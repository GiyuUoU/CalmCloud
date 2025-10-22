from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum

class UserRole(enum.Enum):
    STUDENT = "student"
    COUNSELOR = "counselor"
    ADMIN = "admin"
    PEER_VOLUNTEER = "peer_volunteer"

class AppointmentStatus(enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class ResourceType(enum.Enum):
    ARTICLE = "article"
    VIDEO = "video"
    AUDIO = "audio"
    GUIDE = "guide"
    EXERCISE = "exercise"

class SeverityLevel(enum.Enum):
    MINIMAL = "minimal"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    college_name = Column(String)
    department = Column(String)
    year_of_study = Column(Integer)
    phone_number = Column(String)
    emergency_contact = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    appointments = relationship("Appointment", back_populates="student")
    counselor_appointments = relationship("Appointment", foreign_keys="Appointment.counselor_id", back_populates="counselor")
    forum_posts = relationship("ForumPost", back_populates="author")
    forum_replies = relationship("ForumReply", back_populates="author")
    screening_results = relationship("ScreeningResult", back_populates="user")
    chat_sessions = relationship("ChatSession", back_populates="user")

class Counselor(Base):
    __tablename__ = "counselors"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    specialization = Column(String)
    license_number = Column(String)
    experience_years = Column(Integer)
    bio = Column(Text)
    available_hours = Column(String)  # JSON string of available time slots
    is_available = Column(Boolean, default=True)
    rating = Column(Float, default=0.0)
    total_sessions = Column(Integer, default=0)
    
    user = relationship("User")

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    counselor_id = Column(Integer, ForeignKey("users.id"))
    appointment_date = Column(DateTime)
    duration_minutes = Column(Integer, default=60)
    status = Column(Enum(AppointmentStatus), default=AppointmentStatus.PENDING)
    notes = Column(Text)
    is_emergency = Column(Boolean, default=False)
    meeting_link = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    student = relationship("User", foreign_keys=[student_id], back_populates="appointments")
    counselor = relationship("User", foreign_keys=[counselor_id], back_populates="counselor_appointments")

class Resource(Base):
    __tablename__ = "resources"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    content = Column(Text)
    resource_type = Column(Enum(ResourceType))
    file_url = Column(String)
    thumbnail_url = Column(String)
    language = Column(String, default="en")
    tags = Column(String)  # JSON string of tags
    view_count = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    creator = relationship("User")

class ForumCategory(Base):
    __tablename__ = "forum_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    color = Column(String, default="#007bff")
    is_active = Column(Boolean, default=True)
    
    posts = relationship("ForumPost", back_populates="category")

class ForumPost(Base):
    __tablename__ = "forum_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("forum_categories.id"))
    is_anonymous = Column(Boolean, default=False)
    is_pinned = Column(Boolean, default=False)
    is_locked = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    author = relationship("User", back_populates="forum_posts")
    category = relationship("ForumCategory", back_populates="posts")
    replies = relationship("ForumReply", back_populates="post")

class ForumReply(Base):
    __tablename__ = "forum_replies"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"))
    post_id = Column(Integer, ForeignKey("forum_posts.id"))
    parent_reply_id = Column(Integer, ForeignKey("forum_replies.id"))
    is_anonymous = Column(Boolean, default=False)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    author = relationship("User", back_populates="forum_replies")
    post = relationship("ForumPost", back_populates="replies")
    parent_reply = relationship("ForumReply", remote_side=[id])

class ScreeningResult(Base):
    __tablename__ = "screening_results"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    screening_type = Column(String)  # PHQ-9, GAD-7, GHQ, etc.
    responses = Column(Text)  # JSON string of responses
    total_score = Column(Integer)
    severity_level = Column(Enum(SeverityLevel))
    recommendations = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="screening_results")

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(String, unique=True, index=True)
    messages = Column(Text)  # JSON string of messages
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="chat_sessions")

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float)
    meta_data = Column(Text)  # JSON string for additional data
    date_recorded = Column(DateTime(timezone=True), server_default=func.now())
