"""
Seed Place of Service (POS) codes

Standard POS codes used in behavioral health billing
"""

POS_CODES = [
    {
        "pos_code": "02",
        "description": "Telehealth Provided Other than in Patient's Home",
        "category": "Telehealth",
        "typical_use_cases": "Patient participating in telehealth from workplace, school, or other location"
    },
    {
        "pos_code": "03",
        "description": "School",
        "category": "Facility",
        "typical_use_cases": "Services provided in a school setting"
    },
    {
        "pos_code": "10",
        "description": "Telehealth Provided in Patient's Home",
        "category": "Telehealth",
        "typical_use_cases": "Patient participating in telehealth from their private residence"
    },
    {
        "pos_code": "11",
        "description": "Office",
        "category": "Outpatient",
        "typical_use_cases": "Services in a physician's or mental health professional's office"
    },
    {
        "pos_code": "12",
        "description": "Home",
        "category": "Home-Based",
        "typical_use_cases": "In-person services provided at patient's private residence"
    },
    {
        "pos_code": "22",
        "description": "On Campus-Outpatient Hospital",
        "category": "Hospital",
        "typical_use_cases": "Services in hospital outpatient department"
    },
    {
        "pos_code": "53",
        "description": "Community Mental Health Center",
        "category": "Community",
        "typical_use_cases": "Services in a community mental health center"
    },
    {
        "pos_code": "99",
        "description": "Other Place of Service",
        "category": "Other",
        "typical_use_cases": "Other unlisted service locations"
    }
]

