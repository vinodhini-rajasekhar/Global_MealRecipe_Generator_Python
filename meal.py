from typing import List

class Meal:
    def __init__(self, ID: str, area: List[str], category: List[str], ingredient_list: List[str]):
        """
        initializes a meal instance
        args:
            ID (str): unique id representing the meal
            area (List[str]): list of regions/cuisines associated with the meal
            category (List[str]): list of categories for the meal
            ingredient_list (List[str]): list of meal ingredients
        returns:
            none
        """
        self.ID = ID
        self.area = area
        self.category = category
        self.ingredient_list = ingredient_list
        self.__locked = False
        self.title = ""
        self.instructions = ""
        self.thumb_url = ""
        self.generated = False
        self.image_pixmap = None
        self.multiplier = 1.0 # Default scale factor

    def get_id(self) -> str:
        """
        returns the meal's id
        args:
            none
        returns:
            str: the id of the meal
        """
        return self.ID

    def set_id(self, new_id: str) -> None:
        """
        sets a new id for the meal
        args:
            new_id (str): the new id to assign
        returns:
            none
        """
        self.ID = new_id

    def get_area(self) -> List[str]:
        """
        returns the list of regions assigned to the meal
        args:
            none
        returns:
            List[str]: meal regions
        """
        return self.area

    def add_area(self, new_area: str) -> None:
        """
        adds a new region to the meal
        args:
            new_area (str): the region to add
        returns:
            none
        """
        self.area.append(new_area)

    def get_category(self) -> List[str]:
        """
        returns list of categories of the meal
        args:
            none
        returns:
            List[str]: meal categories
        """
        return self.category

    def add_category(self, new_category: str) -> None:
        """
        adds a category to the meal.
        args:
            new_category (str): the category to add.
        returns:
            none
        """
        self.category.append(new_category)

    def get_ingredients(self) -> List[str]:
        """
        returns list of ingredients in the meal
        args:
            none
        returns:
            List[str]: ingredients list
        """
        return self.ingredient_list

    def add_ingredient(self, ingredient: str) -> None:
        """
        adds an ingredient to the meal
        args:
            ingredient (str): the ingredient to add
        returns:
            none
        """
        self.ingredient_list.append(ingredient)

    @property
    def locked(self) ->bool:
        """
        returns whether the meal is locked
        args:
            none
        returns:
            bool: true if locked, false otherwise
        """
        return self.__locked

    @locked.setter
    def locked(self, value: bool) -> None:
        """
       sets the locked attribute of the meal
        args:
            value (bool): whether the meal is locked
        returns:
            none
        raises:
            TypeError: if value is not a boolean
        """
        if not isinstance(value, bool):
            raise TypeError("locked must be a boolean")
        self.__locked = value

    def __str__(self):
        """
        string representation of the meal instance
        args:
            none
        returns:
            str: readable representation of meal fields
        """
        return (
            f"Meal(ID={self.ID}, locked={self.locked}, "
            f"title='{self.title}', area={self.area}, "
            f"category={self.category}, ingredients={self.ingredient_list})"
        )
    
    
    def get_list(self):
        """
        returns serialized meal values for reconstruction
        args:
            none
        returns:
            tuple: (id, area, category, ingredient_list, title, instructions,
            thumb_url, generated, locked, multiplier)
        """
        return (
            self.ID,
            self.area,
            self.category,
            self.ingredient_list,
            self.title,
            self.instructions,
            self.thumb_url,
            self.generated,
            self.locked,
            self.multiplier,
        )



