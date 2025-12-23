import json
import time
import requests
import pytest

from api_handler import APIHandler


class DummyCache:
    def __init__(self, maxsize=1000, ttl=3600):
        self.storage = {}
        self.maxsize = maxsize
        self.ttl = ttl

    @property
    def currsize(self):
        return len(self.storage)

    def __len__(self):
        return len(self.storage)

    def get(self, key, default=None):
        return self.storage.get(key, default)

    def __setitem__(self, key, value):
        self.storage[key] = value

    def clear(self):
        self.storage.clear()


class MockResponse:
    def __init__(self, status_code=200, json_data=None, raise_json_error=False):
        self.status_code = status_code
        self._json_data = json_data
        self.raise_json_error = raise_json_error

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(response=self)

    def json(self):
        if self.raise_json_error:
            # Dummy arguments for JSONDecodeError
            raise json.JSONDecodeError("Invalid JSON", "x", 0)
        return self._json_data


class SequenceSession:
    """
    Session that returns a sequence of responses for successive get calls.
    """
    def __init__(self, responses_or_excs):
        self._items = list(responses_or_excs)

    def get(self, url, params=None, timeout=None):
        if not self._items:
            raise RuntimeError("No more responses in SequenceSession")
        item = self._items.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    def close(self):
        self.closed = True


class ErrorSession:
    """
    Session that always raises a specific exception from get.
    """
    def __init__(self, exc):
        self.exc = exc

    def get(self, url, params=None, timeout=None):
        raise self.exc

    def close(self):
        self.closed = True


def reset_cache_state():
    APIHandler._cache = None
    APIHandler._default_cache_ttl = 3600
    APIHandler._default_max_cache_size = 1000


def test_init_creates_cache_when_none():
    reset_cache_state()
    handler = APIHandler()
    assert APIHandler._cache is not None
    assert APIHandler._default_cache_ttl == 3600
    assert APIHandler._default_max_cache_size == 1000
    assert isinstance(handler.session, requests.Session)


def test_init_reuses_cache_when_same_config():
    reset_cache_state()
    first = APIHandler(cache_ttl=100, max_cache_size=50)
    cache_id = id(APIHandler._cache)

    second = APIHandler(cache_ttl=100, max_cache_size=50)
    assert id(APIHandler._cache) == cache_id
    assert first is not None
    assert second is not None


def test_init_recreates_cache_when_config_changes():
    reset_cache_state()
    APIHandler(cache_ttl=100, max_cache_size=50)
    first_cache_id = id(APIHandler._cache)

    APIHandler(cache_ttl=200, max_cache_size=50)
    second_cache_id = id(APIHandler._cache)

    assert first_cache_id != second_cache_id



def test_get_cache_key_with_and_without_params():
    reset_cache_state()
    handler = APIHandler()

    key_no_params = handler._get_cache_key("endpoint")
    assert key_no_params == "endpoint"

    key_with_params = handler._get_cache_key("endpoint", {"b": 2, "a": 1})
    assert key_with_params == 'endpoint|{"a":1,"b":2}'


def test_get_from_cache_when_cache_none():
    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = None  # force None

    result = handler._get_from_cache("key")
    assert result is None


def test_get_from_cache_hit_and_miss_with_dummy_cache():
    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = DummyCache()
    APIHandler._cache["hit"] = {"value": 123}

    hit = handler._get_from_cache("hit")
    assert hit == {"value": 123}

    miss = handler._get_from_cache("miss")
    assert miss is None


def test_get_from_cache_handles_exception():
    class BadCache:
        def get(self, key):
            raise RuntimeError("boom")

    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = BadCache()

    result = handler._get_from_cache("anything")
    assert result is None


def test_save_to_cache_when_cache_none():
    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = None

    # Should not raise
    handler._save_to_cache("key", {"x": 1})


def test_save_to_cache_success():
    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = DummyCache()

    handler._save_to_cache("key", {"x": 1})
    assert APIHandler._cache.get("key") == {"x": 1}


def test_save_to_cache_handles_exception():
    class BadCache:
        def __setitem__(self, key, value):
            raise RuntimeError("boom")

    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = BadCache()

    # Should not raise
    handler._save_to_cache("key", {"x": 1})



def test_clear_cache():
    reset_cache_state()
    handler = APIHandler()
    APIHandler._cache = DummyCache()
    APIHandler._cache["k"] = {"v": 1}

    handler.clear_cache()
    assert len(APIHandler._cache) == 0


