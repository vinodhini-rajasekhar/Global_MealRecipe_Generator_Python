from typing import Dict, List, Tuple, Any, Optional
from IngredientParser import IngredientParser
from Units import Units
# Forward declaration issue possible, so we use Any or import inside method if needed
# from DataHandler import DataHandler

class ShoppingListGenerator:
    """
    Generates a shopping list from a MealPlan.
    """
    
    def __init__(self, units_handler: Units = None):
        # We need a Units INSTANCE? Units is designed to be instantiated per item.
        # But we verify `Units` class design: `__init__(self, quantity, unit)`
        # It's a "Value Object", not a converter service.
        # We will instantiate it on the fly.
        pass

    @staticmethod
    def generate(meal_plan, target_unit_system: str = "Metric", data_handler: Any = None) -> dict:
        """
        Aggregates ingredients from the meal plan.
        
        Returns a dict:
        {
            'aggregated': { 'ingredient_name': {'unit': quantity, ...} },
            'others': [ 'raw string 1', 'raw string 2' ]
        }
        """
        aggregated = {}
        others = []
        
        # We need to normalize ingredient names (lowercase, maybe stemming?)
        # For now, simple lowercase.
        
        if not meal_plan:
            return {'aggregated': {}, 'others': []}
            
        days = meal_plan.days
        # Logic:
        # 1. Parse raw ingredients.
        # 2. Normalize to "smallmetric" (ml/g) using Units.
        # 3. Sum these base values.
        # 4. Convert final sums to Target System.
        
        for day in days:
            for meal in day.meals_list:
                multiplier = getattr(meal, 'multiplier', 1.0)
                
                # Need ingredients for this meal
                # Since meal.ingredient_list now holds CONSTRAINTS, we must fetch the ACTUAL result ingredients
                # using the meal ID.
                
                ingredients_to_process = []
                
                if data_handler and meal.ID and meal.generated:
                    # Fetch Full Details (Result)
                    # Use cache inside handler if possible? 
                    # handler_display_by_id has internal cache? No, it calls APIHandler which calls `lookup_meal_by_id_api`
                    # We should hope APIHandler caches. (It does for GET requests usually)
                    
                    try:
                        full_data = data_handler.handler_display_by_id(meal.ID)
                        # Extract ingredients from dict
                        if full_data:
                            for i in range(1, 21):
                                ing = full_data.get(f'strIngredient{i}')
                                meas = full_data.get(f'strMeasure{i}', '').strip()
                                if ing and ing.strip():
                                    ingredients_to_process.append(f"{meas} {ing.strip()}")
                    except Exception as e:
                        print(f"Error fetching details for shopping list ({meal.ID}): {e}")
                        # Fallback? If we can't fetch, maybe it was a manual entry?
                        # If manually entered (not generated), stick to what we have?
                        pass
                
                # If we couldn't fetch (or API failed), fallback to using whatever is in ingredient_list 
                # (which might be just constraints like "Chicken"). Better than nothing?
                # Or empty? Constraints aren't items.
                if not ingredients_to_process:
                     # If generated, fallback is risky.
                     # If NOT generated (Manual Planner?), maybe ingredient_list IS the ingredients?
                     if not meal.generated and meal.ingredient_list:
                         ingredients_to_process = meal.ingredient_list
                
                if not ingredients_to_process: continue
                
                for raw_ing in ingredients_to_process:
                    qty, unit, name = IngredientParser.parse(raw_ing)
                    
                    if qty is not None:
                        # Scale qty is handled inside Units.get_quantity(..., multiplier)
                        # We pass qty and multiplier to Units
                        
                        clean_name = name.lower().strip()
                        if not clean_name: clean_name = "unknown item"
                        
                        if clean_name not in aggregated:
                            aggregated[clean_name] = {'volume_ml': 0.0, 'mass_g': 0.0, 'others': {}}
                        
                        # Normalize using 'smallmetric'
                        u_helper = Units(qty, unit if unit else "")
                        
                        # get_quantity returns (float, str)
                        metric_qty, metric_unit = u_helper.get_quantity("smallmetric", multiplier)
                        
                        converted = False
                        
                        if metric_unit == 'ml':
                            aggregated[clean_name]['volume_ml'] += metric_qty
                            converted = True
                        elif metric_unit == 'g':
                            aggregated[clean_name]['mass_g'] += metric_qty
                            converted = True
                            
                        if not converted:
                             # Unconverted unit
                             u_key = metric_unit.lower().strip()
                             if u_key in aggregated[clean_name]['others']:
                                 aggregated[clean_name]['others'][u_key] += metric_qty
                             else:
                                 aggregated[clean_name]['others'][u_key] = metric_qty
                                 
                    else:
                        others.append(raw_ing)
        
        # Post-process: Convert sums to Target System
        final_aggregated = {}
        
        for name, data in aggregated.items():
            final_aggregated[name] = {}
            
            # 1. Process Volume
            vol = data['volume_ml']
            if vol > 0.0001: 
                u = Units(vol, "ml")
                t_qty, t_unit = u.get_quantity(target_unit_system, 1.0)
                final_aggregated[name][t_unit] = t_qty
                
            # 2. Process Mass
            mass = data['mass_g']
            if mass > 0.0001:
                u = Units(mass, "g")
                t_qty, t_unit = u.get_quantity(target_unit_system, 1.0)
                
                if t_unit in final_aggregated[name]:
                     final_aggregated[name][t_unit] += t_qty
                else:
                     final_aggregated[name][t_unit] = t_qty
                     
            # 3. Process Others
            for unit, qty in data['others'].items():
                u = Units(qty, unit)
                t_qty, t_unit = u.get_quantity(target_unit_system, 1.0)
                
                if t_unit in final_aggregated[name]:
                     final_aggregated[name][t_unit] += t_qty
                else:
                     final_aggregated[name][t_unit] = t_qty
                        
        return {
            'aggregated': final_aggregated,
            'others': sorted(list(set(others))) # Unique and sorted
        }
