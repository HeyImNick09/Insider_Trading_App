"""
Mock database session for testing
"""
from typing import Any, Callable, AsyncGenerator, Optional


class AsyncMockSession:
    """Mock async session for testing"""
    
    def __init__(self):
        """Initialize the mock session"""
        self.committed = False
        self.rolled_back = False
        self.closed = False
        self._items = []
        
    async def commit(self):
        """Mock commit method"""
        self.committed = True
        
    async def rollback(self):
        """Mock rollback method"""
        self.rolled_back = True
        
    async def close(self):
        """Mock close method"""
        self.closed = True
        
    def add(self, item):
        """Mock add method"""
        self._items.append(item)
        
    async def execute(self, *args, **kwargs):
        """Mock execute method"""
        # Return a mock result that can be used with fetchone, fetchall, etc.
        return MockResult()
        
    async def refresh(self, instance):
        """Mock refresh method"""
        pass
        
    async def __aenter__(self):
        """Mock async enter"""
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Mock async exit"""
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()
        await self.close()


class MockResult:
    """Mock query result for testing"""
    
    def __init__(self, items=None):
        """Initialize the mock result"""
        self._items = items or []
        
    async def fetchone(self):
        """Mock fetchone method"""
        return (1,) if not self._items else self._items[0]
        
    async def fetchall(self):
        """Mock fetchall method"""
        return [(1,)] if not self._items else self._items
        
    def __iter__(self):
        """Mock iteration"""
        return iter(self._items)
        
    async def first(self):
        """Mock first method"""
        return await self.fetchone()


async def get_db() -> AsyncGenerator[AsyncMockSession, None]:
    """Get a mock database session"""
    session = AsyncMockSession()
    try:
        yield session
    finally:
        await session.close()
