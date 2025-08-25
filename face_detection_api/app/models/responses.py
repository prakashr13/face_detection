from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class BaseResponse(BaseModel):
    status: str
    message: Optional[str] = None
    timestamp: str = datetime.now().isoformat()

class HealthResponse(BaseResponse):
    is_healthy: bool
    uptime_seconds: float
    system: Dict[str, Any]
    model: Dict[str, Any]
    error: Optional[str] = None

class ApiInfoResponse(BaseResponse):
    api_name: str
    version: str
    description: str
    model: Dict[str, Any]
    start_time: str
    uptime_seconds: float
    endpoints: Optional[list] = None

class StatusResponse(BaseResponse):
    uptime: float

class VerificationResponse(BaseResponse):
    is_verified: bool
    is_national_id: Optional[bool] = None
    input_type: Optional[str] = None
    confidence: Optional[str] = None
    error: Optional[str] = None

class MatchResponse(BaseResponse):
    is_verified: Optional[bool] = Field(default=False)
    is_valid_id: Optional[bool] = Field(default=False)
    is_valid_selfie: Optional[bool] = Field(default=False)
    id_input_type: Optional[str] = Field(default="unknown")
    selfie_input_type: Optional[str] = Field(default="unknown")
    confidence: Optional[str] = Field(default="")
    details: Optional[Dict[str, str]] = Field(default_factory=dict)
    error: Optional[str] = None

class ErrorResponse(BaseResponse):
    error: str
    details: Optional[Dict[str, Any]] = None