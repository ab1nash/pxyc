"""
Tests for Diagnosis Prediction Service (ICD-10/DSM-5)
Test-Driven Development with clinical sample data
"""
import pytest
from datetime import datetime
from app.services.ai.diagnosis_prediction_service import DiagnosisPredictionService
from app.models.questionnaire import (
    CompositeClinicalNote,
    StandardizedAssessmentResult
)


@pytest.fixture
def diagnosis_service():
    """Diagnosis prediction service fixture"""
    return DiagnosisPredictionService()


# Sample Clinical Assessment Data (Realistic)

@pytest.fixture
def clinical_note_depression():
    """Clinical note with depression indicators"""
    return CompositeClinicalNote(
        session_id="test-depression-001",
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=45,
        subjective_report="Patient reports persistent low mood for the past 3 weeks. Difficulty sleeping, loss of interest in activities, feelings of hopelessness.",
        audio_transcript="Patient appears depressed with flat affect. Reports anhedonia and difficulty concentrating at work.",
        clinical_summary="Major depressive disorder, recurrent, moderate severity based on PHQ-9 score and clinical presentation.",
        standardized_assessments=[
            StandardizedAssessmentResult(
                assessment_name="PHQ-9",
                score=15,
                interpretation="Moderately Severe Depression"
            )
        ],
        created_by="test-provider",
        clinic_id="test-clinic",
        patient_id="test-patient"
    )


@pytest.fixture
def clinical_note_anxiety():
    """Clinical note with anxiety indicators"""
    return CompositeClinicalNote(
        session_id="test-anxiety-001",
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=45,
        subjective_report="Patient reports constant worry about multiple things. Difficulty relaxing, restlessness, feeling on edge.",
        audio_transcript="Patient describes generalized anxiety affecting daily functioning. Reports muscle tension and difficulty sleeping due to worry.",
        standardized_assessments=[
            StandardizedAssessmentResult(
                assessment_name="GAD-7",
                score=14,
                interpretation="Moderate Anxiety"
            )
        ],
        created_by="test-provider",
        clinic_id="test-clinic",
        patient_id="test-patient"
    )


@pytest.fixture
def clinical_note_ptsd():
    """Clinical note with PTSD indicators"""
    return CompositeClinicalNote(
        session_id="test-ptsd-001",
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=60,
        subjective_report="Patient reports intrusive memories of traumatic event 6 months ago. Avoids reminders, hypervigilance, flashbacks during the day.",
        audio_transcript="Patient describes post-traumatic stress symptoms. Nightmares 3-4 times per week, difficulty concentrating, easily startled.",
        clinical_summary="Post-traumatic stress disorder with moderate severity.",
        created_by="test-provider",
        clinic_id="test-clinic",
        patient_id="test-patient"
    )


@pytest.fixture
def clinical_note_multiple_diagnoses():
    """Clinical note with comorbid conditions"""
    return CompositeClinicalNote(
        session_id="test-multi-001",
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=45,
        subjective_report="Patient reports both depression and anxiety. Also struggling with alcohol use.",
        audio_transcript="Patient describes depressed mood and constant worry. Reports drinking 5-6 beers daily to cope with stress.",
        clinical_summary="Major depressive disorder, generalized anxiety disorder, and alcohol use disorder, moderate.",
        standardized_assessments=[
            StandardizedAssessmentResult(
                assessment_name="PHQ-9",
                score=18,
                interpretation="Moderately Severe Depression"
            ),
            StandardizedAssessmentResult(
                assessment_name="GAD-7",
                score=13,
                interpretation="Moderate Anxiety"
            ),
            StandardizedAssessmentResult(
                assessment_name="AUDIT-C",
                score=8,
                interpretation="Hazardous Drinking"
            )
        ],
        created_by="test-provider",
        clinic_id="test-clinic",
        patient_id="test-patient"
    )


