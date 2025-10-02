"""
Model Mappers - Reduce code repetition

This module provides utilities to convert database models to API response models.
Following the Data Mapper pattern for clean separation of concerns.
"""
from typing import List, Optional
from app.models.database_models import User, Claim, Session as SessionModel


def user_to_dict(user: User) -> dict:
    """Convert User model to dictionary for API responses"""
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "is_active": user.is_active,
        "phone": user.phone,
        "license_number": user.license_number,
        "specialization": user.specialization,
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat()
    }


def claim_to_dict(claim: Claim) -> dict:
    """Convert Claim model to dictionary for API responses"""
    return {
        "id": claim.id,
        "session_id": claim.session_id,
        "patient_id": claim.patient_id,
        "claim_number": claim.claim_number,
        "status": claim.status.value,
        "cpt_codes": claim.cpt_codes,
        "dsm_codes": claim.dsm_codes,
        "icd_codes": claim.icd_codes,
        "modifiers": claim.modifiers,
        "claim_amount": claim.claim_amount,
        "approved_amount": claim.approved_amount,
        "patient_responsibility": claim.patient_responsibility,
        "insurance_claim_id": claim.insurance_claim_id,
        "payer_name": claim.payer_name,
        "submitted_date": claim.submitted_date.isoformat() if claim.submitted_date else None,
        "approved_date": claim.approved_date.isoformat() if claim.approved_date else None,
        "denied_date": claim.denied_date.isoformat() if claim.denied_date else None,
        "denial_reason": claim.denial_reason,
        "appeal_submitted_date": claim.appeal_submitted_date.isoformat() if claim.appeal_submitted_date else None,
        "appeal_resolution_date": claim.appeal_resolution_date.isoformat() if claim.appeal_resolution_date else None,
        "appeal_outcome": claim.appeal_outcome,
        "notes": claim.notes,
        "created_at": claim.created_at.isoformat(),
        "updated_at": claim.updated_at.isoformat()
    }


def session_to_dict(session: SessionModel) -> dict:
    """Convert Session model to dictionary for API responses"""
    return {
        "id": session.id,
        "patient_id": session.patient_id,
        "doctor_id": session.doctor_id,
        "session_date": session.session_date.isoformat(),
        "duration": session.duration,
        "service_type": session.service_type,
        "is_telehealth": session.is_telehealth,
        "assessment": session.assessment,
        "diagnosis": session.diagnosis,
        "treatment_plan": session.treatment_plan,
        "notes": session.notes,
        "cpt_code": session.cpt_code,
        "cpt_code_manual": session.cpt_code_manual,
        "dsm_codes": session.dsm_codes,
        "icd_codes": session.icd_codes,
        "modifiers": session.modifiers,
        "is_coded": session.is_coded,
        "is_ready_for_claim": session.is_ready_for_claim,
        "created_at": session.created_at.isoformat(),
        "updated_at": session.updated_at.isoformat()
    }

