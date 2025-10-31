"""
Seed Sample Clinical Documentation
Loads realistic clinical documentation for demo/testing purposes
"""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any


def load_sample_documentation() -> List[Dict[str, Any]]:
    """Load sample clinical documentation from JSON file"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, 'sample_clinical_documentation.json')
    
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    return data['sample_sessions']


def create_sample_sessions_for_clinic(
    clinic_id: str,
    patient_map: Dict[str, str],
    provider_id: str,
    db_session
):
    """
    Create sample clinical documentation sessions
    
    Args:
        clinic_id: Clinic identifier
        patient_map: Mapping of patient_identifier (from JSON) to actual patient IDs
        provider_id: Provider ID to assign sessions to
        db_session: Database session
    """
    from app.models.database_models import Session as DBSession
    from app.models.questionnaire import (
        CompositeClinicalNote,
        MentalStatusExamination,
        RiskAssessment,
        StandardizedAssessmentResult,
        MSEAppearance,
        MSEBehavior,
        MSESpeech,
        MSEMoodAffect,
        MSEThought,
        MSEPerception,
        MSECognition,
        MSEInsightJudgment
    )
    
    sample_sessions = load_sample_documentation()
    created_sessions = []
    
    # Base date - start 30 days ago and work forward
    base_date = datetime.utcnow() - timedelta(days=30)
    
    for idx, session_data in enumerate(sample_sessions):
        patient_identifier = session_data['patient_identifier']
        
        if patient_identifier not in patient_map:
            print(f"⚠️  Skipping session for {patient_identifier} - patient not found in map")
            continue
        
        patient_id = patient_map[patient_identifier]
        
        # Calculate session dates - space them out
        session_date = base_date + timedelta(days=idx * 7)  # Weekly sessions
        session_start = session_date.replace(hour=14, minute=0, second=0, microsecond=0)
        session_end = session_start + timedelta(minutes=session_data['duration_minutes'])
        
        # Create basic DB session
        db_session_obj = DBSession(
            clinic_id=clinic_id,
            patient_id=patient_id,
            doctor_id=provider_id,
            session_date=session_start,
            duration=session_data['duration_minutes'],
            service_type=session_data.get('service_type', 'Individual Therapy'),  # Default service type
            is_telehealth=session_data.get('is_telehealth', False),
            assessment=session_data.get('assessment', ''),
            diagnosis=session_data.get('diagnosis', ''),
            treatment_plan=session_data.get('treatment_plan', ''),
            notes=session_data.get('content_of_therapy', ''),
            cpt_code=session_data.get('cpt_code')
        )
        
        db_session.add(db_session_obj)
        db_session.flush()  # Get ID
        
        # Build composite clinical note components
        mse = None
        if 'mental_status_exam' in session_data:
            mse_data = session_data['mental_status_exam']
            
            mse = MentalStatusExamination(
                appearance=MSEAppearance(**mse_data['appearance']),
                behavior=MSEBehavior(**mse_data['behavior']),
                speech=MSESpeech(**mse_data['speech']),
                mood_affect=MSEMoodAffect(**mse_data['mood_affect']),
                thought=MSEThought(**mse_data['thought']),
                perception=MSEPerception(**mse_data['perception']),
                cognition=MSECognition(**mse_data['cognition']),
                insight_judgment=MSEInsightJudgment(**mse_data['insight_judgment'])
            )
        
        risk = None
        if 'risk_assessment' in session_data:
            risk = RiskAssessment(**session_data['risk_assessment'])
        
        assessments = []
        if 'standardized_assessments' in session_data:
            assessments = [
                StandardizedAssessmentResult(**a) 
                for a in session_data['standardized_assessments']
            ]
        
        # Create composite note
        composite_note = CompositeClinicalNote(
            session_id=db_session_obj.id,
            session_start=session_start,
            session_end=session_end,
            duration_minutes=session_data['duration_minutes'],
            audio_transcript=session_data.get('audio_transcript'),
            mental_status_exam=mse,
            risk_assessment=risk,
            standardized_assessments=assessments,
            subjective_report=session_data.get('subjective_report'),
            interventions_used=session_data.get('interventions_used', []),
            content_of_therapy=session_data.get('content_of_therapy'),
            progress_toward_goals=session_data.get('progress_toward_goals'),
            clinical_summary=session_data.get('assessment'),
            created_by=provider_id,
            clinic_id=clinic_id,
            patient_id=patient_id
        )
        
        # Store composite note as JSON in notes field (for now)
        # In production, would use separate CompositeClinicalNote table
        composite_dict = composite_note.to_dict()
        
        # Convert datetime objects to ISO format strings for JSON serialization
        for key, value in composite_dict.items():
            if isinstance(value, datetime):
                composite_dict[key] = value.isoformat()
        
        db_session_obj.notes = json.dumps({
            'composite_note': composite_dict,
            'legacy_notes': session_data.get('content_of_therapy', '')
        }, default=str)  # Fallback serializer for any remaining datetime objects
        
        created_sessions.append(db_session_obj)
        
        print(f"  ✅ Created session {session_data['session_number']} for {patient_identifier} ({session_data['duration_minutes']} min)")
    
    db_session.commit()
    return created_sessions


def get_patient_identifiers() -> List[str]:
    """Get list of patient identifiers from sample data"""
    sample_sessions = load_sample_documentation()
    return list(set(s['patient_identifier'] for s in sample_sessions))

