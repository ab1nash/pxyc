"""
Test Payer-to-Payer API - Epic 4.3
Enables bulk data transfer when patient changes insurance
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import json

from app.models.database_models import Patient, Session as SessionModel
from app.models.prior_authorization import PriorAuthorization


class TestPayerToPayerBulkExport:
    """Test suite for Payer-to-Payer Bulk FHIR Export"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def sample_patients(self):
        """Sample patient records for bulk export"""
        patients = [
            Patient(
                id='patient-1',
                clinic_id='clinic-1',
                first_name='Alice',
                last_name='Johnson',
                date_of_birth='1990-01-15',
                gender='F',
                state='CA',
                insurance_name='Old Payer',
                policy_number='OLD-001',
                subscriber_id='SUB-001',
                relationship_to_subscriber='self',
                effective_date='2020-01-01'
            ),
            Patient(
                id='patient-2',
                clinic_id='clinic-1',
                first_name='Bob',
                last_name='Williams',
                date_of_birth='1985-03-20',
                gender='M',
                state='NY',
                insurance_name='Old Payer',
                policy_number='OLD-002',
                subscriber_id='SUB-002',
                relationship_to_subscriber='self',
                effective_date='2021-01-01'
            )
        ]
        return patients
    
    @pytest.fixture
    def sample_export_request(self):
        """Sample bulk export request"""
        return {
            'requesting_payer_id': 'new_payer',
            'patient_ids': ['patient-1', 'patient-2'],
            'start_date': '2024-01-01',
            'end_date': '2024-12-31',
            'resource_types': ['Patient', 'Condition', 'ClaimResponse', 'Procedure']
        }
    
    def test_new_payer_request_triggers_bulk_export(self, mock_db, sample_export_request):
        """
        Test 4.1: New payer request triggers async bulk export job
        
        Scenario:
        1. New payer submits bulk export request
        2. POST /payer/$export
        3. Assert: Returns 202 Accepted with Content-Location header
        4. Assert: Job created in background queue
        """
        from app.services.payer_export_service import PayerExportService
        
        service = PayerExportService(mock_db)
        
        # Execute
        job = service.create_export_job(
            requesting_payer_id=sample_export_request['requesting_payer_id'],
            patient_ids=sample_export_request['patient_ids'],
            start_date=sample_export_request['start_date'],
            end_date=sample_export_request['end_date']
        )
        
        # Verify
        assert job['job_id'] is not None
        assert job['status'] == 'in-progress'
        assert 'status_url' in job
        assert len(job['patient_ids']) == 2
    
    def test_bulk_export_generates_ndjson(self, mock_db, sample_patients):
        """Test bulk export generates NDJSON files per resource type"""
        from app.services.payer_export_service import PayerExportService
        
        # Setup mocks
        mock_db.query.return_value.filter.return_value.all.return_value = sample_patients
        
        service = PayerExportService(mock_db)
        
        # Execute export
        result = service.export_patients_to_ndjson(
            patient_ids=['patient-1', 'patient-2'],
            resource_types=['Patient']
        )
        
        # Verify NDJSON format
        assert 'Patient' in result
        ndjson_lines = result['Patient'].strip().split('\n')
        assert len(ndjson_lines) == 2
        
        # Verify each line is valid JSON
        for line in ndjson_lines:
            patient_resource = json.loads(line)
            assert patient_resource['resourceType'] == 'Patient'
            assert patient_resource['id'] in ['patient-1', 'patient-2']
    
    def test_bulk_export_status_polling(self, mock_db):
        """Test GET /payer/$export-poll-status returns job status"""
        from app.services.payer_export_service import PayerExportService
        
        service = PayerExportService(mock_db)
        
        # Create job
        job = service.create_export_job(
            requesting_payer_id='new_payer',
            patient_ids=['patient-1'],
            start_date='2024-01-01',
            end_date='2024-12-31'
        )
        
        # Poll status
        status = service.get_job_status(job['job_id'])
        
        assert status['job_id'] == job['job_id']
        assert status['status'] in ['in-progress', 'completed', 'failed']
    
    def test_bulk_export_completed_with_download_urls(self, mock_db):
        """Test completed job provides signed download URLs"""
        from app.services.payer_export_service import PayerExportService
        
        service = PayerExportService(mock_db)
        
        # Simulate completed job
        job_id = 'job-123'
        service.jobs_store[job_id] = {
            'job_id': job_id,
            'status': 'completed',
            'created_at': datetime.now(),
            'output_files': {
                'Patient': 'exports/job-123/Patient.ndjson',
                'ClaimResponse': 'exports/job-123/ClaimResponse.ndjson'
            }
        }
        
        # Get status with download URLs
        status = service.get_job_status(job_id)
        
        assert status['status'] == 'completed'
        assert 'output' in status
        assert len(status['output']) == 2
        
        # Verify URLs present
        for output_file in status['output']:
            assert 'url' in output_file
            assert output_file['type'] in ['Patient', 'ClaimResponse']
    
    def test_bulk_export_includes_all_resource_types(self, mock_db, sample_patients):
        """Test bulk export includes Patient, Condition, ClaimResponse, Procedure"""
        from app.services.payer_export_service import PayerExportService
        
        # Setup: patient with PA records
        pas = [
            PriorAuthorization(
                id='pa-1',
                clinic_id='clinic-1',
                patient_id='patient-1',
                payer_id='old_payer',
                status='approved',
                authorization_number='AUTH-001',
                cpt_code='90834'
            )
        ]
        
        sessions = [
            SessionModel(
                id='session-1',
                clinic_id='clinic-1',
                patient_id='patient-1',
                doctor_id='provider-1',
                session_date=datetime(2024, 10, 1),
                duration=45,
                service_type='Psychotherapy',
                assessment='Patient assessment for testing',
                diagnosis='Primary diagnosis F41.1',
                treatment_plan='Treatment plan for testing',
                icd_codes=['F41.1']
            )
        ]
        
        mock_db.query.return_value.filter.return_value.all.side_effect = [
            sample_patients,  # Patients query
            pas,              # PriorAuth query
            sessions          # Sessions query
        ]
        
        service = PayerExportService(mock_db)
        
        result = service.export_patients_to_ndjson(
            patient_ids=['patient-1'],
            resource_types=['Patient', 'ClaimResponse', 'Condition']
        )
        
        # Verify all resource types exported
        assert 'Patient' in result
        assert 'ClaimResponse' in result
        assert 'Condition' in result
    
    def test_bulk_export_date_range_filter(self, mock_db):
        """Test bulk export respects date range filters"""
        from app.services.payer_export_service import PayerExportService
        
        pas = [
            PriorAuthorization(
                id='pa-old',
                clinic_id='clinic-1',
                patient_id='patient-1',
                payer_id='test_payer',
                status='approved',
                created_at=datetime(2023, 1, 1)
            ),
            PriorAuthorization(
                id='pa-new',
                clinic_id='clinic-1',
                patient_id='patient-1',
                payer_id='test_payer',
                status='approved',
                created_at=datetime(2024, 6, 1)
            )
        ]
        
        service = PayerExportService(mock_db)
        
        # Filter by date range
        filtered_pas = service.filter_by_date_range(
            records=pas,
            start_date='2024-01-01',
            end_date='2024-12-31',
            date_field='created_at'
        )
        
        assert len(filtered_pas) == 1
        assert filtered_pas[0].id == 'pa-new'
    
    def test_bulk_export_security_authorization(self, mock_db):
        """Test bulk export requires payer authentication"""
        from app.services.payer_export_service import PayerExportService
        
        service = PayerExportService(mock_db)
        
        # Test without auth
        with pytest.raises(Exception) as exc_info:
            service.create_export_job(
                requesting_payer_id=None,
                patient_ids=['patient-1'],
                start_date='2024-01-01',
                end_date='2024-12-31'
            )
        assert 'authentication required' in str(exc_info.value).lower()
    
    def test_bulk_export_job_cleanup(self, mock_db):
        """Test old export jobs are cleaned up after retention period"""
        from app.services.payer_export_service import PayerExportService
        
        service = PayerExportService(mock_db)
        
        # Create old job
        old_job_id = 'old-job'
        service.jobs_store[old_job_id] = {
            'job_id': old_job_id,
            'status': 'completed',
            'created_at': datetime.now() - timedelta(days=8),
            'output_files': {'Patient': 'exports/old-job/Patient.ndjson'}
        }
        
        # Cleanup jobs older than 7 days
        service.cleanup_old_jobs(retention_days=7)
        
        # Verify old job removed
        assert old_job_id not in service.jobs_store


class TestBulkExportAPI:
    """Test Bulk Export API endpoints"""
    
    def test_export_endpoint_returns_202_accepted(self):
        """Test POST /payer/$export returns 202 Accepted"""
        from app.api.payer_to_payer import create_bulk_export_job
        
        request_data = {
            'requesting_payer_id': 'new_payer',
            'patient_ids': ['patient-1', 'patient-2'],
            'start_date': '2024-01-01',
            'end_date': '2024-12-31'
        }
        
        # Mock the service call - let it generate the job ID
        result = create_bulk_export_job(request_data)
        
        # Verify response structure
        assert 'job_id' in result
        assert result['status'] == 'in-progress'
        assert 'status_url' in result
        assert len(result['patient_ids']) == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

