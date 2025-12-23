from meal import Meal
from day import Day
from MealPlan import MealPlan
from shopping_list_generator import ShoppingListGenerator

# Create a dummy meal plan
mp = MealPlan(7, 3)
mp.days = []

# Create a day with a meal
day = Day([], [], [], 3, [], "2023-01-01")
day.meals_list = []

# Meal with ingredients
m1 = Meal("Test Meal", ["1 cup Flour", "2 eggs", "pinch of salt"], [], [])
m1.multiplier = 2.0
day.meals_list.append(m1)

# Empty meals
day.meals_list.append(Meal("Empty", [], [], []))
day.meals_list.append(Meal("Empty", [], [], []))

mp.days.append(day)

# Generate
print("Generating...")
data = ShoppingListGenerator.generate(mp, "Metric")
print("Result:", data)

# Test headers
aggregated = data.get('aggregated', {})
others = data.get('others', [])

plain_text = "SHOPPING LIST\n=============\n\n"
if aggregated:
    plain_text += "INGREDIENTS:\n"
    for name in sorted(aggregated.keys()):
        plain_text += f"- {name}\n"
        
print("Plain Text Preview:\n", plain_text)
