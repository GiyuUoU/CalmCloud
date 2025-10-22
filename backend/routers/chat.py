from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import User, ChatSession
from schemas import ChatSessionResponse
from auth import get_current_active_user
import json
import uuid
from datetime import datetime

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.post("/start-session")
async def start_chat_session(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Create new chat session
    session_id = str(uuid.uuid4())
    
    db_session = ChatSession(
        user_id=current_user.id,
        session_id=session_id,
        messages=json.dumps([{
            "message": "Hello! I'm here to provide mental health support and guidance. How are you feeling today?",
            "is_user": False,
            "timestamp": datetime.now().isoformat()
        }]),
        is_active=True
    )
    
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    
    return {"session_id": session_id, "message": "Chat session started successfully"}

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(ChatSession.created_at.desc()).all()
    
    # Parse messages from JSON
    for session in sessions:
        if session.messages:
            session.messages = json.loads(session.messages)
        else:
            session.messages = []
    
    return sessions

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Parse messages from JSON
    if session.messages:
        session.messages = json.loads(session.messages)
    else:
        session.messages = []
    
    return session

@router.post("/sessions/{session_id}/message")
async def send_message(
    session_id: str,
    message: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Parse existing messages
    messages = json.loads(session.messages) if session.messages else []
    
    # Add user message
    user_message = {
        "message": message,
        "is_user": True,
        "timestamp": datetime.now().isoformat()
    }
    messages.append(user_message)
    
    # Generate AI response (placeholder - you'll integrate your AI here)
    ai_response = generate_ai_response(message)
    ai_message = {
        "message": ai_response,
        "is_user": False,
        "timestamp": datetime.now().isoformat()
    }
    messages.append(ai_message)
    
    # Update session
    session.messages = json.dumps(messages)
    db.commit()
    
    return {"user_message": user_message, "ai_response": ai_message}

def generate_ai_response(user_message: str) -> str:
    """
    Placeholder function for AI response generation.
    Replace this with your actual AI integration.
    """
    # Simple keyword-based responses for demonstration
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['anxious', 'anxiety', 'worried', 'nervous']):
        return """I understand you're feeling anxious. Here are some immediate techniques that might help:

1. **Deep Breathing**: Try the 4-7-8 technique - breathe in for 4, hold for 7, exhale for 8
2. **Grounding**: Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste
3. **Progressive Muscle Relaxation**: Tense and release each muscle group

Would you like me to guide you through any of these techniques? Also, if your anxiety is severe or persistent, I recommend speaking with one of our counselors."""

    elif any(word in message_lower for word in ['sad', 'depressed', 'down', 'hopeless']):
        return """I'm sorry you're feeling this way. Your feelings are valid, and it's important that you reached out.

Some things that might help:
1. **Connect with others**: Reach out to friends, family, or our peer support forum
2. **Small activities**: Try doing one small thing you usually enjoy
3. **Movement**: Even a short walk can help improve mood
4. **Self-compassion**: Be kind to yourself - you're going through a difficult time

If these feelings persist or worsen, please consider booking an appointment with one of our counselors. You don't have to go through this alone."""

    elif any(word in message_lower for word in ['stress', 'stressed', 'overwhelmed', 'pressure']):
        return """Stress can feel overwhelming, but there are ways to manage it:

**Immediate relief:**
- Take 5 deep breaths
- Step away from the stressor if possible
- Do a quick body scan to release tension

**Longer-term strategies:**
- Break large tasks into smaller, manageable steps
- Practice saying "no" to additional commitments
- Schedule regular breaks and self-care time

**Academic stress specifically:**
- Use time management techniques like the Pomodoro method
- Seek help from professors or tutors when needed
- Remember that grades don't define your worth

Would you like specific guidance on any of these strategies?"""

    elif any(word in message_lower for word in ['sleep', 'insomnia', 'tired', 'exhausted']):
        return """Sleep issues can significantly impact mental health. Here are some evidence-based tips:

**Sleep Hygiene:**
- Keep a consistent sleep schedule
- Create a relaxing bedtime routine
- Avoid screens 1 hour before bed
- Keep your bedroom cool and dark

**If your mind is racing:**
- Try journaling before bed to "dump" your thoughts
- Practice progressive muscle relaxation
- Use guided sleep meditations

**Avoid:**
- Caffeine after 2 PM
- Large meals close to bedtime
- Using your bed for activities other than sleep

If sleep problems persist for more than 2 weeks, consider speaking with a healthcare provider."""

    elif any(word in message_lower for word in ['lonely', 'alone', 'isolated', 'friends']):
        return """Feeling lonely is more common than you might think, especially among college students.

**Ways to connect:**
- Join our peer support forum to connect with others who understand
- Participate in campus clubs or activities aligned with your interests
- Volunteer for causes you care about
- Reach out to old friends or family members

**Building meaningful connections:**
- Be genuine and authentic in your interactions
- Practice active listening
- Be patient - deep friendships take time to develop

**Remember:**
- Quality over quantity in relationships
- It's okay to feel lonely sometimes
- You're worthy of friendship and connection

Our peer support forum is a great place to start connecting with others who share similar experiences."""

    elif any(word in message_lower for word in ['help', 'support', 'counselor', 'therapy']):
        return """I'm glad you're seeking help - that takes courage and is an important step.

**Available support options:**
1. **Counselor appointments**: Book a session with our licensed mental health professionals
2. **Peer support forum**: Connect with others who understand your experiences
3. **Crisis support**: Available 24/7 for urgent situations
4. **Self-help resources**: Guided exercises, articles, and tools

**How to get started:**
- For non-urgent support: Browse our resources or book a counselor appointment
- For peer connection: Join our forum discussions
- For crisis situations: Contact our emergency helpline immediately

Would you like me to help you find specific resources or guide you to book an appointment?"""

    else:
        return """Thank you for sharing with me. I'm here to listen and provide support.

I can help with:
- Anxiety and stress management
- Depression and mood support
- Sleep and wellness tips
- Academic pressure
- Relationship concerns
- General mental health guidance

Feel free to tell me more about what's on your mind, or let me know if you'd like information about any specific topic. 

If you need immediate professional support, I can also help you connect with our counselors or crisis resources."""

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Process the message and send response
            # This is where you'd integrate with your AI system
            response = f"AI Response to: {data}"
            await manager.send_personal_message(response, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
