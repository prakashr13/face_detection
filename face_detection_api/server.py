from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from PIL import Image
import base64
import uvicorn
from io import BytesIO
from fastapi.middleware.cors import CORSMiddleware
from vlm_model import generate_text_from_image
import time
import psutil
import torch
import os
from datetime import datetime
import requests
from typing import Optional

app = FastAPI(title="Face Verification")
app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

START_TIME = time.time()

class ImageInput(BaseModel):
    id_image: str
    id_image_type: str = "url"  

class MatchImages(BaseModel):
    id_image: str
    id_image_type: str = "base64"  # "base64" or "url"
    selfie_image: str
    selfie_image_type: str = "base64"  # "base64" or "url"


def is_valid(answer: str, answer_keywords: list = ["yes"]):
    answer = answer.lower()
    answer = answer.split("assistant")[-1]
    return any(word in answer for word in answer_keywords)


def decode_base64_image(base64_str: str) -> Image.Image:
    """Decode base64 string to PIL Image."""
    try:
        # Handle base64 strings with or without data URI prefix
        if base64_str.startswith('data:image'):
            image_bytes = base64.b64decode(base64_str.split(",")[-1])
        else:
            image_bytes = base64.b64decode(base64_str)
        
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        return image
    except Exception as e:
        raise ValueError(f"Invalid base64 image: {e}")


def download_image_from_url(url: str) -> Image.Image:
    """Download image from URL and convert to PIL Image."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content)).convert("RGB")
        return image
    except Exception as e:
        raise ValueError(f"Failed to download image from URL: {e}")


def get_image_from_input(data: ImageInput|MatchImages, key: str) -> Image.Image:
    """Get PIL Image from either base64 string or URL."""
    image_data = getattr(data, key)
    input_type = getattr(data, f"{key}_type")
    
    if input_type == "base64":
        return decode_base64_image(image_data)
    elif input_type == "url":
        return download_image_from_url(image_data)
    else:
        raise ValueError(f"Unsupported input_type: {input_type}. Use 'base64' or 'url'")


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "status": "success",
        "message": "National ID Verification API is running",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "info": "/info",
            "is_national_id": "/is_national_id (POST)",
            "match_images": "/match_id_selfie (POST)"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if model is loaded and responsive
        test_image = Image.new('RGB', (100, 100), color='red')
        test_response = generate_text_from_image(test_image, "Is this a test?")
        
        # System health metrics
        memory_usage = psutil.virtual_memory()
        disk_usage = psutil.disk_usage('/')
        
        return {
            "status": "success",
            "is_healthy": True,
            "timestamp": datetime.now().isoformat(),
            "uptime_seconds": round(time.time() - START_TIME, 2),
            "system": {
                "cpu_percent": psutil.cpu_percent(),
                "memory_usage_percent": memory_usage.percent,
                "memory_available_gb": round(memory_usage.available / (1024**3), 2),
                "disk_usage_percent": disk_usage.percent,
                "disk_free_gb": round(disk_usage.free / (1024**3), 2)
            },
            "model": {
                "status": "loaded",
                "device": "cuda" if torch.cuda.is_available() else "cpu",
                "test_response": "model_responding" if test_response else "no_response"
            }
        }
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "is_healthy": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }, status_code=500)


@app.get("/info")
async def api_info():
    """API information endpoint"""
    return {
        "status": "success",
        "api_name": "National ID Verification API",
        "version": "1.0.0",
        "description": "API for verifying national ID documents and matching photos",
        "model": {
            "name": "HuggingFaceTB/SmolVLM-256M-Instruct",
            "device": "cuda" if torch.cuda.is_available() else "cpu"
        },
        "endpoints": [
            {"path": "/", "method": "GET", "description": "API root information"},
            {"path": "/health", "method": "GET", "description": "System health check"},
            {"path": "/info", "method": "GET", "description": "API information"},
            {"path": "/is_national_id", "method": "POST", "description": "Verify if image is a national ID"},
            {"path": "/match_id_selfie", "method": "POST", "description": "Match ID photo with selfie"}
        ],
        "start_time": datetime.fromtimestamp(START_TIME).isoformat(),
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }


@app.get("/status")
async def api_status():
    """Simple status endpoint"""
    return {
        "status": "success",
        "message": "API is running",
        "timestamp": datetime.now().isoformat(),
        "uptime": round(time.time() - START_TIME, 2)
    }


@app.post("/is_national_id")
async def is_national_id(data: ImageInput):
    try:
        image = get_image_from_input(data, "id_image")
        answer = generate_text_from_image(image, "Is this a national ID photo? Answer with only yes or no.")
        is_national = is_valid(answer, ["yes", "national", "id", "document", "card"])
        
        return {
            "status": "success",
            "is_verified": is_national,
            "is_national_id": is_national,
            "input_type": data.id_image_type,
            "confidence": answer
        }
        
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "is_verified": False,
            "input_type": data.input_type,
            "error": str(e)
        }, status_code=500)


@app.post("/match_id_selfie")
async def match_id_selfie(data: MatchImages):
    try:
        is_id, is_selfie, is_match = False, False, False
        answer1, answer2, answer3 = None, None, None
        
        id_image = get_image_from_input(data, "id_image")
        selfie_image = get_image_from_input(data, "selfie_image")

        # Process images sequentially for better compatibility
        question1 = "Is this first image a national ID photo? Answer with only yes or no."
        answer1 = generate_text_from_image(id_image, question1)
        
        is_id = is_valid(answer1)

        if not is_id:
            raise Exception("Please upload a valid ID proof")
        
        question2 = "Is this second image a selfie photo? Answer with only yes or no."
        answer2 = generate_text_from_image(selfie_image, question2)
        
        is_selfie = is_valid(answer2)
        
        if not is_selfie:
            raise Exception("Please upload a valid selfie photo")
        
        question3 = "Do these two photos show the same person? Look carefully at facial features. Answer with only yes or no."
        answer3 = generate_text_from_image([id_image, selfie_image], question3)

        is_match = is_valid(answer3, ["yes", "same", "match", "identical", "similar person"])
        
        return {
            "status": "success",
            "is_verified": is_match,
            "is_valid_id": is_id,
            "is_valid_selfie": is_selfie,
            "id_input_type": data.id_image_type,
            "selfie_input_type": data.selfie_image_type,
            "confidence": answer3,
            "details": {
                "id_check": answer1,
                "selfie_check": answer2,
                "match_check": answer3
            }
        }
        
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "is_verified": False,
            "id_input_type": data.id_image_type,
            "selfie_input_type": data.selfie_image_type,
            "error": str(e)
        }, status_code=500)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8888)