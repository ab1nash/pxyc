"""
API dependencies for FastAPI endpoints

DEPRECATED: This file is deprecated. Use app.core.auth_core.auth_middleware instead.

The get_current_clinic_id() function has been replaced by the AuthContext system.
All API endpoints should now use:
  - get_current_auth_context() to get the authenticated user's context
  - get_db_for_auth_context() to get the database session for the user's clinic

See IMPLEMENTATION_SUMMARY.md for migration details.
"""

import warnings


def get_current_clinic_id() -> str:
    """
    DEPRECATED: Use get_current_auth_context() instead.

    This function is kept only for backwards compatibility and will be removed in a future version.
    All new code should use the AuthContext system from app.core.auth_core.auth_middleware.
    """
    warnings.warn(
        "get_current_clinic_id() is deprecated. Use get_current_auth_context() instead.",
        DeprecationWarning,
        stacklevel=2,
    )
    return "default_clinic"
