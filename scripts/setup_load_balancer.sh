#!/bin/bash

# ==============================================================================
# Google Cloud Load Balancer Setup for a Single-Page Application (SPA)
# ==============================================================================
#
# This script configures a global external HTTP Load Balancer to serve a frontend
# from a Google Cloud Storage bucket and route API traffic to a backend service
# (like Cloud Run).
#
# Prerequisites:
# 1. A Google Cloud Storage bucket containing the frontend build.
# 2. A deployed backend service (e.g., Cloud Run).
# 3. `gcloud` CLI installed and authenticated, with the correct project set.
#    (gcloud config set project YOUR_PROJECT_ID)

# --- Configuration ---
# Replace these with your specific resource names.

# Your Google Cloud Project ID
PROJECT_ID="pxyc-prod"

# The name of the GCS bucket where your frontend is stored
GCS_BUCKET_NAME="pxyc-bucket-1"

# The name of your backend Cloud Run service
CLOUD_RUN_SERVICE="pxyc-backend-prod"

# The region where your Cloud Run service is deployed
CLOUD_RUN_REGION="us-central1"

# A static IP address for the frontend (optional, but recommended)
# If you don't have one, create it first:
# gcloud compute addresses create pxyc-frontend-static-ip --global
# Then put the name here:
IP_ADDRESS_NAME="pxyc-frontend-static-ip" # You may need to create this first

# --- Resource Naming ---
# Choose consistent names for the resources that will be created.

BACKEND_BUCKET_NAME="pxyc-frontend-backend-bucket"
URL_MAP_NAME="pxyc-frontend-url-map"
HTTP_PROXY_NAME="pxyc-frontend-http-proxy"
FORWARDING_RULE_NAME="pxyc-frontend-forwarding-rule"

API_BACKEND_SERVICE_NAME="pxyc-api-backend-service"
API_NEG_NAME="pxyc-backend-neg"


# --- Script ---

echo "Setting active project to $PROJECT_ID..."
gcloud config set project $PROJECT_ID

echo "--- Step 1: Configuring GCS Bucket for SPA Routing ---"
# Configure the GCS bucket to serve index.html for all paths (required for React Router)
gcloud storage buckets update gs://$GCS_BUCKET_NAME \
    --web-main-page-suffix=index.html \
    --web-error-page=index.html

echo "--- Step 2: Creating Backend Bucket for Frontend ---"
gcloud compute backend-buckets create $BACKEND_BUCKET_NAME \
    --gcs-bucket-name=$GCS_BUCKET_NAME \
    --enable-cdn \
    --cache-mode=CACHE_ALL_STATIC

echo "--- Step 3: Creating Backend Service for API ---"
# Use HTTPS for end-to-end encryption (important for HIPAA compliance)
gcloud compute backend-services create $API_BACKEND_SERVICE_NAME \
    --global \
    --load-balancing-scheme=EXTERNAL_MANAGED \
    --protocol=HTTPS

echo "--- Step 4: Creating Serverless NEG for Cloud Run ---"
gcloud compute network-endpoint-groups create $API_NEG_NAME \
    --region=$CLOUD_RUN_REGION \
    --network-endpoint-type=serverless \
    --cloud-run-service=$CLOUD_RUN_SERVICE

echo "--- Step 5: Connecting NEG to API Backend Service ---"
gcloud compute backend-services add-backend $API_BACKEND_SERVICE_NAME \
    --global \
    --network-endpoint-group=$API_NEG_NAME \
    --network-endpoint-group-region=$CLOUD_RUN_REGION

echo "--- Step 6: Creating the URL Map with Routing Rules ---"
# First, create a basic URL map pointing to the frontend bucket as the default
gcloud compute url-maps create $URL_MAP_NAME \
    --default-backend-bucket=$BACKEND_BUCKET_NAME

# Next, add the path matcher to route API traffic
gcloud compute url-maps add-path-matcher $URL_MAP_NAME \
    --default-backend-bucket=$BACKEND_BUCKET_NAME \
    --path-matcher-name=api-path-matcher \
    --path-rules='/api/*='$API_BACKEND_SERVICE_NAME

echo "--- Step 7: Creating the HTTP Target Proxy ---"
gcloud compute target-http-proxies create $HTTP_PROXY_NAME \
    --url-map=$URL_MAP_NAME

echo "--- Step 8: Creating the Global Forwarding Rule (Public IP) ---"
# This step creates the public IP and connects it to the proxy.
# If you created a static IP, reference it here.
gcloud compute forwarding-rules create $FORWARDING_RULE_NAME \
    --global \
    --target-http-proxy=$HTTP_PROXY_NAME \
    --ports=80 \
    # --address=$IP_ADDRESS_NAME # Uncomment this line if you are using a pre-created static IP

echo "✅ Load balancer setup complete!"
echo "It may take 5-10 minutes for the configuration to fully propagate."
echo ""
echo "You can find the IP address by running:"
echo "gcloud compute forwarding-rules describe $FORWARDING_RULE_NAME --global"
echo ""
echo "📝 Note: The GCS bucket is configured for SPA routing (React Router support)"
echo "   All non-existent paths will return index.html, allowing client-side routing."
