import pytest
from DataHandler import DataHandler  

############## Generated using ChatGpt ##################


class DummyAPIHandler:
    """
    Fake APIHandler used for unit tests.
    It returns fixed data so tests are deterministic.
    """

    def __init__(self) -> None:
        self.meal_italian_chicken = {
            "idMeal": "101",
            "strMeal": "Italian Chicken",
            "strMealThumb": "thumb_italian_chicken.jpg",
        }
        self.meal_pasta = {
            "idMeal": "102",
            "strMeal": "Simple Pasta",
            "strMealThumb": "thumb_pasta.jpg",
        }
        self.meal_american_beef = {
            "idMeal": "103",
            "strMeal": "American Beef",
            "strMealThumb": "thumb_american_beef.jpg",
        }

    def search_meal_by_name_api(self, name: str) -> dict | None:
        if name.lower() == "arrabiata":
            return {
                "meals": [
                    {
                        "idMeal": "200",
                        "strMeal": "Arrabiata",
                        "strMealThumb": "thumb_arrabiata.jpg",
                        "strArea": "",
                        "strInstructions": None,
                    }
                ]
            }
        return {"meals": None}

    def list_meals_by_first_letter_api(self, letter: str) -> dict | None:
        if letter.lower() == "a":
            return {
                "meals": [
                    {
                        "idMeal": "200",
                        "strMeal": "Arrabiata",
                        "strMealThumb": "thumb_arrabiata.jpg",
                    },
                    {
                        "idMeal": "201",
                        "strMeal": "Apple Pie",
                        "strMealThumb": "thumb_applepie.jpg",
                    },
                ]
            }
        return {"meals": None}

    def lookup_meal_by_id_api(self, meal_id: str) -> dict | None:
        if meal_id == "101":
            return {"meals": [self.meal_italian_chicken]}
        elif meal_id == "102":
            return {"meals": [self.meal_pasta]}
        return {"meals": None}

    def get_random_meal_api(self) -> dict | None:

        return {"meals": [self.meal_pasta]}


    def list_categories_api(self) -> dict | None:
        # used by meal_category_description
        return {
            "categories": [
                {
                    "idCategory": "1",
                    "strCategory": "Chicken",
                    "strCategoryDescription": "All chicken-based meals",
                    "extra": None,
                },
                {
                    "idCategory": "2",
                    "strCategory": "Beef",
                    "strCategoryDescription": "",
                },
            ]
        }

    def list_all_categories_api(self) -> dict | None:
        return {
            "meals": [
                {"strCategory": "Chicken"},
                {"strCategory": "Pasta"},
            ]
        }

    def list_all_areas_api(self) -> dict | None:
        return {
            "meals": [
                {"strArea": "Italian"},
                {"strArea": "American"},
            ]
        }

    def list_all_ingredients_api(self) -> dict | None:
        return {
            "meals": [
                {"strIngredient": "Chicken"},
                {"strIngredient": "Salt"},
            ]
        }


    def filter_by_category_api(self, category: str) -> dict | None:
        # "Chicken" => meal_italian_chicken
        # "Pasta"   => meal_pasta
        if category == "Chicken":
            return {"meals": [self.meal_italian_chicken]}
        if category == "Pasta":
            return {"meals": [self.meal_pasta]}
        return {"meals": None}

    def filter_by_area_api(self, area: str) -> dict | None:
        # "Italian"  => meal_italian_chicken
        # "American" => meal_american_beef
        if area == "Italian":
            return {"meals": [self.meal_italian_chicken]}
        if area == "American":
            return {"meals": [self.meal_american_beef]}
        return {"meals": None}

    def filter_by_ingredient_api(self, ingredient: str) -> dict | None:
        # "Chicken" => meal_italian_chicken
        # "Beef"    => meal_american_beef
        if ingredient == "Chicken":
            return {"meals": [self.meal_italian_chicken]}
        if ingredient == "Beef":
            return {"meals": [self.meal_american_beef]}
        return {"meals": None}


# ---------- Helper to create a DataHandler with DummyAPI ----------

def make_data_handler() -> DataHandler:
    dummy_api = DummyAPIHandler()
    return DataHandler(dummy_api) # type: ignore


# ---------- Tests for clean_dish_helper ----------

def test_clean_dish_helper_removes_empty_and_none():
    dh = make_data_handler()
    raw = {
        "a": None,
        "b": "",
        "c": " ",
        "d": "OK",
        "e": 0,
    }
    cleaned = dh.clean_dish_helper(raw)
    # Only "d" and "e" should remain
    assert cleaned == {"d": "OK", "e": 0}


