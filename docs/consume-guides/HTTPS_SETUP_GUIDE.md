# HTTPS Setup Guide for Pxyc

This guide documents the process of enabling HTTPS for the Pxyc application hosted on Google Cloud Platform with a static IP address.

**Last Updated:** November 2024  
**Domain:** turtlercm.org  
**Static IP:** <!--our IP-->

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [HTTPS Setup Process](#https-setup-process)
4. [Troubleshooting Common Issues](#troubleshooting-common-issues)
5. [Verification](#verification)
6. [Maintenance](#maintenance)

---

## Overview

Pxyc uses a Google Cloud Global Load Balancer to serve the frontend (from Cloud Storage) and route API requests to the backend (Cloud Run). This guide covers:

- Setting up SSL/TLS certificates for HTTPS
- Configuring the load balancer to handle HTTPS traffic
- Fixing common routing and CORS issues
- Verifying the setup works correctly

**Cost:** Google-managed SSL certificates are **free**. No additional infrastructure costs.

**Time Estimate:** 1-2 hours (including DNS propagation and certificate provisioning)

---

## Prerequisites

Before starting, ensure you have:

1. ✅ **Domain name registered** (e.g., `turtlercm.org`)
2. ✅ **GCP project set up** with load balancer already configured
3. ✅ **Static IP address** assigned to the load balancer
4. ✅ **gcloud CLI installed and authenticated**
5. ✅ **Correct GCP project selected**: `gcloud config set project pxyc-prod`

**Current Configuration:**
- **Project ID:** `pxyc-prod`
- **Region:** `us-central1`
- **Load Balancer URL Map:** `pxyc-frontend-url-map`
- **Backend Service:** `pxyc-api-backend-service`
- **Frontend Bucket:** `pxyc-bucket-1`

---

## HTTPS Setup Process

### Step 1: Create Google-Managed SSL Certificate

Create a managed SSL certificate for your domain(s). Google will automatically provision and renew the certificate.

```bash
gcloud compute ssl-certificates create pxyc-ssl-cert \
    --domains=turtlercm.org,www.turtlercm.org \
    --global
```

**Expected Output:**
```
Created [https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/sslCertificates/pxyc-ssl-cert].
NAME           TYPE     CREATION_TIMESTAMP             EXPIRE_TIME  REGION  MANAGED_STATUS
pxyc-ssl-cert  MANAGED  2025-11-18T17:12:47.517-08:00                       PROVISIONING
    turtlercm.org: PROVISIONING
    www.turtlercm.org: PROVISIONING
```

**Note:** The certificate will show `PROVISIONING` status until DNS is configured and Google verifies domain ownership (15-60 minutes).

### Step 2: Create HTTPS Target Proxy

Create an HTTPS proxy that uses the SSL certificate and your existing URL map.

```bash
gcloud compute target-https-proxies create pxyc-frontend-https-proxy \
    --url-map=pxyc-frontend-url-map \
    --ssl-certificates=pxyc-ssl-cert
```

**Expected Output:**
```
Created [https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/targetHttpsProxies/pxyc-frontend-https-proxy].
NAME                       SSL_CERTIFICATES  URL_MAP                REGION  CERTIFICATE_MAP
pxyc-frontend-https-proxy  pxyc-ssl-cert     pxyc-frontend-url-map
```

### Step 3: Get Your Static IP Address

Find your existing static IP address from the HTTP forwarding rule:

```bash
gcloud compute forwarding-rules list --global
```

**Expected Output:**
```
NAME                           REGION  IP_ADDRESS      IP_PROTOCOL  TARGET
pxyc-frontend-forwarding-rule          <!--our IP-->  TCP          pxyc-frontend-http-proxy
```

Note the `IP_ADDRESS` value (e.g., `<!--our IP-->`).

### Step 4: Create HTTPS Forwarding Rule

Create a forwarding rule for HTTPS traffic on port 443 using the same static IP:

```bash
gcloud compute forwarding-rules create pxyc-frontend-https-forwarding-rule \
    --global \
    --target-https-proxy=pxyc-frontend-https-proxy \
    --address=<!--our IP--> \
    --ports=443
```

**Expected Output:**
```
Created [https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/forwardingRules/pxyc-frontend-https-forwarding-rule].
```

### Step 5: Configure DNS

Point your domain to the static IP address. Add these A records in your DNS provider:

```
A Record: turtlercm.org → <!--our IP-->
A Record: www.turtlercm.org → <!--our IP-->
```

**DNS Propagation:** Changes typically take 5-60 minutes to propagate globally.

### Step 6: Fix URL Map Host Rules (Critical!)

**IMPORTANT:** The load balancer URL map must use a wildcard host matcher (`*`) to route API requests correctly for all domains (IP, domain name, www subdomain).

Check current configuration:
```bash
gcloud compute url-maps describe pxyc-frontend-url-map --global
```

If the host rules only match specific IPs or domains, update them:

**Export current config:**
```bash
gcloud compute url-maps export pxyc-frontend-url-map --global --destination=/tmp/url-map.yaml
```

**Create fixed configuration:**
```bash
cat > /tmp/url-map-fixed.yaml << 'EOF'
defaultService: https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/backendBuckets/pxyc-frontend-backend-bucket
hostRules:
- hosts:
  - '*'
  pathMatcher: api-path-matcher
name: pxyc-frontend-url-map
pathMatchers:
- defaultService: https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/backendBuckets/pxyc-frontend-backend-bucket
  name: api-path-matcher
  pathRules:
  - paths:
    - /api/*
    service: https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/backendServices/pxyc-api-backend-service
EOF
```

**Import the fixed configuration:**
```bash
gcloud compute url-maps import pxyc-frontend-url-map --source=/tmp/url-map-fixed.yaml --global
```

**Verify the update:**
```bash
gcloud compute url-maps describe pxyc-frontend-url-map --global --format="yaml(hostRules,pathMatchers)"
```

**Expected Output:**
```yaml
hostRules:
- hosts:
  - '*'
  pathMatcher: api-path-matcher
pathMatchers:
- defaultService: https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/backendBuckets/pxyc-frontend-backend-bucket
  name: api-path-matcher
  pathRules:
  - paths:
    - /api/*
    service: https://www.googleapis.com/compute/v1/projects/pxyc-prod/global/backendServices/pxyc-api-backend-service
```

### Step 7: Update Backend CORS Configuration

The backend must allow HTTPS origins. Update `backend/main.py`:

**Before:**
```python
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001,http://<!--our IP-->",
)
```

**After:**
```python
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001,http://<!--our IP-->,https://<!--our IP-->,https://turtlercm.org,https://www.turtlercm.org",
)
```

**Deploy the change:**
```bash
git add backend/main.py
git commit -m "fix: Add HTTPS origins to CORS configuration"
git push origin prod
```

This triggers the CI/CD pipeline to redeploy the backend with updated CORS settings.

---

## Troubleshooting Common Issues

### Issue 1: XML Error "POST object expects Content-Type multipart/form-data"

**Symptoms:**
- Login/API calls return XML error from Google Cloud Storage
- Error mentions `multipart/form-data`

**Cause:**
- URL map host rules only match specific IP/domain
- Requests from other domains (e.g., `turtlercm.org`) don't match host rules
- All requests (including `/api/*`) get routed to frontend bucket instead of backend

**Solution:**
- Update URL map to use wildcard host matcher (`*`) as shown in Step 6 above

### Issue 2: CORS Error (400 Bad Request)

**Symptoms:**
- Browser console shows CORS errors
- Network requests fail with 400 status
- Error mentions "preflight" or "CORS policy"

**Cause:**
- Backend CORS configuration doesn't include HTTPS origins
- Browser blocks requests due to CORS policy

**Solution:**
- Update `backend/main.py` CORS configuration (Step 7 above)
- Redeploy backend via CI/CD pipeline

### Issue 3: SSL Certificate Stuck in PROVISIONING

**Symptoms:**
- Certificate shows `PROVISIONING` status for > 1 hour
- HTTPS requests fail with certificate errors

**Possible Causes:**
1. **DNS not configured:** Domain doesn't point to static IP
2. **DNS not propagated:** Changes haven't propagated yet
3. **Wrong IP address:** Domain points to different IP

**Solution:**
1. Verify DNS records:
   ```bash
   dig turtlercm.org +short
   dig www.turtlercm.org +short
   ```
   Both should return `<!--our IP-->`

2. Check certificate status:
   ```bash
   gcloud compute ssl-certificates describe pxyc-ssl-cert --global
   ```

3. Wait for propagation (can take up to 60 minutes)

4. If still stuck after 2 hours, delete and recreate the certificate:
   ```bash
   gcloud compute ssl-certificates delete pxyc-ssl-cert --global
   # Then repeat Step 1
   ```

### Issue 4: Mixed Content Warnings

**Symptoms:**
- Browser shows "Mixed Content" warnings
- Some resources load over HTTP instead of HTTPS

**Cause:**
- Hardcoded HTTP URLs in frontend code or configuration

**Solution:**
- Pxyc frontend uses relative paths (no hardcoded URLs), so this shouldn't occur
- If it does, check for any hardcoded `http://` URLs in:
  - Frontend environment variables
  - API service configurations
  - Third-party resource URLs

---

## Verification

### 1. Check SSL Certificate Status

```bash
gcloud compute ssl-certificates describe pxyc-ssl-cert --global \
    --format="table(name, managed.status, managed.domainStatus)"
```

**Expected Output (when ready):**
```
NAME           STATUS    DOMAIN_STATUS
pxyc-ssl-cert  ACTIVE    {'turtlercm.org': 'ACTIVE', 'www.turtlercm.org': 'ACTIVE'}
```

### 2. Test HTTPS Access

```bash
# Test domain access
curl -I https://turtlercm.org
curl -I https://www.turtlercm.org

# Test API endpoint
curl -I https://turtlercm.org/api/v1/health
```

**Expected:** HTTP 200 or 401 (not certificate errors)

### 3. Verify Load Balancer Configuration

```bash
# Check forwarding rules
gcloud compute forwarding-rules list --global

# Check target proxies
gcloud compute target-https-proxies list

# Check URL map
gcloud compute url-maps describe pxyc-frontend-url-map --global
```

### 4. Test Login Flow

1. Open `https://turtlercm.org` in browser
2. Open browser DevTools → Network tab
3. Attempt to log in
4. Verify:
   - ✅ No CORS errors in console
   - ✅ API calls go to `https://turtlercm.org/api/v1/auth/login`
   - ✅ Login succeeds (or shows proper authentication error, not CORS/400)

### 5. Check Browser Certificate

1. Click the lock icon in browser address bar
2. Verify certificate is valid and issued by "Google Trust Services"
3. Check certificate details show `turtlercm.org` and `www.turtlercm.org`

---

## Maintenance

### Certificate Renewal

Google-managed SSL certificates **automatically renew**. No action required.

### Adding New Domains

To add additional domains to the certificate:

```bash
# Delete existing certificate
gcloud compute ssl-certificates delete pxyc-ssl-cert --global

# Recreate with additional domains
gcloud compute ssl-certificates create pxyc-ssl-cert \
    --domains=turtlercm.org,www.turtlercm.org,newdomain.com \
    --global

# Update target proxy (if needed)
gcloud compute target-https-proxies update pxyc-frontend-https-proxy \
    --ssl-certificates=pxyc-ssl-cert \
    --global
```

### Updating CORS Origins

When adding new domains, update CORS in `backend/main.py`:

```python
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001,http://<!--our IP-->,https://<!--our IP-->,https://turtlercm.org,https://www.turtlercm.org,https://newdomain.com",
)
```

Then commit and push to trigger redeployment.

### Monitoring Certificate Status

Set up alerts for certificate issues:

```bash
# Check certificate status regularly
gcloud compute ssl-certificates describe pxyc-ssl-cert --global \
    --format="value(managed.status)"
```

Consider adding this to a monitoring script or cron job.

### HTTP to HTTPS Redirect (Optional)

To automatically redirect all HTTP traffic to HTTPS, create a separate URL map for HTTP that redirects to HTTPS. This is optional but recommended for production.

**Note:** This guide focuses on HTTPS setup. HTTP redirect can be added later if needed.

---

## Quick Reference Commands

```bash
# Check certificate status
gcloud compute ssl-certificates describe pxyc-ssl-cert --global

# Check forwarding rules
gcloud compute forwarding-rules list --global

# Check URL map
gcloud compute url-maps describe pxyc-frontend-url-map --global

# Test DNS resolution
dig turtlercm.org +short
dig www.turtlercm.org +short

# Test HTTPS endpoint
curl -I https://turtlercm.org/api/v1/health
```

---

## Summary

After completing this guide:

✅ SSL certificate created and provisioned  
✅ HTTPS forwarding rule configured  
✅ URL map routing fixed for all domains  
✅ Backend CORS updated for HTTPS  
✅ DNS configured  
✅ HTTPS access working  

**Total Setup Time:** ~1-2 hours (mostly waiting for DNS/certificate provisioning)  
**Ongoing Maintenance:** Minimal (automatic certificate renewal)

---

## Related Documentation

- [Deployment Guide](./Deployment.md) - General deployment setup
- [GCP Metadata DB Setup](./GCP_METADATA_DB_SETUP.md) - Database configuration
- [Deployment Troubleshooting](./Deployment_Troubleshooting_Log.md) - Common deployment issues

