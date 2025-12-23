import requests
import logging
import time
import json
from typing import Optional, Dict, Any
from cachetools import TTLCache
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIHandler:
    """
    Handles API requests to TheMealDB with caching and retry logic.
    Retains original class name for compatibility.
    """
    BASE_URL = "https://www.themealdb.com/api/json/v1/1/"
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    TIMEOUT = 10  # seconds

    # Shared cache across all instances
    #Implemented parts of caching with Gemini
    _cache: Optional[TTLCache] = None
    _default_cache_ttl = 3600
    _default_max_cache_size = 1000

    def __init__(self, cache_ttl: int = 3600, max_cache_size: int = 1000):
        """
        Initialize the API client.

        Args:
            cache_ttl: Time-to-live for cache items in seconds.
            max_cache_size: Maximum number of items in the cache.
        """
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "MealDiscoveryApp/1.0",
            "Accept": "application/json",
        })

        if (
            APIHandler._cache is None
            or cache_ttl != APIHandler._default_cache_ttl
            or max_cache_size != APIHandler._default_max_cache_size
        ):
            APIHandler._default_cache_ttl = cache_ttl
            APIHandler._default_max_cache_size = max_cache_size
            APIHandler._cache = TTLCache(
                maxsize=max_cache_size,
                ttl=cache_ttl,
            )
            logger.info(
                f"Created new shared TTLCache (ttl={cache_ttl}, maxsize={max_cache_size})"
            )

    def _get_cache_key(self, endpoint: str, params: Optional[Dict] = None) -> str:
        """
        Created a cache key from endpoint and params.
        Uses a sorted JSON string for params.
        """
        if params:
            param_str = json.dumps(params, sort_keys=True, separators=(",", ":"))
            cache_key = f"{endpoint}|{param_str}"
        else:
            cache_key = endpoint
        logger.debug(f"Generated cache key: {cache_key}")
        return cache_key

    def _get_from_cache(self, key: str) -> Optional[Dict]:
        """Retrieve data from cache if available."""
        if APIHandler._cache is None:
            return None
        
        try:
            data = APIHandler._cache.get(key)
            if data:
                logger.info(f"Cache HIT for key: {key}")
                return data
        except Exception as e:
            logger.warning(f"Cache read error: {e}")
        
        logger.info(f"Cache MISS for key: {key}")
        return None

    def _save_to_cache(self, key: str, data: Dict) -> None:
        """Save data to cache."""
        if APIHandler._cache is None:
            return

        try:
            APIHandler._cache[key] = data
            logger.info(
                f"Cached data for key: {key} (ttl={APIHandler._default_cache_ttl}s, size={len(APIHandler._cache)})"
            )
        except Exception as e:
            logger.warning(f"Cache write error: {e}")

    def clear_cache(self):
        """Clear the shared cache."""
        cache = APIHandler._cache
        if cache is not None:
            cache.clear()
        logger.info("Cache cleared for all APIHandler instances")

    @classmethod
    def get_cache_stats(cls) -> Dict[str, Any]:
        """Get basic cache statistics."""
        cache = cls._cache
        if cache is None:
            return {
                "total_entries": 0,
                "max_size": cls._default_max_cache_size,
                "ttl_seconds": cls._default_cache_ttl,
                "created_at": None,
            }

        # TTLCache already evicts expired entries on access.
        # So len(cache) gives current valid entries.
        return {
            "total_entries": cache.currsize,
            "max_size": cache.maxsize,
            "ttl_seconds": cache.ttl,
            "created_at": datetime.fromtimestamp(getattr(cache, "_Timer__time", lambda: 0)())
            if hasattr(cache, "_Timer__time") else None,
        }


    def get_data_from_api_call(self, endpoint: str, params: Optional[Dict] = None, use_cache: bool = True) -> Optional[Dict]:
        """
        Internal method to make API requests with error handling, retry logic, and caching.

        Args:
            endpoint: API endpoint 
            params: Optional dictionary of query parameters.
            use_cache: Whether to use the cache for this request. Defaults to True.

        Returns:
            Optional[Dict]: The JSON response as a dictionary, or None if the request failed.
        """
        url = f"{self.BASE_URL}{endpoint}"

        # Step 1: cache
        cache_key = self._get_cache_key(endpoint, params)
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                return cached_data

        logger.info(f"Calling API: {url} with params {params}")

        # Step 2: retry logic
        for attempt in range(self.MAX_RETRIES):
            try:
                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.TIMEOUT,
                )
                response.raise_for_status()

                data = response.json()
                if not isinstance(data, dict):
                    logger.error("Invalid API response format")
                    return None

                # Step 3: cache
                if use_cache:
                    self._save_to_cache(cache_key, data)
                return data

            except requests.exceptions.Timeout:
                logger.warning(
                    f"Request timeout (attempt {attempt + 1}/{self.MAX_RETRIES})"
                )
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
                else:
                    logger.error("Request timed out after multiple attempts")
                    return None

            except requests.exceptions.ConnectionError:
                logger.warning(
                    f"Connection error (attempt {attempt + 1}/{self.MAX_RETRIES})"
                )
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
                else:
                    logger.error("Unable to connect to API")
                    return None

            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error: {e.response.status_code}")
                return None

            except json.JSONDecodeError:
                logger.error("Invalid JSON response from API")
                return None

            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                return None

        return None

    def filter_by_ingredient_api(self, ingredient: str) -> Optional[Dict]:
        """
        Filter meals by main ingredient.

        Args:
            ingredient: The ingredient to filter by.

        Returns:
            Optional[Dict]: A dictionary containing a list of meals or None if failed.
        """
        if not ingredient or not ingredient.strip():
            return None

        return self.get_data_from_api_call("filter.php", params={"i": ingredient.strip()})

    def get_random_meal_api(self) -> Optional[Dict]:
        """
        Fetch a single random meal.
        Bypasses cache to ensure randomness.

        Returns:
            Optional[Dict]: A dictionary containing the random meal details, or None if failed.
        """
        return self.get_data_from_api_call("random.php", use_cache=False)

    def lookup_meal_by_id_api(self, meal_id: str) -> Optional[Dict]:
        """
        Lookup full meal details by its ID.

        Args:
            meal_id: The ID of the meal.

        Returns:
            Optional[Dict]: A dictionary containing the meal details or None if failed.
        """
        if not meal_id:
            return None
        return self.get_data_from_api_call("lookup.php", params={"i": meal_id})

    def list_categories_api(self) -> Optional[Dict]:
        """
        List all meal categories with details (thumbnails, descriptions).

        Returns:
            Optional[Dict]: A dictionary containing the list of categories or None if failed.
        """
        return self.get_data_from_api_call("categories.php")

    def filter_by_category_api(self, category: str) -> Optional[Dict]:
        """
        Filter meals by category.

        Args:
            category: The category to filter by (e.g., "Seafood").

        Returns:
            Optional[Dict]: A dictionary containing a list of meals or None if failed.
        """
        if not category or not category.strip():
            return None
        return self.get_data_from_api_call("filter.php", params={"c": category.strip()})

    def filter_by_area_api(self, area: str) -> Optional[Dict]:
        """
        Filter meals by area.

        Args:
            area: The area to filter by (e.g., "Canadian").

        Returns:
            Optional[Dict]: A dictionary containing a list of meals or None if failed.
        """
        if not area or not area.strip():
            return None
        return self.get_data_from_api_call("filter.php", params={"a": area.strip()})

    def list_all_areas_api(self) -> Optional[Dict]:
        """
        List all available areas.

        Returns:
            Optional[Dict]: A dictionary containing the list of areas, or None if failed.
        """
        return self.get_data_from_api_call("list.php", params={"a": "list"})

    def list_all_ingredients_api(self) -> Optional[Dict]:
        """
        List all available ingredients.

        Returns:
            Optional[Dict]: A dictionary containing the list of ingredients or None if failed.
        """
        return self.get_data_from_api_call("list.php", params={"i": "list"})
        
    def list_all_categories_api(self) -> Optional[Dict]:
        """
        List all categories.

        Returns:
            Optional[Dict]: A dictionary containing the list of categories or None if failed.
        """
        return self.get_data_from_api_call("list.php", params={"c": "list"})

    def search_meal_by_name_api(self, meal_name: str) -> Optional[Dict]:
        """
        Search for meals by name.

        Args:
            meal_name: The name (or partial name) of the meal to search for.

        Returns:
            Optional[Dict]: A dictionary containing a list of matching meals or None if failed.
        """
        if not meal_name or not meal_name.strip():
             return None
        return self.get_data_from_api_call("search.php", params={"s": meal_name.strip()})

    def list_meals_by_first_letter_api(self, letter: str) -> Optional[Dict]:
        """
        List meals by the first letter.

        Args:
            letter: The single letter to filter by.

        Returns:
            Optional[Dict]: A dictionary containing a list of meals or None if failed.
        """
        if not letter or len(letter) != 1 or not letter.isalpha():
            return None
        return self.get_data_from_api_call("search.php", params={"f": letter.lower()})

    def close(self):
        """Close the underlying requests session."""
        self.session.close()
        logger.info("API client session closed")
