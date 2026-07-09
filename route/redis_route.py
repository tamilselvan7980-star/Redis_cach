from typing import Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from redis_caching.service.redis_service import redis_service

router = APIRouter(tags=["Redis Caching"])

class RedisSetRequest(BaseModel):
    key: str
    value: str
    ttl_seconds: Optional[int] = None

@router.get("/health")
def get_redis_health():
    """
    Check if the Redis service is healthy and reachable.
    """
    health_status = redis_service.health()
    if health_status["status"] == "disconnected":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "message": "Redis is disconnected or unavailable",
                "info": health_status
            }
        )
    return health_status

@router.post("/set", status_code=status.HTTP_201_CREATED)
def set_cache_value(payload: RedisSetRequest):
    """
    Cache a key-value pair, with an optional TTL (in seconds).
    """
    success = redis_service.set(payload.key, payload.value, payload.ttl_seconds)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store value in Redis. Redis service might be unavailable."
        )
    return {"message": "Success", "key": payload.key}

@router.get("/get/{key}")
def get_cache_value(key: str):
    """
    Retrieve a cached value by key.
    """
    value = redis_service.get(key)
    if value is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Key '{key}' not found in cache or Redis is offline."
        )
    return {"key": key, "value": value}

@router.delete("/delete/{key}")
def delete_cache_value(key: str):
    """
    Delete a cached value by key.
    """
    deleted = redis_service.delete(key)
    if not deleted:
        # Note: In Redis, deleting a non-existent key returns 0 (which maps to False).
        # We return a message indicating we couldn't delete the key (either not found or offline).
        return {"message": f"Key '{key}' was not deleted (could be missing or Redis offline)", "deleted": False}
    return {"message": f"Successfully deleted key '{key}'", "deleted": True}

@router.post("/clear")
def clear_all_cache():
    """
    Flush the entire Redis cache.
    """
    success = redis_service.clear()
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to flush Redis. Redis service might be unavailable."
        )
    return {"message": "Successfully cleared all cache keys."}
