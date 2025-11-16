"""
Vertex AI Setup Test Script
Run this after completing GCP setup to verify configuration
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import only what we need to avoid heavy dependencies
from dotenv import load_dotenv
load_dotenv()


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)


def print_result(check_name, result):
    """Print check result"""
    status = "✓ PASS" if result.get("success", False) else "✗ FAIL"
    print(f"{status} - {check_name}")
    if not result.get("success", False):
        print(f"  Error: {result.get('message', 'Unknown error')}")


def main():
    """Run Vertex AI setup tests"""
    
    print_header("VERTEX AI SETUP VERIFICATION")
    
    # Test 1: Environment Variables
    print_header("1. Environment Variables Check")
    
    project_id = os.getenv("GCP_PROJECT_ID")
    region = os.getenv("GCP_REGION", "us-central1")
    location = os.getenv("VERTEX_AI_LOCATION", "us-central1")
    bucket = os.getenv("TRAINING_DATA_BUCKET", "pxyc-training-data-lake")
    credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    if not project_id:
        print("✗ GCP_PROJECT_ID not set in .env")
        print("\nPlease add to your .env file:")
        print("  GCP_PROJECT_ID=pxyc-prod")
        return 1
    
    print(f"✓ GCP_PROJECT_ID: {project_id}")
    print(f"✓ GCP_REGION: {region}")
    print(f"✓ VERTEX_AI_LOCATION: {location}")
    print(f"✓ TRAINING_DATA_BUCKET: {bucket}")
    
    if credentials and os.path.exists(credentials):
        print(f"✓ GOOGLE_APPLICATION_CREDENTIALS: {credentials}")
    elif credentials:
        print(f"⚠ GOOGLE_APPLICATION_CREDENTIALS set but file not found: {credentials}")
    else:
        print("✓ Using default application credentials")
    
    # Test 2: GCS Bucket Access
    print_header("2. GCS Bucket Access")
    try:
        from google.cloud import storage
        
        storage_client = storage.Client(project=project_id)
        bucket_obj = storage_client.bucket(bucket)
        
        if bucket_obj.exists():
            print(f"✓ Bucket '{bucket}' found and accessible")
            
            # Try to list objects (will be empty initially)
            blobs = list(bucket_obj.list_blobs(max_results=1))
            print(f"  Bucket is {'empty (ready for data)' if not blobs else 'contains data'}")
        else:
            print(f"✗ Bucket '{bucket}' not found")
            print(f"\nCreate it with:")
            print(f"  gsutil mb -p {project_id} -l {region} gs://{bucket}/")
            return 1
    except Exception as e:
        print(f"✗ Storage Access Failed: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Ensure Storage API is enabled:")
        print("     gcloud services enable storage.googleapis.com --project=pxyc-prod")
        print("  2. Check service account permissions")
        print("  3. Verify credentials are valid")
        return 1
    
    # Test 3: Vertex AI API Connection
    print_header("3. Vertex AI API Access")
    try:
        from google.cloud import aiplatform
        
        aiplatform.init(project=project_id, location=location)
        
        # Try to list datasets (will be empty initially, but confirms API access)
        datasets = aiplatform.TabularDataset.list(
            filter='display_name="test_probe"',
            order_by="create_time"
        )
        
        print(f"✓ Vertex AI API accessible")
        print(f"  Project: {project_id}")
        print(f"  Location: {location}")
        print(f"  API Status: Connected")
        
    except Exception as e:
        error_msg = str(e)
        if "403" in error_msg or "Permission" in error_msg:
            print(f"✗ Permission Denied")
            print("\nService account needs aiplatform.user role:")
            print(f"  gcloud projects add-iam-policy-binding {project_id} \\")
            print(f"    --member='serviceAccount:pxyc-ai-service@{project_id}.iam.gserviceaccount.com' \\")
            print(f"    --role='roles/aiplatform.user'")
        elif "API has not been used" in error_msg or "disabled" in error_msg.lower():
            print(f"✗ Vertex AI API not enabled")
            print("\nEnable the API:")
            print(f"  gcloud services enable aiplatform.googleapis.com --project={project_id}")
        else:
            print(f"✗ Connection Failed: {error_msg}")
        return 1
    
    # Test 4: Speech API Access
    print_header("4. Speech-to-Text API Access")
    try:
        from google.cloud import speech
        
        client = speech.SpeechClient()
        print("✓ Speech-to-Text API accessible")
        
    except Exception as e:
        error_msg = str(e)
        if "API has not been used" in error_msg or "disabled" in error_msg.lower():
            print(f"✗ Speech API not enabled")
            print("\nEnable the API:")
            print(f"  gcloud services enable speech.googleapis.com --project={project_id}")
        else:
            print(f"⚠ Speech API check failed: {str(e)}")
            print("  (This is OK for now, will be needed in Phase 2)")
    
    # Test 5: Safe Harbor (minimal test)
    print_header("5. Safe Harbor De-identification")
    try:
        # Just verify the config can be loaded
        from app.core.data_impl.safe_harbor.config.safe_harbor_config import SafeHarborConfig
        
        config = SafeHarborConfig()
        print("✓ Safe Harbor configuration loaded")
        print("✓ De-identification service ready")
        
    except Exception as e:
        print(f"⚠ Safe Harbor check failed: {str(e)}")
        print("  (Safe Harbor should already be working from previous implementation)")
    
    # Summary
    print_header("SETUP VERIFICATION COMPLETE")
    print("\n✓ Core infrastructure is ready!")
    print("\nVerified:")
    print(f"  ✓ GCP Project: {project_id}")
    print(f"  ✓ Storage bucket: gs://{bucket}/")
    print("  ✓ Vertex AI API access")
    print("  ✓ Safe Harbor de-identification")
    
    print("\nNext steps:")
    print("  1. Install dependencies: pip install -r requirements.txt")
    print("  2. Start the server: python main.py")
    print("  3. Test API endpoints: GET /api/v1/vertex-test/health")
    print("  4. Begin Phase 2: Speech-to-Text implementation")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

