"""
Scheduler API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, date
from sqlalchemy import and_, or_

from app.database import get_db
from app.services.session_service import SessionService
from app.services.patient_service import PatientService
from app.models.database_models import (
    Session,
    User,
)
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

router = APIRouter()

# Request/Response models
class AppointmentCreateRequest(BaseModel):
    patient_id: str
    doctor_id: str
    session_date: str  # ISO format
    session_time: str  # HH:MM format
    duration: int  # minutes
    service_type: str
    is_telehealth: bool = False
    notes: Optional[str] = None

class AppointmentUpdateRequest(BaseModel):
    session_date: Optional[str] = None
    session_time: Optional[str] = None
    duration: Optional[int] = None
    service_type: Optional[str] = None
    is_telehealth: Optional[bool] = None
    notes: Optional[str] = None

class AppointmentResponse(BaseModel):
    id: str
    patient_id: str
    patient_name: str
    doctor_id: str
    doctor_name: str
    session_date: str
    session_time: str
    duration: int
    service_type: str
    is_telehealth: bool
    notes: Optional[str]
    is_coded: bool
    is_ready_for_claim: bool
    pre_auth_info: Optional[dict]
    created_at: str
    updated_at: str

class ScheduleResponse(BaseModel):
    appointments: List[AppointmentResponse]
    date_range: dict
    conflicts: List[dict]


@router.post("/appointments", response_model=AppointmentResponse)
async def create_appointment(
    appointment_data: AppointmentCreateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create a new appointment"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        patient_service = PatientService(db)

        # Combine date and time
        session_datetime = datetime.fromisoformat(f"{appointment_data.session_date}T{appointment_data.session_time}")

        # No conflict checking - allow flexible scheduling

        # Get patient info
        patient = patient_service.get_patient(appointment_data.patient_id, clinic_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")

        # Get pre-auth info for this patient and service type
        pre_auth_info = session_service.get_pre_auth_info(
            appointment_data.patient_id, 
            appointment_data.service_type,
            clinic_id
        )

        # Create session data
        session_data = {
            "patient_id": appointment_data.patient_id,
            "doctor_id": appointment_data.doctor_id,
            "session_date": session_datetime,
            "duration": appointment_data.duration,
            "service_type": appointment_data.service_type,
            "is_telehealth": appointment_data.is_telehealth,
            "assessment": "blank assessment",  # Will be filled during clinical documentation
            "diagnosis": "blank diagnosis",   # Will be filled during clinical documentation
            "treatment_plan": "blank treatment plan",  # Will be filled during clinical documentation
            "notes": appointment_data.notes or ""
        }

        # Validate data
        errors = session_service.validate_session_data(session_data)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")

        session = session_service.create_session(clinic_id, session_data)

        # Get doctor info
        doctor = db.query(User).filter(User.id == appointment_data.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        return AppointmentResponse(
            id=session.id,
            patient_id=session.patient_id,
            patient_name=f"{patient.first_name} {patient.last_name}",
            doctor_id=session.doctor_id,
            doctor_name=doctor_name,
            session_date=session.session_date.date().isoformat(),
            session_time=session.session_date.time().strftime("%H:%M"),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            notes=session.notes,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            pre_auth_info=pre_auth_info,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating appointment: {str(e)}")


@router.get("/appointments", response_model=ScheduleResponse)
async def get_schedule(
    doctor_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get schedule for a date range"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        patient_service = PatientService(db)

        # Parse dates
        if start_date:
            # If start_date is date only, add 00:00:00 time
            if 'T' not in start_date:
                start_dt = datetime.fromisoformat(f"{start_date}T00:00:00")
            else:
                start_dt = datetime.fromisoformat(start_date)
        else:
            start_dt = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        if end_date:
            # If end_date is date only, add 23:59:59 time
            if 'T' not in end_date:
                end_dt = datetime.fromisoformat(f"{end_date}T23:59:59")
            else:
                end_dt = datetime.fromisoformat(end_date)
        else:
            end_dt = start_dt.replace(hour=23, minute=59, second=59)

        # Get sessions
        sessions = session_service.get_sessions_by_date_range(
            clinic_id, start_dt, end_dt, doctor_id
        )

        appointments = []
        for session in sessions:
            # Get patient info
            patient = patient_service.get_patient(session.patient_id, clinic_id)
            patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

            # Get doctor info
            doctor = db.query(User).filter(User.id == session.doctor_id).first()
            doctor_name = doctor.full_name if doctor else "Unknown Doctor"

            # Get pre-auth info
            pre_auth_info = session_service.get_pre_auth_info(
                session.patient_id, 
                session.service_type,
                clinic_id
            )

            appointments.append(AppointmentResponse(
                id=session.id,
                patient_id=session.patient_id,
                patient_name=patient_name,
                doctor_id=session.doctor_id,
                doctor_name=doctor_name,
                session_date=session.session_date.date().isoformat(),
                session_time=session.session_date.time().strftime("%H:%M"),
                duration=session.duration,
                service_type=session.service_type,
                is_telehealth=session.is_telehealth,
                notes=session.notes,
                is_coded=session.is_coded,
                is_ready_for_claim=session.is_ready_for_claim,
                pre_auth_info=pre_auth_info,
                created_at=session.created_at.isoformat(),
                updated_at=session.updated_at.isoformat()
            ))

        # No conflict checking - allow flexible scheduling
        conflicts = []

        return ScheduleResponse(
            appointments=appointments,
            date_range={
                "start_date": start_dt.isoformat(),
                "end_date": end_dt.isoformat()
            },
            conflicts=conflicts
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting schedule: {str(e)}")


@router.get("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get appointment by ID"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        patient_service = PatientService(db)

        session = session_service.get_session(appointment_id, clinic_id)
        if not session:
            raise HTTPException(status_code=404, detail="Appointment not found")

        # Get patient info
        patient = patient_service.get_patient(session.patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        # Get doctor info
        doctor = db.query(User).filter(User.id == session.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        # Get pre-auth info
        pre_auth_info = session_service.get_pre_auth_info(
            session.patient_id, 
            session.service_type,
            clinic_id
        )

        return AppointmentResponse(
            id=session.id,
            patient_id=session.patient_id,
            patient_name=patient_name,
            doctor_id=session.doctor_id,
            doctor_name=doctor_name,
            session_date=session.session_date.date().isoformat(),
            session_time=session.session_date.time().strftime("%H:%M"),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            notes=session.notes,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            pre_auth_info=pre_auth_info,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting appointment: {str(e)}")


@router.put("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: str,
    appointment_data: AppointmentUpdateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update an appointment"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        patient_service = PatientService(db)

        # Get existing session
        existing_session = session_service.get_session(appointment_id, clinic_id)
        if not existing_session:
            raise HTTPException(status_code=404, detail="Appointment not found")

        # Prepare update data
        update_dict = {}

        if appointment_data.session_date and appointment_data.session_time:
            session_datetime = datetime.fromisoformat(f"{appointment_data.session_date}T{appointment_data.session_time}")
            update_dict["session_date"] = session_datetime
        elif appointment_data.session_date:
            # Keep existing time, update date
            existing_time = existing_session.session_date.time()
            session_datetime = datetime.fromisoformat(f"{appointment_data.session_date}T{existing_time.isoformat()}")
            update_dict["session_date"] = session_datetime
        elif appointment_data.session_time:
            # Keep existing date, update time
            existing_date = existing_session.session_date.date()
            session_datetime = datetime.fromisoformat(f"{existing_date.isoformat()}T{appointment_data.session_time}")
            update_dict["session_date"] = session_datetime

        if appointment_data.duration is not None:
            update_dict["duration"] = appointment_data.duration

        if appointment_data.service_type is not None:
            update_dict["service_type"] = appointment_data.service_type

        if appointment_data.is_telehealth is not None:
            update_dict["is_telehealth"] = appointment_data.is_telehealth

        if appointment_data.notes is not None:
            update_dict["notes"] = appointment_data.notes

        # No conflict checking - allow flexible scheduling

        # Update session
        session = session_service.update_session(appointment_id, clinic_id, update_dict)

        # Get patient info
        patient = patient_service.get_patient(session.patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        # Get doctor info
        doctor = db.query(User).filter(User.id == session.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        # Get pre-auth info
        pre_auth_info = session_service.get_pre_auth_info(
            session.patient_id, 
            session.service_type,
            clinic_id
        )

        return AppointmentResponse(
            id=session.id,
            patient_id=session.patient_id,
            patient_name=patient_name,
            doctor_id=session.doctor_id,
            doctor_name=doctor_name,
            session_date=session.session_date.date().isoformat(),
            session_time=session.session_date.time().strftime("%H:%M"),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            notes=session.notes,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            pre_auth_info=pre_auth_info,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating appointment: {str(e)}")


@router.delete("/appointments/{appointment_id}")
async def delete_appointment(
    appointment_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Delete an appointment"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        success = session_service.delete_session(appointment_id, clinic_id)
        if not success:
            raise HTTPException(status_code=404, detail="Appointment not found")

        return {"message": "Appointment deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting appointment: {str(e)}")
