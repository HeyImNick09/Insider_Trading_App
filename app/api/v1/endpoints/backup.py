"""
Backup and restore API endpoints for protecting against data loss
"""
from typing import Dict, Any, List
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_200_OK, HTTP_404_NOT_FOUND

from app.api.deps import get_db
from app.middleware.auth import has_permission
from app.models.user import User, Permission
from app.core.backup import backup_manager

router = APIRouter()


@router.get("/list", response_model=Dict[str, List[Dict[str, Any]]])
async def list_backups(
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    List all backups.
    
    Requires MANAGE_SYSTEM permission.
    """
    backups = await backup_manager.list_backups()
    return backups


@router.post("/database", response_model=Dict[str, Any])
async def create_database_backup(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Create a database backup.
    
    Requires MANAGE_SYSTEM permission.
    """
    # Run backup in background task to avoid blocking the request
    background_tasks.add_task(backup_manager.create_database_backup, db)
    
    return {
        "status": HTTP_200_OK,
        "message": "Database backup started in background",
    }


@router.post("/files", response_model=Dict[str, Any])
async def create_file_backup(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Create a file backup.
    
    Requires MANAGE_SYSTEM permission.
    """
    # Run backup in background task to avoid blocking the request
    from app.core.config import settings
    
    background_tasks.add_task(
        backup_manager.create_file_backup,
        Path(settings.UPLOAD_DIR),
        ["**/*"],
    )
    
    return {
        "status": HTTP_200_OK,
        "message": "File backup started in background",
    }


@router.post("/full", response_model=Dict[str, Any])
async def create_full_backup(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Create a full backup of database and files.
    
    Requires MANAGE_SYSTEM permission.
    """
    # Run backup in background task to avoid blocking the request
    background_tasks.add_task(backup_manager.create_full_backup, db)
    
    return {
        "status": HTTP_200_OK,
        "message": "Full backup started in background",
    }


@router.post("/restore/database", response_model=Dict[str, Any])
async def restore_database_backup(
    backup_filename: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Restore a database backup.
    
    Requires MANAGE_SYSTEM permission.
    """
    from app.core.config import settings
    
    # Get backup path
    backup_path = Path(settings.BACKUP_DIR) / backup_filename
    
    # Check if backup file exists
    if not backup_path.exists():
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"Backup file not found: {backup_filename}",
        )
        
    # Run restore in background task to avoid blocking the request
    background_tasks.add_task(backup_manager.restore_database_backup, db, backup_path)
    
    return {
        "status": HTTP_200_OK,
        "message": "Database restore started in background",
    }


@router.post("/restore/files", response_model=Dict[str, Any])
async def restore_file_backup(
    backup_filename: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Restore a file backup.
    
    Requires MANAGE_SYSTEM permission.
    """
    from app.core.config import settings
    
    # Get backup path
    backup_path = Path(settings.BACKUP_DIR) / backup_filename
    
    # Check if backup file exists
    if not backup_path.exists():
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"Backup file not found: {backup_filename}",
        )
        
    # Run restore in background task to avoid blocking the request
    background_tasks.add_task(
        backup_manager.restore_file_backup,
        backup_path,
        Path(settings.UPLOAD_DIR),
    )
    
    return {
        "status": HTTP_200_OK,
        "message": "File restore started in background",
    }


@router.post("/restore/full", response_model=Dict[str, Any])
async def restore_full_backup(
    db_backup_filename: str,
    file_backup_filename: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Restore a full backup of database and files.
    
    Requires MANAGE_SYSTEM permission.
    """
    from app.core.config import settings
    
    # Get backup paths
    db_backup_path = Path(settings.BACKUP_DIR) / db_backup_filename
    file_backup_path = Path(settings.BACKUP_DIR) / file_backup_filename
    
    # Check if backup files exist
    if not db_backup_path.exists():
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"Database backup file not found: {db_backup_filename}",
        )
        
    if not file_backup_path.exists():
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"File backup file not found: {file_backup_filename}",
        )
        
    # Run restore in background task to avoid blocking the request
    background_tasks.add_task(
        backup_manager.restore_full_backup,
        db,
        db_backup_path,
        file_backup_path,
    )
    
    return {
        "status": HTTP_200_OK,
        "message": "Full restore started in background",
    }


@router.delete("/{backup_filename}", response_model=Dict[str, Any])
async def delete_backup(
    backup_filename: str,
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Delete a backup file.
    
    Requires MANAGE_SYSTEM permission.
    """
    from app.core.config import settings
    
    # Get backup path
    backup_path = Path(settings.BACKUP_DIR) / backup_filename
    
    # Check if backup file exists
    if not backup_path.exists():
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail=f"Backup file not found: {backup_filename}",
        )
        
    # Delete backup
    await backup_manager.delete_backup(backup_path)
    
    return {
        "status": HTTP_200_OK,
        "message": f"Backup deleted: {backup_filename}",
    }
