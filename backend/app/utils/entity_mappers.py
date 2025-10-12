"""
Entity Mappers - Common utilities for mapping database entities to display names

This module provides reusable functions for converting database entities
to human-readable display names, reducing code duplication across the API.
"""
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.database_models import Patient, Session as SessionModel, User


def get_patient_name(patient: Optional[Patient]) -> str:
    """
    Get formatted patient name from Patient entity
    
    Args:
        patient: Patient entity or None
        
    Returns:
        Formatted patient name or "Unknown Patient" if None
    """
    if not patient:
        return "Unknown Patient"
    return f"{patient.first_name} {patient.last_name}"


def get_doctor_name(doctor: Optional[User]) -> str:
    """
    Get formatted doctor name from User entity
    
    Args:
        doctor: User entity or None
        
    Returns:
        Formatted doctor name or "Unknown Doctor" if None
    """
    if not doctor:
        return "Unknown Doctor"
    return doctor.full_name if hasattr(doctor, 'full_name') and doctor.full_name else f"{doctor.first_name} {doctor.last_name}"


def create_patient_name_map(patients: List[Patient]) -> Dict[str, str]:
    """
    Create a mapping of patient ID to formatted patient name
    
    Args:
        patients: List of Patient entities
        
    Returns:
        Dictionary mapping patient_id -> "First Last"
    """
    return {p.id: get_patient_name(p) for p in patients}


def create_doctor_name_map(doctors: List[User]) -> Dict[str, str]:
    """
    Create a mapping of doctor ID to formatted doctor name
    
    Args:
        doctors: List of User entities
        
    Returns:
        Dictionary mapping doctor_id -> "Full Name"
    """
    return {d.id: get_doctor_name(d) for d in doctors}


def create_session_date_map(sessions: List[SessionModel]) -> Dict[str, datetime]:
    """
    Create a mapping of session ID to session date
    
    Args:
        sessions: List of Session entities
        
    Returns:
        Dictionary mapping session_id -> session_date
    """
    return {s.id: s.session_date for s in sessions}


def batch_fetch_patients(db: Session, patient_ids: List[str], clinic_id: str) -> Dict[str, str]:
    """
    Batch fetch patients and return name mapping
    
    Args:
        db: Database session
        patient_ids: List of patient IDs to fetch
        clinic_id: Clinic ID for filtering
        
    Returns:
        Dictionary mapping patient_id -> "First Last"
    """
    if not patient_ids:
        return {}
    
    patients = (
        db.query(Patient)
        .filter(Patient.id.in_(patient_ids), Patient.clinic_id == clinic_id)
        .all()
    )
    return create_patient_name_map(patients)


def batch_fetch_doctors(db: Session, doctor_ids: List[str], clinic_id: str) -> Dict[str, str]:
    """
    Batch fetch doctors and return name mapping
    
    Args:
        db: Database session
        doctor_ids: List of doctor IDs to fetch
        clinic_id: Clinic ID for filtering
        
    Returns:
        Dictionary mapping doctor_id -> "Full Name"
    """
    if not doctor_ids:
        return {}
    
    doctors = (
        db.query(User)
        .filter(User.id.in_(doctor_ids), User.clinic_id == clinic_id)
        .all()
    )
    return create_doctor_name_map(doctors)


def batch_fetch_sessions(db: Session, session_ids: List[str], clinic_id: str) -> Dict[str, datetime]:
    """
    Batch fetch sessions and return date mapping
    
    Args:
        db: Database session
        session_ids: List of session IDs to fetch
        clinic_id: Clinic ID for filtering
        
    Returns:
        Dictionary mapping session_id -> session_date
    """
    if not session_ids:
        return {}
    
    sessions = (
        db.query(SessionModel)
        .filter(SessionModel.id.in_(session_ids), SessionModel.clinic_id == clinic_id)
        .all()
    )
    return create_session_date_map(sessions)


def format_session_date(session_date: Optional[datetime]) -> Optional[str]:
    """
    Format session date to ISO string
    
    Args:
        session_date: Datetime object or None
        
    Returns:
        ISO formatted date string or None
    """
    if not session_date:
        return None
    return session_date.isoformat()
