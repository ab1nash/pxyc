#!/bin/bash
set -euo pipefail

# ==============================================================================
# GCP Global HTTPS Load Balancer Setup
# ==============================================================================
#
# Sets up the full load balancer stack for turtlercm.org:
#   - Global static IP
#   - Backend bucket (frontend via Cloud CDN) → GCS
#   - Backend service + Serverless NEG (API) → Cloud Run
#   - URL map: /* → frontend, /api/* → backend
#   - Google-managed SSL certificate
#   - HTTPS + HTTP forwarding rules
#
# Prerequisites:
#   - gcloud CLI installed and authenticated
#   - GCS bucket with frontend build exists
#   - Cloud Run backend service is deployed
#
# Usage: ./scripts/setup_load_balancer.sh

PROJECT_ID="pxyc-prod"
GCS_BUCKET_NAME="pxyc-bucket-1"
CLOUD_RUN_SERVICE="pxyc-backend-prod"
CLOUD_RUN_REGION="us-central1"

IP_ADDRESS_NAME="pxyc-frontend-static-ip"
BACKEND_BUCKET_NAME="pxyc-frontend-backend-bucket"
URL_MAP_NAME="pxyc-frontend-url-map"
HTTP_PROXY_NAME="pxyc-frontend-http-proxy"
HTTPS_PROXY_NAME="pxyc-frontend-https-proxy"
HTTP_FORWARDING_RULE="pxyc-frontend-forwarding-rule"
HTTPS_FORWARDING_RULE="pxyc-frontend-https-forwarding-rule"
SSL_CERT_NAME="pxyc-ssl-cert"
API_BACKEND_SERVICE_NAME="pxyc-api-backend-service"
API_NEG_NAME="pxyc-backend-neg"
DOMAINS="turtlercm.org,www.turtlercm.org"

echo "=============================================="
echo "  Setting up GCP Load Balancer for pxyc-prod"
echo "=============================================="
echo ""

gcloud config set project $PROJECT_ID

echo "--- Step 1/11: Reserving global static IP ---"
gcloud compute addresses create $IP_ADDRESS_NAME --global

STATIC_IP=$(gcloud compute addresses describe $IP_ADDRESS_NAME --global --format="value(address)")
echo "    Static IP: $STATIC_IP"
echo ""

echo "--- Step 2/11: Configuring GCS bucket for SPA routing ---"
gcloud storage buckets update gs://$GCS_BUCKET_NAME \
    --web-main-page-suffix=index.html \
    --web-error-page=index.html
echo ""

echo "--- Step 3/11: Creating backend bucket (frontend + CDN) ---"
gcloud compute backend-buckets create $BACKEND_BUCKET_NAME \
    --gcs-bucket-name=$GCS_BUCKET_NAME \
    --enable-cdn \
    --cache-mode=CACHE_ALL_STATIC
echo ""

echo "--- Step 4/11: Creating backend service (API) ---"
gcloud compute backend-services create $API_BACKEND_SERVICE_NAME \
    --global \
    --load-balancing-scheme=EXTERNAL_MANAGED \
    --protocol=HTTP
echo ""

echo "--- Step 5/11: Creating serverless NEG → Cloud Run ---"
gcloud compute network-endpoint-groups create $API_NEG_NAME \
    --region=$CLOUD_RUN_REGION \
    --network-endpoint-type=serverless \
    --cloud-run-service=$CLOUD_RUN_SERVICE
echo ""

echo "--- Step 6/11: Attaching NEG to backend service ---"
gcloud compute backend-services add-backend $API_BACKEND_SERVICE_NAME \
    --global \
    --network-endpoint-group=$API_NEG_NAME \
    --network-endpoint-group-region=$CLOUD_RUN_REGION
echo ""

echo "--- Step 7/11: Creating URL map with routing rules ---"
gcloud compute url-maps create $URL_MAP_NAME \
    --default-backend-bucket=$BACKEND_BUCKET_NAME

gcloud compute url-maps add-path-matcher $URL_MAP_NAME \
    --default-backend-bucket=$BACKEND_BUCKET_NAME \
    --path-matcher-name=api-path-matcher \
    --path-rules="/api/*=$API_BACKEND_SERVICE_NAME" \
    --new-hosts="*"
echo ""

echo "--- Step 8/11: Creating Google-managed SSL certificate ---"
gcloud compute ssl-certificates create $SSL_CERT_NAME \
    --domains=$DOMAINS \
    --global
echo ""

echo "--- Step 9/11: Creating HTTPS target proxy ---"
gcloud compute target-https-proxies create $HTTPS_PROXY_NAME \
    --url-map=$URL_MAP_NAME \
    --ssl-certificates=$SSL_CERT_NAME
echo ""

echo "--- Step 10/11: Creating HTTP target proxy ---"
gcloud compute target-http-proxies create $HTTP_PROXY_NAME \
    --url-map=$URL_MAP_NAME
echo ""

echo "--- Step 11/11: Creating forwarding rules ---"
echo "    HTTPS (port 443)..."
gcloud compute forwarding-rules create $HTTPS_FORWARDING_RULE \
    --global \
    --target-https-proxy=$HTTPS_PROXY_NAME \
    --address=$IP_ADDRESS_NAME \
    --ports=443

echo "    HTTP (port 80)..."
gcloud compute forwarding-rules create $HTTP_FORWARDING_RULE \
    --global \
    --target-http-proxy=$HTTP_PROXY_NAME \
    --address=$IP_ADDRESS_NAME \
    --ports=80
echo ""

echo "=============================================="
echo "  Load Balancer Setup Complete"
echo "=============================================="
echo ""
echo "  Static IP: $STATIC_IP"
echo ""
echo "  DNS RECORDS NEEDED:"
echo "    A Record: turtlercm.org     → $STATIC_IP"
echo "    A Record: www.turtlercm.org → $STATIC_IP"
echo ""
echo "  SSL certificate will provision in 15-60 min after DNS is set."
echo "  Check status: gcloud compute ssl-certificates describe $SSL_CERT_NAME --global"
echo "=============================================="
