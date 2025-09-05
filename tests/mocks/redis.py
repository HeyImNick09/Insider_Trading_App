"""
Mock Redis service for testing
"""
from typing import Optional, Any, Dict, List, Union


class RedisService:
    """Mock Redis service for testing"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, 
                 db: int = 0, password: Optional[str] = None):
        """Initialize the Redis service"""
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self._data = {}  # In-memory storage for mocking Redis
        
    async def ping(self) -> bool:
        """Mock ping method"""
        return True
        
    async def get(self, key: str) -> Optional[bytes]:
        """Mock get method"""
        return self._data.get(key, None)
        
    async def set(self, key: str, value: Any, 
                  expire: Optional[int] = None) -> bool:
        """Mock set method"""
        self._data[key] = value
        return True
        
    async def delete(self, key: str) -> bool:
        """Mock delete method"""
        if key in self._data:
            del self._data[key]
            return True
        return False
        
    async def exists(self, key: str) -> bool:
        """Mock exists method"""
        return key in self._data
        
    async def incr(self, key: str) -> int:
        """Mock incr method"""
        if key not in self._data:
            self._data[key] = 0
        self._data[key] += 1
        return self._data[key]
        
    async def hset(self, name: str, key: str, value: Any) -> bool:
        """Mock hset method"""
        if name not in self._data:
            self._data[name] = {}
        self._data[name][key] = value
        return True
        
    async def hget(self, name: str, key: str) -> Optional[bytes]:
        """Mock hget method"""
        if name not in self._data:
            return None
        return self._data[name].get(key, None)
        
    async def hgetall(self, name: str) -> Dict[str, bytes]:
        """Mock hgetall method"""
        if name not in self._data:
            return {}
        return self._data[name]
        
    async def close(self) -> None:
        """Mock close method"""
        self._data = {}
