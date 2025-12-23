from __future__ import annotations
from api_handler import APIHandler
from typing import List 
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataHandler():
    def __init__(self:DataHandler, api_handler:APIHandler) -> None:
        ''''Initialization DataHandler with an object from APIHandler class
        Args:
            api_handler: an object from APIHandler class
        Returns:
            None
        '''
        self.__api=api_handler
    
    @property
    def api(self)->APIHandler:
        '''Getter for api, gui will only use this
        Args:
            None
        Returns:
            the api handler object
        '''
        return self.__api



    def clean_dish_helper(self,input:dict|None)->dict:
        '''helper function to display items, it will ignore null stuff
        Args:
            input: a dictionary of meals with full info about dish including nulls
        Returns:
            modified_dict: a cleaned dictionary without any none and nulls
        '''
        if not input:
            return{}
        modified_input={}
        for key,value in input.items():
            if value is None or value=="" or value == None or value ==' ':
                continue
            else:
                modified_input[key]=value

        return modified_input
    
    def handler_search_by_food_name(self,food_name:str)->dict:
        ''' This method calls api to search dish by name
        Args:
            food_name: a string with single dish name
        Returns:
            dictionary: a cleaned dictionary with all information about the meal
        '''
        logger.info("Searching meal by name: %s", food_name)
        try:
            dic=self.api.search_meal_by_name_api(food_name)  
        except Exception as e:
            logger.error("Error searching meal by name '%s': %s", food_name, e, exc_info=True)
            return {}

        if dic is None:
            return{}
        else:
            inner_list=dic.get("meals")
            if inner_list is None:
                dic2={}
            else:
                dic2=inner_list[0]
        return self.clean_dish_helper(dic2)
    

    def helper_dic_to_list_of_dic_converter(self,attr:str,initial_dic:dict|None)->List:
        ''''helper fucntion to get seperate dic
        Args:
            initial_dic:gets a dic of dic which has more dic
        Returns:
            List: a list of dictionaries
        '''
        if not initial_dic:
            return []

        dic1 = initial_dic.get(attr)
        if dic1 is None:
            return []

        list_of_dic: List[dict] = []
        for thing in dic1:
            if isinstance(thing, dict):
                cleaned = self.clean_dish_helper(thing)
                list_of_dic.append(cleaned)

        return list_of_dic
       
    def handler_search_by_first_letter(self,letter:str)->list:
        ''' Takes in a list and returns a list of dictionaries that have meals from that letter
        Args:
            letter: takes in a string that has a first letter
        Returns:
            returns a list of dictionaries, each dictionary refers to a meal
        '''
        logger.info("Listing meals by first letter: %s", letter)
        try:
            dic_meals=self.api.list_meals_by_first_letter_api(letter) 
        except Exception as e:
            logger.error("Error listing meals by first letter '%s': %s", letter, e, exc_info=True)
            return []
        return self.helper_dic_to_list_of_dic_converter("meals",dic_meals)
    
    def handler_display_by_id(self,meal_id:str)->dict:
        ''' Takes in mealid in from of string and returns a cleaned dic of that meal info
        Args:
            meal_id: takes in a string that has id of a meal
        Returns:
            returns a dictionary that refers to a meal
        '''
        logger.info("Looking up meal by id: %s", meal_id)
        try:
            dic_meal=self.api.lookup_meal_by_id_api(meal_id) 
        except Exception as e:
            logger.error("Error looking up meal by id '%s': %s", meal_id, e, exc_info=True)
            return {}
        if dic_meal is None:
            return{}
        else:
            inner_list=dic_meal.get("meals")
            if inner_list is None:
                dic2={}
            else:
                dic2=inner_list[0]
        return self.clean_dish_helper(dic2)
    

    def single_random_meal(self)->dict:
        '''This returns a dic of 1 meal info
        Args:
            None
        Returns:
            returns a dictionary that refers to a meal'''
        try:
            random_meal=self.api.get_random_meal_api()
        except Exception as e:
            logger.error("Error getting random meal: %s", e, exc_info=True)
            return {}
        
        if random_meal is None:
            return{}
        else:
            inner_list=random_meal.get("meals")
            if inner_list is None:
                dic2={}
            else:
                dic2=inner_list[0]
        return self.clean_dish_helper(dic2)


    def meal_category_description(self)->List:
        ''''used ot give description of each meal category it create a df for category
        Args:
            None
        Returns:
            a list of dictionaries, where each dictionary has category id and description
        '''
        try:
            logger.info("Listing meal category descriptions")
        except Exception as e:
            logger.error("Error listing categories: %s", e, exc_info=True)
            return []

        categories_description=self.api.list_categories_api()
        l1=self.helper_dic_to_list_of_dic_converter("categories",categories_description)
        return(l1)
    

    def initial_gui_population_category(self)->List:
        ''''Returns all meal categories
        Args:
            None
        Returns:
            a list of dictionary, where each dic has a category name'''
        logger.info("Initial GUI population: categories")
        try:
            dic_category_name=self.api.list_all_categories_api()
        except Exception as e:
            logger.error("Error listing all categories: %s", e, exc_info=True)
            return []
        return self.helper_dic_to_list_of_dic_converter("meals",dic_category_name)
    
    def initial_gui_population_area(self)->List:
        ''''Returns all area categories
        Args:
            None
        Returns:
            a list of dictionary, where each dic has a area name'''
        logger.info("Initial GUI population: areas")
        try:
            dic_area_name=self.api.list_all_areas_api()
        except Exception as e:
            logger.error("Error listing all areas: %s", e, exc_info=True)
            return []
        return self.helper_dic_to_list_of_dic_converter("meals",dic_area_name)
    
    def initial_gui_population_ingredient(self)->List:
        ''''Returns all ingredients
        Args:
            None
        Returns:
            a list of dictionary, where each dic has a ingredient name'''
        logger.info("Initial GUI population: ingredients")
        try:
            dic_ingredient_name=self.api.list_all_ingredients_api()
        except Exception as e:
            logger.error("Error listing all ingredients: %s", e, exc_info=True)
            return []
        return self.helper_dic_to_list_of_dic_converter("meals",dic_ingredient_name)
    
    # handler_find_meal modified using Chatgpt 
    def handler_find_meal(self,
    list_categories: list | None = None,
    list_area: list | None = None,
    list_ingredients: list | None = None
    ) -> list:
        '''
        Find meals that match selected categories, areas, and ingredients.
        Args:
            list_categories: a list of categories 
            list_area: a list of area names
            list_ingredients: a list of ingredients
        Returns:
            List: a list of  meal dicts with idMeal, strMeal, strMealThumb.
        '''
        if list_categories is None:
            list_categories = []
        if list_area is None:
            list_area = []
        if list_ingredients is None:
            list_ingredients = []

        logger.info("Finding meals with categories=%s, areas=%s, ingredients=%s",list_categories, list_area, list_ingredients)

        id_to_meal = {}

    
        category_ids = set()
        for cat in list_categories:
            try:
                res = self.api.filter_by_category_api(cat)
            except Exception as e:
                logger.error("Error filtering by category '%s': %s", cat, e, exc_info=True)
                continue
            meals_list = self.helper_dic_to_list_of_dic_converter("meals", res)
            for meal in meals_list:
                meal_id = meal.get("idMeal")
                if not meal_id:
                    continue
                category_ids.add(meal_id)
                if meal_id not in id_to_meal:
                    id_to_meal[meal_id] = {
                        "idMeal": meal_id,
                        "strMeal": meal.get("strMeal"),
                        "strMealThumb": meal.get("strMealThumb"),
                    }

        area_ids = set()
        for area in list_area:
            try:
                res = self.api.filter_by_area_api(area)
            except Exception as e:
                logger.error("Error filtering by area '%s': %s", area, e, exc_info=True)
                continue
            meals_list = self.helper_dic_to_list_of_dic_converter("meals", res)
            for meal in meals_list:
                meal_id = meal.get("idMeal")
                if not meal_id:
                    continue
                area_ids.add(meal_id)
                if meal_id not in id_to_meal:
                    id_to_meal[meal_id] = {
                        "idMeal": meal_id,
                        "strMeal": meal.get("strMeal"),
                        "strMealThumb": meal.get("strMealThumb"),
                    }

        ingredient_ids = set()
        for ing in list_ingredients:
            try:
                res = self.api.filter_by_ingredient_api(ing)
            except Exception as e:
                logger.error("Error filtering by ingredient '%s': %s", ing, e, exc_info=True)
                continue
            meals_list = self.helper_dic_to_list_of_dic_converter("meals", res)
            for meal in meals_list:
                meal_id = meal.get("idMeal")
                if not meal_id:
                    continue
                ingredient_ids.add(meal_id)
                if meal_id not in id_to_meal:
                    id_to_meal[meal_id] = {
                        "idMeal": meal_id,
                        "strMeal": meal.get("strMeal"),
                        "strMealThumb": meal.get("strMealThumb"),
                    }

        id_sets = []
        if category_ids:
            id_sets.append(category_ids)
        if area_ids:
            id_sets.append(area_ids)
        if ingredient_ids:
            id_sets.append(ingredient_ids)

        if not id_sets:
            logger.info("No filters applied or no IDs found; returning empty list.")
            return []
        final_ids = set.intersection(*id_sets)
        if not final_ids:
            logger.info("No meals matched all selected filters; returning empty list.")
            return []

      
        result_meals = []
        for meal_id in final_ids:
            info = id_to_meal.get(meal_id)
            if info:
                result_meals.append(info)

        logger.info("Found %d meals matching filters.", len(result_meals))
        return result_meals


    def handler_filtered_random_meal(self,list_categories: list | None = None,list_area: list | None = None,list_ingredients: list | None = None)->dict:
        '''
        Find a random meal that match selected categories, areas, and ingredients.
        Args:
            list_categories: a list of categories 
            list_area: a list of area names
            list_ingredients: a list of ingredients
        Returns:
            a dictionary with information about the meal
        '''
        logger.info("Getting filtered random meal with categories=%s, areas=%s, ingredients=%s",list_categories, list_area, list_ingredients)
        try:
            meal_list=self.handler_find_meal(list_categories,list_area,list_ingredients)
        except Exception as e:
            logger.error("Error getting filtered random meal: %s", e, exc_info=True)
            return {}
        if not meal_list:
            logger.info("No meals found for filters; returning empty dict.")
            return {}
        chosen = random.choice(meal_list)
        logger.info("Selected random meal id=%s", chosen.get("idMeal"))
        return chosen
        

# api = APIHandler()

# # Create DataHandler using the API handler
# dh = DataHandler(api)

# # ---- TEST 1: search by food name ----
# print("\n=== TEST: Search by food name ===")
# result = dh.handler_search_by_food_name("Arrabiata")
# print(result)
# print("-"*40)
# print(dh.handler_display_by_id("52772"))
# print("-"*100)
# print(dh.single_random_meal())
# # # print("-"*100)
# # # print(dh.meal_category_description())
# # # print("-"*100)
# # # print(dh.initial_gui_population_category())

# # # print("-"*100)
# # # print(dh.initial_gui_population_area())

# # print("-"*100)
# # print(dh.initial_gui_population_ingredient())
# print(dh.handler_filtered_random_meal(["Chicken","Pasta"],["Italian","Italian","American"],["Chicken","Salt"]))