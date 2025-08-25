from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import os
import uuid
from datetime import datetime

router = APIRouter(tags=["File Upload"])

# Setup templates directory
current_dir = Path(__file__).parent
project_root = current_dir.parent.parent
templates_path = project_root / "templates"

# Create templates directory if it doesn't exist
templates_path.mkdir(exist_ok=True)

# Setup uploads directory
uploads_dir = project_root / "files" / "uploads"
uploads_dir.mkdir(parents=True, exist_ok=True)

templates = Jinja2Templates(directory=str(templates_path))

@router.get("/upload", response_class=HTMLResponse)
async def file_upload_ui():
    """Serve the file upload UI."""
    try:
        return templates.TemplateResponse("upload.html", {"request": {}})
    except Exception as e:
        # Fallback: return simple HTML if template not found
        html_content = """
        <!DOCTYPE html>
        <html>
        <body>
            <h2>File Upload</h2>
            <form action="/file_upload" method="post" enctype="multipart/form-data">
                <input type="file" name="file" accept="image/*" required>
                <select name="image_type" required>
                    <option value="id_card">ID Card</option>
                    <option value="selfie">Selfie</option>
                </select>
                <button type="submit">Upload</button>
            </form>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)

@router.post("/file_upload")
async def upload_file(
    file: UploadFile = File(..., description="Image file to upload"),
    image_type: str = Form(..., description="Type of image")
):
    """Handle file upload from UI."""
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "Only image files are allowed"}
            )

        # Generate unique filename
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"{image_type}_{uuid.uuid4().hex}{file_extension}"
        file_path = uploads_dir / unique_filename

        # Read and save file
        contents = await file.read()
        file_size = len(contents)
        
        with open(file_path, "wb") as f:
            f.write(contents)

        # Return success response
        return {
            "status": "success",
            "message": "File uploaded successfully",
            "filename": unique_filename,
            "original_filename": file.filename,
            "file_path": str(file_path),
            "file_size": file_size,
            "image_type": image_type,
            "content_type": file.content_type,
            "uploaded_at": datetime.now().isoformat(),
            "view_url": f"/files/{unique_filename}",  # Add view URL
            "download_url": f"/download/{unique_filename}"  # Add download URL
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Upload failed: {str(e)}"}
        )

@router.get("/uploaded_files")
async def list_uploaded_files():
    """List all uploaded files."""
    try:
        files = []
        for file_path in uploads_dir.glob("*"):
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "size": stat.st_size,
                    "uploaded_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "view_url": f"/files/{file_path.name}",
                    "download_url": f"/download/{file_path.name}"
                })
        
        return {
            "status": "success",
            "files": sorted(files, key=lambda x: x["uploaded_at"], reverse=True),
            "total_files": len(files),
            "total_size": sum(f["size"] for f in files)
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Failed to list files: {str(e)}"}
        )

@router.get("/files/{filename}")
async def view_uploaded_file(filename: str):
    """Serve an uploaded file for viewing in browser."""
    try:
        file_path = uploads_dir / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Return the actual file for viewing in browser
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="image/jpeg"  # This will be auto-detected based on file extension
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to serve file: {str(e)}")

@router.get("/download/{filename}")
async def download_uploaded_file(filename: str):
    """Download an uploaded file."""
    try:
        file_path = uploads_dir / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Return file with download headers
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download file: {str(e)}")

@router.get("/file_info/{filename}")
async def get_uploaded_file_info(filename: str):
    """Get information about an uploaded file."""
    try:
        file_path = uploads_dir / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        stat = file_path.stat()
        return {
            "status": "success",
            "filename": filename,
            "size": stat.st_size,
            "uploaded_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "view_url": f"/files/{filename}",
            "download_url": f"/download/{filename}"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get file info: {str(e)}")