from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List
from datetime import datetime, timedelta
from database import get_db
from models import User, Appointment, Resource, ForumPost, ScreeningResult, Analytics, UserRole
from schemas import AnalyticsData, DashboardStats
from auth import get_current_active_user

router = APIRouter()

def check_admin_permission(current_user: User):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")

@router.get("/dashboard", response_model=AnalyticsData)
async def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Get current date for filtering
    today = datetime.now().date()
    
    # Total users
    total_users = db.query(User).count()
    
    # Active sessions (users who logged in within last 24 hours)
    yesterday = datetime.now() - timedelta(days=1)
    active_sessions = db.query(User).filter(User.updated_at >= yesterday).count()
    
    # Appointments today
    appointments_today = db.query(Appointment).filter(
        func.date(Appointment.appointment_date) == today
    ).count()
    
    # Forum posts today
    forum_posts_today = db.query(ForumPost).filter(
        func.date(ForumPost.created_at) == today
    ).count()
    
    # Screening completions (last 7 days)
    week_ago = datetime.now() - timedelta(days=7)
    screening_completions = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= week_ago
    ).count()
    
    # High risk users (severe screening results in last 30 days)
    month_ago = datetime.now() - timedelta(days=30)
    high_risk_users = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= month_ago,
        ScreeningResult.severity_level == "severe"
    ).count()
    
    return AnalyticsData(
        total_users=total_users,
        active_sessions=active_sessions,
        appointments_today=appointments_today,
        forum_posts_today=forum_posts_today,
        screening_completions=screening_completions,
        high_risk_users=high_risk_users
    )

@router.get("/stats", response_model=DashboardStats)
async def get_detailed_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # User registrations over last 30 days
    user_registrations = []
    for i in range(30):
        date = datetime.now().date() - timedelta(days=i)
        count = db.query(User).filter(func.date(User.created_at) == date).count()
        user_registrations.append({
            "date": date.isoformat(),
            "count": count
        })
    
    # Appointment trends over last 7 days
    appointment_trends = []
    for i in range(7):
        date = datetime.now().date() - timedelta(days=i)
        count = db.query(Appointment).filter(func.date(Appointment.appointment_date) == date).count()
        appointment_trends.append({
            "date": date.isoformat(),
            "count": count
        })
    
    # Popular resources (top 10 by view count)
    popular_resources = db.query(Resource).order_by(desc(Resource.view_count)).limit(10).all()
    popular_resources_data = [
        {
            "title": resource.title,
            "view_count": resource.view_count,
            "resource_type": resource.resource_type.value
        }
        for resource in popular_resources
    ]
    
    # Forum activity (posts and replies per category)
    forum_activity = db.query(
        ForumPost.category_id,
        func.count(ForumPost.id).label('post_count')
    ).group_by(ForumPost.category_id).all()
    
    forum_activity_data = [
        {
            "category_id": activity.category_id,
            "post_count": activity.post_count
        }
        for activity in forum_activity
    ]
    
    # Screening results distribution
    screening_results = db.query(
        ScreeningResult.severity_level,
        func.count(ScreeningResult.id).label('count')
    ).group_by(ScreeningResult.severity_level).all()
    
    screening_results_data = [
        {
            "severity": result.severity_level.value,
            "count": result.count
        }
        for result in screening_results
    ]
    
    return DashboardStats(
        user_registrations=user_registrations,
        appointment_trends=appointment_trends,
        popular_resources=popular_resources_data,
        forum_activity=forum_activity_data,
        screening_results=screening_results_data
    )

@router.get("/users")
async def get_all_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/high-risk-users")
async def get_high_risk_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Get users with severe screening results in last 30 days
    month_ago = datetime.now() - timedelta(days=30)
    high_risk_results = db.query(ScreeningResult).filter(
        ScreeningResult.created_at >= month_ago,
        ScreeningResult.severity_level == "severe"
    ).all()
    
    # Get unique users
    user_ids = list(set([result.user_id for result in high_risk_results]))
    users = db.query(User).filter(User.id.in_(user_ids)).all()
    
    return [
        {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "college_name": user.college_name,
            "latest_screening": max([r for r in high_risk_results if r.user_id == user.id], 
                                 key=lambda x: x.created_at)
        }
        for user in users
    ]

@router.post("/send-alert/{user_id}")
async def send_wellness_alert(
    user_id: int,
    message: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # In a real implementation, you would send email/SMS/push notification
    # For now, we'll just log the alert
    return {
        "message": f"Wellness alert sent to {user.full_name}",
        "alert_content": message,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/system-health")
async def get_system_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    # Basic system health metrics
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_appointments = db.query(Appointment).count()
    total_resources = db.query(Resource).count()
    total_forum_posts = db.query(ForumPost).count()
    
    return {
        "status": "healthy",
        "metrics": {
            "total_users": total_users,
            "active_users": active_users,
            "user_activity_rate": round((active_users / total_users * 100), 2) if total_users > 0 else 0,
            "total_appointments": total_appointments,
            "total_resources": total_resources,
            "total_forum_posts": total_forum_posts
        },
        "timestamp": datetime.now().isoformat()
    }

@router.post("/create-counselor")
async def create_counselor_account(
    email: str,
    username: str,
    full_name: str,
    password: str,
    specialization: str,
    license_number: str,
    experience_years: int,
    bio: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check_admin_permission(current_user)
    
    from auth import get_password_hash
    from models import Counselor
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create counselor user account
    hashed_password = get_password_hash(password)
    counselor_user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
        full_name=full_name,
        role=UserRole.COUNSELOR,
        is_active=True,
        is_verified=True
    )
    
    db.add(counselor_user)
    db.commit()
    db.refresh(counselor_user)
    
    # Create counselor profile
    counselor_profile = Counselor(
        user_id=counselor_user.id,
        specialization=specialization,
        license_number=license_number,
        experience_years=experience_years,
        bio=bio,
        is_available=True
    )
    
    db.add(counselor_profile)
    db.commit()
    
    return {
        "message": "Counselor account created successfully",
        "counselor_id": counselor_user.id,
        "email": email
    }
