from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from models import UserRole, AppointmentStatus, ResourceType, SeverityLevel

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    college_name: Optional[str] = None
    department: Optional[str] = None
    year_of_study: Optional[int] = None
    phone_number: Optional[str] = None
    emergency_contact: Optional[str] = None

class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.STUDENT

class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Appointment Schemas
class AppointmentBase(BaseModel):
    appointment_date: datetime
    duration_minutes: int = 60
    notes: Optional[str] = None
    is_emergency: bool = False

class AppointmentCreate(AppointmentBase):
    counselor_id: int

class AppointmentResponse(AppointmentBase):
    id: int
    student_id: int
    counselor_id: int
    status: AppointmentStatus
    meeting_link: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Resource Schemas
class ResourceBase(BaseModel):
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    resource_type: ResourceType
    file_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    language: str = "en"
    tags: Optional[str] = None

class ResourceCreate(ResourceBase):
    pass

class ResourceResponse(ResourceBase):
    id: int
    view_count: int
    is_featured: bool
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Forum Schemas
class ForumCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    color: str = "#007bff"

class ForumCategoryResponse(ForumCategoryBase):
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True

class ForumPostBase(BaseModel):
    title: str
    content: str
    category_id: int
    is_anonymous: bool = False

class ForumPostCreate(ForumPostBase):
    pass

class ForumPostResponse(ForumPostBase):
    id: int
    author_id: int
    is_pinned: bool
    is_locked: bool
    view_count: int
    like_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ForumReplyBase(BaseModel):
    content: str
    is_anonymous: bool = False

class ForumReplyCreate(ForumReplyBase):
    post_id: int
    parent_reply_id: Optional[int] = None

class ForumReplyResponse(ForumReplyBase):
    id: int
    author_id: int
    post_id: int
    parent_reply_id: Optional[int] = None
    like_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Screening Schemas
class ScreeningQuestion(BaseModel):
    question: str
    options: List[str]

class ScreeningResponse(BaseModel):
    question_id: int
    response: int

class ScreeningSubmission(BaseModel):
    screening_type: str
    responses: List[ScreeningResponse]

class ScreeningResult(BaseModel):
    id: int
    screening_type: str
    total_score: int
    severity_level: SeverityLevel
    recommendations: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Chat Schemas
class ChatMessage(BaseModel):
    message: str
    is_user: bool
    timestamp: datetime

class ChatSessionResponse(BaseModel):
    session_id: str
    messages: List[ChatMessage]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Analytics Schemas
class AnalyticsData(BaseModel):
    total_users: int
    active_sessions: int
    appointments_today: int
    forum_posts_today: int
    screening_completions: int
    high_risk_users: int

class DashboardStats(BaseModel):
    user_registrations: List[dict]
    appointment_trends: List[dict]
    popular_resources: List[dict]
    forum_activity: List[dict]
    screening_results: List[dict]
