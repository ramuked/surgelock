
from abc import ABC, abstractmethod
from surgelock.rate_limit_store import RateLimitStore
class RateLimiter(ABC):

    def __init__(self, backend: RateLimitStore, key_prefix: str = "rl"):
        self.backend = backend
        self.key_prefix = key_prefix
    
    def _key(self, client_id: str, suffix: str = "")-> str:
        parts = [self.key_prefix, client_id]
        if suffix:
            parts.append(suffix)
        return ":".join(parts)
    
    @abstractmethod
    def allow(self, client_id:str) -> bool:
        """To be implemented by child class"""


    