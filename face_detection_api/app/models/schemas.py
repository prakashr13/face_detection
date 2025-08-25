from pydantic import BaseModel
from typing import Optional

class ImageInput(BaseModel):
    id_image: str
    id_image_type: str = "url"

class MatchImages(BaseModel):
    id_image: str
    id_image_type: str = "base64"
    selfie_image: str
    selfie_image_type: str = "base64"

class HealthResponse(BaseModel):
    status: str
    is_healthy: bool
    timestamp: str
    uptime_seconds: float
    system: dict
    model: dict

class VerificationResponse(BaseModel):
    status: str
    is_verified: bool
    input_type: Optional[str] = None
    confidence: Optional[str] = None
    error: Optional[str] = None

class MatchResponse(BaseModel):
    status: str
    is_verified: bool
    is_valid_id: bool
    is_valid_selfie: bool
    id_input_type: str
    selfie_input_type: str
    confidence: str
    details: dict
    error: Optional[str] = None

class FileUploadResponse(BaseModel):
    status: str
    message: str
    filename: str
    file_path: str
    image_type: str
    file_size: int