#!/bin/bash
# Script to check the current Cloud Run service configuration

SERVICE_NAME="pxyc-backend-prod"
REGION="us-central1"

echo "🔍 Checking Cloud Run Service Configuration"
echo "============================================================"
echo ""

echo "📋 Environment Variables (secrets masked):"
echo "----------------------------------------"
gcloud run services describe $SERVICE_NAME \
  --region=$REGION \
  --format="value(spec.template.spec.containers[0].env)" 2>/dev/null | \
  sed -E "s/([:,]'value': ')[^']*password[^']*(')/\1****MASKED****\2/gi" || echo "Failed to get env vars"

echo ""
echo "🔐 Secrets Mounted:"
echo "----------------------------------------"
gcloud run services describe $SERVICE_NAME \
  --region=$REGION \
  --format="value(spec.template.spec.containers[0].env[?valueFrom.secretKeyRef])" 2>/dev/null || echo "Failed to get secrets"

echo ""
echo "🔗 Cloud SQL Instances:"
echo "----------------------------------------"
gcloud run services describe $SERVICE_NAME \
  --region=$REGION \
  --format="value(spec.template.metadata.annotations.run\.googleapis\.com/cloudsql-instances)" 2>/dev/null || echo "Failed to get Cloud SQL instances"

echo ""
echo "============================================================"
echo ""
echo "💡 To see the full service configuration:"
echo "   gcloud run services describe $SERVICE_NAME --region=$REGION"
