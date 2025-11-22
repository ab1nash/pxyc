"""
Database model for documentation analytics
Tracks page views with privacy-compliant hashing
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


class DocsPageView(Base):
    """Model for tracking documentation page views"""
    __tablename__ = "docs_page_views"

    id = Column(Integer, primary_key=True, index=True)
    page_path = Column(String, index=True)  # e.g., "/intro", "/getting-started"
    ip_hash = Column(String)  # Hashed IP for privacy (not personally identifiable)
    user_agent = Column(String, nullable=True)
    referrer = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def __repr__(self):
        return f"<DocsPageView(page={self.page_path}, time={self.timestamp})>"

