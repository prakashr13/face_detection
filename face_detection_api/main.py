from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.controllers.health_controller import router as health_router
from app.controllers.verification_controller import router as verification_router
from app.controllers.file_controller import router as file_router

app = FastAPI(title="Face Verification API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Serve static files
app.mount("/static", StaticFiles(directory="files/uploads"), name="uploaded_files")

# Include routers
app.include_router(health_router)
app.include_router(verification_router)
app.include_router(file_router)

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
            "file_upload_ui": "/file_upload (GET)",
            "file_upload": "/file_upload (POST)",
            "is_national_id": "/is_national_id (POST)",
            "match_images": "/match_id_selfie (POST)"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8888)