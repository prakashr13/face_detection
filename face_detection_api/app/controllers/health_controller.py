from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.services.health_service import health_service
from app.models.responses import HealthResponse, ApiInfoResponse, StatusResponse

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    health_status = health_service.get_health_status()
    
    if health_status["status"] == "error":
        return JSONResponse(health_status, status_code=500)
    
    return health_status

@router.get("/info", response_model=ApiInfoResponse)
async def api_info():
    """API information endpoint."""
    info = health_service.get_api_info()
    
    return {
        "status": "success",
        "message": "API information retrieved successfully",
        **info,
        "endpoints": [
            {"path": "/", "method": "GET", "description": "API root information"},
            {"path": "/health", "method": "GET", "description": "System health check"},
            {"path": "/info", "method": "GET", "description": "API information"},
            {"path": "/is_national_id", "method": "POST", "description": "Verify if image is a national ID"},
            {"path": "/match_id_selfie", "method": "POST", "description": "Match ID photo with selfie"}
        ]
    }

@router.get("/status", response_model=StatusResponse)
async def api_status():
    """Simple status endpoint."""
    return {
        "status": "success",
        "message": "API is running",
        "uptime": round(time.time() - health_service.start_time, 2)
    }