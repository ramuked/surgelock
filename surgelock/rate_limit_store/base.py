
from abc import ABC, abstractmethod
from typing import Optional

class RateLimitStore(ABC):
    """
    Minimal primitives every store must provide.
    All operations on a single key must be atomic.
    """

    @abstractmethod
    def increment(self, key : str, ttl_seconds: float) -> int:
        """
        Atomically increment an integer counter
        Sets TTL on first creation
        Returns the new value
        """

    @abstractmethod
    def get_json(self, key: str) -> Optional[dict]:
        """Fetch a JSON blob, or None if missing / expired."""
    

    @abstractmethod
    def set_json(self, key: str, value: dict, ttl_seconds: float) -> None:
        """Store a JSON blob with a TTL (overwrite)"""


    @abstractmethod
    def sorted_set_add(self, key: str, score: float, member: str, ttl_seconds: float) -> None:
        """Add (score, member) to a sorted set. Used by sliding-window log."""

    @abstractmethod
    def sorted_set_remove_before(self, key: str, max_score: float)-> None:
        """Remove all members with score < max_score"""

    @abstractmethod
    def sorted_set_count(self, key: str) -> None:
        """Return current cardianlity of the sorted set."""
