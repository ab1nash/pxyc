"""
Seed CPT codes for behavioral health services

Populates the medical_service_codes with common behavioral health CPT codes
"""

CPT_CODES = [
    # Diagnostic Evaluation
    {
        "code": "90791",
        "description": "Psychiatric diagnostic evaluation",
        "service_type": "Diagnostic Evaluation",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    {
        "code": "90792",
        "description": "Psychiatric diagnostic evaluation with medical services",
        "service_type": "Diagnostic Evaluation",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    
    # Individual Psychotherapy
    {
        "code": "90832",
        "description": "Psychotherapy, 30 minutes with patient",
        "service_type": "Individual Psychotherapy",
        "min_duration_minutes": 16,
        "max_duration_minutes": 37,
        "is_add_on_code": False,
        "requires_modifier_logic": True
    },
    {
        "code": "90834",
        "description": "Psychotherapy, 45 minutes with patient",
        "service_type": "Individual Psychotherapy",
        "min_duration_minutes": 38,
        "max_duration_minutes": 52,
        "is_add_on_code": False,
        "requires_modifier_logic": True
    },
    {
        "code": "90837",
        "description": "Psychotherapy, 60 minutes with patient",
        "service_type": "Individual Psychotherapy",
        "min_duration_minutes": 53,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": True
    },
    
    # Family Therapy
    {
        "code": "90846",
        "description": "Family psychotherapy (without patient present)",
        "service_type": "Family Therapy",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    {
        "code": "90847",
        "description": "Family psychotherapy (conjoint with patient present)",
        "service_type": "Family Therapy",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    
    # Group Therapy
    {
        "code": "90853",
        "description": "Group psychotherapy (other than of a multiple-family group)",
        "service_type": "Group Therapy",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    
    # Crisis Intervention
    {
        "code": "90839",
        "description": "Psychotherapy for crisis; first 60 minutes",
        "service_type": "Crisis Intervention",
        "min_duration_minutes": 30,
        "max_duration_minutes": 74,
        "is_add_on_code": False,
        "requires_modifier_logic": False
    },
    {
        "code": "90840",
        "description": "Psychotherapy for crisis; each additional 30 minutes",
        "service_type": "Crisis Intervention",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": True,
        "requires_modifier_logic": False
    },
    
    # Add-on Codes
    {
        "code": "90785",
        "description": "Interactive complexity (add-on code)",
        "service_type": "Add-On",
        "min_duration_minutes": 0,
        "max_duration_minutes": 999,
        "is_add_on_code": True,
        "requires_modifier_logic": False
    }
]

