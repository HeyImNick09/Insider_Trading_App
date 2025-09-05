"""
CRUD operations for user feedback system
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.feedback import (
    UserFeedback, FeedbackComment, FeedbackAttachment, FeedbackUpvote,
    FeedbackType, FeedbackStatus
)
from app.schemas.feedback import UserFeedbackCreate, UserFeedbackUpdate


class CRUDUserFeedback:
    """
    CRUD operations for user feedback
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: UserFeedbackCreate,
        user_id: Optional[int] = None,
    ) -> UserFeedback:
        """
        Create a new user feedback
        
        Args:
            db: Database session
            obj_in: User feedback data
            user_id: User ID
            
        Returns:
            Created user feedback
        """
        db_obj = UserFeedback(
            user_id=user_id,
            feedback_type=obj_in.feedback_type,
            title=obj_in.title,
            description=obj_in.description,
            priority=obj_in.priority,
            is_public=obj_in.is_public,
            browser=obj_in.browser,
            os=obj_in.os,
            device=obj_in.device,
            app_version=obj_in.app_version,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get(self, db: AsyncSession, id: str) -> Optional[UserFeedback]:
        """
        Get user feedback by ID
        
        Args:
            db: Database session
            id: User feedback ID
            
        Returns:
            User feedback if found, None otherwise
        """
        result = await db.execute(select(UserFeedback).filter(UserFeedback.id == id))
        return result.scalars().first()
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: UserFeedback,
        obj_in: UserFeedbackUpdate,
    ) -> UserFeedback:
        """
        Update user feedback
        
        Args:
            db: Database session
            db_obj: Existing user feedback
            obj_in: Updated user feedback data
            
        Returns:
            Updated user feedback
        """
        update_data = obj_in.dict(exclude_unset=True)
        
        # Handle status change to completed
        if "status" in update_data and update_data["status"] == FeedbackStatus.COMPLETED and db_obj.status != FeedbackStatus.COMPLETED:
            db_obj.resolved_at = datetime.utcnow()
        
        # Handle duplicate marking
        if "duplicate_of" in update_data and update_data["duplicate_of"]:
            # Ensure we're not marking as duplicate of itself
            if update_data["duplicate_of"] == db_obj.id:
                update_data["duplicate_of"] = None
                
            # Set status to duplicate
            update_data["status"] = FeedbackStatus.DUPLICATE
        
        # Update fields
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def delete(self, db: AsyncSession, *, id: str) -> bool:
        """
        Delete user feedback
        
        Args:
            db: Database session
            id: User feedback ID
            
        Returns:
            True if deleted, False otherwise
        """
        result = await db.execute(select(UserFeedback).filter(UserFeedback.id == id))
        obj = result.scalars().first()
        
        if obj:
            await db.delete(obj)
            await db.commit()
            return True
            
        return False
    
    async def search(
        self,
        db: AsyncSession,
        *,
        feedback_type: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        user_id: Optional[int] = None,
        assigned_to: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        search_term: Optional[str] = None,
        is_public: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[UserFeedback]:
        """
        Search user feedback
        
        Args:
            db: Database session
            feedback_type: Feedback type filter
            status: Status filter
            priority: Priority filter
            user_id: User ID filter
            assigned_to: Assigned to filter
            start_date: Start date filter
            end_date: End date filter
            search_term: Search term filter
            is_public: Is public filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of user feedback
        """
        # Build query
        query = select(UserFeedback)
        
        # Apply filters
        filters = []
        
        if feedback_type:
            filters.append(UserFeedback.feedback_type == feedback_type)
            
        if status:
            filters.append(UserFeedback.status == status)
            
        if priority:
            filters.append(UserFeedback.priority == priority)
            
        if user_id:
            filters.append(UserFeedback.user_id == user_id)
            
        if assigned_to:
            filters.append(UserFeedback.assigned_to == assigned_to)
            
        if start_date:
            filters.append(UserFeedback.created_at >= start_date)
            
        if end_date:
            filters.append(UserFeedback.created_at <= end_date)
            
        if search_term:
            filters.append(
                or_(
                    UserFeedback.title.ilike(f"%{search_term}%"),
                    UserFeedback.description.ilike(f"%{search_term}%"),
                )
            )
            
        if is_public is not None:
            filters.append(UserFeedback.is_public == is_public)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(desc(UserFeedback.created_at)).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def count(
        self,
        db: AsyncSession,
        *,
        feedback_type: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        user_id: Optional[int] = None,
        assigned_to: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        search_term: Optional[str] = None,
        is_public: Optional[bool] = None,
    ) -> int:
        """
        Count user feedback
        
        Args:
            db: Database session
            feedback_type: Feedback type filter
            status: Status filter
            priority: Priority filter
            user_id: User ID filter
            assigned_to: Assigned to filter
            start_date: Start date filter
            end_date: End date filter
            search_term: Search term filter
            is_public: Is public filter
            
        Returns:
            Number of user feedback
        """
        # Build query
        query = select(func.count()).select_from(UserFeedback)
        
        # Apply filters
        filters = []
        
        if feedback_type:
            filters.append(UserFeedback.feedback_type == feedback_type)
            
        if status:
            filters.append(UserFeedback.status == status)
            
        if priority:
            filters.append(UserFeedback.priority == priority)
            
        if user_id:
            filters.append(UserFeedback.user_id == user_id)
            
        if assigned_to:
            filters.append(UserFeedback.assigned_to == assigned_to)
            
        if start_date:
            filters.append(UserFeedback.created_at >= start_date)
            
        if end_date:
            filters.append(UserFeedback.created_at <= end_date)
            
        if search_term:
            filters.append(
                or_(
                    UserFeedback.title.ilike(f"%{search_term}%"),
                    UserFeedback.description.ilike(f"%{search_term}%"),
                )
            )
            
        if is_public is not None:
            filters.append(UserFeedback.is_public == is_public)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Execute query
        result = await db.execute(query)
        return result.scalar()
    
    async def get_summary(
        self,
        db: AsyncSession,
        *,
        days: int = 30,
    ) -> Dict[str, Any]:
        """
        Get user feedback summary
        
        Args:
            db: Database session
            days: Number of days to include in summary
            
        Returns:
            User feedback summary
        """
        # Calculate cutoff date
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get total feedback
        total_query = select(func.count()).select_from(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date
        )
        total_result = await db.execute(total_query)
        total_feedback = total_result.scalar() or 0
        
        # Get open feedback
        open_query = select(func.count()).select_from(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date,
            UserFeedback.status.in_([FeedbackStatus.NEW, FeedbackStatus.UNDER_REVIEW, FeedbackStatus.IN_PROGRESS]),
        )
        open_result = await db.execute(open_query)
        open_feedback = open_result.scalar() or 0
        
        # Get bug reports
        bug_query = select(func.count()).select_from(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date,
            UserFeedback.feedback_type == FeedbackType.BUG_REPORT,
        )
        bug_result = await db.execute(bug_query)
        bug_reports = bug_result.scalar() or 0
        
        # Get feature requests
        feature_query = select(func.count()).select_from(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date,
            UserFeedback.feedback_type == FeedbackType.FEATURE_REQUEST,
        )
        feature_result = await db.execute(feature_query)
        feature_requests = feature_result.scalar() or 0
        
        # Get high priority feedback
        high_query = select(func.count()).select_from(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date,
            UserFeedback.priority.in_(["high", "critical"]),
        )
        high_result = await db.execute(high_query)
        high_priority = high_result.scalar() or 0
        
        # Get recent feedback
        recent_query = select(UserFeedback).filter(
            UserFeedback.created_at >= cutoff_date,
        ).order_by(
            desc(UserFeedback.created_at),
        ).limit(5)
        
        recent_result = await db.execute(recent_query)
        recent_feedback = recent_result.scalars().all()
        
        return {
            "total_feedback": total_feedback,
            "open_feedback": open_feedback,
            "bug_reports": bug_reports,
            "feature_requests": feature_requests,
            "high_priority": high_priority,
            "recent_feedback": recent_feedback,
        }


class CRUDFeedbackComment:
    """
    CRUD operations for feedback comments
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        user_id: int,
        comment: str,
        is_internal: bool = False,
    ) -> FeedbackComment:
        """
        Create a new feedback comment
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            user_id: User ID
            comment: Comment text
            is_internal: Whether the comment is internal
            
        Returns:
            Created feedback comment
        """
        db_obj = FeedbackComment(
            feedback_id=feedback_id,
            user_id=user_id,
            comment=comment,
            is_internal=is_internal,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get_by_feedback(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        include_internal: bool = False,
    ) -> List[FeedbackComment]:
        """
        Get comments for a feedback
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            include_internal: Whether to include internal comments
            
        Returns:
            List of feedback comments
        """
        query = select(FeedbackComment).filter(
            FeedbackComment.feedback_id == feedback_id,
        )
        
        if not include_internal:
            query = query.filter(FeedbackComment.is_internal == False)
            
        query = query.order_by(FeedbackComment.created_at)
        
        result = await db.execute(query)
        return result.scalars().all()


class CRUDFeedbackAttachment:
    """
    CRUD operations for feedback attachments
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        file_name: str,
        file_path: str,
        file_type: str,
        file_size: int,
        uploaded_by: int,
    ) -> FeedbackAttachment:
        """
        Create a new feedback attachment
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            file_name: File name
            file_path: File path
            file_type: File type
            file_size: File size
            uploaded_by: User ID
            
        Returns:
            Created feedback attachment
        """
        db_obj = FeedbackAttachment(
            feedback_id=feedback_id,
            file_name=file_name,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            uploaded_by=uploaded_by,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get_by_feedback(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
    ) -> List[FeedbackAttachment]:
        """
        Get attachments for a feedback
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            
        Returns:
            List of feedback attachments
        """
        query = select(FeedbackAttachment).filter(
            FeedbackAttachment.feedback_id == feedback_id,
        ).order_by(
            FeedbackAttachment.uploaded_at,
        )
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def delete(
        self,
        db: AsyncSession,
        *,
        id: str,
    ) -> bool:
        """
        Delete a feedback attachment
        
        Args:
            db: Database session
            id: Attachment ID
            
        Returns:
            True if deleted, False otherwise
        """
        result = await db.execute(select(FeedbackAttachment).filter(FeedbackAttachment.id == id))
        obj = result.scalars().first()
        
        if obj:
            await db.delete(obj)
            await db.commit()
            return True
            
        return False


class CRUDFeedbackUpvote:
    """
    CRUD operations for feedback upvotes
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        user_id: int,
    ) -> Tuple[FeedbackUpvote, bool]:
        """
        Create a new feedback upvote
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            user_id: User ID
            
        Returns:
            Tuple of (created feedback upvote, whether it was newly created)
        """
        # Check if user already upvoted
        result = await db.execute(
            select(FeedbackUpvote).filter(
                FeedbackUpvote.feedback_id == feedback_id,
                FeedbackUpvote.user_id == user_id,
            )
        )
        existing = result.scalars().first()
        
        if existing:
            return existing, False
            
        # Create new upvote
        db_obj = FeedbackUpvote(
            feedback_id=feedback_id,
            user_id=user_id,
        )
        
        db.add(db_obj)
        
        # Update upvote count on feedback
        feedback_result = await db.execute(select(UserFeedback).filter(UserFeedback.id == feedback_id))
        feedback = feedback_result.scalars().first()
        
        if feedback:
            feedback.upvotes += 1
            db.add(feedback)
            
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj, True
    
    async def delete(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        user_id: int,
    ) -> bool:
        """
        Delete a feedback upvote
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            user_id: User ID
            
        Returns:
            True if deleted, False otherwise
        """
        result = await db.execute(
            select(FeedbackUpvote).filter(
                FeedbackUpvote.feedback_id == feedback_id,
                FeedbackUpvote.user_id == user_id,
            )
        )
        obj = result.scalars().first()
        
        if obj:
            await db.delete(obj)
            
            # Update upvote count on feedback
            feedback_result = await db.execute(select(UserFeedback).filter(UserFeedback.id == feedback_id))
            feedback = feedback_result.scalars().first()
            
            if feedback and feedback.upvotes > 0:
                feedback.upvotes -= 1
                db.add(feedback)
                
            await db.commit()
            return True
            
        return False
    
    async def has_upvoted(
        self,
        db: AsyncSession,
        *,
        feedback_id: str,
        user_id: int,
    ) -> bool:
        """
        Check if user has upvoted a feedback
        
        Args:
            db: Database session
            feedback_id: Feedback ID
            user_id: User ID
            
        Returns:
            True if user has upvoted, False otherwise
        """
        result = await db.execute(
            select(FeedbackUpvote).filter(
                FeedbackUpvote.feedback_id == feedback_id,
                FeedbackUpvote.user_id == user_id,
            )
        )
        return result.scalars().first() is not None


# Create singleton instances
user_feedback = CRUDUserFeedback()
feedback_comment = CRUDFeedbackComment()
feedback_attachment = CRUDFeedbackAttachment()
feedback_upvote = CRUDFeedbackUpvote()
