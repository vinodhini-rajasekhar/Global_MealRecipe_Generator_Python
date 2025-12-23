from datetime import date, timedelta
from typing import List, Tuple

import pytest
from MealPlan import MealPlan
from day import Day


def create_sample_mealplan(num_days: int = 3, num_meals_per_day: int = 2) -> MealPlan:
    """creates a sample mealplan instance for reuse across tests.
    args:
        num_days (int): number of days in the mealplan.
        num_meals_per_day (int): meals planned per day.
    returns:
        MealPlan: configured mealplan instance.
    """
    start = date(2025, 1, 1)
    return MealPlan(num_days=num_days, num_meals_per_day=num_meals_per_day, start_date=start)


def test_init_and_basic_getters() -> None:
    """tests initialization and getter methods for a typical case.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=4, num_meals_per_day=3)

    assert mp.get_num_days() == 4
    assert mp.get_num_meals_per_day() == 3
    assert mp.start_date == date(2025, 1, 1)
    assert len(mp.days) == 4
    # each day should have num_meals_per_day as initial num_meals
    for d in mp.days:
        assert d.get_num_meals() == 3


def test_create_days_resets_and_rebuilds_days() -> None:
    """tests that create_days rebuilds the days list correctly.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=1)

    # modify days to ensure recreate works
    mp.days = []
    mp.num_days = 3
    mp.num_meals_per_day = 2

    mp.create_days()

    assert len(mp.days) == 3
    for d in mp.days:
        assert d.get_num_meals() == 2


def test_date_sequence_in_days_is_consecutive() -> None:
    """tests that day dates are consecutive starting from start_date.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=5, num_meals_per_day=1)

    for i, d in enumerate(mp.days):
        expected_date = mp.start_date + timedelta(days=i)
        assert d.get_date() == expected_date


def test_get_all_dates_returns_all_day_dates() -> None:
    """tests get_all_dates returns list of all dates in the plan.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=3, num_meals_per_day=1)
    dates = mp.get_all_dates()

    assert len(dates) == 3
    assert dates == [
        date(2025, 1, 1),
        date(2025, 1, 2),
        date(2025, 1, 3),
    ]


def test_add_meal_to_day_valid_index() -> None:
    """tests add_meal_to_day adds a meal when index is valid.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=0)

    mp.add_meal_to_day(0, "pasta")
    mp.add_meal_to_day(0, "salad")

    assert mp.days[0].get_meal_names() == ["pasta", "salad"]
    assert mp.days[0].get_num_meals() == 2


def test_add_meal_to_day_invalid_index_no_crash() -> None:
    """tests add_meal_to_day does nothing on invalid index.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=0)

    # negative index
    mp.add_meal_to_day(-1, "should not be added")
    # index beyond range
    mp.add_meal_to_day(5, "should not be added")

    assert mp.days[0].get_num_meals() == 0
    assert mp.days[1].get_num_meals() == 0


def test_total_meals_with_zero_initial_meals() -> None:
    """tests total_meals when all days start with zero meals.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=3, num_meals_per_day=0)

    assert mp.total_meals() == 0

    mp.add_meal_to_day(0, "pasta")
    mp.add_meal_to_day(1, "salad")
    mp.add_meal_to_day(1, "soup")

    assert mp.total_meals() == 3


def test_total_meals_with_nonzero_initial_meals() -> None:
    """tests total_meals when days are initialized with meals.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=3)

    # 2 days * 3 meals per day
    assert mp.total_meals() == 6

    mp.add_meal_to_day(0, "extra")
    assert mp.total_meals() == 7


def test_str_representation_contains_core_fields() -> None:
    """tests __str__ includes key mealplan attributes.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=1)
    s = str(mp)

    assert "MealPlan(" in s
    assert f"start_date={mp.start_date}" in s
    assert f"num_days={mp.num_days}" in s
    assert f"meals_per_day={mp.num_meals_per_day}" in s
    assert f"total_meals={mp.total_meals()}" in s


def test_get_list_structure_and_values() -> None:
    """tests get_list returns expected tuple structure and values.
    args:
        none
    returns:
        none
    """
    mp = create_sample_mealplan(num_days=2, num_meals_per_day=1)

    result = mp.get_list()
    num_days, num_meals_per_day, start_date_str, days_data = result

    assert num_days == mp.num_days
    assert num_meals_per_day == mp.num_meals_per_day
    assert start_date_str == str(mp.start_date)
    assert isinstance(days_data, list)
    assert len(days_data) == mp.num_days
