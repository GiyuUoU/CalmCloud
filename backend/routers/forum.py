from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import User, ForumCategory, ForumPost, ForumReply
from schemas import (
    ForumCategoryResponse, ForumPostCreate, ForumPostResponse, 
    ForumReplyCreate, ForumReplyResponse
)
from auth import get_current_active_user

router = APIRouter()

@router.get("/categories", response_model=List[ForumCategoryResponse])
async def get_forum_categories(db: Session = Depends(get_db)):
    categories = db.query(ForumCategory).filter(ForumCategory.is_active == True).all()
    return categories

@router.post("/posts", response_model=ForumPostResponse)
async def create_forum_post(
    post: ForumPostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if category exists
    category = db.query(ForumCategory).filter(ForumCategory.id == post.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db_post = ForumPost(
        title=post.title,
        content=post.content,
        author_id=current_user.id,
        category_id=post.category_id,
        is_anonymous=post.is_anonymous
    )
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    return db_post

@router.get("/posts", response_model=List[ForumPostResponse])
async def get_forum_posts(
    category_id: int = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(ForumPost)
    
    if category_id:
        query = query.filter(ForumPost.category_id == category_id)
    
    posts = query.order_by(ForumPost.created_at.desc()).offset(skip).limit(limit).all()
    return posts

@router.get("/posts/{post_id}", response_model=ForumPostResponse)
async def get_forum_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Increment view count
    post.view_count += 1
    db.commit()
    
    return post

@router.post("/posts/{post_id}/replies", response_model=ForumReplyResponse)
async def create_forum_reply(
    post_id: int,
    reply: ForumReplyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if post exists
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    db_reply = ForumReply(
        content=reply.content,
        author_id=current_user.id,
        post_id=post_id,
        parent_reply_id=reply.parent_reply_id,
        is_anonymous=reply.is_anonymous
    )
    
    db.add(db_reply)
    db.commit()
    db.refresh(db_reply)
    
    return db_reply

@router.get("/posts/{post_id}/replies", response_model=List[ForumReplyResponse])
async def get_forum_replies(
    post_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    replies = db.query(ForumReply).filter(
        ForumReply.post_id == post_id
    ).order_by(ForumReply.created_at.asc()).offset(skip).limit(limit).all()
    
    return replies

@router.post("/posts/{post_id}/like")
async def like_forum_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    post.like_count += 1
    db.commit()
    
    return {"message": "Post liked successfully"}

@router.post("/replies/{reply_id}/like")
async def like_forum_reply(
    reply_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    reply = db.query(ForumReply).filter(ForumReply.id == reply_id).first()
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found")
    
    reply.like_count += 1
    db.commit()
    
    return {"message": "Reply liked successfully"}

# Initialize default forum categories
@router.post("/init-categories")
async def initialize_forum_categories(db: Session = Depends(get_db)):
    default_categories = [
        {"name": "General Support", "description": "General mental health discussions and support", "color": "#007bff"},
        {"name": "Anxiety & Stress", "description": "Share experiences and coping strategies for anxiety", "color": "#28a745"},
        {"name": "Depression & Mood", "description": "Support for depression and mood-related challenges", "color": "#6f42c1"},
        {"name": "Academic Pressure", "description": "Discuss academic stress and study-related concerns", "color": "#fd7e14"},
        {"name": "Relationships", "description": "Family, friends, and relationship support", "color": "#e83e8c"},
        {"name": "Self-Care & Wellness", "description": "Tips and discussions about self-care practices", "color": "#20c997"},
        {"name": "Success Stories", "description": "Share your journey and inspire others", "color": "#ffc107"},
        {"name": "Resources & Tools", "description": "Recommend helpful resources and tools", "color": "#6c757d"}
    ]
    
    for cat_data in default_categories:
        existing = db.query(ForumCategory).filter(ForumCategory.name == cat_data["name"]).first()
        if not existing:
            category = ForumCategory(**cat_data)
            db.add(category)
    
    db.commit()
    return {"message": "Forum categories initialized successfully"}
