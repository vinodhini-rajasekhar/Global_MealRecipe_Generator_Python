from typing import List, Tuple

import pytest
from meal import Meal


def create_sample_meal() -> Meal:
    """creates a sample meal instance for reuse in tests.
    args:
        none
    returns:
        Meal: configured meal instance.
    """
    area: List[str] = ["italian"]
    category: List[str] = ["dinner"]
    ingredients: List[str] = ["tomato", "basil"]
    return Meal("123", area, category, ingredients)


def test_init_and_get_id() -> None:
    """tests initialization and get_id behavior.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()

    assert meal.get_id() == "123"
    assert meal.get_area() == ["italian"]
    assert meal.get_category() == ["dinner"]
    assert meal.get_ingredients() == ["tomato", "basil"]
    assert meal.locked is False
    assert meal.title == ""
    assert meal.instructions == ""
    assert meal.thumb_url == ""
    assert meal.generated is False
    assert meal.multiplier == 1.0


def test_set_id_updates_id() -> None:
    """tests that set_id correctly updates the id.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.set_id("999")

    assert meal.get_id() == "999"


def test_add_area_appends_region() -> None:
    """tests add_area adds a new region to area list.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.add_area("mediterranean")

    assert meal.get_area() == ["italian", "mediterranean"]


def test_add_category_appends_category() -> None:
    """tests add_category adds a new category to category list.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.add_category("vegetarian")

    assert meal.get_category() == ["dinner", "vegetarian"]


def test_add_ingredient_appends_ingredient() -> None:
    """tests add_ingredient adds a new ingredient to ingredient_list.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.add_ingredient("olive oil")

    assert meal.get_ingredients() == ["tomato", "basil", "olive oil"]


def test_locked_default_and_setter_valid_values() -> None:
    """tests default locked value and valid updates through setter.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()

    # default should be false
    assert meal.locked is False

    # set to true
    meal.locked = True
    assert meal.locked is True

    # set back to false
    meal.locked = False
    assert meal.locked is False


def test_locked_setter_raises_typeerror_on_non_bool() -> None:
    """tests locked setter raises typeerror when given non-boolean value.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()

    with pytest.raises(TypeError):
        meal.locked = "yes"  # type: ignore[assignment]


def test_str_representation_contains_core_fields() -> None:
    """tests __str__ output contains id, area, category, and ingredients.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.title = "margherita pizza"

    s = str(meal)

    assert "Meal(" in s
    assert "ID=123" in s
    assert "locked=False" in s
    assert "margherita pizza" in s
    assert "['italian']" in s
    assert "['dinner']" in s
    assert "['tomato', 'basil']" in s


def test_get_list_structure_and_values_default_state() -> None:
    """tests get_list returns expected tuple structure and default values.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()

    result = meal.get_list()
    (
        ID,
        area,
        category,
        ingredient_list,
        title,
        instructions,
        thumb_url,
        generated,
        locked,
        multiplier,
    ) = result

    assert ID == meal.ID
    assert area == meal.area
    assert category == meal.category
    assert ingredient_list == meal.ingredient_list
    assert title == meal.title
    assert instructions == meal.instructions
    assert thumb_url == meal.thumb_url
    assert generated == meal.generated
    assert locked == meal.locked
    assert multiplier == meal.multiplier


def test_get_list_after_modifications() -> None:
    """tests get_list after modifying several attributes.
    args:
        none
    returns:
        none
    """
    meal = create_sample_meal()
    meal.title = "pasta arrabiata"
    meal.instructions = "boil pasta and mix with sauce"
    meal.thumb_url = "http://example.com/pasta.jpg"
    meal.generated = True
    meal.locked = True
    meal.multiplier = 2.5

    result = meal.get_list()
    (
        ID,
        area,
        category,
        ingredient_list,
        title,
        instructions,
        thumb_url,
        generated,
        locked,
        multiplier,
    ) = result

    assert ID == "123"
    assert title == "pasta arrabiata"
    assert instructions == "boil pasta and mix with sauce"
    assert thumb_url == "http://example.com/pasta.jpg"
    assert generated is True
    assert locked is True
    assert multiplier == 2.5
