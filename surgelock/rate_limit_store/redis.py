import json
from typing import Optional

from surgelock.rate_limit_store import RateLimitStore

class RedisStore(RateLimitStore):
    """
    Redis-backed store.
 
    Uses Lua scripts for all multi-step operations so they execute
    as a single atomic transaction on the Redis server.
 
    Usage:
        import redis
        client = redis.Redis(host="localhost", port=6379, decode_responses=True)
        store = RedisStore(client)
    """
    #Atomically increment with TTL only on first creation
    _LUA_INCREMENT = """
    local current = redis.call('GET', KEYS[1])
    if current == false then
        redis.call('SET', KEYS[1], 1, 'PX', ARGV[1])
        return 1
    else
        return redis.call('INCR', KEYS[1])
    end
    """
    
    def __init__(self, client) -> None:
        self._r = client
        self._increment_script = client.register_script(self._LUA_INCREMENT)

    def increment(self, key: str, ttl_seconds: float) -> int:
        ttl_ms = int(ttl_seconds * 1000)
        return int(self._increment_script(keys=[key], args=[ttl_ms]))

    def get_json(self, key : str)->Optional[dict]:
        raw = self._r.get(key)
        if raw is None:
            return None
        return json.loads(raw)
    
    def set_json(self, key: str, value: dict, ttl_seconds: float)->None:
        self._r.set(key, json.dumps(value), px=int(ttl_seconds * 1000))
    
    def sorted_set_add(self, key: str, score: float, member: str, ttl_seconds: float) -> None:
        pipe = self._r.pipeline()
        pipe.zadd(key, {member: score})
        pipe.pexpire(key, int(ttl_seconds * 1000))
        pipe.execute()
    
    def sorted_set_remove_before(self, key: str, max_score: float) -> None:
        self._r.zremrangebyscore(key, "-inf", max_score)

    def sorted_set_count(self, key: str) -> int:
        return self._r.zcard(key)
 
    def delete(self, key: str) -> None:
        self._r.delete(key)
