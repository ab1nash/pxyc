# Quick Start: Authentication System

Get up and running with the new authentication system in 5 minutes.

## Prerequisites

- Python 3.10+ with venv activated
- Node.js 16+ and npm
- Existing Pxyc installation

---

## Step 1: Update Backend Dependencies

```bash
cd /home/bisco/github/pxyc/backend
source venv/bin/activate
pip install python-jose[cryptography] passlib[bcrypt]
```

---

## Step 2: Configure Environment

Generate a secure JWT secret key:

```bash
python3 << EOF
import secrets
print(f"JWT_SECRET_KEY={secrets.token_urlsafe(32)}")
EOF
```

Add the output to your `.env` file (or create from `env.example`):

```bash
# Add these lines to backend/.env
JWT_SECRET=your-generated-secret-from-above
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
METADATA_DB_URL=sqlite:///pxyc_metadata.db
```

---

## Step 3: Initialize Authentication System

```bash
# From backend/ directory
python init_auth_system.py --all
```

This will:
- ✅ Create metadata database
- ✅ Sync existing users to central registry
- ✅ Create default admin user for each clinic

**Default credentials created**:
- Username: `admin`
- Password: `admin123`
- ⚠️ **CHANGE THIS IMMEDIATELY IN PRODUCTION**

---

## Step 4: Start Backend

```bash
python main.py
```

You should see:
```
✅ Metadata database initialized
🚀 Starting Pxyc - Behavioral Health RCM Platform
🌐 Starting server on 0.0.0.0:8001
```

---

## Step 5: Start Frontend

```bash
cd /home/bisco/github/pxyc/frontend
npm start
```

---

## Step 6: Test Login

1. Open browser to `http://localhost:3000/login`
2. Login with:
   - Username: `admin`
   - Password: `admin123`
3. You should be redirected to the dashboard
4. **Change password immediately** (in Phase 2)

---

## Step 7: Test User Management (Admin Only)

1. Navigate to `http://localhost:3000/user-management` or click "User Management" in the sidebar
2. View all users in your clinic
3. Click "+ Add New User" to create a new user:
   - Fill in username, email, full name
   - Select role (admin, doctor, or biller)
   - Set initial password
   - Click "Create User"
4. Test editing and deactivating users

---

## Verification Checklist

- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Can access login page
- [ ] Can login with default admin credentials
- [ ] Redirected to dashboard after login
- [ ] Can access user management page (admin only)
- [ ] Can create new users
- [ ] Can edit users
- [ ] Can deactivate users
- [ ] Protected routes redirect to login when logged out
- [ ] Token refresh works automatically (wait 1 hour, still logged in)

---

## Troubleshooting

### "No database configuration found"
```bash
# Check clinic config
python -c "from app.clinic_config import get_clinic_config; print(get_clinic_config().get_all_clinics())"
```

### "User not found in registry"
```bash
# Re-sync users
python init_auth_system.py --sync
```

### "Invalid token"
- Clear browser localStorage (F12 → Application → Local Storage → Clear All)
- Login again

### Frontend won't start
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

---

## Next Steps

1. **Change default password** (implement in Phase 2 or via SQL)
2. **Create clinic users**: Add doctors, billers, and admins
3. **Test role-based access**: Login as different roles
4. **Read full documentation**: See `docs/AUTHENTICATION_SYSTEM.md`
5. **Plan Phase 2**: Review `docs/FIREBASE_SETUP_GUIDE.md`

---

## Key Files Created/Modified

### Backend
- `app/models/user_registry.py` - Central registry model
- `app/metadata_db.py` - Metadata database config
- `app/core/auth_core/` - JWT and auth middleware
- `app/api/auth.py` - Auth endpoints
- `app/services/auth_service.py` - Auth business logic
- `init_auth_system.py` - Setup script

### Frontend
- `src/pages/Login.jsx` - Login page
- `src/pages/UserManagement.jsx` - User CRUD page
- `src/components/ProtectedRoute.jsx` - Auth wrapper
- `src/App.jsx` - Updated routing

---

## Quick Reference

### API Endpoints
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/logout` - Logout
- `POST /api/v1/auth/refresh` - Refresh token
- `GET /api/v1/auth/me` - Get current user
- `GET /api/v1/users` - List users (authenticated)
- `POST /api/v1/users` - Create user (admin only)

### Environment Variables
```bash
JWT_SECRET_KEY=<your-secret-key>
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
METADATA_DB_URL=sqlite:///pxyc_metadata.db
```

### Default Credentials
```
Username: admin
Password: admin123
```

---

**Need Help?** See full documentation in `docs/AUTHENTICATION_SYSTEM.md`

