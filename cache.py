class CacheManager:
    """
    Simple in-memory cache manager.
    """
    def __init__(self):
        self._cache = {}

    def get(self, key):
        """Retrieve a value from the cache."""
        return self._cache.get(key)

    def set(self, key, value):
        """Set a value in the cache."""
        self._cache[key] = value

    def clear(self):
        """Clear the cache."""
        self._cache = {}
