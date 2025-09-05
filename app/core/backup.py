"""
Backup and restore functionality for protecting against data loss
"""
import os
import json
import logging
import shutil
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

import aiofiles
import asyncpg
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings

logger = logging.getLogger(__name__)

# Define backup directory
BACKUP_DIR = Path(settings.BACKUP_DIR)


class BackupManager:
    """
    Backup and restore manager for database and file backups
    """
    
    def __init__(self, backup_dir: Optional[Path] = None):
        """
        Initialize backup manager
        
        Args:
            backup_dir: Directory to store backups
        """
        self.backup_dir = backup_dir or BACKUP_DIR
        
        # Create backup directory if it doesn't exist
        os.makedirs(self.backup_dir, exist_ok=True)
        
    async def create_database_backup(self, db: AsyncSession) -> Path:
        """
        Create a database backup
        
        Args:
            db: Database session
            
        Returns:
            Path to backup file
        """
        # Generate backup filename with timestamp
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"db_backup_{timestamp}.sql"
        backup_path = self.backup_dir / backup_filename
        
        # Get database connection parameters
        db_url = settings.SQLALCHEMY_DATABASE_URI
        db_name = db_url.split("/")[-1]
        db_user = db_url.split("://")[1].split(":")[0]
        db_password = db_url.split("://")[1].split(":")[1].split("@")[0]
        db_host = db_url.split("@")[1].split(":")[0]
        db_port = db_url.split("@")[1].split(":")[1].split("/")[0]
        
        # Create pg_dump command
        cmd = [
            "pg_dump",
            f"--dbname=postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}",
            "--format=custom",
            f"--file={backup_path}",
        ]
        
        # Execute pg_dump command
        import subprocess
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            stdout, stderr = process.communicate()
            
            if process.returncode != 0:
                logger.error(f"Database backup failed: {stderr.decode()}")
                raise Exception(f"Database backup failed: {stderr.decode()}")
                
            logger.info(f"Database backup created: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            raise
            
    async def restore_database_backup(self, db: AsyncSession, backup_path: Path) -> bool:
        """
        Restore a database backup
        
        Args:
            db: Database session
            backup_path: Path to backup file
            
        Returns:
            True if successful
        """
        # Check if backup file exists
        if not backup_path.exists():
            logger.error(f"Backup file not found: {backup_path}")
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
        # Get database connection parameters
        db_url = settings.SQLALCHEMY_DATABASE_URI
        db_name = db_url.split("/")[-1]
        db_user = db_url.split("://")[1].split(":")[0]
        db_password = db_url.split("://")[1].split(":")[1].split("@")[0]
        db_host = db_url.split("@")[1].split(":")[0]
        db_port = db_url.split("@")[1].split(":")[1].split("/")[0]
        
        # Create pg_restore command
        cmd = [
            "pg_restore",
            f"--dbname=postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}",
            "--clean",
            "--if-exists",
            str(backup_path),
        ]
        
        # Execute pg_restore command
        import subprocess
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            stdout, stderr = process.communicate()
            
            if process.returncode != 0:
                logger.error(f"Database restore failed: {stderr.decode()}")
                raise Exception(f"Database restore failed: {stderr.decode()}")
                
            logger.info(f"Database restored from backup: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Database restore failed: {e}")
            raise
            
    async def create_file_backup(self, source_dir: Path, include_patterns: List[str] = None) -> Path:
        """
        Create a backup of files
        
        Args:
            source_dir: Directory to backup
            include_patterns: List of glob patterns to include
            
        Returns:
            Path to backup file
        """
        # Generate backup filename with timestamp
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"file_backup_{timestamp}.tar.gz"
        backup_path = self.backup_dir / backup_filename
        
        # Create temporary directory for filtered files
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Copy files to temporary directory
            if include_patterns:
                for pattern in include_patterns:
                    for file_path in source_dir.glob(pattern):
                        if file_path.is_file():
                            # Create relative path
                            rel_path = file_path.relative_to(source_dir)
                            # Create destination path
                            dest_path = temp_path / rel_path
                            # Create parent directories
                            os.makedirs(dest_path.parent, exist_ok=True)
                            # Copy file
                            shutil.copy2(file_path, dest_path)
            else:
                # Copy all files
                shutil.copytree(source_dir, temp_path, dirs_exist_ok=True)
                
            # Create tar.gz archive
            with tarfile.open(backup_path, "w:gz") as tar:
                tar.add(temp_path, arcname="")
                
        logger.info(f"File backup created: {backup_path}")
        return backup_path
        
    async def restore_file_backup(self, backup_path: Path, target_dir: Path) -> bool:
        """
        Restore a file backup
        
        Args:
            backup_path: Path to backup file
            target_dir: Directory to restore to
            
        Returns:
            True if successful
        """
        # Check if backup file exists
        if not backup_path.exists():
            logger.error(f"Backup file not found: {backup_path}")
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
        # Create target directory if it doesn't exist
        os.makedirs(target_dir, exist_ok=True)
        
        # Extract tar.gz archive
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(path=target_dir)
            
        logger.info(f"File backup restored: {backup_path} to {target_dir}")
        return True
        
    async def list_backups(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        List all backups
        
        Returns:
            Dictionary with database and file backups
        """
        # Get all backup files
        db_backups = []
        file_backups = []
        
        for file_path in self.backup_dir.glob("*"):
            if file_path.is_file():
                file_info = {
                    "filename": file_path.name,
                    "path": str(file_path),
                    "size": file_path.stat().st_size,
                    "created_at": datetime.fromtimestamp(file_path.stat().st_mtime),
                }
                
                if file_path.name.startswith("db_backup_"):
                    db_backups.append(file_info)
                elif file_path.name.startswith("file_backup_"):
                    file_backups.append(file_info)
                    
        # Sort backups by creation time (newest first)
        db_backups.sort(key=lambda x: x["created_at"], reverse=True)
        file_backups.sort(key=lambda x: x["created_at"], reverse=True)
        
        return {
            "database_backups": db_backups,
            "file_backups": file_backups,
        }
        
    async def delete_backup(self, backup_path: Path) -> bool:
        """
        Delete a backup file
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if successful
        """
        # Check if backup file exists
        if not backup_path.exists():
            logger.error(f"Backup file not found: {backup_path}")
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
        # Delete backup file
        os.remove(backup_path)
        
        logger.info(f"Backup deleted: {backup_path}")
        return True
        
    async def create_full_backup(self, db: AsyncSession) -> Dict[str, Path]:
        """
        Create a full backup of database and files
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with paths to backup files
        """
        # Create database backup
        db_backup_path = await self.create_database_backup(db)
        
        # Create file backup
        file_backup_path = await self.create_file_backup(
            Path(settings.UPLOAD_DIR),
            include_patterns=["**/*"],
        )
        
        return {
            "database_backup": db_backup_path,
            "file_backup": file_backup_path,
        }
        
    async def restore_full_backup(
        self, db: AsyncSession, db_backup_path: Path, file_backup_path: Path
    ) -> bool:
        """
        Restore a full backup of database and files
        
        Args:
            db: Database session
            db_backup_path: Path to database backup file
            file_backup_path: Path to file backup file
            
        Returns:
            True if successful
        """
        # Restore database backup
        await self.restore_database_backup(db, db_backup_path)
        
        # Restore file backup
        await self.restore_file_backup(file_backup_path, Path(settings.UPLOAD_DIR))
        
        return True


# Create a singleton instance
backup_manager = BackupManager()


async def schedule_backups():
    """
    Schedule backups to run periodically
    """
    from app.core.scheduler import scheduler
    
    # Run database backup every day at 1 AM
    @scheduler.scheduled_job("cron", hour=1, minute=0)
    async def run_database_backup():
        """
        Run database backup job
        """
        logger.info("Starting scheduled database backup")
        
        try:
            # Get database session
            from app.db.session import get_db
            
            async for db in get_db():
                # Create backup
                backup_path = await backup_manager.create_database_backup(db)
                
                logger.info(f"Database backup completed: {backup_path}")
                break
        except Exception as e:
            logger.error(f"Error running database backup: {e}")
            
    # Run file backup every day at 2 AM
    @scheduler.scheduled_job("cron", hour=2, minute=0)
    async def run_file_backup():
        """
        Run file backup job
        """
        logger.info("Starting scheduled file backup")
        
        try:
            # Create backup
            backup_path = await backup_manager.create_file_backup(
                Path(settings.UPLOAD_DIR),
                include_patterns=["**/*"],
            )
            
            logger.info(f"File backup completed: {backup_path}")
        except Exception as e:
            logger.error(f"Error running file backup: {e}")
            
    # Clean up old backups every week at 3 AM on Sunday
    @scheduler.scheduled_job("cron", day_of_week=6, hour=3, minute=0)
    async def clean_old_backups():
        """
        Clean up old backups job
        """
        logger.info("Starting scheduled backup cleanup")
        
        try:
            # Get all backups
            backups = await backup_manager.list_backups()
            
            # Keep only the last 7 daily backups and 4 weekly backups
            db_backups = backups["database_backups"]
            file_backups = backups["file_backups"]
            
            # Delete old database backups
            if len(db_backups) > 7:
                for backup in db_backups[7:]:
                    await backup_manager.delete_backup(Path(backup["path"]))
                    
            # Delete old file backups
            if len(file_backups) > 7:
                for backup in file_backups[7:]:
                    await backup_manager.delete_backup(Path(backup["path"]))
                    
            logger.info("Backup cleanup completed")
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {e}")
            
    logger.info("Backups scheduled")
