"""
Service for documentation analytics
Handles page view tracking with privacy protections
"""
import hashlib
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.docs_analytics import DocsPageView
from typing import Dict, List


def hash_ip(ip_address: str) -> str:
    """
    Hash IP address for privacy compliance
    Uses SHA-256 with salt to prevent reverse lookup
    """
    salt = "turtlercm_docs_analytics_salt_2025"
    return hashlib.sha256(f"{ip_address}{salt}".encode()).hexdigest()


def record_page_view(
    db: Session,
    page_path: str,
    ip_address: str,
    user_agent: str = None,
    referrer: str = None
) -> DocsPageView:
    """
    Record a page view in the database
    IP is hashed for privacy
    """
    ip_hash = hash_ip(ip_address)
    
    page_view = DocsPageView(
        page_path=page_path,
        ip_hash=ip_hash,
        user_agent=user_agent,
        referrer=referrer
    )
    
    db.add(page_view)
    db.commit()
    db.refresh(page_view)
    
    return page_view


def get_total_views(db: Session) -> int:
    """Get total number of page views across all pages"""
    return db.query(DocsPageView).count()


def get_page_views(db: Session, page_path: str) -> int:
    """Get view count for a specific page"""
    return db.query(DocsPageView).filter(DocsPageView.page_path == page_path).count()


def get_unique_visitors(db: Session, days: int = 30) -> int:
    """
    Get count of unique visitors (by hashed IP) in the last N days
    """
    since_date = datetime.utcnow() - timedelta(days=days)
    return db.query(func.count(func.distinct(DocsPageView.ip_hash)))\
        .filter(DocsPageView.timestamp >= since_date)\
        .scalar()


def get_popular_pages(db: Session, limit: int = 10) -> List[Dict]:
    """Get most popular pages by view count"""
    results = db.query(
        DocsPageView.page_path,
        func.count(DocsPageView.id).label('views')
    ).group_by(DocsPageView.page_path)\
     .order_by(desc('views'))\
     .limit(limit)\
     .all()
    
    return [{"page": page, "views": views} for page, views in results]


def get_views_today(db: Session) -> int:
    """Get view count for today"""
    today = datetime.utcnow().date()
    return db.query(DocsPageView).filter(
        func.date(DocsPageView.timestamp) == today
    ).count()


def get_analytics_summary(db: Session) -> Dict:
    """
    Get comprehensive analytics summary
    """
    return {
        "total_views": get_total_views(db),
        "views_today": get_views_today(db),
        "unique_visitors_30d": get_unique_visitors(db, days=30),
        "popular_pages": get_popular_pages(db, limit=5)
    }

