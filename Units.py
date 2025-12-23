from typing import Tuple
def build_dict(units:list, metric_value:tuple, metric_dict:dict, us_value:tuple, us_dict:dict) -> None:
    """Builds a US and a Metric dictionary of units and their conversion factor and unit in a tuple
    
    Inputs: 
        units as a list of units to add to the dictionaries
        metric_value as a tuple of the metric value for the list of units
        metric_dict as the metric dictionary to be updated
        us_value as a tuple of the us value for the list of units
        us_dict as the us dictionary to be updated
    
    Returns:
    None"""
    for unit in units:
        metric_dict[unit] = metric_value
        us_dict[unit] = us_value

metric_dict = {}
us_dict = {}
#US units
build_dict(["cup", "cups"], (236.588, "ml"), metric_dict, (1, "cup"), us_dict)
build_dict(["tbsp", "tblsp", "tbs", "tablespoon", "tablespoons"], (14.787, "ml"), metric_dict, (1, "tbsp"), us_dict)
build_dict(["tsp", "teaspoon", "teaspoons"], (4.929, "ml"), metric_dict, (1, "tsp"), us_dict)
build_dict(["oz", "ounce", "ounces"], (28.3495, "g"), metric_dict, (1, "oz"), us_dict)
build_dict(["lb", "pound", "pounds"], (453.592, "g"), metric_dict, (1, "lb"), us_dict)
build_dict(["pt", "pint", "pints"], (473.176, "ml"), metric_dict, (1, "pt"), us_dict)
build_dict(["qt", "quart", "quarts"], (946.353, "ml"), metric_dict, (1, "qt"), us_dict)
build_dict(["gal", "gallon", "gallons"], (3785.41, "ml"), metric_dict, (1, "gal"), us_dict)
#metric units
build_dict(["ml", "milliliter", "milliliters"], (1, "ml"), metric_dict, (0.202884, "tsp"), us_dict)
build_dict(["kg", "kilogram", "kilograms"], (1000, "g"), metric_dict, (35.274, "oz"), us_dict)
build_dict(["g", "gram", "grams"], (1, "g"), metric_dict, (1/28.35, "oz"), us_dict)
build_dict(["l", "liter", "litre", "liters", "litres"], (1000, "ml"), metric_dict, (2.11338, "pt"), us_dict)


class Units:
    """Simple class to handle unit conversions and scaling."""
    def __init__(self, quantity:float, unit:str)-> None:
        """init function to create the class and set the internal variables. from here all of the scaling will be handeled internally.

        Inputs:
            quantity as a float to indicate the amount of the ingredient
            unit as a string to indicate the unit of measurement
        Returns:
            None
        """
        self.__quantity = quantity
        self.__unit = unit
    
    def get_quantity(self, format:str, multiplier:float) -> tuple[float, str]:
        """This functions allows the user to grab the quantity and unit of the ingredient in the desired format. 
        Function returns the original quantity and unit if the format is not recognized.

        Inputs:
            format as a string to indicate the desired format
            multiplier as a float to indicate the desired multiplier
        
        Returns:
            quantity as a float to indicate the amount of the ingredient
            unit as a string to indicate the unit of measurement
        """
        unit = self.__unit.lower().split(" ")
        if format == "metric" or format == "smallmetric":
            conversion_dict = metric_dict
        elif format == "US":
            conversion_dict = us_dict
        else:
            return self.__quantity * multiplier, self.__unit
        for word in unit:
            word = word.strip()
            if word != "":
                result = conversion_dict.get(word, "NotFound")
                if result != "NotFound":
                    if format == "smallmetric":
                        return self.__quantity * multiplier * result[0], result[1]
                    return self.change_to_bigger(self.__quantity * multiplier * result[0], result[1])
        
        return self.__quantity * multiplier, self.__unit
    

    def change_to_bigger(self, quantity:float, unit:str) -> (float, str):
        """This function converts the quantity to a larger unit if possible.
        
        Inputs:
            quantity as a float before conversion
            unit as a string before conversion
        
        Returns:
            quantity as a float after conversion
            unit as a string after conversion
        """
        if unit == "ml" and quantity >= 1000:
            quantity /= 1000
            unit = "L"
        elif unit == "g" and quantity >= 1000:
            quantity /= 1000
            unit = "kg"
        elif unit == "oz" and quantity >= 16:
            quantity /= 16
            unit = "lb"
        if unit == "tsp" and quantity >= 3:
            quantity /= 3
            unit = "tbsp"
        if unit == "tbsp" and quantity >= 16:
            quantity /= 16
            unit = "cup"
        return quantity, unit
