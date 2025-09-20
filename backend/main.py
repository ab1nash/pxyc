"""
Pxyc - Behavioral Health RCM Platform
Main FastAPI application
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Pxyc - Behavioral Health RCM",
    description="Revenue Cycle Management platform for behavioral health providers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "pxyc-backend"}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Pxyc - Behavioral Health RCM Platform",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Database initialization endpoint
@app.post("/init-db")
async def init_database():
    """Initialize database with tables and sample data"""
    try:
        from app.database import create_tables
        from init_db import populate_initial_data, create_sample_data
        
        # Create tables
        create_tables()
        
        # Populate initial data
        populate_initial_data()
        
        # Create sample data
        create_sample_data()
        
        return {"message": "Database initialized successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database initialization failed: {str(e)}")

# Include API routes
from app.api import patients, sessions, claims, users, medical_codes

app.include_router(patients.router, prefix="/api/v1/patients", tags=["patients"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(claims.router, prefix="/api/v1/claims", tags=["claims"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(medical_codes.router, prefix="/api/v1/medical-codes", tags=["medical-codes"])

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
