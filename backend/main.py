from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import uvicorn

from database import engine, get_db
from models import Base
from routers import auth, users, appointments, resources, forum, admin, screening, chat

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CalmCloud - Digital Psychological Intervention System",
    description="A comprehensive mental health platform for college students",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="../"), name="static")

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(appointments.router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(resources.router, prefix="/api/resources", tags=["Resources"])
app.include_router(forum.router, prefix="/api/forum", tags=["Forum"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(screening.router, prefix="/api/screening", tags=["Screening"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("../index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "CalmCloud API is running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
