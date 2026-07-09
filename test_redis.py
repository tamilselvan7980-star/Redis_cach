from redis_caching.service.redis_service import redis_service

print(redis_service.health())

redis_service.set("name", "Tamil", 60)

print(redis_service.get("name"))