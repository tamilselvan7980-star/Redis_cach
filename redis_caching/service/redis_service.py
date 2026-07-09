import os
import logging
from typing import Optional, cast
import redis
import redis.exceptions as _rex

RedisConnectionError = _rex.ConnectionError
RedisTimeoutError = _rex.TimeoutError
RedisError = _rex.RedisError

logger = logging.getLogger("home_inspection.redis_service")


class RedisCacheService:
    """
    Redis Cache Service that provides robust caching functionality.
    """

    def __init__(self):
        # Read Redis configuration from .env
        self.host = os.getenv("REDIS_HOST", "localhost")

        try:
            self.port = int(os.getenv("REDIS_PORT", 6379))
        except ValueError:
            self.port = 6379

        self.username = os.getenv("REDIS_USERNAME", "default")
        self.password = os.getenv("REDIS_PASSWORD", None) or None

        try:
            self.db = int(os.getenv("REDIS_DB", 0))
        except ValueError:
            self.db = 0

        logger.info(
            f"Initializing Redis connection to {self.host}:{self.port} (DB {self.db})"
        )

        # Create Redis connection pool
        self.pool = redis.ConnectionPool(
            host=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            db=self.db,
            decode_responses=True,
            socket_timeout=5,
            socket_connect_timeout=5,
            retry_on_timeout=True,
            health_check_interval=30,
        )

        self.client = redis.Redis(connection_pool=self.pool)

    def set(self, key: str, value: str, ttl_seconds: Optional[int] = None) -> bool:
        """
        Store a key-value pair in Redis.
        """
        try:
            self.client.set(name=key, value=value, ex=ttl_seconds)
            return True

        except (RedisConnectionError, RedisTimeoutError) as ce:
            logger.warning(f"Redis unavailable while SET '{key}': {ce}")
            return False

        except RedisError as re:
            logger.error(f"Redis error while SET '{key}': {re}")
            return False

    def get(self, key: str) -> Optional[str]:
        """
        Retrieve a value from Redis.
        """
        try:
            return cast(Optional[str], self.client.get(name=key))

        except (RedisConnectionError, RedisTimeoutError) as ce:
            logger.warning(f"Redis unavailable while GET '{key}': {ce}")
            return None

        except RedisError as re:
            logger.error(f"Redis error while GET '{key}': {re}")
            return None

    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis.
        """
        try:
            return bool(self.client.delete(key))

        except (RedisConnectionError, RedisTimeoutError) as ce:
            logger.warning(f"Redis unavailable while DELETE '{key}': {ce}")
            return False

        except RedisError as re:
            logger.error(f"Redis error while DELETE '{key}': {re}")
            return False

    def exists(self, key: str) -> bool:
        """
        Check if a key exists.
        """
        try:
            return bool(self.client.exists(key))

        except (RedisConnectionError, RedisTimeoutError) as ce:
            logger.warning(f"Redis unavailable while EXISTS '{key}': {ce}")
            return False

        except RedisError as re:
            logger.error(f"Redis error while EXISTS '{key}': {re}")
            return False

    def ttl(self, key: str) -> int:
        """
        Get remaining TTL of a key.
        """
        try:
            return self.client.ttl(key)

        except RedisError:
            return -2

    def clear(self) -> bool:
        """
        Flush the current Redis database.
        """
        try:
            self.client.flushdb()
            return True

        except (RedisConnectionError, RedisTimeoutError) as ce:
            logger.warning(f"Redis unavailable while FLUSHDB: {ce}")
            return False

        except RedisError as re:
            logger.error(f"Redis error while FLUSHDB: {re}")
            return False

    def health(self) -> dict:
        """
        Check Redis connection.
        """
        try:
            self.client.ping()

            return {
                "status": "connected",
                "host": self.host,
                "port": self.port,
                "db": self.db,
                "username": self.username,
            }

        except Exception as e:
            logger.error(f"Redis health check failed: {e}")

            return {
                "status": "disconnected",
                "host": self.host,
                "port": self.port,
                "db": self.db,
                "username": self.username,
                "error": str(e),
            }


# Global Redis service instance
redis_service = RedisCacheService()