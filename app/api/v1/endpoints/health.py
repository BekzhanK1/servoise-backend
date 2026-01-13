"""
Health check and hello world endpoints
"""

from fastapi import APIRouter, Request
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "service": settings.PROJECT_NAME,
    }


@router.get("/health/cors")
async def cors_check(request: Request):
    """Debug endpoint to check CORS configuration"""
    origin = request.headers.get("origin", "No origin header")
    cors_origins = settings.cors_origins_list
    
    return {
        "cors_origins_configured": cors_origins,
        "request_origin": origin,
        "origin_allowed": origin in cors_origins if origin != "No origin header" else None,
        "debug_mode": settings.DEBUG,
    }
