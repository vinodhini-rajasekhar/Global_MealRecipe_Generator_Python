# Global Recipe & Meal Data

## Project Team
- **Project Group:** Group 1 : Global Recipe & Meal Data
- **Team Members:**  
  - Ananya Singh  
  - Astha Sul  
  - Tim Force  
  - Vinodhini Rajasekhar  
- **Repository:**  
  `git@gitlab.oit.duke.edu:jpastorino/p4ml-f25/groups/f25_ECE590_c54e2724.git`

---

## Description
The **Global Recipe & Meal Data** project is designed to simplify and enhance everyday cooking decisions using intuitive data-driven features. Our motivation comes from a genuine enthusiasm for cooking and the desire to create a tool we would personally use beyond this course.

The goal of the application is to offer an easy-to-use interface for browsing, planning, and discovering meals using TheMealDB API (with potential future integration of additional recipe sources). The system helps address the daily cooking dilemma: **“What should we make for dinner tonight?”**

Our application supports:
- Flexible daily and long-term meal planning
- Recipe exploration through intelligent search
- Random meal suggestions when you need inspiration
- Automatic shopping list generation
- Recipe scaling and unit conversions suitable for real kitchen use
- Exportable recipes for printing or saving

In essence, this tool goes beyond a typical programming assignment — it blends usability, practicality, and creativity to deliver a kitchen-friendly solution that reduces planning stress and sparks culinary experimentation.
---

## Features

- **Meal Planning**  
  Plan meals for a day or across a selected timeline, customizing the number of meals per day.

- **Dish Search**  
  Search and browse recipes using keywords or meal categories.

- **Random Meal Generator**  
  Suggest a random meal when you need inspiration or a quick idea.

---

## Setup

This section describes how to configure and run the project.

1. Clone this repository  
2. Install dependencies using `requirements.txt`  
3. Run the GUI interface to start meal planning  

---

## File Overview

| File                         | Contributor                 |
|------------------------------|-----------------------------|
| `api_handler.py`             | Vinodhini Rajasekhar        |
| `tests_apihandler.py`        | Vinodhini Rajasekhar        |
| `DataHandler.py`             | Ananya Singh                |
| `tests_dataHandler.py`       | Ananya Singh                |
| `day.py`                     | Astha Sul                   |
| `tests_day.py`               | Astha Sul                   |
| `meal.py`                    | Astha Sul                   |
| `tests_meal.py`              | Astha Sul                   |
| `MealPlan.py`                | Astha Sul                   |
| `tests_MealPlan.py`          | Astha Sul                   |
| `Gui.py`                     | Tim + Gemini                |
| `Units.py`                   | Tim Force                   |
| `checkable_combo_box.py`     | Tim + Gemini                |
| `debug_shopping.py`          | Tim + Gemini                |
| `dish_search_dialog.py`      | Tim + Gemini                |
| `dish_search_widget.py`      | Tim + Gemini                |
| `generation_worker.py`       | Tim + Gemini                |
| `IngredientParser.py`        | Tim + Gemini                |
| `meal_cell_widget.py`        | Tim + Gemini                |
| `meal_planner_logic.py`      | Tim + Gemini                |
| `meal_selection_dialog.py`   | Tim + Gemini                |
| `random_meal_widget.py`      | Tim + Gemini                |
| `setting_dialog.py`          | Tim + Gemini                |
| `shopping_list_dialog.py`    | Tim + Gemini                |
| `shopping_list_generator.py` | Tim + Gemini                |
| `requirements.txt`           | Ananya Singh                |
| `README.md`                  | Astha Sul                   |

---

## AI Acknowledgement

Each team member utilized AI tools responsibly to support learning and productivity.

- **Ananya:** Assistance from ChatGPT-5.1 was used to generate the MockAPI helper test class and to improve the efficiency of the findMeal method in Data Handler.

- **Astha:**  ChatGPT 5.1 was used as a reference tool while designing the tests (tests_day.py, tests_meal.py, and tests_MealPlan.py). I relied on its suggestions for test coverage, structure, and clarity, and incorporated many of its generated examples. All test logic was reviewed and adapted to ensure compatibility and accurate validation of our implementation.

- **Tim:**  Gemini Pro 3 was used to generate all of the GUI code for this project. I used the antigravity IDE during development and walked it through the functionality of the application to ensure it met our needs. Early on I used the QT6 Generator tool to manually create the window format for our application but quickly realized that it was not going to be viable for the timeline of this project.

- **Vinodhini:**  
Used Gemini pro for implementing some parts of caching mechanism in the api handler such as get_cache_stats, get cache and save cache and also in cache test cases.
