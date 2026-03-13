"""Performance optimization utilities."""
import asyncio
import time
import hashlib
import json
from typing import Any, Dict, List, Optional, Callable
from functools import wraps
from datetime import datetime, timedelta

import redis.asyncio as redis
from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheManager:
    """Redis-based caching with TTL and invalidation."""
    
    def __init__(self):
        self.redis_client = None
        self.default_ttl = 3600  # 1 hour default TTL
        self.cache_prefix = "els_cache:"
    
    async def _get_redis_client(self):
        """Get Redis client with connection pooling."""
        if not self.redis_client:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
                health_check_interval=30
            )
        return self.redis_client
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get cached value."""
        client = await self._get_redis_client()
        try:
            cached_value = await client.get(f"{self.cache_prefix}{key}")
            if cached_value:
                return json.loads(cached_value)
            return default
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {str(e)}")
            return default
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set cached value with TTL."""
        client = await self._get_redis_client()
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value, default=str)
            
            result = await client.setex(
                f"{self.cache_prefix}{key}",
                serialized_value,
                ex=ttl
            )
            return result
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {str(e)}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete cached value."""
        client = await self._get_redis_client()
        try:
            result = await client.delete(f"{self.cache_prefix}{key}")
            return result
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {str(e)}")
            return False
    
    async def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate cache keys matching pattern."""
        client = await self._get_redis_client()
        try:
            keys = await client.keys(f"{self.cache_prefix}{pattern}*")
            if keys:
                result = await client.delete(*keys)
                return len(keys)
            return 0
        except Exception as e:
            logger.error(f"Cache invalidation error for pattern {pattern}: {str(e)}")
            return 0


class QueryOptimizer:
    """Database query optimization utilities."""
    
    @staticmethod
    def create_cache_key(query: str, params: Dict[str, Any]) -> str:
        """Create cache key for query."""
        # Create hash of query and params
        key_data = f"{query}:{sorted(params.items())}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    @staticmethod
    def optimize_select_fields(fields: List[str]) -> List[str]:
        """Optimize SELECT fields to avoid unnecessary data."""
        # Only select required fields
        optimized_fields = []
        
        field_mapping = {
            "events": ["id", "name", "status", "start_date", "end_date"],
            "participants": ["id", "name", "email", "role", "event_id"],
            "sessions": ["id", "title", "event_id", "duration_minutes", "venue_id"],
            "venues": ["id", "name", "capacity", "event_id"]
        }
        
        for field in fields:
            if field in field_mapping.get("events", []):
                optimized_fields.extend(field_mapping["events"])
            elif field in field_mapping.get("participants", []):
                optimized_fields.extend(field_mapping["participants"])
            elif field in field_mapping.get("sessions", []):
                optimized_fields.extend(field_mapping["sessions"])
            elif field in field_mapping.get("venues", []):
                optimized_fields.extend(field_mapping["venues"])
        
        return list(set(optimized_fields))
    
    @staticmethod
    def batch_size_limit(max_batch_size: int = 1000) -> int:
        """Get appropriate batch size based on conditions."""
        # In production, this could be dynamic based on system load
        return max_batch_size


class ResponseCache:
    """API response caching."""
    
    def __init__(self):
        self.cache = CacheManager()
    
    async def get_cached_response(self, cache_key: str, ttl: int = 300) -> Optional[Any]:
        """Get cached API response."""
        return await self.cache.get(cache_key)
    
    async def set_cached_response(self, cache_key: str, response_data: Any, ttl: int = 300) -> None:
        """Cache API response."""
        await self.cache.set(cache_key, response_data, ttl)
    
    async def invalidate_cache_pattern(self, pattern: str) -> None:
        """Invalidate cache entries matching pattern."""
        await self.cache.invalidate_pattern(pattern)


class Debouncer:
    """Debounce utility for preventing excessive operations."""
    
    def __init__(self, delay: float = 1.0):
        self.delay = delay
        self.timers = {}
    
    async def debounce(self, key: str, operation: Callable) -> None:
        """Debounce operation calls."""
        if key in self.timers:
            self.timers[key].cancel()
        
        self.timers[key] = asyncio.create_task(
            asyncio.sleep(self.delay)
        )
        
        # Execute operation after delay
        def execute_operation():
            self.timers.pop(key, None)
            asyncio.create_task(operation())
        
        self.timers[key].add_done_callback(execute_operation)
    
    def cancel(self, key: str) -> None:
        """Cancel debounced operation."""
        if key in self.timers:
            self.timers[key].cancel()
            self.timers.pop(key, None)


