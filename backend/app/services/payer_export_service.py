"""
Payer Export Service - Epic 4.3
Bulk FHIR export for payer-to-payer data transfer
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import json
import uuid

from app.models.database_models import Patient, Session as SessionModel
from app.models.prior_authorization import PriorAuthorization


class PayerExportService:
    """
    Service for Payer-to-Payer Bulk FHIR Export
    
    Implements FHIR Bulk Data Access IG for patient data transfer
    when insurance changes.
    """
    
    def __init__(self, db: Session):
        self.db = db
        # In-memory job store (use Redis or DB in production)
        self.jobs_store: Dict[str, Dict] = {}
    
    def create_export_job(
        self,
        requesting_payer_id: str,
        patient_ids: List[str],
        start_date: str,
        end_date: str,
        resource_types: Optional[List[str]] = None
    ) -> Dict:
        """
        Create async bulk export job
        
        Args:
            requesting_payer_id: New payer requesting data
            patient_ids: List of patient IDs to export
            start_date: Start date for data (YYYY-MM-DD)
            end_date: End date for data (YYYY-MM-DD)
            resource_types: List of FHIR resource types to export
            
        Returns:
            Job metadata with status URL
            
        Raises:
            ValueError: If authentication fails
        """
        if not requesting_payer_id:
            raise ValueError("Authentication required")
        
        # Create job ID
        job_id = str(uuid.uuid4())
        
        # Default resource types
        if not resource_types:
            resource_types = ['Patient', 'Condition', 'ClaimResponse', 'Procedure']
        
        # Create job record
        job = {
            'job_id': job_id,
            'requesting_payer_id': requesting_payer_id,
            'patient_ids': patient_ids,
            'start_date': start_date,
            'end_date': end_date,
            'resource_types': resource_types,
            'status': 'in-progress',
            'created_at': datetime.now(),
            'status_url': f'/api/v1/payer/$export-poll-status?job_id={job_id}'
        }
        
        # Store job
        self.jobs_store[job_id] = job
        
        # In production: trigger background task
        # For now: mark as in-progress
        
        return {
            'job_id': job_id,
            'status': 'in-progress',
            'status_url': job['status_url'],
            'patient_ids': patient_ids
        }
    
    def get_job_status(self, job_id: str) -> Dict:
        """
        Get export job status
        
        Args:
            job_id: Job identifier
            
        Returns:
            Job status with download URLs if completed
            
        Raises:
            ValueError: If job not found
        """
        job = self.jobs_store.get(job_id)
        
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        response = {
            'job_id': job_id,
            'status': job['status'],
            'created_at': job['created_at'].isoformat()
        }
        
        # Add output files if completed
        if job['status'] == 'completed' and 'output_files' in job:
            response['output'] = []
            for resource_type, file_path in job['output_files'].items():
                response['output'].append({
                    'type': resource_type,
                    'url': f'/api/v1/payer/download?file={file_path}'
                })
        
        return response
    
    def export_patients_to_ndjson(
        self,
        patient_ids: List[str],
        resource_types: List[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Export patient data to NDJSON format
        
        Args:
            patient_ids: List of patient IDs
            resource_types: List of resource types to export
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Dict mapping resource type to NDJSON string
        """
        output = {}
        
        for resource_type in resource_types:
            if resource_type == 'Patient':
                ndjson = self._export_patients(patient_ids)
                output['Patient'] = ndjson
            
            elif resource_type == 'Condition':
                ndjson = self._export_conditions(patient_ids)
                output['Condition'] = ndjson
            
            elif resource_type == 'ClaimResponse':
                ndjson = self._export_claim_responses(patient_ids, start_date, end_date)
                output['ClaimResponse'] = ndjson
        
        return output
    
    def _export_patients(self, patient_ids: List[str]) -> str:
        """Export Patient resources as NDJSON"""
        patients = self.db.query(Patient).filter(
            Patient.id.in_(patient_ids)
        ).all()
        
        ndjson_lines = []
        
        for patient in patients:
            patient_fhir = {
                'resourceType': 'Patient',
                'id': patient.id,
                'name': [{
                    'use': 'official',
                    'family': patient.last_name,
                    'given': [patient.first_name]
                }],
                'gender': self._map_gender(patient.gender),
                'birthDate': patient.date_of_birth
            }
            
            if patient.phone:
                patient_fhir['telecom'] = [{'system': 'phone', 'value': patient.phone}]
            
            if patient.address:
                patient_fhir['address'] = [{
                    'line': [patient.address],
                    'city': patient.city,
                    'state': patient.state,
                    'postalCode': patient.zip_code
                }]
            
            ndjson_lines.append(json.dumps(patient_fhir))
        
        return '\n'.join(ndjson_lines)
    
    def _export_conditions(self, patient_ids: List[str]) -> str:
        """Export Condition resources as NDJSON"""
        sessions = self.db.query(SessionModel).filter(
            SessionModel.patient_id.in_(patient_ids)
        ).all()
        
        ndjson_lines = []
        seen_conditions = set()
        
        for session in sessions:
            if session.icd_codes:
                for code in session.icd_codes:
                    condition_key = f"{session.patient_id}-{code}"
                    if condition_key not in seen_conditions:
                        seen_conditions.add(condition_key)
                        
                        condition = {
                            'resourceType': 'Condition',
                            'id': f'condition-{condition_key}',
                            'clinicalStatus': {
                                'coding': [{
                                    'system': 'http://terminology.hl7.org/CodeSystem/condition-clinical',
                                    'code': 'active'
                                }]
                            },
                            'code': {
                                'coding': [{
                                    'system': 'http://hl7.org/fhir/sid/icd-10-cm',
                                    'code': code
                                }]
                            },
                            'subject': {'reference': f'Patient/{session.patient_id}'}
                        }
                        
                        ndjson_lines.append(json.dumps(condition))
        
        return '\n'.join(ndjson_lines)
    
    def _export_claim_responses(
        self,
        patient_ids: List[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> str:
        """Export ClaimResponse resources as NDJSON"""
        query = self.db.query(PriorAuthorization).filter(
            PriorAuthorization.patient_id.in_(patient_ids)
        )
        
        # Apply date filter
        if start_date:
            query = query.filter(PriorAuthorization.created_at >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(PriorAuthorization.created_at <= datetime.fromisoformat(end_date))
        
        pas = query.all()
        
        ndjson_lines = []
        
        for pa in pas:
            claim_response = {
                'resourceType': 'ClaimResponse',
                'id': pa.id,
                'status': 'active',
                'type': {
                    'coding': [{
                        'system': 'http://terminology.hl7.org/CodeSystem/claim-type',
                        'code': 'professional'
                    }]
                },
                'use': 'preauthorization',
                'patient': {'reference': f'Patient/{pa.patient_id}'},
                'created': pa.created_at.isoformat() if pa.created_at else datetime.now().isoformat(),
                'outcome': 'complete' if pa.status == 'approved' else 'error'
            }
            
            if pa.authorization_number:
                claim_response['preAuthRef'] = pa.authorization_number
            
            ndjson_lines.append(json.dumps(claim_response))
        
        return '\n'.join(ndjson_lines)
    
    def filter_by_date_range(
        self,
        records: List,
        start_date: str,
        end_date: str,
        date_field: str = 'created_at'
    ) -> List:
        """
        Filter records by date range
        
        Args:
            records: List of database records
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            date_field: Field name containing date
            
        Returns:
            Filtered list of records
        """
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        
        filtered = []
        for record in records:
            record_date = getattr(record, date_field)
            if isinstance(record_date, str):
                record_date = datetime.fromisoformat(record_date)
            
            if start <= record_date <= end:
                filtered.append(record)
        
        return filtered
    
    def cleanup_old_jobs(self, retention_days: int = 7):
        """
        Remove old export jobs from storage
        
        Args:
            retention_days: Number of days to retain completed jobs
        """
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        jobs_to_remove = []
        for job_id, job in self.jobs_store.items():
            if job['created_at'] < cutoff_date:
                jobs_to_remove.append(job_id)
        
        for job_id in jobs_to_remove:
            del self.jobs_store[job_id]
    
    def _map_gender(self, gender: str) -> str:
        """Map internal gender code to FHIR gender"""
        gender_map = {'M': 'male', 'F': 'female', 'O': 'other', 'U': 'unknown'}
        return gender_map.get(gender, 'unknown')

