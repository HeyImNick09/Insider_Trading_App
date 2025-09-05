"""
File storage service for handling file uploads and downloads
"""
import os
import uuid
import shutil
from pathlib import Path
from typing import List, Optional, BinaryIO

from fastapi import UploadFile, HTTPException
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_413_REQUEST_ENTITY_TOO_LARGE

from app.core.config import settings


class FileStorage:
    """
    File storage service for handling file uploads and downloads
    """
    
    def __init__(self, base_path: str = None):
        """
        Initialize file storage service
        
        Args:
            base_path: Base path for file storage
        """
        self.base_path = base_path or settings.UPLOAD_DIR
        
        # Create base directory if it doesn't exist
        os.makedirs(self.base_path, exist_ok=True)
    
    async def save_file(
        self,
        file: UploadFile,
        folder: str = "",
        max_size: int = 5 * 1024 * 1024,  # 5MB default
        allowed_types: Optional[List[str]] = None,
        filename: Optional[str] = None,
    ) -> str:
        """
        Save a file to storage
        
        Args:
            file: File to save
            folder: Folder to save file in (relative to base path)
            max_size: Maximum file size in bytes
            allowed_types: List of allowed MIME types
            filename: Custom filename (if None, a UUID will be generated)
            
        Returns:
            Path to saved file (relative to base path)
            
        Raises:
            HTTPException: If file is too large or has an invalid type
        """
        # Check file size
        if file.size > max_size:
            raise HTTPException(
                status_code=HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size is {max_size / 1024 / 1024}MB",
            )
            
        # Check file type
        if allowed_types and file.content_type not in allowed_types:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_types)}",
            )
            
        # Create folder if it doesn't exist
        folder_path = os.path.join(self.base_path, folder)
        os.makedirs(folder_path, exist_ok=True)
        
        # Generate filename if not provided
        if not filename:
            ext = os.path.splitext(file.filename)[1] if file.filename else ""
            filename = f"{uuid.uuid4()}{ext}"
            
        # Save file
        file_path = os.path.join(folder_path, filename)
        
        with open(file_path, "wb") as f:
            # Reset file pointer
            await file.seek(0)
            
            # Copy file
            shutil.copyfileobj(file.file, f)
            
        # Return relative path
        return os.path.join(folder, filename)
    
    def get_file_path(self, relative_path: str) -> str:
        """
        Get absolute file path from relative path
        
        Args:
            relative_path: Relative path to file
            
        Returns:
            Absolute path to file
        """
        return os.path.join(self.base_path, relative_path)
    
    def delete_file(self, relative_path: str) -> bool:
        """
        Delete a file
        
        Args:
            relative_path: Relative path to file
            
        Returns:
            True if file was deleted, False otherwise
        """
        file_path = self.get_file_path(relative_path)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
            
        return False
    
    def file_exists(self, relative_path: str) -> bool:
        """
        Check if a file exists
        
        Args:
            relative_path: Relative path to file
            
        Returns:
            True if file exists, False otherwise
        """
        file_path = self.get_file_path(relative_path)
        return os.path.exists(file_path)


# Create singleton instance
file_storage = FileStorage()
