"""
SQLAlchemy database models
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, Float, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from enum import Enum as PyEnum

from app.database import Base


class UserRole(PyEnum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    BILLER = "biller"


class ClaimStatus(PyEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    DENIED = "denied"
    PENDING = "pending"


# ServiceType enum removed - now using plain string fields for flexibility
# Keeping this as a reference for common service types, but not enforcing as enum
# Common service types: "Individual Therapy", "Group Therapy", "Family Therapy",
# "Crisis Intervention", "Telehealth", "Assessment", "Follow-up"


class CodeType(PyEnum):
    CPT = "cpt"
    DSM = "dsm"
    ICD = "icd"
    HCPCS = "hcpcs"


class InsuranceType(PyEnum):
    MEDICARE = "MEDICARE"
    MEDICAID = "MEDICAID"
    TRICARE = "TRICARE"
    CHAMPVA = "CHAMPVA"
    GROUP_HEALTH_PLAN = "GROUP_HEALTH_PLAN"
    FECA_BLK_LUNG = "FECA_BLK_LUNG"
    OTHER = "OTHER"


# User table
class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    hashed_password = Column(String(255), nullable=False)
    phone = Column(String(20))
    license_number = Column(String(50))
    specialization = Column(String(100))
    clinic_id = Column(String, nullable=False)
    last_login = Column(DateTime, nullable=True)  # Track last successful login
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sessions = relationship("Session", back_populates="doctor")
    created_patients = relationship("Patient", back_populates="created_by_user")


# Patient table
class Patient(Base):
    __tablename__ = "patients"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False)
    created_by = Column(String, ForeignKey("users.id"))

    # Demographics
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(String(10), nullable=False)  # YYYY-MM-DD format
    gender = Column(String(1), nullable=False)  # M, F, O, U
    phone = Column(String(20))
    email = Column(String(255))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(2), nullable=False)
    zip_code = Column(String(10))

    # Insurance
    insurance_name = Column(String(200), nullable=False)
    insurance_type = Column(Enum(InsuranceType), nullable=True)  # Type of insurance
    policy_number = Column(String(50), nullable=False)
    group_number = Column(String(50))
    subscriber_id = Column(String(50), nullable=False)
    relationship_to_subscriber = Column(String(20), nullable=False)
    effective_date = Column(String(10), nullable=False)
    expiration_date = Column(String(10))
    # Extended CMS-1500 fields
    insured_name = Column(String(200))  # Name of insured (SAME if same as patient)
    insured_dob = Column(String(10))  # Insured date of birth
    insured_sex = Column(String(1))  # Insured sex (M, F, O)
    insured_address = Column(Text)  # Insured address (SAME if same as patient)
    payer_id = Column(String(50))  # Reference to payer configuration

    # Secondary insurance
    secondary_insurance_name = Column(String(200))
    secondary_insurance_type = Column(Enum(InsuranceType))
    secondary_policy_number = Column(String(50))
    secondary_group_number = Column(String(50))
    secondary_subscriber_id = Column(String(50))
    secondary_relationship_to_subscriber = Column(String(20))
    secondary_effective_date = Column(String(10))
    secondary_expiration_date = Column(String(10))
    secondary_insured_name = Column(String(200))
    secondary_insured_dob = Column(String(10))
    secondary_insured_sex = Column(String(1))
    secondary_insured_address = Column(Text)
    secondary_payer_id = Column(String(50))

    # Additional info
    notes = Column(Text)
    data_sharing_opt_out = Column(Boolean, default=False, nullable=False)  # Provider Access API opt-out
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by_user = relationship("User", back_populates="created_patients")
    sessions = relationship("Session", back_populates="patient")
    pre_auths = relationship("PreAuthorization", back_populates="patient")
    claims = relationship("Claim", back_populates="patient")


# Pre-authorization table
class PreAuthorization(Base):
    __tablename__ = "pre_authorizations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id = Column(String, ForeignKey("patients.id"), nullable=False)
    clinic_id = Column(String, nullable=False)

    auth_number = Column(String(50), nullable=False)
    service_type = Column(
        String(50), nullable=False
    )  # Changed from Enum to String for flexibility
    approved_sessions = Column(Integer, nullable=False)
    used_sessions = Column(Integer, default=0)
    start_date = Column(String(10), nullable=False)
    end_date = Column(String(10), nullable=False)
    is_active = Column(Boolean, default=True)

    # Additional details
    payer_name = Column(String(200))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    patient = relationship("Patient", back_populates="pre_auths")


# Session table
class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id = Column(String, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(String, ForeignKey("users.id"), nullable=False)
    clinic_id = Column(String, nullable=False)

    # Session details
    session_date = Column(DateTime, nullable=False)
    duration = Column(Integer, nullable=False)  # minutes
    service_type = Column(
        String(50), nullable=False
    )  # Changed from Enum to String for flexibility
    is_telehealth = Column(Boolean, default=False)

    # Clinical documentation
    assessment = Column(Text, nullable=False)
    diagnosis = Column(Text, nullable=False)
    treatment_plan = Column(Text, nullable=False)
    notes = Column(Text)

    # Coding (can be manual or AI-suggested)
    cpt_code = Column(String(10))
    cpt_code_manual = Column(Boolean, default=False)  # True if manually entered
    dsm_codes = Column(JSON)  # List of DSM codes
    icd_codes = Column(JSON)  # List of ICD codes
    modifiers = Column(JSON)  # List of modifiers

    # Status
    is_coded = Column(Boolean, default=False)
    is_ready_for_claim = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    patient = relationship("Patient", back_populates="sessions")
    doctor = relationship("User", back_populates="sessions")
    claims = relationship("Claim", back_populates="session")


# Medical codes table
class MedicalCode(Base):
    __tablename__ = "medical_codes"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False)
    
    code = Column(String(20), nullable=False)
    code_type = Column(Enum(CodeType), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100))
    
    # State-specific rules
    state = Column(String(2))  # NULL means universal
    is_state_specific = Column(Boolean, default=False)
    
    # Time requirements for CPT codes
    min_duration = Column(Integer)  # minutes
    max_duration = Column(Integer)  # minutes
    
    # Additional requirements
    modifiers = Column(JSON)  # List of applicable modifiers
    requirements = Column(JSON)  # Additional requirements
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# State rules table
class StateRule(Base):
    __tablename__ = "state_rules"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False)
    
    state = Column(String(2), nullable=False)
    rule_type = Column(String(50), nullable=False)  # telehealth, modifier, pos_code, etc.
    
    # Rule details
    rule_name = Column(String(200), nullable=False)
    rule_description = Column(Text)
    rule_data = Column(JSON)  # Flexible rule data
    
    # Applicability
    service_types = Column(JSON)  # Which service types this applies to
    payer_types = Column(JSON)  # Which payer types this applies to
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Claims table
class Claim(Base):
    __tablename__ = "claims"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    patient_id = Column(String, ForeignKey("patients.id"), nullable=False)
    clinic_id = Column(String, nullable=False)

    # Claim details
    claim_number = Column(String(50), unique=True)
    status = Column(Enum(ClaimStatus), default=ClaimStatus.DRAFT)

    # Codes
    cpt_codes = Column(JSON, nullable=False)
    dsm_codes = Column(JSON)
    icd_codes = Column(JSON)
    modifiers = Column(JSON)

    # Financial
    claim_amount = Column(Float)
    approved_amount = Column(Float)
    patient_responsibility = Column(Float)

    # Insurance
    insurance_claim_id = Column(String(50))
    payer_name = Column(String(200))

    # Dates
    submitted_date = Column(DateTime)
    approved_date = Column(DateTime)
    denied_date = Column(DateTime)

    # Denial/Appeal info
    denial_reason = Column(Text)
    appeal_submitted_date = Column(DateTime)
    appeal_resolution_date = Column(DateTime)
    appeal_outcome = Column(String(50))

    # Additional info
    notes = Column(Text)

    # Store full canonical claim model for complete data preservation
    canonical_claim_json = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    session = relationship("Session", back_populates="claims")
    patient = relationship("Patient", back_populates="claims")


# AI suggestions table (for tracking AI recommendations)
class AISuggestion(Base):
    __tablename__ = "ai_suggestions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False)
    
    # What this suggestion is for
    entity_type = Column(String(50), nullable=False)  # session, claim, pre_auth, etc.
    entity_id = Column(String, nullable=False)
    
    # Suggestion details
    suggestion_type = Column(String(50), nullable=False)  # cpt_code, modifier, pre_auth_required, etc.
    suggested_value = Column(JSON, nullable=False)
    confidence_score = Column(Float)  # 0.0 to 1.0
    
    # Status
    is_accepted = Column(Boolean, default=False)
    is_rejected = Column(Boolean, default=False)
    manual_override = Column(Boolean, default=False)
    
    # Additional info
    reasoning = Column(Text)  # Why this suggestion was made
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Audit log table (for HIPAA compliance)
class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False)
    
    # Who
    user_id = Column(String, ForeignKey("users.id"))
    user_role = Column(String(50))
    
    # What
    action = Column(String(100), nullable=False)  # create, read, update, delete
    entity_type = Column(String(50), nullable=False)  # patient, session, claim, etc.
    entity_id = Column(String, nullable=False)
    
    # When and where
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    
    # Additional details
    old_values = Column(JSON)
    new_values = Column(JSON)
    reason = Column(Text)
    
    # Relationships
    user = relationship("User")