class ConnectionPoolOptimizer:
    """Database connection pool optimization."""
    
    @staticmethod
    def get_optimal_pool_size() -> Dict[str, int]:
        """Get optimal pool size based on system resources."""
        # This could be dynamic based on available memory
        return {
            "pool_size": 10,  # Default
            "max_overflow": 20,  # Default
            "pool_recycle": 3600,  # Recycle connections every hour
            "pool_timeout": 30,  # Connection timeout
            "pool_pre_ping": True  # Validate connections
        }
    
    @staticmethod
    async def monitor_pool_performance(db) -> Dict[str, Any]:
        """Monitor connection pool performance."""
        try:
            # Get pool stats (this would require access to the underlying pool)
            pool_stats = {
                "active_connections": 0,  # Would be actual pool stats
                "total_connections": 0,
                "pool_utilization": 0.0,
                "average_wait_time": 0.0,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Simulate pool monitoring (in real implementation, use actual pool metrics)
            await db.execute("SELECT 1")  # Test connection
            
            return pool_stats
            
        except Exception as e:
            logger.error(f"Pool monitoring failed: {str(e)}")
            return {
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }


class MemoryManager:
    """Memory usage monitoring and optimization."""
    
    def __init__(self):
        self.memory_cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    def cache_large_object(self, key: str, obj: Any, max_size_mb: int = 10) -> bool:
        """Cache large objects with size limit."""
        try:
            import sys
            obj_size = sys.getsizeof(obj) / (1024 * 1024)  # Convert to MB
            
            if obj_size > max_size_mb:
                logger.warning(f"Object too large for cache: {key} ({obj_size:.2f}MB > {max_size_mb}MB)")
                return False
            
            # Simple in-memory cache with TTL
            self.memory_cache[key] = {
                "data": obj,
                "timestamp": time.time(),
                "size_mb": obj_size
            }
            
            # Clean up old cache entries periodically
            self._cleanup_cache()
            
            return True
            
        except Exception as e:
            logger.error(f"Memory cache error for {key}: {str(e)}")
            return False
    
    def get_cached_object(self, key: str, max_age_seconds: int = 300) -> Optional[Any]:
        """Get cached large object."""
        try:
            if key in self.memory_cache:
                cache_entry = self.memory_cache[key]
                age = time.time() - cache_entry["timestamp"]
                
                if age < max_age_seconds:
                    return cache_entry["data"]
                else:
                    del self.memory_cache[key]
                    return None
            
            return None
            
        except Exception as e:
            logger.error(f"Memory cache get error for {key}: {str(e)}")
            return None
    
    def _cleanup_cache(self) -> None:
        """Clean up old cache entries."""
        current_time = time.time()
        expired_keys = [
            key for key, entry in self.memory_cache.items()
            if current_time - entry["timestamp"] > self.cache_ttl
        ]
        
        for key in expired_keys:
            del self.memory_cache[key]


# Performance monitoring decorator
def monitor_performance(operation_name: str):
    """Decorator to monitor operation performance."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = await func(*args, **kwargs)
                
                # Log performance metrics
                duration = (time.time() - start_time) * 1000  # Convert to milliseconds
                logger.info(f"Operation '{operation_name}' completed in {duration:.2f}ms")
                
                # Alert on slow operations
                if duration > 1000:  # > 1 second
                    logger.warning(f"Slow operation detected: '{operation_name}' took {duration:.2f}ms")
                
                return result
                
            except Exception as e:
                duration = (time.time() - start_time) * 1000
                logger.error(f"Operation '{operation_name}' failed after {duration:.2f}ms: {str(e)}")
                raise
        
        return wrapper
    return decorator


class RateLimiter:
    """Advanced rate limiting with sliding window."""
    
    def __init__(self):
        self.requests = {}
        self.window_size = 60  # 1 minute window
        self.max_requests = 100
    
    async def is_allowed(self, key: str, identifier: str) -> bool:
        """Check if request is allowed using sliding window."""
        now = time.time()
        window_start = now - self.window_size
        
        if key not in self.requests:
            self.requests[key] = []
        
        # Remove old requests outside window
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if req_time > window_start
        ]
        
        # Check if under limit
        if len(self.requests[key]) >= self.max_requests:
            return False
        
        # Add current request
        self.requests[key].append(now)
        return True
    
    def get_status(self, key: str) -> Dict[str, Any]:
        """Get rate limit status for a key."""
        now = time.time()
        window_start = now - self.window_size
        
        if key not in self.requests:
            return {"allowed": True, "remaining": self.max_requests}
        
        # Count requests in current window
        recent_requests = [
            req_time for req_time in self.requests[key]
            if req_time > window_start
        ]
        
        remaining = max(0, self.max_requests - len(recent_requests))
        
        return {
            "allowed": remaining > 0,
            "remaining": remaining,
            "window_requests": len(recent_requests),
            "reset_time": window_start + self.window_size
        }
