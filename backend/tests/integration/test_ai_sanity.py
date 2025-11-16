"""
AI Services Sanity Check
Quick verification that all AI services work
"""
from datetime import datetime
from app.services.ai.cpt_prediction_service import CPTPredictionService
from app.services.ai.diagnosis_prediction_service import DiagnosisPredictionService
from app.services.ai.rules_engine_service import RulesEngineService
from app.services.ai.denial_prediction_service import DenialPredictionService
from app.models.questionnaire import CompositeClinicalNote, StandardizedAssessmentResult
from app.database import get_db_session
from app.services.ai_management_service import AIManagementService


def test_cpt_prediction():
    """Test CPT prediction service"""
    print("Testing CPT Prediction Service...")
    service = CPTPredictionService()
    
    note = CompositeClinicalNote(
        session_id='sanity-test-cpt',
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=45,
        audio_transcript='Patient highly agitated. Family present during session.',
        created_by='test-user',
        clinic_id='test-clinic',
        patient_id='test-patient'
    )
    
    result = service.predict_cpt_codes(note, 'user-123', 'clinic-123')
    
    assert result['success'] == True
    assert len(result['predictions']) >= 1
    
    base_code = [p for p in result['predictions'] if p['type'] == 'base'][0]
    print(f"  ✓ Predicted CPT: {base_code['code']} (confidence: {base_code['confidence']})")
    
    # Should detect 90785
    add_ons = [p for p in result['predictions'] if p['type'] == 'add_on']
    if add_ons:
        print(f"  ✓ Detected add-on: {add_ons[0]['code']}")
    
    return True


def test_diagnosis_prediction():
    """Test diagnosis prediction service"""
    print("\nTesting Diagnosis Prediction Service...")
    service = DiagnosisPredictionService()
    
    note = CompositeClinicalNote(
        session_id='sanity-test-dx',
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=45,
        subjective_report='Patient reports depression and anxiety',
        standardized_assessments=[
            StandardizedAssessmentResult(
                assessment_name='PHQ-9',
                score=16,
                interpretation='Moderately Severe Depression'
            )
        ],
        created_by='test-user',
        clinic_id='test-clinic',
        patient_id='test-patient'
    )
    
    result = service.predict_diagnosis_codes(note, 'user-123', 'clinic-123')
    
    assert result['success'] == True
    assert len(result['predictions']) >= 1
    
    print(f"  ✓ Found {len(result['predictions'])} diagnoses:")
    for pred in result['predictions'][:3]:
        print(f"    - {pred['icd10_code']}: {pred.get('dsm5_description', 'N/A')} ({pred['confidence']:.0%})")
    
    return True


def test_rules_engine():
    """Test rules engine service"""
    print("\nTesting Rules Engine Service...")
    service = RulesEngineService()
    
    result = service.check_compliance(
        cpt_code='90834',
        patient_state='TX',
        payer_name='Aetna',
        is_telehealth=True,
        user_id='user-123',
        clinic_id='clinic-123'
    )
    
    assert result['success'] == True
    
    print(f"  ✓ Compliance check complete")
    print(f"    Compliant: {result['compliant']}")
    print(f"    Required modifiers: {result['required_modifiers']}")
    print(f"    Alerts: {len(result['alerts'])}")
    
    return True


def test_ai_management():
    """Test AI management service"""
    print("\nTesting AI Management Service...")
    db = get_db_session('default_clinic')
    service = AIManagementService(db)
    
    # Get config
    config = service.get_ai_config('default_clinic')
    print(f"  ✓ Config loaded for default_clinic")
    print(f"    CPT enabled: {config.cpt_prediction_enabled}")
    print(f"    Rules enabled: {config.rules_engine_enabled}")
    
    # Track usage
    usage = service.track_usage(
        clinic_id='default_clinic',
        service_name='sanity_check',
        operation='test',
        success=True
    )
    print(f"  ✓ Usage tracking works (record ID: {usage.id})")
    
    db.close()
    return True


def test_denial_prediction():
    """Test denial prediction service"""
    print("\nTesting Denial Prediction Service...")
    service = DenialPredictionService()
    
    result = service.predict_denial_risk(
        cpt_code='90791',
        payer_name='UnitedHealthcare',
        has_preauth=False,
        diagnosis_codes=[],
        user_id='user-123',
        clinic_id='clinic-123'
    )
    
    assert result['success'] == True
    
    print(f"  ✓ Risk prediction complete")
    print(f"    Risk level: {result['risk_level']}")
    print(f"    Probability: {result['denial_probability']}")
    
    return True


if __name__ == '__main__':
    print("=" * 60)
    print("AI SERVICES SANITY CHECK")
    print("=" * 60)
    
    try:
        test_cpt_prediction()
        test_diagnosis_prediction()
        test_rules_engine()
        test_ai_management()
        test_denial_prediction()
        
        print("\n" + "=" * 60)
        print("✅ ALL SANITY CHECKS PASSED")
        print("=" * 60)
        print("\nAI services are ready for production!")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ SANITY CHECK FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        exit(1)

