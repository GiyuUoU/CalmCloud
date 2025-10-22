from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import User, Resource, ResourceType
from schemas import ResourceCreate, ResourceResponse
from auth import get_current_active_user
import json

router = APIRouter()

@router.post("/", response_model=ResourceResponse)
async def create_resource(
    resource: ResourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_resource = Resource(
        title=resource.title,
        description=resource.description,
        content=resource.content,
        resource_type=resource.resource_type,
        file_url=resource.file_url,
        thumbnail_url=resource.thumbnail_url,
        language=resource.language,
        tags=resource.tags,
        created_by=current_user.id
    )
    
    db.add(db_resource)
    db.commit()
    db.refresh(db_resource)
    
    return db_resource

@router.get("/", response_model=List[ResourceResponse])
async def get_resources(
    resource_type: Optional[ResourceType] = None,
    language: Optional[str] = None,
    featured_only: bool = False,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(Resource)
    
    if resource_type:
        query = query.filter(Resource.resource_type == resource_type)
    if language:
        query = query.filter(Resource.language == language)
    if featured_only:
        query = query.filter(Resource.is_featured == True)
    
    resources = query.offset(skip).limit(limit).all()
    return resources

@router.get("/{resource_id}", response_model=ResourceResponse)
async def get_resource(resource_id: int, db: Session = Depends(get_db)):
    resource = db.query(Resource).filter(Resource.id == resource_id).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    # Increment view count
    resource.view_count += 1
    db.commit()
    
    return resource

@router.get("/search/{query}")
async def search_resources(
    query: str,
    resource_type: Optional[ResourceType] = None,
    language: Optional[str] = None,
    db: Session = Depends(get_db)
):
    db_query = db.query(Resource).filter(
        Resource.title.contains(query) | 
        Resource.description.contains(query) |
        Resource.tags.contains(query)
    )
    
    if resource_type:
        db_query = db_query.filter(Resource.resource_type == resource_type)
    if language:
        db_query = db_query.filter(Resource.language == language)
    
    resources = db_query.all()
    return resources

@router.get("/featured/list", response_model=List[ResourceResponse])
async def get_featured_resources(db: Session = Depends(get_db)):
    resources = db.query(Resource).filter(Resource.is_featured == True).limit(6).all()
    return resources

@router.get("/popular/list", response_model=List[ResourceResponse])
async def get_popular_resources(db: Session = Depends(get_db)):
    resources = db.query(Resource).order_by(Resource.view_count.desc()).limit(10).all()
    return resources

# Predefined mental health resources
@router.get("/predefined/stress-management")
async def get_stress_management_resources():
    return {
        "title": "Stress Management Techniques",
        "resources": [
            {
                "title": "5-Minute Breathing Exercise",
                "type": "exercise",
                "description": "Quick breathing technique to reduce immediate stress",
                "content": "1. Sit comfortably and close your eyes\n2. Breathe in slowly for 4 counts\n3. Hold for 4 counts\n4. Exhale slowly for 6 counts\n5. Repeat for 5 minutes",
                "language": "en"
            },
            {
                "title": "Progressive Muscle Relaxation",
                "type": "exercise", 
                "description": "Systematic tension and relaxation of muscle groups",
                "content": "Start with your toes and work up to your head, tensing each muscle group for 5 seconds, then relaxing for 10 seconds.",
                "language": "en"
            },
            {
                "title": "Mindful Walking",
                "type": "exercise",
                "description": "Walking meditation to reduce stress and anxiety",
                "content": "Walk slowly and focus on each step, the feeling of your feet touching the ground, and your breathing rhythm.",
                "language": "en"
            }
        ]
    }

@router.get("/predefined/anxiety-help")
async def get_anxiety_help_resources():
    return {
        "title": "Anxiety Management Resources",
        "resources": [
            {
                "title": "Grounding Technique: 5-4-3-2-1",
                "type": "exercise",
                "description": "Sensory grounding technique for anxiety attacks",
                "content": "Name:\n5 things you can see\n4 things you can touch\n3 things you can hear\n2 things you can smell\n1 thing you can taste",
                "language": "en"
            },
            {
                "title": "Understanding Anxiety",
                "type": "guide",
                "description": "Educational content about anxiety and its symptoms",
                "content": "Anxiety is a normal response to stress, but when it becomes overwhelming, it can interfere with daily life. Common symptoms include racing heart, sweating, difficulty concentrating, and excessive worry.",
                "language": "en"
            },
            {
                "title": "Cognitive Restructuring",
                "type": "exercise",
                "description": "Challenge negative thought patterns",
                "content": "1. Identify the anxious thought\n2. Examine the evidence for and against it\n3. Consider alternative perspectives\n4. Develop a balanced, realistic thought",
                "language": "en"
            }
        ]
    }

@router.get("/predefined/sleep-hygiene")
async def get_sleep_hygiene_resources():
    return {
        "title": "Sleep Hygiene and Better Rest",
        "resources": [
            {
                "title": "Sleep Hygiene Checklist",
                "type": "guide",
                "description": "Essential practices for better sleep quality",
                "content": "• Keep a consistent sleep schedule\n• Create a relaxing bedtime routine\n• Avoid screens 1 hour before bed\n• Keep bedroom cool and dark\n• Limit caffeine after 2 PM\n• Exercise regularly, but not close to bedtime",
                "language": "en"
            },
            {
                "title": "Body Scan for Sleep",
                "type": "exercise",
                "description": "Relaxation technique to prepare for sleep",
                "content": "Lie down comfortably and mentally scan your body from head to toe, consciously relaxing each part as you go.",
                "language": "en"
            }
        ]
    }
