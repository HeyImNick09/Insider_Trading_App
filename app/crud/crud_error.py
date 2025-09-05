"""
CRUD operations for error reporting
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.error import ErrorReport, ErrorComment
from app.schemas.error import ErrorReportCreate, ErrorReportUpdate


class CRUDErrorReport:
    """
    CRUD operations for error reports
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: ErrorReportCreate,
    ) -> ErrorReport:
        """
        Create a new error report
        
        Args:
            db: Database session
            obj_in: Error report data
            
        Returns:
            Created error report
        """
        # Check for similar errors in the last 24 hours
        similar_error = await self._find_similar_error(
            db,
            error_type=obj_in.error_type,
            error_message=obj_in.error_message,
            component=obj_in.component,
        )
        
        if similar_error:
            # Update existing error report
            similar_error.occurrence_count += 1
            similar_error.last_occurrence = datetime.utcnow()
            
            # Update with any new information
            if obj_in.stack_trace:
                similar_error.stack_trace = obj_in.stack_trace
                
            db.add(similar_error)
            await db.commit()
            await db.refresh(similar_error)
            
            return similar_error
        
        # Create new error report
        db_obj = ErrorReport(
            error_type=obj_in.error_type,
            error_message=obj_in.error_message,
            stack_trace=obj_in.stack_trace,
            component=obj_in.component,
            severity=obj_in.severity,
            user_id=obj_in.user_id,
            session_id=obj_in.session_id,
            request_path=obj_in.request_path,
            request_method=obj_in.request_method,
            request_params=obj_in.request_params,
            request_headers=obj_in.request_headers,
            environment=obj_in.environment,
            version=obj_in.version,
            browser=obj_in.browser,
            os=obj_in.os,
            device=obj_in.device,
            ip_address=obj_in.ip_address,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def _find_similar_error(
        self,
        db: AsyncSession,
        *,
        error_type: str,
        error_message: str,
        component: str,
    ) -> Optional[ErrorReport]:
        """
        Find a similar error report
        
        Args:
            db: Database session
            error_type: Error type
            error_message: Error message
            component: Component
            
        Returns:
            Similar error report if found, None otherwise
        """
        # Get errors from the last 24 hours
        from datetime import timedelta
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        # Find errors with the same type and component
        query = select(ErrorReport).filter(
            ErrorReport.error_type == error_type,
            ErrorReport.component == component,
            ErrorReport.timestamp >= cutoff_time,
            ErrorReport.is_duplicate == False,  # Only check against original reports
        )
        
        result = await db.execute(query)
        similar_errors = result.scalars().all()
        
        # Find the most similar error by message
        most_similar = None
        highest_similarity = 0
        
        for error in similar_errors:
            similarity = self._calculate_similarity(error_message, error.error_message)
            if similarity > highest_similarity and similarity > 0.7:  # 70% similarity threshold
                highest_similarity = similarity
                most_similar = error
        
        return most_similar
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate similarity between two strings
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score between 0 and 1
        """
        # Simple similarity calculation based on common words
        words1 = set(str1.lower().split())
        words2 = set(str2.lower().split())
        
        if not words1 or not words2:
            return 0
        
        common_words = words1.intersection(words2)
        return len(common_words) / max(len(words1), len(words2))
    
    async def get(self, db: AsyncSession, id: str) -> Optional[ErrorReport]:
        """
        Get error report by ID
        
        Args:
            db: Database session
            id: Error report ID
            
        Returns:
            Error report if found, None otherwise
        """
        result = await db.execute(select(ErrorReport).filter(ErrorReport.id == id))
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ErrorReport,
        obj_in: ErrorReportUpdate,
    ) -> ErrorReport:
        """
        Update error report
        
        Args:
            db: Database session
            db_obj: Existing error report
            obj_in: Updated error report data
            
        Returns:
            Updated error report
        """
        update_data = obj_in.dict(exclude_unset=True)
        
        # Handle status change
        if "status" in update_data and update_data["status"] == "resolved" and db_obj.status != "resolved":
            db_obj.resolved_at = datetime.utcnow()
        
        # Handle duplicate marking
        if "is_duplicate" in update_data and update_data["is_duplicate"] and "duplicate_of" in update_data:
            # Ensure we're not marking as duplicate of itself
            if update_data["duplicate_of"] == db_obj.id:
                update_data["is_duplicate"] = False
                update_data["duplicate_of"] = None
        
        # Update fields
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def search(
        self,
        db: AsyncSession,
        *,
        error_type: Optional[str] = None,
        component: Optional[str] = None,
        severity: Optional[str] = None,
        status: Optional[str] = None,
        environment: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        user_id: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[ErrorReport]:
        """
        Search error reports
        
        Args:
            db: Database session
            error_type: Error type filter
            component: Component filter
            severity: Severity filter
            status: Status filter
            environment: Environment filter
            start_time: Start time filter
            end_time: End time filter
            user_id: User ID filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of error reports
        """
        # Build query
        query = select(ErrorReport)
        
        # Apply filters
        filters = []
        
        if error_type:
            filters.append(ErrorReport.error_type == error_type)
            
        if component:
            filters.append(ErrorReport.component == component)
            
        if severity:
            filters.append(ErrorReport.severity == severity)
            
        if status:
            filters.append(ErrorReport.status == status)
            
        if environment:
            filters.append(ErrorReport.environment == environment)
            
        if start_time:
            filters.append(ErrorReport.timestamp >= start_time)
            
        if end_time:
            filters.append(ErrorReport.timestamp <= end_time)
            
        if user_id:
            filters.append(ErrorReport.user_id == user_id)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(desc(ErrorReport.timestamp)).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def count(
        self,
        db: AsyncSession,
        *,
        error_type: Optional[str] = None,
        component: Optional[str] = None,
        severity: Optional[str] = None,
        status: Optional[str] = None,
        environment: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        user_id: Optional[int] = None,
    ) -> int:
        """
        Count error reports
        
        Args:
            db: Database session
            error_type: Error type filter
            component: Component filter
            severity: Severity filter
            status: Status filter
            environment: Environment filter
            start_time: Start time filter
            end_time: End time filter
            user_id: User ID filter
            
        Returns:
            Number of error reports
        """
        # Build query
        query = select(func.count()).select_from(ErrorReport)
        
        # Apply filters
        filters = []
        
        if error_type:
            filters.append(ErrorReport.error_type == error_type)
            
        if component:
            filters.append(ErrorReport.component == component)
            
        if severity:
            filters.append(ErrorReport.severity == severity)
            
        if status:
            filters.append(ErrorReport.status == status)
            
        if environment:
            filters.append(ErrorReport.environment == environment)
            
        if start_time:
            filters.append(ErrorReport.timestamp >= start_time)
            
        if end_time:
            filters.append(ErrorReport.timestamp <= end_time)
            
        if user_id:
            filters.append(ErrorReport.user_id == user_id)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Execute query
        result = await db.execute(query)
        return result.scalar()
    
    async def get_summary(
        self,
        db: AsyncSession,
        *,
        days: int = 7,
    ) -> Dict[str, Any]:
        """
        Get error report summary
        
        Args:
            db: Database session
            days: Number of days to include in summary
            
        Returns:
            Error report summary
        """
        # Calculate cutoff date
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get total errors
        total_query = select(func.count()).select_from(ErrorReport).filter(
            ErrorReport.timestamp >= cutoff_date
        )
        total_result = await db.execute(total_query)
        total_errors = total_result.scalar() or 0
        
        # Get open errors
        open_query = select(func.count()).select_from(ErrorReport).filter(
            ErrorReport.timestamp >= cutoff_date,
            ErrorReport.status.in_(["open", "in_progress"]),
        )
        open_result = await db.execute(open_query)
        open_errors = open_result.scalar() or 0
        
        # Get critical errors
        critical_query = select(func.count()).select_from(ErrorReport).filter(
            ErrorReport.timestamp >= cutoff_date,
            ErrorReport.severity == "critical",
        )
        critical_result = await db.execute(critical_query)
        critical_errors = critical_result.scalar() or 0
        
        # Get high severity errors
        high_query = select(func.count()).select_from(ErrorReport).filter(
            ErrorReport.timestamp >= cutoff_date,
            ErrorReport.severity == "high",
        )
        high_result = await db.execute(high_query)
        high_severity_errors = high_result.scalar() or 0
        
        # Get most common error type
        error_type_query = select(
            ErrorReport.error_type,
            func.count().label("count"),
        ).filter(
            ErrorReport.timestamp >= cutoff_date,
        ).group_by(
            ErrorReport.error_type,
        ).order_by(
            desc("count"),
        ).limit(1)
        
        error_type_result = await db.execute(error_type_query)
        error_type_row = error_type_result.first()
        most_common_error_type = error_type_row[0] if error_type_row else "None"
        
        # Get most affected component
        component_query = select(
            ErrorReport.component,
            func.count().label("count"),
        ).filter(
            ErrorReport.timestamp >= cutoff_date,
        ).group_by(
            ErrorReport.component,
        ).order_by(
            desc("count"),
        ).limit(1)
        
        component_result = await db.execute(component_query)
        component_row = component_result.first()
        most_affected_component = component_row[0] if component_row else "None"
        
        # Get recent errors
        recent_query = select(ErrorReport).filter(
            ErrorReport.timestamp >= cutoff_date,
        ).order_by(
            desc(ErrorReport.timestamp),
        ).limit(5)
        
        recent_result = await db.execute(recent_query)
        recent_errors = recent_result.scalars().all()
        
        return {
            "total_errors": total_errors,
            "open_errors": open_errors,
            "critical_errors": critical_errors,
            "high_severity_errors": high_severity_errors,
            "most_common_error_type": most_common_error_type,
            "most_affected_component": most_affected_component,
            "recent_errors": recent_errors,
        }


class CRUDErrorComment:
    """
    CRUD operations for error comments
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        error_report_id: str,
        user_id: int,
        comment: str,
    ) -> ErrorComment:
        """
        Create a new error comment
        
        Args:
            db: Database session
            error_report_id: Error report ID
            user_id: User ID
            comment: Comment text
            
        Returns:
            Created error comment
        """
        db_obj = ErrorComment(
            error_report_id=error_report_id,
            user_id=user_id,
            comment=comment,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get_by_error_report(
        self,
        db: AsyncSession,
        *,
        error_report_id: str,
    ) -> List[ErrorComment]:
        """
        Get comments for an error report
        
        Args:
            db: Database session
            error_report_id: Error report ID
            
        Returns:
            List of error comments
        """
        query = select(ErrorComment).filter(
            ErrorComment.error_report_id == error_report_id,
        ).order_by(
            ErrorComment.timestamp,
        )
        
        result = await db.execute(query)
        return result.scalars().all()


# Create singleton instances
error_report = CRUDErrorReport()
error_comment = CRUDErrorComment()
