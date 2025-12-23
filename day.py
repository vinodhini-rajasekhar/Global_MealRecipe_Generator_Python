from meal import Meal
from datetime import date
from typing import List
 
class Day:
    def __init__(self, area: List[str], category: List[str], ingredient_list: List[str], num_meals: int, meal_names: List[str], date_obj: date):
        """
        initializes a day instance
        args:
            area (List[str]): regions/cuisines of meals
            category (List[str]): categories of meals
            ingredient_list (List[str]): ingredients used in the day
            num_meals (int): number of meals planned for the day
            meal_names (List[str]): list of meal names planned
            date_obj (date): date corresponding to this day
        returns:
            none
        """
        self.area = area
        self.category = category
        self.ingredient_list = ingredient_list
        self.num_meals = num_meals
        self.meal_names = meal_names
        self.date = date_obj # Explicitly store date
        self.meals_list: List[Meal] = [] # Initialize empty list for Meal objects
 
    def get_num_meals(self) -> int:
        """
        returns the number of meals plannedd
        args:
            none
        returns:
            int: total number of meals for the day
        """
        return self.num_meals
 
    def get_meal_names(self) -> List[str]:
        """
       returns the list of meals for the day.
        args:
            none
        returns:
            List[str]: list of meal names
        """
        return self.meal_names
 
    def add_meal(self, meal_name: str) -> None:
        """
        adds a meal name and updates the meal count.
        args:
            meal_name (str): name of the meal to add.
        returns:
            none
        """
        self.meal_names.append(meal_name)
        self.num_meals = len(self.meal_names)
 
    def get_date(self) -> date:
        """
        returns the date associated with this day.
        args:
            none
        returns:
            date: date object for this da
        """
        return self.date
 
    def __str__(self) -> str:
        """
        string representation of the day object.
        args:
            none
        returns:
            str: readable representation of the day
        """
        return f"Day: areas={self.area}, categories={self.category}, meals={self.meal_names}"
   
    def get_list(self):
        """
       returns serialized day data for reconstruction.
        args:
            none
        returns:
            Tuple: (area, category, ingredient_list, num_meals, meal_names, date, meals_data)
        """
        meals_data = [m.get_list() for m in self.meals_list]
        return (self.area, self.category, self.ingredient_list, self.num_meals, self.meal_names, str(self.date), meals_data)