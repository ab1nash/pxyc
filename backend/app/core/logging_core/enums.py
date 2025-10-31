from enum import Enum


class LogAction(str, Enum):
    """User activity log action types"""
    # Authentication & Authorization
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILED = "login_failed"
    LOGOUT = "logout"
    PASSWORD_CHANGED = "password_changed"
    PASSWORD_RESET_REQUESTED = "password_reset_requested"
    PASSWORD_RESET_COMPLETED = "password_reset_completed"
    TOKEN_REFRESHED = "token_refreshed"

    # Authorization Violations
    PRIVILEGE_BREACH_ATTEMPT = "privilege_breach_attempt"
    UNAUTHORIZED_ACCESS_ATTEMPT = "unauthorized_access_attempt"

    # User Management
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    USER_ACTIVATED = "user_activated"
    USER_DEACTIVATED = "user_deactivated"

    # Data Access - Patients
    PATIENT_VIEWED = "patient_viewed"
    PATIENT_CREATED = "patient_created"
    PATIENT_UPDATED = "patient_updated"
    PATIENT_DELETED = "patient_deleted"
    PATIENT_SEARCH = "patient_search"

    # Data Access - Sessions
    SESSION_VIEWED = "session_viewed"
    SESSION_CREATED = "session_created"
    SESSION_UPDATED = "session_updated"
    SESSION_DELETED = "session_deleted"

    # Data Access - Claims
    CLAIM_VIEWED = "claim_viewed"
    CLAIM_CREATED = "claim_created"
    CLAIM_UPDATED = "claim_updated"
    CLAIM_DELETED = "claim_deleted"
    CLAIM_SUBMITTED = "claim_submitted"

    # Safe Data Harbor Access
    SDH_DATA_ACCESSED = "sdh_data_accessed"
    SDH_DATA_ANONYMIZED = "sdh_data_anonymized"
    SDH_DATA_EXPORTED = "sdh_data_exported"

    # AI Operations
    AI_REQUEST = "ai_request"
    AI_RESPONSE = "ai_response"
    AI_ERROR = "ai_error"
    AI_MODEL_PREDICTION = "ai_model_prediction"
    AI_SUGGESTION_ACCEPTED = "ai_suggestion_accepted"
    AI_SUGGESTION_REJECTED = "ai_suggestion_rejected"

    # System Events
    SYSTEM_EVENT = "system_event"

    # Policy & Configuration Changes
    POLICY_UPDATED = "policy_updated"
    FIREWALL_RULE_CHANGED = "firewall_rule_changed"
    CONFIG_UPDATED = "config_updated"

    # Data Export
    DATA_EXPORTED = "data_exported"
    REPORT_GENERATED = "report_generated"

    # System Events
    SYSTEM_ERROR = "system_error"
    API_ERROR = "api_error"


class LogSeverity(str, Enum):
    """Log severity levels matching GCP Cloud Logging"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    NOTICE = "NOTICE"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    ALERT = "ALERT"
    EMERGENCY = "EMERGENCY"
