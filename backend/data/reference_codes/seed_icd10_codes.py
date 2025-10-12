"""
Seed ICD-10-CM codes for behavioral health

Common behavioral health diagnosis codes (F01-F99 chapter)
"""

ICD10_CODES = [
    # Depressive Disorders (F32-F33)
    {
        "code": "F329",
        "formatted_code": "F32.9",
        "description": "Major depressive disorder, single episode, unspecified",
        "category_code": "F32",
        "category_description": "Major depressive disorder, single episode",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F331",
        "formatted_code": "F33.1",
        "description": "Major depressive disorder, recurrent, moderate",
        "category_code": "F33",
        "category_description": "Major depressive disorder, recurrent",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F332",
        "formatted_code": "F33.2",
        "description": "Major depressive disorder, recurrent severe without psychotic features",
        "category_code": "F33",
        "category_description": "Major depressive disorder, recurrent",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F339",
        "formatted_code": "F33.9",
        "description": "Major depressive disorder, recurrent, unspecified",
        "category_code": "F33",
        "category_description": "Major depressive disorder, recurrent",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Anxiety Disorders (F40-F41)
    {
        "code": "F410",
        "formatted_code": "F41.0",
        "description": "Panic disorder [episodic paroxysmal anxiety]",
        "category_code": "F41",
        "category_description": "Other anxiety disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F411",
        "formatted_code": "F41.1",
        "description": "Generalized anxiety disorder",
        "category_code": "F41",
        "category_description": "Other anxiety disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F4010",
        "formatted_code": "F40.10",
        "description": "Social anxiety disorder, unspecified",
        "category_code": "F40",
        "category_description": "Phobic anxiety disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Trauma and Stressor-Related Disorders (F43)
    {
        "code": "F4310",
        "formatted_code": "F43.10",
        "description": "Post-traumatic stress disorder, unspecified",
        "category_code": "F43",
        "category_description": "Reaction to severe stress, and adjustment disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F4321",
        "formatted_code": "F43.21",
        "description": "Adjustment disorder with depressed mood",
        "category_code": "F43",
        "category_description": "Reaction to severe stress, and adjustment disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F4322",
        "formatted_code": "F43.22",
        "description": "Adjustment disorder with anxiety",
        "category_code": "F43",
        "category_description": "Reaction to severe stress, and adjustment disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Bipolar Disorders (F31)
    {
        "code": "F3110",
        "formatted_code": "F31.10",
        "description": "Bipolar disorder, current episode manic without psychotic features, unspecified",
        "category_code": "F31",
        "category_description": "Bipolar disorder",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F3181",
        "formatted_code": "F31.81",
        "description": "Bipolar II disorder",
        "category_code": "F31",
        "category_description": "Bipolar disorder",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # ADHD (F90)
    {
        "code": "F909",
        "formatted_code": "F90.9",
        "description": "Attention-deficit hyperactivity disorder, unspecified type",
        "category_code": "F90",
        "category_description": "Attention-deficit hyperactivity disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # OCD (F42)
    {
        "code": "F429",
        "formatted_code": "F42.9",
        "description": "Obsessive-compulsive disorder, unspecified",
        "category_code": "F42",
        "category_description": "Obsessive-compulsive disorder",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Eating Disorders (F50)
    {
        "code": "F5001",
        "formatted_code": "F50.01",
        "description": "Anorexia nervosa, restricting type",
        "category_code": "F50",
        "category_description": "Eating disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F5002",
        "formatted_code": "F50.02",
        "description": "Anorexia nervosa, binge eating/purging type",
        "category_code": "F50",
        "category_description": "Eating disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F502",
        "formatted_code": "F50.2",
        "description": "Bulimia nervosa",
        "category_code": "F50",
        "category_description": "Eating disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Substance Use Disorders (F10-F19)
    {
        "code": "F1020",
        "formatted_code": "F10.20",
        "description": "Alcohol dependence, uncomplicated",
        "category_code": "F10",
        "category_description": "Alcohol related disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F1120",
        "formatted_code": "F11.20",
        "description": "Opioid dependence, uncomplicated",
        "category_code": "F11",
        "category_description": "Opioid related disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F1220",
        "formatted_code": "F12.20",
        "description": "Cannabis dependence, uncomplicated",
        "category_code": "F12",
        "category_description": "Cannabis related disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Schizophrenia (F20)
    {
        "code": "F209",
        "formatted_code": "F20.9",
        "description": "Schizophrenia, unspecified",
        "category_code": "F20",
        "category_description": "Schizophrenia",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F259",
        "formatted_code": "F25.9",
        "description": "Schizoaffective disorder, unspecified",
        "category_code": "F25",
        "category_description": "Schizoaffective disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Personality Disorders (F60)
    {
        "code": "F603",
        "formatted_code": "F60.3",
        "description": "Borderline personality disorder",
        "category_code": "F60",
        "category_description": "Specific personality disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    {
        "code": "F602",
        "formatted_code": "F60.2",
        "description": "Antisocial personality disorder",
        "category_code": "F60",
        "category_description": "Specific personality disorders",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    },
    
    # Unspecified (default/fallback)
    {
        "code": "F99",
        "formatted_code": "F99",
        "description": "Mental disorder, not otherwise specified",
        "category_code": "F99",
        "category_description": "Unspecified mental disorder",
        "chapter": "F01-F99",
        "is_behavioral_health": True
    }
]

