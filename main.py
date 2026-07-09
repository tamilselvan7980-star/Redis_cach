import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from route.redis_route import router as redis_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info("🚀 FastAPI application starting up...")
    yield
    logger.info("🛑 FastAPI application shutting down...")

# Create FastAPI app
app = FastAPI(
    title="Redis Caching API",
    description="A FastAPI application for Redis caching operations",
    version="1.0.0",
    lifespan=lifespan
)

# Include Redis routes
app.include_router(redis_router, prefix="/api/cache", tags=["cache"])

# Root endpoint
@app.get("/")
async def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to Redis Caching API",
        "docs": "/docs",
        "endpoints": {
            "health": "GET /api/cache/health",
            "set": "POST /api/cache/set",
            "get": "GET /api/cache/get/{key}",
            "delete": "DELETE /api/cache/delete/{key}",
            "clear": "POST /api/cache/clear"
        }
    }

@app.get("/health")
async def app_health():
    """Application health check"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
