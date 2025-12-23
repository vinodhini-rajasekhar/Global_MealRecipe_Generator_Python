
import pytest
from unittest.mock import Mock, MagicMock, patch
from PyQt6.QtWidgets import QApplication, QWidget
import sys
from datetime import date

# Import classes to test
# Adjust imports based on actual file locations if needed
from meal_planner_logic import MealPlannerLogic
from DataHandler import DataHandler

@pytest.fixture(scope="module")
def qapp():
    """Create QApplication instance for Qt widgets."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app

@pytest.fixture
def mock_data_handler():
    """Mocks the DataHandler class."""
    handler = Mock(spec=DataHandler)
    handler.api = Mock() # Mock the internal api property if accessed
    return handler

@pytest.fixture
def logic(qapp, mock_data_handler):
    """Creates a MealPlannerLogic instance with mocked DataHandler."""
    # We need to mock MealPlan and Day etc if they are complex, 
    # but MealPlannerLogic creates them internally.
    # We might need to patch 'meal_planner_logic.MealPlan' if we want to isolate logic.
    # For now, let's let it create real MealPlan objects (since they are data classes mostly).
    
    # Logic init: __init__(self, data_handler, settings_callback)
    logic = MealPlannerLogic(mock_data_handler, lambda: {})
    return logic

class TestMealPlannerLogic:
    """Test the MealPlannerLogic class with DataHandler."""

    def test_initialization(self, logic, mock_data_handler):
        """Test that Logic initializes with DataHandler."""
        assert logic.data_handler == mock_data_handler
        assert hasattr(logic, 'meal_plan')

    def test_generate_single_meal_random(self, logic, mock_data_handler):
        """Test random generation (no filters)."""
        # Setup mock return for single_random_meal
        mock_meal_data = {
            'idMeal': '12345',
            'strMeal': 'Test Random Meal',
            'strInstructions': 'Cook it.',
            'strMealThumb': 'http://example.com/img.jpg'
        }
        mock_data_handler.single_random_meal.return_value = mock_meal_data
        
        # Access a meal object to generate
        day = logic.meal_plan.days[0]
        meal = day.meals_list[0]
        
        # Execute logic (synchronous for test)
        logic.generate_single_meal_logic(meal, is_threaded=False)
        
        # Verify interactions
        mock_data_handler.single_random_meal.assert_called_once()
        assert meal.title == 'Test Random Meal'
        assert meal.generated is True
        assert meal.ID == '12345'

    def test_generate_single_meal_filtered(self, logic, mock_data_handler):
        """Test generation with filters using handler_find_meal."""
        # Setup a meal with filters
        day = logic.meal_plan.days[0]
        meal = day.meals_list[0]
        meal.category = ['Beef']
        meal.area = ['British']
        
        # Setup mock return for handler_find_meal (returns LIST of candidates)
        candidates = [
            {'idMeal': '55555', 'strMeal': 'Beef Wellington', 'strMealThumb': ''},
            {'idMeal': '66666', 'strMeal': 'Beef Pie', 'strMealThumb': ''}
        ]
        mock_data_handler.handler_find_meal.return_value = candidates
        
        # Setup mock return for handler_display_by_id (fetching details of chosen one)
        full_details = {
            'idMeal': '55555',
            'strMeal': 'Beef Wellington',
            'strInstructions': 'Bake it.',
            'strMealThumb': 'http://example.com/beef.jpg'
        }
        mock_data_handler.handler_display_by_id.return_value = full_details
        
        # We need to withstand randomness. 
        # Logic picks random ID from candidates, then calls display_by_id.
        # We can constrain candidates to 1 to be deterministic, or mock display_by_id to return valid data for any ID.
        
        def display_side_effect(meal_id):
            if meal_id == '55555': return full_details
            if meal_id == '66666': 
                return {'idMeal': '66666', 'strMeal': 'Beef Pie', 'strInstructions': 'Pie', 'strMealThumb': ''}
            return {}
            
        mock_data_handler.handler_display_by_id.side_effect = display_side_effect

        # Execute
        logic.generate_single_meal_logic(meal, is_threaded=False)
        
        # Verify handler_find_meal called with correct filters
        mock_data_handler.handler_find_meal.assert_called_once()
        call_args = mock_data_handler.handler_find_meal.call_args
        # args: (categories, areas, ingredients)
        # Note: logic might pass them in specific order.
        # Check MealPlannerLogic.generate_single_meal_logic implementation details
        # It calls: self._get_random_filtered_meal(categories, areas, ingredients)
        # which calls handler_find_meal(categories, areas, ingredients)
        assert 'Beef' in call_args[0][0] # First arg categories
        assert 'British' in call_args[0][1] # Second arg areas

        # Verify display_by_id called
        assert mock_data_handler.handler_display_by_id.called is True
        
        # Verify meal updated
        assert meal.generated is True
        assert meal.title in ['Beef Wellington', 'Beef Pie']

