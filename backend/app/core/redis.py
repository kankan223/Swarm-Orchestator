"""Redis client configuration."""
import redis
from app.core.config import settings

# Redis client for synchronous operations
redis_client = None

def initialize_redis():
    """Initialize Redis connection if available."""
    global redis_client
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_keepalive=True,
            health_check_interval=30,
        )
        # Test the connection
        redis_client.ping()
        print("Redis connection established successfully")
        return True
    except Exception as e:
        print(f"Failed to connect to Redis: {str(e)}")
        print("Redis functionality will be disabled")
        redis_client = None
        return False

# Initialize Redis on module import
initialize_redis()

# Key prefixes for different data types
KEY_PREFIXES = {
    "session": "els:session",
    "task": "els:task",
    "log": "els:log",
    "cache": "els:cache",
    "rate_limit": "els:rl",
}


def get_key(prefix: str, *parts: str) -> str:
    """Generate a Redis key with proper prefix."""
    base = KEY_PREFIXES.get(prefix, "els:general")
    if parts:
        return f"{base}:{':'.join(parts)}"
    return base


def publish_log(event_id: str, agent_name: str, message: str, level: str = "info"):
    """Publish log message to Redis pub/sub."""
    if not redis_client:
        return False
    channel = f"els:logs:{event_id}"
    data = {
        "agent": agent_name,
        "message": message,
        "level": level,
        "timestamp": redis_client.time()[0],
    }
    redis_client.publish(channel, str(data))
    return True


def enqueue_task(queue_name: str, task_data: dict) -> str | None:
    """Add task to Redis queue."""
    if not redis_client:
        return None
    queue_key = get_key("task", queue_name)
    task_id = redis_client.lpush(queue_key, str(task_data))
    return str(task_id)


def get_task(queue_name: str, timeout: int = 5) -> str | None:
    """Get task from Redis queue (blocking)."""
    if not redis_client:
        return None
    queue_key = get_key("task", queue_name)
    result = redis_client.brpop(queue_key, timeout=timeout)
    if result:
        return result[1]
    return None


def cache_set(key: str, value: str, ttl: int = 3600):
    """Set cache value with TTL."""
    if not redis_client:
        return False
    cache_key = get_key("cache", key)
    redis_client.setex(cache_key, ttl, value)
    return True


def cache_get(key: str) -> str | None:
    """Get cache value."""
    if not redis_client:
        return None
    cache_key = get_key("cache", key)
    return redis_client.get(cache_key)


def check_health() -> bool:
    """Check Redis connection health."""
    if not redis_client:
        return False
    try:
        return redis_client.ping()
    except redis.ConnectionError:
        return False
