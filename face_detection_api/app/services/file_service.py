import os
import uuid
from datetime import datetime
from fastapi import UploadFile, HTTPException
from pathlib import Path

class FileService:
    def __init__(self):
        self.upload_dir = Path("files")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_file(self, file: UploadFile, image_type: str) -> dict:
        """Save uploaded file and return file info."""
        try:
            # Validate file type
            if not file.content_type.startswith('image/'):
                raise HTTPException(400, "Only image files are allowed")
            
            # Generate unique filename
            file_extension = Path(file.filename).suffix.lower()
            unique_filename = f"{uuid.uuid4().hex}{file_extension}"
            file_path = self.upload_dir / unique_filename
            
            # Save file
            file_size = 0
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
                file_size = len(content)
            
            return {
                "filename": unique_filename,
                "file_path": str(file_path),
                "image_type": image_type,
                "file_size": file_size,
                "original_filename": file.filename,
                "content_type": file.content_type
            }
            
        except Exception as e:
            raise HTTPException(500, f"Failed to save file: {str(e)}")
    
    def get_file_info(self, filename: str) -> dict:
        """Get information about an uploaded file."""
        file_path = self.upload_dir / filename
        if not file_path.exists():
            raise HTTPException(404, "File not found")
        
        return {
            "filename": filename,
            "file_path": str(file_path),
            "file_size": file_path.stat().st_size,
            "created_at": datetime.fromtimestamp(file_path.stat().st_ctime),
            "modified_at": datetime.fromtimestamp(file_path.stat().st_mtime)
        }

file_service = FileService()