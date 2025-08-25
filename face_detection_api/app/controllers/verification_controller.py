from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models.schemas import ImageInput, MatchImages
from app.models.responses import VerificationResponse, MatchResponse
from app.services.image_service import image_service
from app.services.verification_service import verification_service

router = APIRouter(tags=["Verification"])

@router.post("/is_national_id", response_model=VerificationResponse)
async def is_national_id(data: ImageInput):
    """Verify if image is a national ID."""
    try:
        image = image_service.process_image_input(data, "id_image")
        is_national, confidence = verification_service.verify_national_id(image)
        
        return VerificationResponse(
            status="success",
            message="National ID verification completed",
            is_verified=is_national,
            is_national_id=is_national,
            input_type=data.id_image_type,
            confidence=confidence
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content=VerificationResponse(
                status="error",
                message="National ID verification failed",
                is_verified=False,
                input_type=data.id_image_type,
                error=str(e)
            ).dict()
        )

@router.post("/match_id_selfie", response_model=MatchResponse)
async def match_id_selfie(data: MatchImages):
    """Match ID photo with selfie."""
    try:
        id_image = image_service.process_image_input(data, "id_image")
        selfie_image = image_service.process_image_input(data, "selfie_image")

        # Verify ID
        is_id, answer1 = verification_service.verify_national_id(id_image)
        if not is_id:
            return JSONResponse(
                status_code=400,
                content=MatchResponse(
                    status="error",
                    message="Please upload a valid ID proof",
                    is_verified=False,
                    is_valid_id=False,
                    is_valid_selfie=False,
                    id_input_type=data.id_image_type,
                    selfie_input_type=data.selfie_image_type,
                    confidence="Invalid ID",
                    details={
                        "id_check": answer1,
                        "selfie_check": "Not checked",
                        "match_check": "Not checked due to invalid ID"
                    }
                ).dict()
            )
        
        # Verify selfie
        is_selfie, answer2 = verification_service.verify_selfie(selfie_image)
        if not is_selfie:
            return JSONResponse(
                status_code=400,
                content=MatchResponse(
                    status="error",
                    message="Please upload a valid selfie photo",
                    is_verified=False,
                    is_valid_id=is_id,
                    is_valid_selfie=False,
                    id_input_type=data.id_image_type,
                    selfie_input_type=data.selfie_image_type,
                    confidence="Invalid selfie",
                    details={
                        "id_check": answer1,
                        "selfie_check": answer2,
                        "match_check": "Not checked due to invalid selfie"
                    }
                ).dict()
            )
        
        # Verify match
        is_match, answer3 = verification_service.verify_match(id_image, selfie_image)
        
        return MatchResponse(
            status="success",
            message="ID and selfie matching completed",
            is_verified=is_match,
            is_valid_id=is_id,
            is_valid_selfie=is_selfie,
            id_input_type=data.id_image_type,
            selfie_input_type=data.selfie_image_type,
            confidence=answer3,
            details={
                "id_check": answer1,
                "selfie_check": answer2,
                "match_check": answer3
            }
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content=MatchResponse(
                status="error",
                message=f"ID and selfie matching failed: {str(e)}",
                is_verified=False,
                is_valid_id=False,
                is_valid_selfie=False,
                id_input_type=data.id_image_type if hasattr(data, 'id_image_type') else "unknown",
                selfie_input_type=data.selfie_image_type if hasattr(data, 'selfie_image_type') else "unknown",
                confidence="Error occurred during processing",
                details={
                    "id_check": "Error",
                    "selfie_check": "Error",
                    "match_check": f"Error: {str(e)}"
                }
            ).dict()
        )
