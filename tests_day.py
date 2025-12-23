from datetime import date
from typing import List, Tuple

import pytest
from day import Day


class DummyMeal:
    
    def __init__(self, value: str) -> None:
        """initializes a dummymeal instance.
        args:
            value (str): value used to identify the dummy meal.
        returns:
            none
        """
        self.value = value

    def get_list(self) -> Tuple[str]:
        """returns a serialized representation of the dummy meal.
        args:
            none
        returns:
            Tuple[str]: single-element tuple containing the stored value.
        """
        return (self.value,)


def create_sample_day(num_meals: int = 2) -> Day:
    """creates a sample day instance for reuse across tests.
    args:
        num_meals (int): number of meal names to include in the sample day.
    returns:
        Day: configured day instance for tests.
    """
    area: List[str] = ["italian"]
    category: List[str] = ["dinner"]
    ingredient_list: List[str] = ["tomato", "basil"]
    meal_names: List[str] = ["pasta", "salad"][:num_meals]
    return Day(area, category, ingredient_list, num_meals, meal_names, date(2025, 1, 1))


def test_init_and_getters_basic() -> None:
    """tests initialization and basic getters with a typical case.
    args:
        none
    returns:
        none
    """
    d = create_sample_day(num_meals=2)

    assert d.get_num_meals() == 2
    assert d.get_meal_names() == ["pasta", "salad"]
    assert d.get_date() == date(2025, 1, 1)


def test_init_zero_meals_boundary() -> None:
    """tests boundary behavior when day is created with zero meals.
    args:
        none
    returns:
        none
    """
    d = Day(area=[], category=[], ingredient_list=[], num_meals=0, meal_names=[], date_obj=date(2025, 1, 2))

    assert d.get_num_meals() == 0
    assert d.get_meal_names() == []
    assert d.get_date() == date(2025, 1, 2)


def test_add_meal_updates_count_and_list_from_zero() -> None:
    """tests that add_meal updates both count and list from zero meals.
    args:
        none
    returns:
        none
    """
    d = Day(
        area=["indian"],
        category=["lunch"],
        ingredient_list=["rice"],
        num_meals=0,
        meal_names=[],
        date_obj=date(2025, 1, 3),
    )

    d.add_meal("dal chawal")

    assert d.get_num_meals() == 1
    assert d.get_meal_names() == ["dal chawal"]


def test_add_multiple_meals_keeps_correct_count() -> None:
    """tests that multiple calls to add_meal keep count and list in sync.
    args:
        none
    returns:
        none
    """
    d = Day(
        area=["mexican"],
        category=["dinner"],
        ingredient_list=["tortilla"],
        num_meals=0,
        meal_names=[],
        date_obj=date(2025, 1, 4),
    )

    d.add_meal("tacos")
    d.add_meal("quesadilla")

    assert d.get_num_meals() == 2
    assert d.get_meal_names() == ["tacos", "quesadilla"]


def test_str_representation_contains_key_fields() -> None:
    """tests that __str__ output contains areas, categories, and meals.
    args:
        none
    returns:
        none
    """
    d = create_sample_day(num_meals=2)
    s = str(d)

    assert "areas=" in s
    assert "categories=" in s
    assert "meals=" in s
    assert "pasta" in s
    assert "salad" in s


def test_get_list_structure_and_values_empty_meals_list() -> None:
    """tests get_list structure and values when meals_list is empty.
    args:
        none
    returns:
        none
    """
    d = create_sample_day(num_meals=1)

    result = d.get_list()
    area, category, ingredient_list, num_meals, meal_names, date_str, meals_data = result

    assert area == d.area
    assert category == d.category
    assert ingredient_list == d.ingredient_list
    assert num_meals == d.get_num_meals()
    assert meal_names == d.get_meal_names()
    assert date_str == str(d.get_date())
    assert meals_data == []