def test_clean_dish_helper_with_none_input():
    dh = make_data_handler()
    assert dh.clean_dish_helper(None) == {}
    assert dh.clean_dish_helper({}) == {}

# ---------- Tests for helper_dic_to_list_of_dic_converter ----------

def test_helper_dic_to_list_of_dic_converter_meals():
    dh = make_data_handler()
    initial = {
        "meals": [
            {"idMeal": "1", "strMeal": "Test1", "extra": None},
            {"idMeal": "2", "strMeal": "Test2", "extra": ""},
        ]
    }
    result = dh.helper_dic_to_list_of_dic_converter("meals", initial)
    assert len(result) == 2
    assert result[0] == {"idMeal": "1", "strMeal": "Test1"}
    assert result[1] == {"idMeal": "2", "strMeal": "Test2"}


def test_helper_dic_to_list_of_dic_converter_missing_key():
    dh = make_data_handler()
    assert dh.helper_dic_to_list_of_dic_converter("unknown", {"meals": []}) == []
    assert dh.helper_dic_to_list_of_dic_converter("meals", None) == []



#####################   Gpt code ends here ####################

def test_handler_001()->None:
    ''' Testing dearch by name and seeing if null is removed'''
    dh = make_data_handler()
    result = dh.handler_search_by_food_name("Arrabiata")
    assert result["idMeal"] == "200"
    assert result["strMeal"] == "Arrabiata"
    assert "strInstructions" not in result  
    assert "strArea" not in result   


def test_handler_002()->None:
    '''Testing to see if unknown stuff is passed if it returns empty dic  '''
    dh = make_data_handler()
    result = dh.handler_search_by_food_name("smth")
    assert result == {} 


def test_handler_003()->None:
    ''' Testing if  list is populated'''
    dh = make_data_handler()
    cats = dh.initial_gui_population_category()
    assert isinstance(cats, list)
    assert len(cats) == 2
    assert {"strCategory": "Chicken"} in cats
    assert {"strCategory": "Pasta"} in cats


def test_handler_004()->None:
    ''' Testing if area list is populated'''
    dh = make_data_handler()
    areas = dh.initial_gui_population_area()
    assert {"strArea": "Italian"} in areas
    assert {"strArea": "American"} in areas


def test_handler_005()->None:
    ''' Testing if ingredients list is populated'''
    dh = make_data_handler()
    ings = dh.initial_gui_population_ingredient()
    assert {"strIngredient": "Chicken"} in ings
    assert {"strIngredient": "Salt"} in ings


def test_handler_006()->None:
    '''Testing generation of 1 random meal'''
    dh = make_data_handler()
    meal = dh.single_random_meal()
    assert meal["idMeal"] == "102"
    assert meal["strMeal"] == "Simple Pasta"
    assert "strInstructions" not in meal  


def test_handler_007()->None:
    '''Testing find meal for empty string'''
    dh = make_data_handler()
    result = dh.handler_find_meal()
    assert result == []


def test_handler_008()->None:
    '''testing to see result if only a category is filtered'''
    dh = make_data_handler()
    result = dh.handler_find_meal(list_categories=["Chicken"])
    assert len(result) == 1
    assert result[0]["idMeal"] == "101"
    assert result[0]["strMeal"] == "Italian Chicken"


def test_handler_009()->None:
    '''tesiting to see if multiple filter options are there'''
    dh = make_data_handler()
    result = dh.handler_find_meal(
        list_categories=["Chicken"],
        list_area=["Italian"],
        list_ingredients=["Chicken"],
    )
    assert len(result) == 1
    meal = result[0]
    assert meal["idMeal"] == "101"
    assert meal["strMeal"] == "Italian Chicken"


def test_handler_010()->None:
    '''testing for case when intersection is empty'''
    dh = make_data_handler()
    result = dh.handler_find_meal(
        list_categories=["Chicken"],
        list_area=["American"],
        list_ingredients=["Chicken"],
    )
    assert result == []

def test_handler_011()->None:
    ''' testing filtered random meal'''
    dh = make_data_handler()
    result = dh.handler_filtered_random_meal(
        list_categories=["Chicken"],
        list_area=["Italian"],
        list_ingredients=["Chicken"],
    )
    assert result["idMeal"] == "101"
    assert result["strMeal"] == "Italian Chicken"


def test_handler_012()->None:
    ''' testing when intersection of filter is empty'''
    dh = make_data_handler()
    result = dh.handler_filtered_random_meal(
        list_categories=["Pasta"],
        list_area=["American"],
        list_ingredients=["Beef"],
    )
    assert result == {}
