from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from database import get_db
from models import User, ScreeningResult, SeverityLevel
from schemas import ScreeningSubmission, ScreeningResult as ScreeningResultSchema
from auth import get_current_active_user
import json

router = APIRouter()

# PHQ-9 Depression Screening Questions
PHQ9_QUESTIONS = [
    {
        "id": 1,
        "question": "Little interest or pleasure in doing things",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 2,
        "question": "Feeling down, depressed, or hopeless",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 3,
        "question": "Trouble falling or staying asleep, or sleeping too much",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 4,
        "question": "Feeling tired or having little energy",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 5,
        "question": "Poor appetite or overeating",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 6,
        "question": "Feeling bad about yourself or that you are a failure or have let yourself or your family down",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 7,
        "question": "Trouble concentrating on things, such as reading the newspaper or watching television",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 8,
        "question": "Moving or speaking so slowly that other people could have noticed, or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 9,
        "question": "Thoughts that you would be better off dead, or of hurting yourself in some way",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    }
]

# GAD-7 Anxiety Screening Questions
GAD7_QUESTIONS = [
    {
        "id": 1,
        "question": "Feeling nervous, anxious, or on edge",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 2,
        "question": "Not being able to stop or control worrying",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 3,
        "question": "Worrying too much about different things",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 4,
        "question": "Trouble relaxing",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 5,
        "question": "Being so restless that it is hard to sit still",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 6,
        "question": "Becoming easily annoyed or irritable",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    },
    {
        "id": 7,
        "question": "Feeling afraid, as if something awful might happen",
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"]
    }
]

def calculate_phq9_score(responses: List[Dict]) -> tuple:
    total_score = sum(response["response"] for response in responses)
    
    if total_score <= 4:
        severity = SeverityLevel.MINIMAL
        recommendations = "Your responses suggest minimal depression symptoms. Continue with healthy lifestyle practices and self-care."
    elif total_score <= 9:
        severity = SeverityLevel.MILD
        recommendations = "Your responses suggest mild depression symptoms. Consider speaking with a counselor and practicing stress management techniques."
    elif total_score <= 14:
        severity = SeverityLevel.MODERATE
        recommendations = "Your responses suggest moderate depression symptoms. We recommend scheduling an appointment with a mental health professional."
    else:
        severity = SeverityLevel.SEVERE
        recommendations = "Your responses suggest severe depression symptoms. Please seek immediate professional help. Contact our emergency support or visit a mental health professional."
    
    return total_score, severity, recommendations

def calculate_gad7_score(responses: List[Dict]) -> tuple:
    total_score = sum(response["response"] for response in responses)
    
    if total_score <= 4:
        severity = SeverityLevel.MINIMAL
        recommendations = "Your responses suggest minimal anxiety symptoms. Continue with healthy lifestyle practices and relaxation techniques."
    elif total_score <= 9:
        severity = SeverityLevel.MILD
        recommendations = "Your responses suggest mild anxiety symptoms. Consider practicing relaxation techniques and speaking with a counselor if symptoms persist."
    elif total_score <= 14:
        severity = SeverityLevel.MODERATE
        recommendations = "Your responses suggest moderate anxiety symptoms. We recommend scheduling an appointment with a mental health professional and learning anxiety management techniques."
    else:
        severity = SeverityLevel.SEVERE
        recommendations = "Your responses suggest severe anxiety symptoms. Please seek immediate professional help. Contact our emergency support or visit a mental health professional."
    
    return total_score, severity, recommendations

@router.get("/phq9/questions")
async def get_phq9_questions():
    return {
        "title": "PHQ-9 Depression Screening",
        "description": "Over the last 2 weeks, how often have you been bothered by any of the following problems?",
        "questions": PHQ9_QUESTIONS
    }

@router.get("/gad7/questions")
async def get_gad7_questions():
    return {
        "title": "GAD-7 Anxiety Screening",
        "description": "Over the last 2 weeks, how often have you been bothered by any of the following problems?",
        "questions": GAD7_QUESTIONS
    }

@router.post("/submit", response_model=ScreeningResultSchema)
async def submit_screening(
    submission: ScreeningSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if submission.screening_type == "PHQ-9":
        total_score, severity, recommendations = calculate_phq9_score(submission.responses)
    elif submission.screening_type == "GAD-7":
        total_score, severity, recommendations = calculate_gad7_score(submission.responses)
    else:
        raise HTTPException(status_code=400, detail="Invalid screening type")
    
    # Save screening result
    db_result = ScreeningResult(
        user_id=current_user.id,
        screening_type=submission.screening_type,
        responses=json.dumps([r.dict() for r in submission.responses]),
        total_score=total_score,
        severity_level=severity,
        recommendations=recommendations
    )
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return db_result

@router.get("/my-results", response_model=List[ScreeningResultSchema])
async def get_my_screening_results(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    results = db.query(ScreeningResult).filter(
        ScreeningResult.user_id == current_user.id
    ).order_by(ScreeningResult.created_at.desc()).all()
    
    return results

@router.get("/results/{result_id}", response_model=ScreeningResultSchema)
async def get_screening_result(
    result_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = db.query(ScreeningResult).filter(
        ScreeningResult.id == result_id,
        ScreeningResult.user_id == current_user.id
    ).first()
    
    if not result:
        raise HTTPException(status_code=404, detail="Screening result not found")
    
    return result

@router.get("/wellness-check")
async def wellness_check_questions():
    return {
        "title": "Daily Wellness Check",
        "description": "How are you feeling today?",
        "questions": [
            {
                "id": 1,
                "question": "How would you rate your overall mood today?",
                "type": "scale",
                "scale": {"min": 1, "max": 10, "labels": {"1": "Very Low", "10": "Excellent"}}
            },
            {
                "id": 2,
                "question": "How well did you sleep last night?",
                "type": "scale",
                "scale": {"min": 1, "max": 10, "labels": {"1": "Very Poor", "10": "Excellent"}}
            },
            {
                "id": 3,
                "question": "How stressed do you feel right now?",
                "type": "scale",
                "scale": {"min": 1, "max": 10, "labels": {"1": "Not at all", "10": "Extremely"}}
            },
            {
                "id": 4,
                "question": "Have you engaged in any self-care activities today?",
                "type": "multiple_choice",
                "options": ["Exercise", "Meditation", "Reading", "Social time", "Creative activities", "None"]
            }
        ]
    }
