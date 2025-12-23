from meal import Meal
from day import Day
from datetime import date, timedelta
from typing import List

class MealPlan:
    def __init__(self, num_days: int, num_meals_per_day: int, start_date: date):
        """
        initializes a mealplan instance
        args:
            num_days (int): number of days in the meal plan
            num_meals_per_day (int): number of meals planned per day
            start_date (date): date from which the meal plan begins
        returns:
            none
        """
        self.num_days = num_days
        self.num_meals_per_day = num_meals_per_day
        self.start_date=start_date
        self.days: List[Day]=[]

        self.create_days()

    def get_num_days(self) -> int:
        """
        returns number of days in the mealplan
        args:
            none
        returns:
            int: total number of days
        """
        return self.num_days

    def get_num_meals_per_day(self) -> int:
        """
        returns number of meals per day
        args:
            none
        returns:
            int: total meals planned per day
        """
        return self.num_meals_per_day

    #def get_date(self) -> date:
     #   return self.date

    #def set_date(self, new_date: date) -> None:
     #   self.date = new_date

    def create_days(self)->None:
        """
        creates day objects for each day in the plan
        args:
            none
        returns:
            none
        """
        self.days = []
        for i in range(self.num_days):
            day_date = self.start_date + timedelta(days=i)
            self.days.append(Day([],[],[], self.num_meals_per_day, [], day_date))

    def get_all_dates(self) -> List[date]:
        """
        returns list of all dates in the mealplan
        args:
            none
        returns:
            List[date]: list of date objects
        """
        return [day.date for day in self.days]

    def add_meal_to_day(self, day_index: int, meal):
        """
        adds a meal to the specified day index
        args:
            day_index (int): index of the day to which the meal is added
            meal (str): name of the meal to add
        returns:
            none
        """
        if 0 <= day_index < len(self.days):
            self.days[day_index].add_meal(meal)

    def total_meals(self) -> int:
        """
        returns total meals across the full mealplan
        args:
            none
        returns:
            int: sum of meals planned across all days
        """
        return sum(day.get_num_meals() for day in self.days)

    def __str__(self):
        """
        string representation of the mealplan object
        args:
            none
        returns:
            str: readable representation of the mealplan
        """
        return (
            f"MealPlan(start_date={self.start_date}, num_days={self.num_days},"
            f"meals_per_day={self.num_meals_per_day}, total_meals={self.total_meals()})"
        )

    def get_list(self):
        """
        returns serialized mealplan for reconstruction
        args:
            none
        returns:
            Tuple: (num_days, num_meals_per_day, start_date, days_data)
        """
        days_data = []
        for d in self.days:
            days_data.append(d.get_list())
 
        return (self.num_days, self.num_meals_per_day, str(self.start_date), days_data)
 