def test_get_cache_stats_when_cache_none():
    reset_cache_state()
    APIHandler._cache = None

    stats = APIHandler.get_cache_stats()
    assert stats["total_entries"] == 0
    assert stats["max_size"] == APIHandler._default_max_cache_size
    assert stats["ttl_seconds"] == APIHandler._default_cache_ttl
    assert stats["created_at"] is None


def test_get_cache_stats_with_cache():
    reset_cache_state()
    APIHandler._cache = DummyCache(maxsize=50, ttl=10)
    APIHandler._cache["k1"] = 1
    APIHandler._cache["k2"] = 2

    stats = APIHandler.get_cache_stats()
    assert stats["total_entries"] == 2
    assert stats["max_size"] == 50
    assert stats["ttl_seconds"] == 10
    assert "created_at" in stats


def test_get_data_from_api_call_cache_hit():
    reset_cache_state()
    handler = APIHandler()
    # avoid real network use
    class DummySession:
        def get(self, *args, **kwargs):
            raise AssertionError("Should not be called in cache hit test")

        def close(self):
            pass

    handler.session = DummySession()

    # force cache hit by overriding _get_from_cache
    handler._get_from_cache = lambda key: {"cached": True}

    result = handler.get_data_from_api_call("endpoint", {"x": 1}, use_cache=True)
    assert result == {"cached": True}


def test_get_data_from_api_call_success_first_attempt():
    reset_cache_state()
    handler = APIHandler()
    handler.session = SequenceSession([
        MockResponse(200, {"ok": True})
    ])

    result = handler.get_data_from_api_call("endpoint", {"a": 1}, use_cache=True)
    assert result == {"ok": True}


def test_get_data_from_api_call_success_no_cache_use():
    reset_cache_state()
    handler = APIHandler()
    handler.session = SequenceSession([
        MockResponse(200, {"ok": True})
    ])

    # explode if cache save is called when use_cache is False
    def bad_save(key, data):
        raise AssertionError("Should not save to cache when use_cache=False")

    handler._save_to_cache = bad_save

    result = handler.get_data_from_api_call("endpoint", {"a": 1}, use_cache=False)
    assert result == {"ok": True}


def test_get_data_from_api_call_timeout_retries_and_fails():
    reset_cache_state()
    handler = APIHandler()
    handler.session = ErrorSession(requests.exceptions.Timeout())
    handler.MAX_RETRIES = 3
    original_sleep = time.sleep
    sleep_calls = []

    def fake_sleep(seconds):
        sleep_calls.append(seconds)

    time.sleep = fake_sleep
    try:
        result = handler.get_data_from_api_call("endpoint", {"a": 1})
    finally:
        time.sleep = original_sleep

    assert result is None
    assert sleep_calls == [1, 2]


def test_get_data_from_api_call_connection_error_retries_and_fails():
    reset_cache_state()
    handler = APIHandler()
    handler.session = ErrorSession(requests.exceptions.ConnectionError())
    handler.MAX_RETRIES = 2

    original_sleep = time.sleep
    sleep_calls = []

    def fake_sleep(seconds):
        sleep_calls.append(seconds)

    time.sleep = fake_sleep
    try:
        result = handler.get_data_from_api_call("endpoint", {"a": 1})
    finally:
        time.sleep = original_sleep

    assert result is None
    assert sleep_calls == [1]



def test_get_data_from_api_call_http_error():
    reset_cache_state()
    handler = APIHandler()
    handler.session = SequenceSession([
        MockResponse(status_code=404, json_data={"msg": "not found"})
    ])
    result = handler.get_data_from_api_call("endpoint", {"a": 1})
    assert result is None


def test_get_data_from_api_call_invalid_json():
    reset_cache_state()
    handler = APIHandler()
    handler.session = SequenceSession([
        MockResponse(status_code=200, json_data=None, raise_json_error=True)
    ])
    result = handler.get_data_from_api_call("endpoint", {"a": 1})
    assert result is None


def test_get_data_from_api_call_non_dict_json():
    reset_cache_state()
    handler = APIHandler()
    handler.session = SequenceSession([
        MockResponse(status_code=200, json_data=["not", "a", "dict"])
    ])
    result = handler.get_data_from_api_call("endpoint", {"a": 1})
    assert result is None


def test_get_data_from_api_call_generic_exception():
    reset_cache_state()
    handler = APIHandler()
    handler.session = ErrorSession(ValueError("boom"))
    handler.MAX_RETRIES = 3

    result = handler.get_data_from_api_call("endpoint", {"a": 1})
    assert result is None


