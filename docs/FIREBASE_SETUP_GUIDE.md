# Firebase/Google Cloud Identity Platform Setup Guide

## Prerequisites
- Google Cloud Platform account
- GCP project created
- Billing enabled on GCP project

---

## Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Add project" or "Create a project"
3. Enter project name (e.g., "pxyc-production")
4. Enable Google Analytics (optional)
5. Click "Create project"

---

## Step 2: Enable Firebase Authentication

1. In Firebase Console, go to **Authentication** (left sidebar)
2. Click "Get started"
3. Enable sign-in methods:
   - **Email/Password**: Enable this
   - **Google**: Enable this (optional, for Google Sign-In)
4. Go to **Settings** → **Project settings**
5. Note down your:
   - Project ID
   - Web API Key

---

## Step 3: Enable Identity Platform (Advanced Features)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your Firebase project
3. Navigate to **Identity Platform** in the menu
4. Click "Enable Identity Platform"
5. This provides:
   - Multi-tenancy support (one tenant per clinic)
   - Advanced password policies
   - Session management
   - Account recovery

---

## Step 4: Create Service Account for Backend

1. In Google Cloud Console, go to **IAM & Admin** → **Service Accounts**
2. Click "Create Service Account"
3. Enter details:
   - Name: `pxyc-backend-service`
   - Description: "Service account for Pxyc backend Firebase Admin SDK"
4. Grant role: **Firebase Admin**
5. Click "Done"
6. Click on the created service account
7. Go to **Keys** tab
8. Click "Add Key" → "Create new key"
9. Choose **JSON** format
10. Download the JSON file
11. **IMPORTANT**: Store this file securely, never commit to git

---

## Step 5: Configure Backend Environment

1. Place the service account JSON file in a secure location:
   ```bash
   # Development
   /home/bisco/github/pxyc/backend/firebase-credentials.json
   
   # Production (use Secret Manager)
   # Store in GCP Secret Manager
   ```

2. Add to `.env`:
   ```bash
   # Firebase Configuration
   FIREBASE_CREDENTIALS_PATH=/path/to/firebase-credentials.json
   # OR for production:
   FIREBASE_CREDENTIALS_JSON='{"type":"service_account",...}'
   
   FIREBASE_PROJECT_ID=your-project-id
   FIREBASE_WEB_API_KEY=your-web-api-key
   ```

3. Update `.gitignore`:
   ```
   firebase-credentials.json
   *-credentials.json
   ```

---

## Step 6: Install Firebase Admin SDK

```bash
cd backend
source venv/bin/activate
pip install firebase-admin
pip freeze > requirements.txt
```

---

## Step 7: Configure Frontend Firebase

1. In Firebase Console, go to **Project Settings**
2. Scroll to "Your apps" section
3. Click "Add app" → Select **Web** (</> icon)
4. Register app name: "Pxyc Web App"
5. Copy the Firebase config object:
   ```javascript
   const firebaseConfig = {
     apiKey: "...",
     authDomain: "...",
     projectId: "...",
     storageBucket: "...",
     messagingSenderId: "...",
     appId: "..."
   };
   ```
6. Add to frontend `.env`:
   ```bash
   REACT_APP_FIREBASE_API_KEY=your-api-key
   REACT_APP_FIREBASE_AUTH_DOMAIN=your-project-id.firebaseapp.com
   REACT_APP_FIREBASE_PROJECT_ID=your-project-id
   REACT_APP_FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
   REACT_APP_FIREBASE_MESSAGING_SENDER_ID=your-sender-id
   REACT_APP_FIREBASE_APP_ID=your-app-id
   ```

---

## Step 8: Configure Password Policies

1. In Firebase Console → **Authentication** → **Settings**
2. Under "User account management":
   - Enable "Email enumeration protection"
   - Set password policy:
     - Minimum 8 characters
     - Require uppercase
     - Require lowercase
     - Require number
     - Require special character
3. Under "Authorized domains":
   - Add your production domain
   - Keep localhost for development

---

## Step 9: Set Up Multi-Tenancy (Optional - For Phase 3)

If you want to use Firebase multi-tenancy (one tenant per clinic):

1. Go to **Identity Platform** in Cloud Console
2. Click "Tenants"
3. Create tenant for each clinic
4. Each tenant gets its own tenant ID
5. Update clinic_config to include tenant IDs

---

## Step 10: Enable Email Templates

1. In Firebase Console → **Authentication** → **Templates**
2. Customize email templates:
   - Password reset
   - Email verification
   - Email change verification
3. Update sender name and email

---

## Step 11: Set Up Logging (For Phase 2)

1. Go to **Cloud Logging** in Google Cloud Console
2. Create log sink for authentication events:
   - Filter: `resource.type="firebase_auth"`
   - Destination: Cloud Storage or BigQuery
3. Set retention policy: 6 years (HIPAA compliance)

---

## Step 12: Production Security Checklist

- [ ] Service account JSON not in version control
- [ ] API keys restricted by domain (production domain only)
- [ ] Email enumeration protection enabled
- [ ] Strong password policy configured
- [ ] Session timeout configured (1 hour recommended)
- [ ] MFA enabled for admin accounts
- [ ] Audit logging enabled
- [ ] Regular security reviews scheduled

---

## Testing Firebase Setup

After setup, test with:

```bash
# Backend test
python test_firebase_connection.py

# Frontend test - should see Firebase initialized in console
npm start
```

---

## Cost Estimates

Firebase Authentication pricing (as of 2024):
- First 50,000 monthly active users: **Free**
- Identity Platform (advanced features): **$0.06 per MAU** after 50 free
- No charge for email/password authentication
- Google Sign-In: No additional cost

Typical small clinic (100 users):
- **Monthly cost**: $0-3

---

## Rollback Plan

If issues occur:
1. Backend falls back to JWT-only authentication
2. Frontend falls back to username/password form
3. No data loss - user credentials in clinic databases remain intact

---

## Next Steps After Setup

Once Firebase is configured:
1. Run Phase 2 migration script (provided separately)
2. Test authentication flow end-to-end
3. Enable additional features:
   - Google Sign-In
   - Password reset emails
   - Email verification
   - MFA (optional)

---

## Support Resources

- [Firebase Auth Docs](https://firebase.google.com/docs/auth)
- [Firebase Admin SDK Python](https://firebase.google.com/docs/admin/setup)
- [Identity Platform Docs](https://cloud.google.com/identity-platform/docs)

