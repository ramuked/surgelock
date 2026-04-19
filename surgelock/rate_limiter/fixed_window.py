import time

from surgelock.rate_limit_store import RateLimitStore
from surgelock.rate_limiter.base import RateLimiter

class FixedWindowLimiter(RateLimiter):
    """
    Divides time into discrete windows of 'window_seconds'. 
    Each client gets 'max_requests' per window.
    """

    def __init__(self, backend: RateLimitStore, max_requests: int, window_seconds: float, key_prefix: str = "fw"):
        super().__init__(backend, key_prefix)
        self.max_requests = max_requests
        self.window = window_seconds

    def allow(self, client_id : str) -> bool:
        window_id = int(time.time() // self.window)
        key = self._key(client_id, str(self.window))
        count = self.backend.increment(key, ttl_seconds=self.window * 2)
        return count <= self.max_requests
