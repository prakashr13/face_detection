import time
import psutil
import torch
from datetime import datetime
from PIL import Image
from app.services.model_service import model_service

START_TIME = time.time()

class HealthService:
    def __init__(self):
        self.start_time = START_TIME

    def get_health_status(self) -> dict:
        """Get system health status."""
        try:
            # Test model responsiveness
            test_image = Image.new('RGB', (100, 100), color='red')
            test_response = model_service.generate_text_from_image(test_image, "Is this a test?")
            
            # System metrics
            memory_usage = psutil.virtual_memory()
            disk_usage = psutil.disk_usage('/')
            
            return {
                "status": "success",
                "is_healthy": True,
                "timestamp": datetime.now().isoformat(),
                "uptime_seconds": round(time.time() - self.start_time, 2),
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
            return {
                "status": "error",
                "is_healthy": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    def get_api_info(self) -> dict:
        """Get API information."""
        return {
            "api_name": "National ID Verification API",
            "version": "1.0.0",
            "description": "API for verifying national ID documents and matching photos",
            "model": {
                "name": "HuggingFaceTB/SmolVLM-256M-Instruct",
                "device": "cuda" if torch.cuda.is_available() else "cpu"
            },
            "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
            "uptime_seconds": round(time.time() - self.start_time, 2)
        }

health_service = HealthService()