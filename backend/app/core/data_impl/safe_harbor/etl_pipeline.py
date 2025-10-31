"""
Safe Harbor ETL Pipeline
Extracts data from clinic databases, de-identifies via Safe Harbor,
and loads into centralized GCS bucket for AI model training
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from google.cloud import storage
import json
from app.core.data_impl.safe_harbor import DeidentificationService
from app.core.data_impl.safe_harbor.models import DeidentificationRequest
from app.core.logging_core import Logger, LogAction
from app.core.ai_core.vertex_config import get_vertex_config


class SafeHarborETL:
    """
    ETL Pipeline for Safe Harbor De-identification
    
    Workflow:
    1. Extract: Pull session/claim data from clinic databases
    2. Transform: De-identify via Safe Harbor (18 HIPAA identifiers)
    3. Load: Upload to GCS training data lake
    
    Ensures NO PHI ever reaches AI training infrastructure
    """
    
    def __init__(self):
        self.deidentification_service = DeidentificationService()
        self.vertex_config = get_vertex_config()
        self.storage_client = None
        self.bucket = None
        
    def _initialize_gcs_client(self):
        """Initialize GCS client lazily"""
        if self.storage_client is None:
            self.storage_client = storage.Client(
                project=self.vertex_config.project_id
            )
            self.bucket = self.storage_client.bucket(
                self.vertex_config.training_data_bucket
            )
    
    def extract_and_deidentify_sessions(
        self,
        sessions: List[Dict[str, Any]],
        clinic_id: str,
        batch_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extract session data and de-identify for training
        
        Args:
            sessions: List of session dictionaries with clinical data
            clinic_id: Clinic identifier
            batch_id: Optional batch identifier for tracking
            
        Returns:
            Dictionary with de-identified data and metadata
        """
        if not batch_id:
            batch_id = f"batch_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        deidentified_sessions = []
        transformation_stats = {
            "total_sessions": len(sessions),
            "successfully_deidentified": 0,
            "failed": 0,
            "total_phi_found": 0
        }
        
        for session in sessions:
            try:
                # Create de-identification request
                request = DeidentificationRequest(
                    document_id=session.get("id", "unknown"),
                    tenant_id=clinic_id,
                    text_fields={
                        "assessment": session.get("assessment", ""),
                        "diagnosis": session.get("diagnosis", ""),
                        "treatment_plan": session.get("treatment_plan", ""),
                        "notes": session.get("notes", "")
                    }
                )
                
                # De-identify
                response = self.deidentification_service.deidentify(request)
                
                if response.status == "SUCCESS":
                    # Create training record with structured + unstructured data
                    training_record = {
                        "session_id_hash": self._hash_id(session.get("id", "")),
                        "clinic_id_hash": self._hash_id(clinic_id),
                        "batch_id": batch_id,
                        
                        # Structured features
                        "duration_minutes": session.get("duration"),
                        "session_date_year": self._extract_year(
                            session.get("session_date")
                        ),
                        "cpt_code": session.get("cpt_code"),
                        "modifiers": session.get("modifiers", []),
                        
                        # De-identified text
                        "assessment_deidentified": response.sanitized_text_fields.get(
                            "assessment", ""
                        ),
                        "diagnosis_deidentified": response.sanitized_text_fields.get(
                            "diagnosis", ""
                        ),
                        "treatment_plan_deidentified": response.sanitized_text_fields.get(
                            "treatment_plan", ""
                        ),
                        
                        # Metadata
                        "phi_removed_count": response.metadata.get(
                            "total_phi_found", 0
                        ),
                        "deidentified_at": datetime.utcnow().isoformat()
                    }
                    
                    deidentified_sessions.append(training_record)
                    transformation_stats["successfully_deidentified"] += 1
                    transformation_stats["total_phi_found"] += response.metadata.get(
                        "total_phi_found", 0
                    )
                else:
                    transformation_stats["failed"] += 1
                    Logger.log(
                        action=LogAction.SDH_DATA_ANONYMIZED,
                        clinic_id=clinic_id,
                        details={
                            "status": "failed",
                            "session_id": session.get("id"),
                            "error": response.error_message
                        }
                    )
                    
            except Exception as e:
                transformation_stats["failed"] += 1
                Logger.log(
                    action=LogAction.SDH_DATA_ANONYMIZED,
                    clinic_id=clinic_id,
                    details={
                        "status": "error",
                        "session_id": session.get("id"),
                        "error": str(e)
                    }
                )
        
        # Log ETL operation
        Logger.log(
            action=LogAction.SDH_DATA_EXPORTED,
            clinic_id=clinic_id,
            details={
                "batch_id": batch_id,
                "stats": transformation_stats
            }
        )
        
        return {
            "batch_id": batch_id,
            "deidentified_sessions": deidentified_sessions,
            "stats": transformation_stats
        }
    
    def load_to_gcs(
        self,
        deidentified_data: List[Dict[str, Any]],
        dataset_name: str,
        batch_id: str
    ) -> str:
        """
        Load de-identified data to GCS training data lake
        
        Args:
            deidentified_data: List of de-identified records
            dataset_name: Dataset name (e.g., "session_coding", "denial_prediction")
            batch_id: Batch identifier
            
        Returns:
            GCS path to uploaded data
        """
        self._initialize_gcs_client()
        
        # Create path structure: dataset/year/month/batch_id.jsonl
        now = datetime.utcnow()
        blob_path = (
            f"{dataset_name}/"
            f"{now.year}/"
            f"{now.month:02d}/"
            f"{batch_id}.jsonl"
        )
        
        # Convert to JSONL format (one JSON per line)
        jsonl_content = "\n".join([
            json.dumps(record) for record in deidentified_data
        ])
        
        # Upload to GCS
        blob = self.bucket.blob(blob_path)
        blob.upload_from_string(
            jsonl_content,
            content_type="application/jsonl"
        )
        
        gcs_path = f"gs://{self.vertex_config.training_data_bucket}/{blob_path}"
        
        Logger.log(
            action=LogAction.SDH_DATA_EXPORTED,
            details={
                "batch_id": batch_id,
                "dataset_name": dataset_name,
                "gcs_path": gcs_path,
                "record_count": len(deidentified_data)
            }
        )
        
        return gcs_path
    
    def run_etl_pipeline(
        self,
        sessions: List[Dict[str, Any]],
        clinic_id: str,
        dataset_name: str = "session_coding"
    ) -> Dict[str, Any]:
        """
        Run full ETL pipeline: Extract -> De-identify -> Load
        
        Args:
            sessions: List of session records
            clinic_id: Clinic identifier
            dataset_name: Target dataset name
            
        Returns:
            Pipeline execution result with stats and GCS path
        """
        # Extract and de-identify
        result = self.extract_and_deidentify_sessions(sessions, clinic_id)
        
        if result["stats"]["successfully_deidentified"] == 0:
            return {
                "success": False,
                "message": "No sessions successfully de-identified",
                "stats": result["stats"]
            }
        
        # Load to GCS
        gcs_path = self.load_to_gcs(
            deidentified_data=result["deidentified_sessions"],
            dataset_name=dataset_name,
            batch_id=result["batch_id"]
        )
        
        return {
            "success": True,
            "batch_id": result["batch_id"],
            "gcs_path": gcs_path,
            "stats": result["stats"]
        }
    
    @staticmethod
    def _hash_id(id_value: str) -> str:
        """Hash ID for pseudonymization"""
        import hashlib
        return hashlib.sha256(id_value.encode()).hexdigest()[:16]
    
    @staticmethod
    def _extract_year(date_value: Any) -> Optional[int]:
        """Extract year from date, keeping only year per HIPAA"""
        if not date_value:
            return None
        
        if isinstance(date_value, datetime):
            return date_value.year
        
        # Try parsing string
        try:
            if isinstance(date_value, str):
                dt = datetime.fromisoformat(date_value.replace("Z", "+00:00"))
                return dt.year
        except:
            pass
        
        return None

