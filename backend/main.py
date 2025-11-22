"""
Pxyc - Behavioral Health RCM Platform
Main FastAPI application
"""
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import uvicorn
import os
import signal
import sys
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import traceback

# Load environment variables
load_dotenv()

# Global variable to track server instance
server_instance = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events"""
    # Startup
    print("🚀 Starting Pxyc - Behavioral Health RCM Platform")
    print("📊 Initializing database connections...")

    # Initialize metadata database (user registry)
    try:
        from app.metadata_db import init_metadata_db

        if init_metadata_db():
            print("✅ Metadata database initialized")
        else:
            print("⚠️  Metadata database initialization failed")
    except Exception as e:
        print(f"⚠️  Error initializing metadata database: {e}")

    # Add any startup logic here
    # e.g., database connection initialization, cache setup, etc.

    yield

    # Shutdown
    print("🛑 Shutting down Pxyc - Behavioral Health RCM Platform")
    print("🧹 Cleaning up resources...")

    # Add any cleanup logic here
    # e.g., close database connections, cleanup cache, etc.

    print("✅ Shutdown complete")


# Create FastAPI app with lifespan manager
app = FastAPI(
    title="Pxyc - Behavioral Health RCM",
    description="Revenue Cycle Management platform for behavioral health providers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
# Get allowed origins from environment variables. Default to a reasonable set for development.
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001,http://34.107.248.248,https://34.107.248.248,https://turtlercm.org,https://www.turtlercm.org",
)
allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",")]

if "*" in allowed_origins:
    allow_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler to catch unhandled exceptions and return a
    standardized JSON response.
    """
    # Get the last 10 lines of the traceback
    traceback_lines = traceback.format_exception(type(exc), exc, exc.__traceback__)

    # Get the last 10 lines for the response
    traceback_snippet = "".join(traceback_lines[-5:])

    # Log the full traceback
    print("".join(traceback_lines))

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc),
            "traceback": traceback_snippet,
        },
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
from app.api import (
    patients,
    sessions,
    claims,
    users,
    medical_codes,
    scheduler,
    clinical_documentation,
    documentation_engine,
    enums,
    auth,
    analytics,
    prior_authorization,
    crd,
    dtr,
    ai_services,
    feedback,
    docs_analytics,
)

# Authentication routes (must come first for proper token handling)
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])

# Resource routes
app.include_router(patients.router, prefix="/api/v1/patients", tags=["patients"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(claims.router, prefix="/api/v1/claims", tags=["claims"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(medical_codes.router, prefix="/api/v1/medical-codes", tags=["medical-codes"])
app.include_router(scheduler.router, prefix="/api/v1/scheduler", tags=["scheduler"])
app.include_router(enums.router, prefix="/api/v1/enums", tags=["enums"])
app.include_router(
    clinical_documentation.router,
    prefix="/api/v1/clinical-documentation",
    tags=["clinical-documentation"],
)
app.include_router(documentation_engine.router)  # Prefix already defined in router
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(
    prior_authorization.router,
    prefix="/api/v1/prior-authorization",
    tags=["prior-authorization"],
)
app.include_router(
    crd.router,
    prefix="/api/v1/crd",
    tags=["coverage-requirements-discovery"],
)
app.include_router(
    dtr.router,
    prefix="/api/v1/dtr",
    tags=["documentation-templates-rules"],
)
app.include_router(ai_services.router)  # Prefix already defined in router
app.include_router(feedback.router, tags=["feedback"])
app.include_router(
    docs_analytics.router, tags=["docs-analytics"]
)  # Public endpoints, no auth required


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    print(f"\n🛑 Received signal {signum}. Shutting down gracefully...")
    if server_instance:
        server_instance.should_exit = True
    sys.exit(0)


def main():
    """Main function to run the application"""
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Get configuration from environment variables
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8001"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info")

    print(f"🌐 Starting server on {host}:{port}")
    print(f"🔄 Reload mode: {reload}")
    print(f"📝 Log level: {log_level}")

    # Run the server
    global server_instance
    server_instance = uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level,
        access_log=True,
    )


if __name__ == "__main__":
    main()
