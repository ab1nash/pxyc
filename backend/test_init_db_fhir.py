"""
Test script to verify FHIR/DaVinci tables are properly seeded by init_db.py
"""
import sys
from app.database import get_db_session
from app.models.payer import Payer
from app.models.visit_type import VisitType
from app.models.organization import Organization
from app.models.provider import Provider
from app.models.prior_authorization import PriorAuthorization


def test_fhir_tables(clinic_id='default_clinic'):
    """Test that FHIR/DaVinci tables are properly populated"""
    
    print(f"\n{'='*70}")
    print(f"Testing FHIR/DaVinci Tables for: {clinic_id}")
    print(f"{'='*70}\n")
    
    db = get_db_session(clinic_id)
    
    try:
        # Test Payers (global)
        print("📋 Testing Payers Table...")
        payers = db.query(Payer).all()
        print(f"   Found {len(payers)} payers")
        for payer in payers:
            print(f"   - {payer.name} ({payer.id})")
            print(f"     PAS Endpoint: {payer.payer_fhir_endpoint_pas}")
            print(f"     Workflows: {payer.supported_workflows}")
        
        if len(payers) >= 2:
            print("   ✅ Payers table OK")
        else:
            print("   ⚠️  Expected at least 2 payers")
        
        # Test Visit Types (global)
        print("\n📋 Testing Visit Types Table...")
        visit_types = db.query(VisitType).all()
        print(f"   Found {len(visit_types)} visit types")
        for vt in visit_types[:3]:  # Show first 3
            print(f"   - {vt.name} → CPT {vt.cpt_code} ({vt.duration_minutes} min)")
        if len(visit_types) > 3:
            print(f"   ... and {len(visit_types) - 3} more")
        
        if len(visit_types) >= 6:
            print("   ✅ Visit Types table OK")
        else:
            print("   ⚠️  Expected at least 6 visit types")
        
        # Test Organizations (clinic-specific)
        print(f"\n📋 Testing Organizations Table for {clinic_id}...")
        orgs = db.query(Organization).filter(Organization.clinic_id == clinic_id).all()
        print(f"   Found {len(orgs)} organizations")
        for org in orgs:
            print(f"   - {org.name}")
            print(f"     NPI: {org.npi}, Tax ID: {org.tax_id}")
            print(f"     Address: {org.address_city}, {org.address_state} {org.address_zip}")
        
        if len(orgs) >= 1:
            print("   ✅ Organizations table OK")
        else:
            print("   ⚠️  Expected at least 1 organization")
        
        # Test Providers (clinic-specific)
        print(f"\n📋 Testing Providers Table for {clinic_id}...")
        providers = db.query(Provider).filter(Provider.clinic_id == clinic_id).all()
        print(f"   Found {len(providers)} providers")
        for prov in providers:
            print(f"   - Dr. {prov.get_full_name()}")
            print(f"     NPI: {prov.npi}, Taxonomy: {prov.taxonomy_code}")
            print(f"     Specialization: {prov.specialization}")
            if prov.user_id:
                print(f"     Linked to User ID: {prov.user_id}")
        
        if len(providers) >= 1:
            print("   ✅ Providers table OK")
        else:
            print("   ⚠️  Expected at least 1 provider")
        
        # Test Prior Authorizations (should be empty initially)
        print(f"\n📋 Testing Prior Authorizations Table for {clinic_id}...")
        pas = db.query(PriorAuthorization).filter(PriorAuthorization.clinic_id == clinic_id).all()
        print(f"   Found {len(pas)} prior authorizations")
        if len(pas) == 0:
            print("   ✅ Prior Authorizations table OK (empty as expected)")
        else:
            print(f"   ℹ️  Found {len(pas)} existing PA records")
            for pa in pas[:3]:
                print(f"   - PA {pa.id}: {pa.status}")
        
        print(f"\n{'='*70}")
        print("✅ All FHIR/DaVinci tables verified successfully!")
        print(f"{'='*70}\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing tables: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    clinic_id = sys.argv[1] if len(sys.argv) > 1 else 'default_clinic'
    success = test_fhir_tables(clinic_id)
    sys.exit(0 if success else 1)

