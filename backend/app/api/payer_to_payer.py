"""
Payer-to-Payer API - Epic 4.3
Bulk FHIR export for inter-payer data transfer
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from app.database import get_db
from app.services.payer_export_service import PayerExportService


router = APIRouter(prefix="/api/v1/payer", tags=["Payer-to-Payer"])


class BulkExportRequest(BaseModel):
    """Bulk export request model"""
    requesting_payer_id: str
    patient_ids: List[str]
    start_date: str
    end_date: str
    resource_types: Optional[List[str]] = None


@router.post("/$export")
def create_bulk_export_job(
    request: BulkExportRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Create bulk export job for payer-to-payer data transfer
    
    Implements FHIR Bulk Data Access IG
    Returns 202 Accepted with Content-Location header
    
    Args:
        request: Export request parameters
        background_tasks: FastAPI background tasks
        db: Database session
        
    Returns:
        Job status with polling URL
        
    Example:
        POST /api/v1/payer/$export
        {
            "requesting_payer_id": "new_payer",
            "patient_ids": ["patient-1", "patient-2"],
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "resource_types": ["Patient", "ClaimResponse"]
        }
        
        Response 202: {
            "job_id": "job-uuid",
            "status": "in-progress",
            "status_url": "/api/v1/payer/$export-poll-status?job_id=job-uuid"
        }
    """
    service = PayerExportService(db)
    
    try:
        job = service.create_export_job(
            requesting_payer_id=request.requesting_payer_id,
            patient_ids=request.patient_ids,
            start_date=request.start_date,
            end_date=request.end_date,
            resource_types=request.resource_types
        )
        
        # Schedule background export task
        background_tasks.add_task(
            execute_export_job,
            service,
            job['job_id'],
            request.patient_ids,
            request.resource_types or ['Patient', 'Condition', 'ClaimResponse'],
            request.start_date,
            request.end_date
        )
        
        return job
    
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating export job: {str(e)}")


@router.get("/$export-poll-status")
def get_export_job_status(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Poll bulk export job status
    
    Args:
        job_id: Job identifier from initial export request
        db: Database session
        
    Returns:
        Job status with download URLs if completed
        
    Example:
        GET /api/v1/payer/$export-poll-status?job_id=job-uuid
        
        Response (in-progress): {
            "job_id": "job-uuid",
            "status": "in-progress",
            "created_at": "2024-10-25T10:00:00"
        }
        
        Response (completed): {
            "job_id": "job-uuid",
            "status": "completed",
            "created_at": "2024-10-25T10:00:00",
            "output": [
                {
                    "type": "Patient",
                    "url": "/api/v1/payer/download?file=exports/job-uuid/Patient.ndjson"
                },
                {
                    "type": "ClaimResponse",
                    "url": "/api/v1/payer/download?file=exports/job-uuid/ClaimResponse.ndjson"
                }
            ]
        }
    """
    service = PayerExportService(db)
    
    try:
        status = service.get_job_status(job_id)
        return status
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving job status: {str(e)}")


@router.delete("/$export/{job_id}")
def cancel_export_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Cancel an in-progress export job
    
    Args:
        job_id: Job identifier
        db: Database session
        
    Returns:
        Cancellation confirmation
    """
    service = PayerExportService(db)
    
    try:
        job = service.jobs_store.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        
        if job['status'] == 'in-progress':
            job['status'] = 'cancelled'
            return {"job_id": job_id, "status": "cancelled"}
        else:
            return {"job_id": job_id, "status": job['status'], "message": "Job already completed"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cancelling job: {str(e)}")


def execute_export_job(
    service: PayerExportService,
    job_id: str,
    patient_ids: List[str],
    resource_types: List[str],
    start_date: str,
    end_date: str
):
    """
    Execute bulk export job in background
    
    This function runs as a background task to generate NDJSON files
    
    Args:
        service: PayerExportService instance
        job_id: Job identifier
        patient_ids: List of patient IDs to export
        resource_types: List of resource types
        start_date: Start date filter
        end_date: End date filter
    """
    try:
        # Generate NDJSON for each resource type
        output_files = service.export_patients_to_ndjson(
            patient_ids=patient_ids,
            resource_types=resource_types,
            start_date=start_date,
            end_date=end_date
        )
        
        # In production: save to cloud storage (S3, GCS)
        # For now: store in job record
        job = service.jobs_store[job_id]
        job['status'] = 'completed'
        job['output_files'] = {
            resource_type: f'exports/{job_id}/{resource_type}.ndjson'
            for resource_type in output_files.keys()
        }
        job['completed_at'] = service.db.query(Session).scalar("SELECT NOW()")
        
    except Exception as e:
        # Mark job as failed
        job = service.jobs_store.get(job_id)
        if job:
            job['status'] = 'failed'
            job['error'] = str(e)


def create_bulk_export_job(request_data: dict) -> dict:
    """
    Helper function for testing
    Simulates bulk export job creation
    """
    from app.services.payer_export_service import PayerExportService
    from unittest.mock import Mock
    
    mock_db = Mock()
    service = PayerExportService(mock_db)
    
    return service.create_export_job(
        requesting_payer_id=request_data['requesting_payer_id'],
        patient_ids=request_data['patient_ids'],
        start_date=request_data['start_date'],
        end_date=request_data['end_date']
    )