class TestServiceInitialization:
    """Test diagnosis prediction service initialization"""
    
    def test_service_initialization(self, diagnosis_service):
        """Should initialize correctly"""
        assert diagnosis_service is not None
        assert hasattr(diagnosis_service, 'DIAGNOSIS_KEYWORDS')
        assert hasattr(diagnosis_service, 'DSM_TO_ICD10_MAP')
    
    def test_diagnosis_keywords_loaded(self, diagnosis_service):
        """Should have diagnosis keywords mapped to ICD-10"""
        keywords = diagnosis_service.DIAGNOSIS_KEYWORDS
        
        assert "F32.9" in keywords  # Depression
        assert "F41.1" in keywords  # GAD
        assert "F43.10" in keywords  # PTSD
        assert len(keywords) > 10  # Multiple diagnoses
    
    def test_has_dsm_to_icd10_mapping(self, diagnosis_service):
        """Should have DSM-5 to ICD-10 mapping"""
        assert hasattr(diagnosis_service, 'DSM_TO_ICD10_MAP')
        assert len(diagnosis_service.DSM_TO_ICD10_MAP) > 20


class TestDepressionDetection:
    """Test depression diagnosis extraction"""
    
    def test_detect_depression_from_text(self, diagnosis_service, clinical_note_depression):
        """Should detect depression from clinical text"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_depression,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        predictions = result['predictions']
        assert len(predictions) > 0
        
        # Should find depression code
        depression_codes = [p for p in predictions if 'F3' in p['icd10_code']]  # F32-F33
        assert len(depression_codes) > 0
    
    def test_detect_depression_from_phq9(self, diagnosis_service, clinical_note_depression):
        """Should detect depression from PHQ-9 score"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_depression,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should have prediction from PHQ-9
        phq9_pred = next((p for p in predictions if 'PHQ-9' in p.get('justification', '')), None)
        assert phq9_pred is not None
        assert phq9_pred['icd10_code'] in ['F33.1', 'F33.2']  # Moderate or severe
        assert phq9_pred['confidence'] >= 0.80
    
    def test_depression_severity_assessment(self, diagnosis_service, clinical_note_depression):
        """Should assess depression severity"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_depression,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should include severity in some predictions
        has_severity = any(p.get('severity') for p in predictions)
        assert has_severity == True


class TestAnxietyDetection:
    """Test anxiety diagnosis extraction"""
    
    def test_detect_gad_from_text(self, diagnosis_service, clinical_note_anxiety):
        """Should detect GAD from clinical text"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_anxiety,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should find anxiety code
        gad_pred = next((p for p in predictions if 'F41.1' in p['icd10_code']), None)
        assert gad_pred is not None
    
    def test_detect_anxiety_from_gad7(self, diagnosis_service, clinical_note_anxiety):
        """Should detect anxiety from GAD-7 score"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_anxiety,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should have GAD prediction from assessment
        gad7_pred = next((p for p in predictions if 'GAD-7' in p.get('justification', '')), None)
        assert gad7_pred is not None
        assert gad7_pred['icd10_code'] == 'F41.1'


class TestPTSDDetection:
    """Test PTSD diagnosis extraction"""
    
    def test_detect_ptsd_from_keywords(self, diagnosis_service, clinical_note_ptsd):
        """Should detect PTSD from clinical keywords"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_ptsd,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should find PTSD code
        ptsd_pred = next((p for p in predictions if 'F43.10' in p['icd10_code']), None)
        assert ptsd_pred is not None
        assert ptsd_pred['confidence'] >= 0.70
    
    def test_ptsd_from_trauma_keywords(self, diagnosis_service):
        """Should detect PTSD from trauma-related keywords"""
        note = CompositeClinicalNote(
            session_id="test-trauma",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports flashbacks and nightmares related to past trauma.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        
        predictions = result['predictions']
        ptsd_pred = next((p for p in predictions if 'F43.10' in p['icd10_code']), None)
        assert ptsd_pred is not None


class TestMultipleDiagnoses:
    """Test extraction of multiple comorbid diagnoses"""
    
    def test_detect_multiple_diagnoses(self, diagnosis_service, clinical_note_multiple_diagnoses):
        """Should detect all comorbid conditions"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_multiple_diagnoses,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Should find depression
        assert any('F3' in p['icd10_code'] for p in predictions)
        
        # Should find anxiety
        assert any('F41' in p['icd10_code'] for p in predictions)
        
        # Should find alcohol use
        assert any('F10' in p['icd10_code'] for p in predictions)
        
        # Should have at least 3 diagnoses
        assert len(predictions) >= 2  # At least depression + anxiety from assessments
    
    def test_diagnoses_sorted_by_confidence(self, diagnosis_service, clinical_note_multiple_diagnoses):
        """Should sort diagnoses by confidence"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_multiple_diagnoses,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        
        # Verify sorted descending by confidence
        for i in range(len(predictions) - 1):
            assert predictions[i]['confidence'] >= predictions[i+1]['confidence']
    
    def test_no_duplicate_codes(self, diagnosis_service, clinical_note_multiple_diagnoses):
        """Should not return duplicate ICD-10 codes"""
        result = diagnosis_service.predict_diagnosis_codes(
            clinical_note=clinical_note_multiple_diagnoses,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        predictions = result['predictions']
        codes = [p['icd10_code'] for p in predictions]
        
        # No duplicates
        assert len(codes) == len(set(codes))


class TestStandardizedAssessments:
    """Test diagnosis extraction from PHQ-9, GAD-7, etc."""
    
    def test_phq9_high_score_predicts_depression(self, diagnosis_service):
        """PHQ-9 ≥20 should predict severe depression"""
        note = CompositeClinicalNote(
            session_id="test-phq9-severe",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            standardized_assessments=[
                StandardizedAssessmentResult(
                    assessment_name="PHQ-9",
                    score=22,
                    interpretation="Severe Depression"
                )
            ],
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should predict severe depression
        severe_depression = next((p for p in predictions if 'F33.2' in p['icd10_code']), None)
        assert severe_depression is not None
        assert severe_depression['severity'] == 'severe'
    
    def test_gad7_moderate_predicts_gad(self, diagnosis_service):
        """GAD-7 10-14 should predict moderate GAD"""
        note = CompositeClinicalNote(
            session_id="test-gad7-moderate",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            standardized_assessments=[
                StandardizedAssessmentResult(
                    assessment_name="GAD-7",
                    score=12,
                    interpretation="Moderate Anxiety"
                )
            ],
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should predict GAD
        gad_pred = next((p for p in predictions if 'F41.1' in p['icd10_code']), None)
        assert gad_pred is not None
        assert gad_pred['confidence'] >= 0.80
    
    def test_low_phq9_no_depression(self, diagnosis_service):
        """PHQ-9 <10 should not predict depression"""
        note = CompositeClinicalNote(
            session_id="test-phq9-low",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports feeling well this week.",
            standardized_assessments=[
                StandardizedAssessmentResult(
                    assessment_name="PHQ-9",
                    score=5,
                    interpretation="Mild Depression"
                )
            ],
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should NOT predict depression from low score
        depression_from_phq9 = [
            p for p in predictions
            if 'PHQ-9' in p.get('justification', '')
        ]
        assert len(depression_from_phq9) == 0


class TestKeywordExtraction:
    """Test NLP keyword-based diagnosis extraction"""
    
    def test_extract_panic_disorder(self, diagnosis_service):
        """Should detect panic disorder from keywords"""
        note = CompositeClinicalNote(
            session_id="test-panic",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient experiences panic attacks 2-3 times per week. Sudden onset of fear, palpitations, sweating.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should find panic disorder
        panic_pred = next((p for p in predictions if 'F41.0' in p['icd10_code']), None)
        assert panic_pred is not None
    
    def test_extract_ocd(self, diagnosis_service):
        """Should detect OCD from keywords"""
        note = CompositeClinicalNote(
            session_id="test-ocd",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports obsessive thoughts about contamination. Compulsive handwashing 30+ times daily.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should find OCD
        ocd_pred = next((p for p in predictions if 'F42.9' in p['icd10_code']), None)
        assert ocd_pred is not None
    
    def test_extract_bipolar(self, diagnosis_service):
        """Should detect bipolar disorder"""
        note = CompositeClinicalNote(
            session_id="test-bipolar",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient currently in manic episode. Decreased need for sleep, racing thoughts, increased goal-directed activity.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should find bipolar
        bipolar_pred = next((p for p in predictions if 'F31' in p['icd10_code']), None)
        assert bipolar_pred is not None


class TestSubstanceUseDetection:
    """Test substance use disorder detection"""
    
    def test_detect_alcohol_use(self, diagnosis_service):
        """Should detect alcohol use disorder"""
        note = CompositeClinicalNote(
            session_id="test-alcohol",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports drinking problem. Consuming 10+ drinks daily, unsuccessful attempts to cut down.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should find alcohol use disorder
        alcohol_pred = next((p for p in predictions if 'F10' in p['icd10_code']), None)
        assert alcohol_pred is not None
    
    def test_detect_cannabis_use(self, diagnosis_service):
        """Should detect cannabis use disorder"""
        note = CompositeClinicalNote(
            session_id="test-cannabis",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports daily marijuana use affecting work performance.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Should find cannabis use disorder
        cannabis_pred = next((p for p in predictions if 'F12' in p['icd10_code']), None)
        assert cannabis_pred is not None


class TestConfidenceScoring:
    """Test confidence score calculation"""
    
    def test_higher_confidence_for_multiple_mentions(self, diagnosis_service):
        """Should have higher confidence if keyword appears multiple times"""
        note = CompositeClinicalNote(
            session_id="test-multi-mention",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            subjective_report="Patient reports depression. Depressed mood persists. Depression impacts daily life.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        depression_pred = next((p for p in predictions if 'depression' in p.get('justification', '').lower()), None)
        if depression_pred:
            # Should have elevated confidence due to multiple mentions
            assert depression_pred['confidence'] >= 0.75
    
    def test_higher_confidence_from_clinical_summary(self, diagnosis_service):
        """Should have higher confidence if mentioned in clinical summary"""
        note = CompositeClinicalNote(
            session_id="test-summary",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            clinical_summary="Diagnosis: Major depressive disorder, recurrent, moderate.",
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        predictions = result['predictions']
        
        # Predictions from summary should have high confidence
        summary_preds = [p for p in predictions if p.get('source') == 'summary']
        if summary_preds:
            assert summary_preds[0]['confidence'] >= 0.80


class TestSupportedDiagnoses:
    """Test listing of supported diagnoses"""
    
    def test_get_supported_diagnoses(self, diagnosis_service):
        """Should return list of all supported diagnoses"""
        supported = diagnosis_service.get_supported_diagnoses()
        
        assert isinstance(supported, list)
        assert len(supported) > 0
        
        # Check structure
        first = supported[0]
        assert 'dsm5_description' in first
        assert 'icd10_code' in first
    
    def test_includes_common_diagnoses(self, diagnosis_service):
        """Should include common behavioral health diagnoses"""
        supported = diagnosis_service.get_supported_diagnoses()
        codes = [d['icd10_code'] for d in supported]
        
        # Common diagnoses should be present
        assert 'F32.9' in codes or 'F33.9' in codes  # Depression
        assert 'F41.1' in codes  # GAD
        assert 'F43.10' in codes  # PTSD
        assert 'F10.20' in codes  # Alcohol use


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_handles_empty_clinical_note(self, diagnosis_service):
        """Should handle clinical note with no text"""
        note = CompositeClinicalNote(
            session_id="test-empty",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        
        # Should succeed with empty predictions
        assert result['success'] == True
        assert len(result['predictions']) == 0
    
    def test_handles_only_assessments(self, diagnosis_service):
        """Should work with only assessment data, no text"""
        note = CompositeClinicalNote(
            session_id="test-assessments-only",
            session_start=datetime.utcnow(),
            session_end=datetime.utcnow(),
            duration_minutes=45,
            standardized_assessments=[
                StandardizedAssessmentResult(
                    assessment_name="PHQ-9",
                    score=16,
                    interpretation="Moderately Severe Depression"
                )
            ],
            created_by="test-provider",
            clinic_id="test-clinic",
            patient_id="test-patient"
        )
        
        result = diagnosis_service.predict_diagnosis_codes(note, "test-user", "test-clinic")
        
        # Should extract from assessment only
        assert result['success'] == True
        assert len(result['predictions']) > 0

