"""
Vertex AI Test API
Endpoints for testing Vertex AI configuration and connectivity
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any
from app.services.ai.vertex_test_service import VertexAITestService
from app.core.auth_core.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/vertex-test", tags=["vertex-ai-test"])


@router.get("/connection")
async def test_vertex_connection(
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Test Vertex AI connection
    Requires authentication
    """
    service = VertexAITestService()
    return service.test_connection()


@router.get("/storage")
async def test_storage_access(
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Test GCS bucket access for training data
    Requires authentication
    """
    service = VertexAITestService()
    return service.test_storage_access()


@router.get("/config")
async def get_vertex_config(
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get Vertex AI configuration status
    Requires authentication
    """
    service = VertexAITestService()
    return service.get_configuration_status()


@router.get("/health")
async def vertex_health_check(
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Complete health check for Vertex AI setup
    Tests connection, storage, and configuration
    """
    service = VertexAITestService()
    
    connection_result = service.test_connection()
    storage_result = service.test_storage_access()
    config = service.get_configuration_status()
    
    all_checks_passed = (
        connection_result.get("success", False) and
        storage_result.get("success", False) and
        storage_result.get("bucket_exists", False)
    )
    
    return {
        "healthy": all_checks_passed,
        "connection": connection_result,
        "storage": storage_result,
        "configuration": config
    }
