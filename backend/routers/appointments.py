from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from database import get_db
from models import User, Appointment, Counselor, AppointmentStatus
from schemas import AppointmentCreate, AppointmentResponse
from auth import get_current_active_user

router = APIRouter()

@router.post("/book", response_model=AppointmentResponse)
async def book_appointment(
    appointment: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if counselor exists and is available
    counselor = db.query(User).filter(User.id == appointment.counselor_id, User.role == "counselor").first()
    if not counselor:
        raise HTTPException(status_code=404, detail="Counselor not found")
    
    # Check for scheduling conflicts
    existing_appointment = db.query(Appointment).filter(
        Appointment.counselor_id == appointment.counselor_id,
        Appointment.appointment_date == appointment.appointment_date,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).first()
    
    if existing_appointment:
        raise HTTPException(status_code=400, detail="Time slot not available")
    
    # Create appointment
    db_appointment = Appointment(
        student_id=current_user.id,
        counselor_id=appointment.counselor_id,
        appointment_date=appointment.appointment_date,
        duration_minutes=appointment.duration_minutes,
        notes=appointment.notes,
        is_emergency=appointment.is_emergency
    )
    
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    
    return db_appointment

@router.get("/my-appointments", response_model=List[AppointmentResponse])
async def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointments = db.query(Appointment).filter(Appointment.student_id == current_user.id).all()
    return appointments

@router.get("/counselor-appointments", response_model=List[AppointmentResponse])
async def get_counselor_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role != "counselor":
        raise HTTPException(status_code=403, detail="Access denied")
    
    appointments = db.query(Appointment).filter(Appointment.counselor_id == current_user.id).all()
    return appointments

@router.put("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: int,
    status: AppointmentStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check permissions
    if current_user.role == "counselor" and appointment.counselor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    elif current_user.role == "student" and appointment.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    appointment.status = status
    db.commit()
    
    return {"message": "Appointment status updated successfully"}

@router.get("/available-slots/{counselor_id}")
async def get_available_slots(
    counselor_id: int,
    date: str,  # Format: YYYY-MM-DD
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Get counselor's booked appointments for the day
    booked_appointments = db.query(Appointment).filter(
        Appointment.counselor_id == counselor_id,
        Appointment.appointment_date >= target_date,
        Appointment.appointment_date < target_date + timedelta(days=1),
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).all()
    
    # Generate available time slots (9 AM to 5 PM, 1-hour slots)
    available_slots = []
    start_hour = 9
    end_hour = 17
    
    for hour in range(start_hour, end_hour):
        slot_time = datetime.combine(target_date, datetime.min.time().replace(hour=hour))
        
        # Check if slot is available
        is_available = True
        for appointment in booked_appointments:
            if appointment.appointment_date.hour == hour:
                is_available = False
                break
        
        if is_available:
            available_slots.append({
                "time": slot_time.strftime("%H:%M"),
                "datetime": slot_time.isoformat()
            })
    
    return {"available_slots": available_slots}

@router.get("/counselors", response_model=List[dict])
async def get_available_counselors(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    counselors = db.query(User, Counselor).join(Counselor, User.id == Counselor.user_id).filter(
        User.role == "counselor",
        User.is_active == True
    ).all()
    
    result = []
    for user, counselor in counselors:
        result.append({
            "id": user.id,
            "name": user.full_name,
            "specialization": counselor.specialization,
            "experience_years": counselor.experience_years,
            "bio": counselor.bio,
            "rating": counselor.rating,
            "is_available": counselor.is_available
        })
    
    return result
