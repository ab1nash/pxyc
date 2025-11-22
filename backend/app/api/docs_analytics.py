"""
Documentation Analytics API
Public endpoints for tracking page views (no authentication required)
"""
from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.orm import Session
from app.metadata_db import get_metadata_db
from app.services import docs_analytics_service
from datetime import datetime, timedelta
from collections import defaultdict


router = APIRouter()

# Rate limiting: Track requests per IP
request_timestamps = defaultdict(list)
RATE_LIMIT_WINDOW = timedelta(seconds=10)  # Max 1 request per 10 seconds per IP
MAX_REQUESTS = 1


class PageViewRequest(BaseModel):
    """Request model for recording page views"""
    page_path: str = Field(..., max_length=500)
    referrer: Optional[str] = Field(None, max_length=500)


class PageViewResponse(BaseModel):
    """Response model for page view recording"""
    success: bool
    message: str


class AnalyticsSummaryResponse(BaseModel):
    """Response model for analytics summary"""
    total_views: int
    views_today: int
    unique_visitors_30d: int


def check_rate_limit(ip_address: str) -> bool:
    """
    Check if IP has exceeded rate limit
    Prevents spam/scraping
    """
    now = datetime.utcnow()
    
    # Clean old timestamps
    request_timestamps[ip_address] = [
        ts for ts in request_timestamps[ip_address]
        if now - ts < RATE_LIMIT_WINDOW
    ]
    
    # Check limit
    if len(request_timestamps[ip_address]) >= MAX_REQUESTS:
        return False
    
    # Record this request
    request_timestamps[ip_address].append(now)
    return True


@router.post("/api/v1/docs/analytics/page-view", response_model=PageViewResponse)
async def record_page_view(
    request_data: PageViewRequest,
    request: Request,
    db: Session = Depends(get_metadata_db)
):
    """
    Record a documentation page view
    - No authentication required (public docs)
    - Rate limited by IP to prevent spam
    - IP addresses are hashed for privacy
    """
    # Get client IP
    client_ip = request.client.host
    
    # Check rate limit
    if not check_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please wait before making another request."
        )
    
    # Get user agent and referrer
    user_agent = request.headers.get("User-Agent")
    
    try:
        # Record the page view
        docs_analytics_service.record_page_view(
            db=db,
            page_path=request_data.page_path,
            ip_address=client_ip,
            user_agent=user_agent,
            referrer=request_data.referrer
        )
        
        return PageViewResponse(
            success=True,
            message="Page view recorded"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to record page view: {str(e)}"
        )


@router.get("/api/v1/docs/analytics/stats", response_model=AnalyticsSummaryResponse)
async def get_analytics_stats(
    db: Session = Depends(get_metadata_db)
):
    """
    Get documentation analytics statistics
    - No authentication required (public stats)
    - Returns aggregate data only (no individual tracking data)
    """
    try:
        summary = docs_analytics_service.get_analytics_summary(db)
        
        return AnalyticsSummaryResponse(
            total_views=summary["total_views"],
            views_today=summary["views_today"],
            unique_visitors_30d=summary["unique_visitors_30d"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch analytics: {str(e)}"
        )

