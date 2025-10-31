"""
Vertex AI Configuration
Centralized configuration for Google Cloud Vertex AI services
"""
import os
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class VertexAIConfig:
    """Configuration for Vertex AI services"""
    
    project_id: str
    region: str
    location: str
    training_data_bucket: str
    
    # Model endpoints (will be populated after deployment)
    session_coding_endpoint: Optional[str] = None
    denial_prediction_endpoint: Optional[str] = None
    
    # Vertex AI Search
    search_datastore_id: Optional[str] = None
    
    # Service account
    credentials_path: Optional[str] = None
    
    @classmethod
    def from_env(cls) -> "VertexAIConfig":
        """Create configuration from environment variables"""
        return cls(
            project_id=os.getenv("GCP_PROJECT_ID", ""),
            region=os.getenv("GCP_REGION", "us-central1"),
            location=os.getenv("VERTEX_AI_LOCATION", "us-central1"),
            training_data_bucket=os.getenv("TRAINING_DATA_BUCKET", "pxyc-training-data-lake"),
            session_coding_endpoint=os.getenv("SESSION_CODING_ENDPOINT"),
            denial_prediction_endpoint=os.getenv("DENIAL_PREDICTION_ENDPOINT"),
            search_datastore_id=os.getenv("VERTEX_SEARCH_DATASTORE_ID"),
            credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        )
    
    def validate(self) -> bool:
        """Validate required configuration"""
        if not self.project_id:
            raise ValueError("GCP_PROJECT_ID is required")
        if not self.region:
            raise ValueError("GCP_REGION is required")
        return True


# Global config instance
_config: Optional[VertexAIConfig] = None


def get_vertex_config() -> VertexAIConfig:
    """Get global Vertex AI configuration instance"""
    global _config
    if _config is None:
        _config = VertexAIConfig.from_env()
        _config.validate()
    return _config


def reset_config():
    """Reset config (for testing)"""
    global _config
    _config = None

