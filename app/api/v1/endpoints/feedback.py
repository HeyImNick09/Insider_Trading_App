"""
API endpoints for user feedback system
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Query, Path, File, UploadFile, Form
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN, HTTP_409_CONFLICT

from app.api.deps import get_db
from app.middleware.auth import has_permission, get_current_user, get_current_user_optional
from app.models.user import User, Permission
from app.crud.crud_feedback import user_feedback, feedback_comment, feedback_attachment, feedback_upvote
from app.schemas.feedback import (
    UserFeedback, UserFeedbackCreate, UserFeedbackUpdate,
    FeedbackComment, FeedbackCommentCreate,
    FeedbackAttachment, FeedbackAttachmentCreate,
    FeedbackUpvote, FeedbackUpvoteCreate,
    UserFeedbackFilter, FeedbackSummary
)
from app.core.storage import file_storage

router = APIRouter()


@router.post("/", response_model=UserFeedback)
async def create_feedback(
    feedback_in: UserFeedbackCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """
    Create a new feedback.
    
    This endpoint can be used by both authenticated and unauthenticated users.
    If authenticated, the user ID will be associated with the feedback.
    """
    # Associate user ID if authenticated
    user_id = current_user.id if current_user else None
        
    return await user_feedback.create(db, obj_in=feedback_in, user_id=user_id)


@router.get("/", response_model=List[UserFeedback])
async def search_feedback(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    feedback_type: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    user_id: Optional[int] = None,
    assigned_to: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    search_term: Optional[str] = None,
    is_public: Optional[bool] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Search feedback with filtering and pagination.
    
    Regular users can only see their own feedback and public feedback.
    Users with MANAGE_FEEDBACK permission can see all feedback.
    """
    # Check if user has permission to see all feedback
    can_see_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    # If user doesn't have permission, restrict to their own feedback and public feedback
    if not can_see_all:
        user_id = current_user.id
        is_public = True
    
    # Count total matching feedback
    total = await user_feedback.count(
        db,
        feedback_type=feedback_type,
        status=status,
        priority=priority,
        user_id=user_id,
        assigned_to=assigned_to,
        start_date=start_date,
        end_date=end_date,
        search_term=search_term,
        is_public=is_public,
    )
    
    # Get feedback
    feedback_list = await user_feedback.search(
        db,
        feedback_type=feedback_type,
        status=status,
        priority=priority,
        user_id=user_id,
        assigned_to=assigned_to,
        start_date=start_date,
        end_date=end_date,
        search_term=search_term,
        is_public=is_public,
        limit=limit,
        offset=offset,
    )
    
    return feedback_list


@router.get("/summary", response_model=FeedbackSummary)
async def get_feedback_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_FEEDBACK)),
    days: int = Query(30, ge=1, le=365),
):
    """
    Get a summary of feedback.
    
    Requires MANAGE_FEEDBACK permission.
    """
    return await user_feedback.get_summary(db, days=days)


