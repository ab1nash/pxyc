"""
Tests for documentation analytics API
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.metadata_db import get_metadata_db
from backend.main import app


# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_docs_analytics.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)


def override_get_metadata_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_metadata_db] = override_get_metadata_db
client = TestClient(app)


def test_record_page_view():
    """Test recording a page view"""
    response = client.post(
        "/api/v1/docs/analytics/page-view",
        json={
            "page_path": "/intro",
            "referrer": "https://google.com"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "recorded" in data["message"].lower()


def test_get_analytics_stats():
    """Test retrieving analytics stats"""
    # First record a view
    client.post(
        "/api/v1/docs/analytics/page-view",
        json={"page_path": "/getting-started"}
    )
    
    # Then get stats
    response = client.get("/api/v1/docs/analytics/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_views" in data
    assert data["total_views"] >= 0


def test_rate_limiting():
    """Test that rate limiting works"""
    # Make first request (should succeed)
    response1 = client.post(
        "/api/v1/docs/analytics/page-view",
        json={"page_path": "/security"}
    )
    assert response1.status_code == 200
    
    # Make immediate second request (should be rate limited)
    response2 = client.post(
        "/api/v1/docs/analytics/page-view",
        json={"page_path": "/faq"}
    )
    assert response2.status_code == 429  # Too Many Requests


# Cleanup
import os
def teardown_module():
    """Clean up test database after tests"""
    if os.path.exists("./test_docs_analytics.db"):
        os.remove("./test_docs_analytics.db")

