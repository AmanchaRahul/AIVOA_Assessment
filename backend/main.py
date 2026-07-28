"""
QMS Customer Complaint Module - FastAPI Backend
================================================
This is the main entry point for the FastAPI backend server.
It sets up CORS, includes all routes, and starts the application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

from app.routes import complaint_routes, chat_routes
from app.database import engine, Base

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(
    title="QMS Customer Complaint Module",
    description="API & FDF Quality Assurance Module - Customer Complaint Management with AI Copilot",
    version="1.0.0"
)

# Configure CORS to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(complaint_routes.router, prefix="/api", tags=["Complaints"])
app.include_router(chat_routes.router, prefix="/api", tags=["Chat"])


@app.get("/")
def root():
    """Health check endpoint"""
    return {"status": "running", "service": "QMS Complaint Module API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("BACKEND_HOST", "0.0.0.0"),
        port=int(os.getenv("BACKEND_PORT", 8000)),
        reload=True
    )
