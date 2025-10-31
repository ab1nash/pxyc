"""
Feedback API Endpoints
Handles user feedback submission with rate limiting
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Dict
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from collections import defaultdict

from app.core.auth_core.auth_middleware import get_current_auth_context, AuthContext

router = APIRouter()

# In-memory rate limiting store
# Format: {user_id: [timestamp1, timestamp2, ...]}
feedback_rate_limit: Dict[str, list] = defaultdict(list)

# Rate limit configuration
MAX_FEEDBACK_PER_HOUR = 3
RATE_LIMIT_WINDOW = timedelta(hours=1)


class FeedbackRequest(BaseModel):
    message: str = Field(..., min_length=10, max_length=5000)
    category: str = Field(default="general")


class FeedbackResponse(BaseModel):
    success: bool
    message: str


def check_rate_limit(user_id: str) -> bool:
    """
    Check if user has exceeded rate limit
    Returns True if user can send feedback, False otherwise
    """
    now = datetime.utcnow()
    cutoff_time = now - RATE_LIMIT_WINDOW
    
    # Clean up old timestamps
    feedback_rate_limit[user_id] = [
        ts for ts in feedback_rate_limit[user_id]
        if ts > cutoff_time
    ]
    
    # Check if under limit
    return len(feedback_rate_limit[user_id]) < MAX_FEEDBACK_PER_HOUR


def record_feedback(user_id: str):
    """Record a feedback submission timestamp"""
    feedback_rate_limit[user_id].append(datetime.utcnow())


def send_feedback_email(
    user_email: str,
    user_name: str,
    clinic_id: str,
    feedback_message: str,
    category: str,
):
    """
    Send feedback email using SMTP
    """
    # Get email configuration from environment
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    feedback_recipient = os.getenv("FEEDBACK_EMAIL")
    
    if not all([smtp_user, smtp_password, feedback_recipient]):
        raise ValueError(
            "Email configuration missing. Please set SMTP_USER, SMTP_PASSWORD, and FEEDBACK_EMAIL environment variables."
        )
    
    # Create email
    msg = MIMEMultipart()
    msg["From"] = smtp_user
    msg["To"] = feedback_recipient
    msg["Subject"] = f"[Pxyc Feedback] {category.title()} - {clinic_id}"
    
    # Email body
    body = f"""
New feedback received from Pxyc platform:

User: {user_name} ({user_email})
Clinic: {clinic_id}
Category: {category}
Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}

Message:
{feedback_message}

---
This is an automated message from Pxyc feedback system.
    """
    
    msg.attach(MIMEText(body, "plain"))
    
    # Send email
    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
    except Exception as e:
        raise Exception(f"Failed to send email: {str(e)}")


@router.post("/api/v1/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    request: FeedbackRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
):
    """
    Submit user feedback
    Rate limited to 3 submissions per hour per user
    """
    user_id = str(auth_context.user_id)
    
    # Check rate limit
    if not check_rate_limit(user_id):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. You can only submit 3 feedbacks per hour. Please try again later."
        )
    
    try:
        # Send feedback email
        send_feedback_email(
            user_email=auth_context.user_email or "unknown@example.com",
            user_name=auth_context.user_full_name or auth_context.username,
            clinic_id=auth_context.clinic_id,
            feedback_message=request.message,
            category=request.category,
        )
        
        # Record the submission
        record_feedback(user_id)
        
        return FeedbackResponse(
            success=True,
            message="Thank you for your feedback! We'll review it shortly."
        )
        
    except ValueError as e:
        # Email configuration error
        raise HTTPException(
            status_code=503,
            detail="Feedback system is not configured. Please contact support."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )


@router.get("/api/v1/feedback/rate-limit")
async def check_feedback_rate_limit(
    auth_context: AuthContext = Depends(get_current_auth_context),
):
    """
    Check remaining feedback submissions for current user
    """
    user_id = str(auth_context.user_id)
    
    # Clean up old timestamps
    now = datetime.utcnow()
    cutoff_time = now - RATE_LIMIT_WINDOW
    feedback_rate_limit[user_id] = [
        ts for ts in feedback_rate_limit[user_id]
        if ts > cutoff_time
    ]
    
    used = len(feedback_rate_limit[user_id])
    remaining = MAX_FEEDBACK_PER_HOUR - used
    
    return {
        "remaining": remaining,
        "max_per_hour": MAX_FEEDBACK_PER_HOUR,
        "used": used,
    }