def test_filter_by_ingredient_api_invalid():
    reset_cache_state()
    handler = APIHandler()

    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}
    assert handler.filter_by_ingredient_api("") is None
    assert handler.filter_by_ingredient_api("   ") is None


def test_filter_by_ingredient_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        captured["use_cache"] = use_cache
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.filter_by_ingredient_api("  Chicken  ")
    assert result == {"ok": True}
    assert captured["endpoint"] == "filter.php"
    assert captured["params"] == {"i": "Chicken"}


def test_get_random_meal_api_uses_no_cache():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        captured["use_cache"] = use_cache
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.get_random_meal_api()
    assert result == {"ok": True}
    assert captured["endpoint"] == "random.php"
    assert captured["params"] is None
    assert captured["use_cache"] is False


def test_lookup_meal_by_id_api_invalid():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}

    assert handler.lookup_meal_by_id_api("") is None
    assert handler.lookup_meal_by_id_api(None) is None


def test_lookup_meal_by_id_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.lookup_meal_by_id_api("1234")
    assert result == {"ok": True}
    assert captured["endpoint"] == "lookup.php"
    assert captured["params"] == {"i": "1234"}


def test_list_categories_api():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda endpoint, params=None, use_cache=True: {
        "endpoint": endpoint,
        "params": params,
    }

    result = handler.list_categories_api()
    assert result == {"endpoint": "categories.php", "params": None}


def test_filter_by_category_api_invalid():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}

    assert handler.filter_by_category_api("") is None
    assert handler.filter_by_category_api("   ") is None


def test_filter_by_category_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.filter_by_category_api("  Seafood  ")
    assert result == {"ok": True}
    assert captured["endpoint"] == "filter.php"
    assert captured["params"] == {"c": "Seafood"}


def test_filter_by_area_api_invalid():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}

    assert handler.filter_by_area_api("") is None
    assert handler.filter_by_area_api("   ") is None


def test_filter_by_area_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.filter_by_area_api("  Canadian  ")
    assert result == {"ok": True}
    assert captured["endpoint"] == "filter.php"
    assert captured["params"] == {"a": "Canadian"}


def test_list_all_areas_api():
    reset_cache_state()
    handler = APIHandler()

    handler.get_data_from_api_call = lambda endpoint, params=None, use_cache=True: {
        "endpoint": endpoint,
        "params": params,
    }
    result = handler.list_all_areas_api()
    assert result == {"endpoint": "list.php", "params": {"a": "list"}}


def test_list_all_ingredients_api():
    reset_cache_state()
    handler = APIHandler()

    handler.get_data_from_api_call = lambda endpoint, params=None, use_cache=True: {
        "endpoint": endpoint,
        "params": params,
    }
    result = handler.list_all_ingredients_api()
    assert result == {"endpoint": "list.php", "params": {"i": "list"}}


def test_list_all_categories_api():
    reset_cache_state()
    handler = APIHandler()

    handler.get_data_from_api_call = lambda endpoint, params=None, use_cache=True: {
        "endpoint": endpoint,
        "params": params,
    }
    result = handler.list_all_categories_api()
    assert result == {"endpoint": "list.php", "params": {"c": "list"}}


def test_search_meal_by_name_api_invalid():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}

    assert handler.search_meal_by_name_api("") is None
    assert handler.search_meal_by_name_api("   ") is None


def test_search_meal_by_name_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.search_meal_by_name_api("  Arrabiata  ")
    assert result == {"ok": True}
    assert captured["endpoint"] == "search.php"
    assert captured["params"] == {"s": "Arrabiata"}


def test_list_meals_by_first_letter_api_invalid():
    reset_cache_state()
    handler = APIHandler()
    handler.get_data_from_api_call = lambda *a, **k: {"should": "not be called"}

    assert handler.list_meals_by_first_letter_api("") is None
    assert handler.list_meals_by_first_letter_api("ab") is None
    assert handler.list_meals_by_first_letter_api("1") is None


def test_list_meals_by_first_letter_api_valid():
    reset_cache_state()
    handler = APIHandler()

    captured = {}

    def fake_call(endpoint, params=None, use_cache=True):
        captured["endpoint"] = endpoint
        captured["params"] = params
        return {"ok": True}

    handler.get_data_from_api_call = fake_call
    result = handler.list_meals_by_first_letter_api("A")
    assert result == {"ok": True}
    assert captured["endpoint"] == "search.php"
    assert captured["params"] == {"f": "a"}


def test_close_closes_session():
    reset_cache_state()
    handler = APIHandler()

    class CloseSession:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    session = CloseSession()
    handler.session = session

    handler.close()
    assert session.closed is True