@router.get("/{feedback_id}", response_model=UserFeedback)
async def get_feedback(
    feedback_id: str = Path(..., title="The ID of the feedback to get"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific feedback by ID.
    
    Regular users can only see their own feedback and public feedback.
    Users with MANAGE_FEEDBACK permission can see all feedback.
    """
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to see this feedback
    can_see_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_see_all and db_obj.user_id != current_user.id and not db_obj.is_public:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this feedback",
        )
        
    return db_obj


@router.put("/{feedback_id}", response_model=UserFeedback)
async def update_feedback(
    feedback_in: UserFeedbackUpdate,
    feedback_id: str = Path(..., title="The ID of the feedback to update"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update a feedback.
    
    Regular users can only update their own feedback.
    Users with MANAGE_FEEDBACK permission can update any feedback.
    """
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to update this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to update this feedback",
        )
        
    # Regular users can only update title and description
    if not can_manage_all:
        update_data = feedback_in.dict(exclude_unset=True)
        allowed_fields = {"title", "description"}
        for field in list(update_data.keys()):
            if field not in allowed_fields:
                update_data.pop(field)
                
        feedback_in = UserFeedbackUpdate(**update_data)
        
    return await user_feedback.update(db, db_obj=db_obj, obj_in=feedback_in)


@router.delete("/{feedback_id}")
async def delete_feedback(
    feedback_id: str = Path(..., title="The ID of the feedback to delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_FEEDBACK)),
):
    """
    Delete a feedback.
    
    Requires MANAGE_FEEDBACK permission.
    """
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    success = await user_feedback.delete(db, id=feedback_id)
    
    if success:
        return {"message": "Feedback deleted successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )


@router.post("/{feedback_id}/comments", response_model=FeedbackComment)
async def add_feedback_comment(
    comment_in: FeedbackCommentCreate,
    feedback_id: str = Path(..., title="The ID of the feedback to comment on"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Add a comment to a feedback.
    
    Regular users can only comment on their own feedback and public feedback.
    Users with MANAGE_FEEDBACK permission can comment on any feedback.
    Internal comments require MANAGE_FEEDBACK permission.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to comment on this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id and not db_obj.is_public:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to comment on this feedback",
        )
        
    # Check if user has permission to create internal comments
    if comment_in.is_internal and not can_manage_all:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to create internal comments",
        )
        
    return await feedback_comment.create(
        db,
        feedback_id=feedback_id,
        user_id=current_user.id,
        comment=comment_in.comment,
        is_internal=comment_in.is_internal,
    )


@router.get("/{feedback_id}/comments", response_model=List[FeedbackComment])
async def get_feedback_comments(
    feedback_id: str = Path(..., title="The ID of the feedback to get comments for"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    include_internal: bool = Query(False),
):
    """
    Get comments for a feedback.
    
    Regular users can only see comments on their own feedback and public feedback.
    Users with MANAGE_FEEDBACK permission can see comments on any feedback.
    Internal comments are only visible to users with MANAGE_FEEDBACK permission.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to see comments on this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id and not db_obj.is_public:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to see comments on this feedback",
        )
        
    # Check if user has permission to see internal comments
    if include_internal and not can_manage_all:
        include_internal = False
        
    return await feedback_comment.get_by_feedback(
        db,
        feedback_id=feedback_id,
        include_internal=include_internal,
    )


@router.post("/{feedback_id}/attachments", response_model=FeedbackAttachment)
async def add_feedback_attachment(
    feedback_id: str = Path(..., title="The ID of the feedback to add attachment to"),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Add an attachment to a feedback.
    
    Regular users can only add attachments to their own feedback.
    Users with MANAGE_FEEDBACK permission can add attachments to any feedback.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to add attachments to this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to add attachments to this feedback",
        )
        
    # Save file
    file_path = await file_storage.save_file(
        file,
        folder=f"feedback/{feedback_id}",
        max_size=10 * 1024 * 1024,  # 10MB
        allowed_types=["image/jpeg", "image/png", "image/gif", "application/pdf", "text/plain"],
    )
    
    # Create attachment
    return await feedback_attachment.create(
        db,
        feedback_id=feedback_id,
        file_name=file.filename,
        file_path=file_path,
        file_type=file.content_type,
        file_size=file.size,
        uploaded_by=current_user.id,
    )


@router.get("/{feedback_id}/attachments", response_model=List[FeedbackAttachment])
async def get_feedback_attachments(
    feedback_id: str = Path(..., title="The ID of the feedback to get attachments for"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get attachments for a feedback.
    
    Regular users can only see attachments on their own feedback and public feedback.
    Users with MANAGE_FEEDBACK permission can see attachments on any feedback.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to see attachments on this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id and not db_obj.is_public:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to see attachments on this feedback",
        )
        
    return await feedback_attachment.get_by_feedback(db, feedback_id=feedback_id)


@router.delete("/{feedback_id}/attachments/{attachment_id}")
async def delete_feedback_attachment(
    feedback_id: str = Path(..., title="The ID of the feedback"),
    attachment_id: str = Path(..., title="The ID of the attachment to delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete an attachment from a feedback.
    
    Regular users can only delete attachments from their own feedback.
    Users with MANAGE_FEEDBACK permission can delete attachments from any feedback.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has permission to delete attachments from this feedback
    can_manage_all = has_permission(Permission.MANAGE_FEEDBACK)(current_user)
    
    if not can_manage_all and db_obj.user_id != current_user.id:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete attachments from this feedback",
        )
        
    success = await feedback_attachment.delete(db, id=attachment_id)
    
    if success:
        return {"message": "Attachment deleted successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )


@router.post("/{feedback_id}/upvote", response_model=FeedbackUpvote)
async def upvote_feedback(
    feedback_id: str = Path(..., title="The ID of the feedback to upvote"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upvote a feedback.
    
    Users can only upvote feedback once.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Create upvote
    upvote, created = await feedback_upvote.create(
        db,
        feedback_id=feedback_id,
        user_id=current_user.id,
    )
    
    if not created:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail="You have already upvoted this feedback",
        )
        
    return upvote


@router.delete("/{feedback_id}/upvote")
async def remove_upvote(
    feedback_id: str = Path(..., title="The ID of the feedback to remove upvote from"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Remove an upvote from a feedback.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Delete upvote
    success = await feedback_upvote.delete(
        db,
        feedback_id=feedback_id,
        user_id=current_user.id,
    )
    
    if success:
        return {"message": "Upvote removed successfully"}
    else:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="You have not upvoted this feedback",
        )


@router.get("/{feedback_id}/has-upvoted")
async def check_has_upvoted(
    feedback_id: str = Path(..., title="The ID of the feedback to check"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Check if the current user has upvoted a feedback.
    """
    # Check if feedback exists
    db_obj = await user_feedback.get(db, id=feedback_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )
        
    # Check if user has upvoted
    has_upvoted = await feedback_upvote.has_upvoted(
        db,
        feedback_id=feedback_id,
        user_id=current_user.id,
    )
    
    return {"has_upvoted": has_upvoted}
