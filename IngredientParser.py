import re
from typing import Tuple, Optional

class IngredientParser:
    """
    Parses ingredient strings into quantity, unit, and name.
    """
    
    # Common units to look for (sorted by length desc to match longest first)
    UNITS = [
        "tablespoons", "tablespoon", "tbsp", "tbs",
        "teaspoons", "teaspoon", "tsp",
        "cups", "cup",
        "ounces", "ounce", "oz",
        "pounds", "pound", "lb", "lbs",
        "milliliters", "milliliter", "ml",
        "liters", "liter", "l",
        "grams", "gram", "g",
        "kilograms", "kilogram", "kg",
        "pieces", "piece", "pcs",
        "slices", "slice",
        "cloves", "clove",
        "pinch"
    ]
    
    @staticmethod
    def parse(ingredient_str: str) -> Tuple[Optional[float], Optional[str], str]:
        """
        Attempts to parse an ingredient string.
        Returns: (quantity, unit, name)
        quantity: float or None
        unit: str or None (normalized)
        name: str (cleaned)
        """
        s = ingredient_str.strip()
        if not s:
            return None, None, ""
            
        # Regex for leading number (integer, decimal, or fraction)
        # Matches: "1.5", "1 1/2", "1/2", "1"
        qty_pattern = r"^(\d+\s+\d+/\d+|\d+/\d+|\d+(\.\d+)?)"
        match = re.match(qty_pattern, s)
        
        quantity = None
        unit = None
        name = s
        
        if match:
            qty_str = match.group(1)
            try:
                quantity = IngredientParser._parse_quantity_str(qty_str)
                
                # Remove quantity from string
                remainder = s[len(qty_str):].strip()
                
                # Check for Unit
                # We check for unit at the start of the remainder
                parts = remainder.split(' ', 1)
                potential_unit = parts[0].lower().rstrip('s') # simple plural check
                if parts[0].lower() in IngredientParser.UNITS or potential_unit in IngredientParser.UNITS:
                    unit = parts[0]
                    if len(parts) > 1:
                        name = parts[1].strip()
                    else:
                        name = "" # "1 cup" -> name is empty?
                else:
                    # No unit found immediately, check if next word is 'of' ?? "1 cup of flour"
                    pass
                    name = remainder
                    
            except ValueError:
                # Failed to parse quantity number
                pass
                
        return quantity, unit, name

    @staticmethod
    def _parse_quantity_str(qty_str: str) -> float:
        """Helper to parse '1 1/2', '1/2', '1.5' into float."""
        qty_str = qty_str.strip()
        if ' ' in qty_str:
            # Mixed fraction "1 1/2"
            whole, frac = qty_str.split()
            return float(whole) + IngredientParser._parse_fraction(frac)
        elif '/' in qty_str:
            return IngredientParser._parse_fraction(qty_str)
        else:
            return float(qty_str)

    @staticmethod
    def _parse_fraction(frac_str: str) -> float:
        num, den = map(float, frac_str.split('/'))
        return num / den
