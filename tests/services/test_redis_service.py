"""
Tests for the Redis service
"""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock

from app.services.redis_service import RedisService


@pytest.fixture
def mock_redis_pool():
    """Fixture for mocking Redis connection pool"""
    with patch('redis.asyncio.ConnectionPool.from_url') as mock_pool:
        yield mock_pool


@pytest.fixture
def mock_redis():
    """Fixture for mocking Redis client"""
    with patch('redis.asyncio.Redis.from_pool') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        yield mock_redis_instance


@pytest.mark.asyncio
async def test_redis_service_init(mock_redis_pool, mock_redis):
    """Test Redis service initialization"""
    # Test initialization without password
    with patch('app.services.redis_service.settings') as mock_settings:
        mock_settings.REDIS_SERVER = "localhost"
        mock_settings.REDIS_PORT = 6379
        mock_settings.REDIS_PASSWORD = None
        
        service = RedisService()
        
        # Assert connection pool was created with correct URL
        mock_redis_pool.assert_called_once_with(
            "redis://localhost:6379",
            decode_responses=True
        )
        
        # Assert Redis client was created from pool
        mock_redis.assert_called_once()


@pytest.mark.asyncio
async def test_redis_service_init_with_password(mock_redis_pool, mock_redis):
    """Test Redis service initialization with password"""
    # Test initialization with password
    with patch('app.services.redis_service.settings') as mock_settings:
        mock_settings.REDIS_SERVER = "localhost"
        mock_settings.REDIS_PORT = 6379
        mock_settings.REDIS_PASSWORD = "secret"
        
        service = RedisService()
        
        # Assert connection pool was created with correct URL including password
        mock_redis_pool.assert_called_once_with(
            "redis://:secret@localhost:6379",
            decode_responses=True
        )


@pytest.mark.asyncio
async def test_redis_ping(mock_redis_pool, mock_redis):
    """Test Redis ping method"""
    # Setup mock
    mock_redis.ping.return_value = True
    
    # Create service
    service = RedisService()
    
    # Test ping
    result = await service.ping()
    
    # Assert
    assert result is True
    mock_redis.ping.assert_called_once()


@pytest.mark.asyncio
async def test_redis_get(mock_redis_pool, mock_redis):
    """Test Redis get method"""
    # Setup mock
    mock_redis.get.return_value = "value"
    
    # Create service
    service = RedisService()
    
    # Test get
    result = await service.get("key")
    
    # Assert
    assert result == "value"
    mock_redis.get.assert_called_once_with("key")


@pytest.mark.asyncio
async def test_redis_set(mock_redis_pool, mock_redis):
    """Test Redis set method"""
    # Setup mock
    mock_redis.set.return_value = True
    
    # Create service
    service = RedisService()
    
    # Test set without expiration
    result = await service.set("key", "value")
    
    # Assert
    assert result is True
    mock_redis.set.assert_called_once_with("key", "value", ex=None)
    
    # Reset mock
    mock_redis.set.reset_mock()
    
    # Test set with expiration
    result = await service.set("key", "value", expire=60)
    
    # Assert
    assert result is True
    mock_redis.set.assert_called_once_with("key", "value", ex=60)


@pytest.mark.asyncio
async def test_redis_delete(mock_redis_pool, mock_redis):
    """Test Redis delete method"""
    # Setup mock
    mock_redis.delete.return_value = 1
    
    # Create service
    service = RedisService()
    
    # Test delete
    result = await service.delete("key")
    
    # Assert
    assert result == 1
    mock_redis.delete.assert_called_once_with("key")


@pytest.mark.asyncio
async def test_redis_exists(mock_redis_pool, mock_redis):
    """Test Redis exists method"""
    # Setup mock
    mock_redis.exists.return_value = 1
    
    # Create service
    service = RedisService()
    
    # Test exists (key exists)
    result = await service.exists("key")
    
    # Assert
    assert result is True
    mock_redis.exists.assert_called_once_with("key")
    
    # Reset mock
    mock_redis.exists.reset_mock()
    mock_redis.exists.return_value = 0
    
    # Test exists (key does not exist)
    result = await service.exists("key")
    
    # Assert
    assert result is False
    mock_redis.exists.assert_called_once_with("key")


@pytest.mark.asyncio
async def test_redis_hash_operations(mock_redis_pool, mock_redis):
    """Test Redis hash operations"""
    # Setup mocks
    mock_redis.hgetall.return_value = {"field1": "value1", "field2": "value2"}
    mock_redis.hset.return_value = 1
    mock_redis.hget.return_value = "value1"
    mock_redis.hdel.return_value = 1
    
    # Create service
    service = RedisService()
    
    # Test hash_get_all
    result = await service.hash_get_all("key")
    assert result == {"field1": "value1", "field2": "value2"}
    mock_redis.hgetall.assert_called_once_with("key")
    
    # Test hash_set
    result = await service.hash_set("key", "field", "value")
    assert result == 1
    mock_redis.hset.assert_called_once_with("key", "field", "value")
    
    # Test hash_get
    result = await service.hash_get("key", "field1")
    assert result == "value1"
    mock_redis.hget.assert_called_once_with("key", "field1")
    
    # Test hash_delete
    result = await service.hash_delete("key", "field1")
    assert result == 1
    mock_redis.hdel.assert_called_once_with("key", "field1")


@pytest.mark.asyncio
async def test_redis_close(mock_redis_pool, mock_redis):
    """Test Redis close method"""
    # Create service
    service = RedisService()
    
    # Test close
    await service.close()
    
    # Assert
    mock_redis.close.assert_called_once()
