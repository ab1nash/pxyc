# Phase 1: JWT Authentication & Clinic Routing System

## Overview

This document describes the Phase 1 implementation of Pxyc's authentication system, implementing secure JWT-based authentication with automatic clinic database routing.

**Status**: ✅ Phase 1 Complete  
**Phase 2**: Firebase/GCIP integration (planned)

---

## Architecture

### Core Principle: Backend-Controlled Clinic Isolation

The authentication system ensures that:
1. **Frontend never knows clinic_id** - It's embedded in JWT tokens by the backend
2. **Central user registry** - Maps users to their clinic databases
3. **Automatic routing** - Backend routes requests to the correct clinic DB based on JWT
4. **Security first** - Failed login tracking, account lockout, secure password hashing

### Components

#### 1. **Central User Registry** (`user_registry` table)
- Stored in separate metadata database (`pxyc_metadata.db`)
- Contains minimal data: username, email, clinic_id
- Used ONLY for authentication routing
- Includes security features: failed login tracking, account lockout

#### 2. **JWT Token System**
- **Access tokens** (1 hour): Used for API requests
- **Refresh tokens** (7 days): Used to get new access tokens
- Tokens contain: `user_id`, `username`, `email`, `clinic_id`, `role`
- Frontend stores both tokens in localStorage

#### 3. **Authentication Flow**

```
1. User enters username/email + password
2. Backend looks up user in central registry → finds clinic_id
3. Backend queries correct clinic database → validates password
4. Backend generates JWT with clinic_id embedded
5. Frontend stores tokens, never sees clinic_id
6. All API requests include JWT → backend extracts clinic_id → routes to correct DB
```

---

## API Endpoints

### Authentication (`/api/v1/auth`)

| Endpoint | Method | Auth Required | Description |
|----------|--------|---------------|-------------|
| `/login` | POST | No | Login with username/email + password |
| `/logout` | POST | Yes | Logout (clears tokens) |
| `/refresh` | POST | No | Get new access token using refresh token |
| `/me` | GET | Yes | Get current user info |
| `/validate-token` | POST | Yes | Check if token is valid |
| `/change-password` | POST | Yes | Change password (requires old password) |
| `/forgot-password` | POST | No | Initiate password reset (Phase 2) |
| `/reset-password` | POST | No | Reset password with token (Phase 2) |

### User Management (`/api/v1/users`)

All user management endpoints require authentication. Admin-only operations are marked with 🔒.

| Endpoint | Method | Access | Description |
|----------|--------|--------|-------------|
| `/` | GET | All | List users in your clinic |
| `/` | POST | 🔒 Admin | Create new user (auto-registers in registry) |
| `/{user_id}` | GET | All | Get user details |
| `/{user_id}` | PUT | 🔒 Admin | Update user |
| `/{user_id}` | DELETE | 🔒 Admin | Deactivate user (removes from registry) |
| `/role/doctors` | GET | All | Get all doctors in clinic |
| `/role/admins` | GET | All | Get all admins in clinic |
| `/role/billers` | GET | All | Get all billers in clinic |

---

## Frontend Implementation

### Login Page (`/login`)
- Clean, modern UI with gradient background
- Username/email + password fields
- "Remember me" checkbox
- "Forgot password" link (Phase 2)
- Error handling with helpful messages
- Loading states

### Protected Routes
All application routes (except `/login`) are wrapped with `<ProtectedRoute>`:
- Checks for valid JWT token
- Redirects to `/login` if not authenticated
- Auto-refreshes expired tokens
- Supports role-based access control

### User Management Page (`/user-management`)
Admin-only page for CRUD operations on clinic users:
- View all users in grid layout
- Create new users (username, email, password, role, etc.)
- Edit user details
- Deactivate users
- Role badges (Admin, Doctor, Biller)
- Active/inactive status indicators

### API Integration
- **Axios interceptors** handle token injection and refresh
- **Auto token refresh**: When 401 received, tries to refresh, then retries request
- **Error handling**: Shows user-friendly error messages
- **Loading states**: Provides feedback during async operations

---

## Backend Implementation

### Database Models

#### UserRegistry (Metadata DB)
```python
- id: UUID
- username: str (unique across all clinics)
- email: str (unique across all clinics)
- clinic_id: str
- is_active: bool
- firebase_uid: str (Phase 2)
- failed_login_attempts: int
- last_failed_login: datetime
- locked_until: datetime
```

#### User (Clinic DB)
```python
- id: UUID
- username: str
- email: str
- hashed_password: str
- full_name: str
- role: UserRole (admin, doctor, biller)
- clinic_id: str
- last_login: datetime  # NEW
- ... (other fields)
```

### Security Features

#### Password Security
- **Bcrypt hashing** with automatic salt generation
- Minimum 8 characters (enforced)
- Passwords never stored in plain text
- Passwords never logged

#### Account Lockout
- **5 failed attempts** → 15 minute lockout
- Failed attempts tracked in user registry
- Lockout persists across sessions
- Reset on successful login

#### Token Security
- **HMAC SHA256** signing
- Configurable expiration times
- Refresh token rotation support
- Tokens include `iat` (issued at) timestamp

#### Additional Security
- **Unique usernames/emails** enforced across ALL clinics
- **Transaction-safe** user creation (registry + clinic DB)
- **Automatic cleanup** on errors (rollback registry if clinic DB fails)
- **Input validation** on all endpoints

---

## Setup & Usage

### 1. Install Dependencies

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy and edit `.env`:
```bash
cp env.example .env
```

Key variables:
```bash
# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production

# Token Expiration
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Metadata Database
METADATA_DB_URL=sqlite:///pxyc_metadata.db
```

### 3. Initialize Authentication System

```bash
# Initialize metadata DB and sync users
python init_auth_system.py --all

# Or step by step:
python init_auth_system.py --sync            # Sync existing users to registry
python init_auth_system.py --create-admins   # Create default admin users
```

This will:
- Create metadata database
- Sync existing users from clinic databases to registry
- Create default admin user (`admin` / `admin123`) for each clinic

### 4. Start Backend

```bash
python main.py
```

Backend will start on `http://localhost:8001`

### 5. Start Frontend

```bash
cd frontend
npm install
npm start
```

Frontend will start on `http://localhost:3000`

### 6. Test Login

1. Navigate to `http://localhost:3000/login`
2. Login with default credentials:
   - Username: `admin`
   - Password: `admin123`
3. **⚠️ IMPORTANT**: Change the password immediately!

---

## Testing

### Manual Testing Checklist

- [ ] Login with username
- [ ] Login with email
- [ ] Invalid credentials show error
- [ ] Account lockout after 5 failed attempts
- [ ] "Remember me" persists across browser restarts
- [ ] Token refresh works automatically
- [ ] Logout clears tokens
- [ ] Protected routes redirect to login when not authenticated
- [ ] Admin can create users
- [ ] Admin can edit users
- [ ] Admin can deactivate users
- [ ] Non-admin cannot access user management
- [ ] User creation registers in both registry and clinic DB
- [ ] User deletion removes from both registry and clinic DB

### Automated Testing (TODO)

```bash
# Backend tests
cd backend
pytest tests/test_auth_system.py

# Frontend tests
cd frontend
npm test -- --testPathPattern=auth
```

---

## Migration from Old System

If you have an existing system with users:

1. **Backup databases** first!
   ```bash
   cp *.db backups/
   ```

2. **Run sync script**:
   ```bash
   python init_auth_system.py --sync
   ```

3. **Verify**:
   Check that all users were synced:
   ```bash
   python init_auth_system.py
   ```

4. **Test login** for several users from different clinics

---

## Troubleshooting

### "No database configuration found for clinic"
- Check that clinic exists in `clinic_config.py`
- Verify `CLINIC_DB_MAPPING` or use default config

### "Invalid username or password" (but credentials are correct)
- User may not be in central registry
- Run sync script: `python init_auth_system.py --sync`

### "Account is locked"
- Wait 15 minutes, or
- Manually reset in metadata DB:
  ```sql
  UPDATE user_registry 
  SET failed_login_attempts = 0, locked_until = NULL 
  WHERE username = 'username';
  ```

### Token refresh fails
- Check `JWT_SECRET_KEY` is set correctly
- Verify `REFRESH_TOKEN_EXPIRE_DAYS` setting
- Clear localStorage and login again

### User creation fails
- Check username/email uniqueness across ALL clinics
- Verify metadata database is accessible
- Check clinic database permissions

---

## Phase 2 Preview: Firebase Integration

Coming in Phase 2:
- ✨ **Firebase Authentication** (Google Cloud Identity Platform)
- 🔐 **Google Sign-In** support
- 📧 **Email verification** and password reset emails
- 🔑 **Multi-factor authentication** (MFA)
- 👥 **Multi-tenancy** (one Firebase tenant per clinic)
- 📝 **Advanced password policies**
- 📊 **Enhanced audit logging** to GCP

Migration to Phase 2 will be seamless - existing JWT system will remain as fallback.

---

## Security Best Practices

### For Production

1. **Generate strong JWT secret**:
   ```bash
   python generate_secret_key.py
   ```

2. **Use PostgreSQL** instead of SQLite:
   ```bash
   METADATA_DB_URL=postgresql://user:pass@host/metadata_db
   ```

3. **Enable HTTPS** for all connections

4. **Set strong password policy**:
   - Minimum 12 characters
   - Require uppercase, lowercase, number, special char
   - Implement password history

5. **Configure short token expiration**:
   ```bash
   ACCESS_TOKEN_EXPIRE_MINUTES=15
   ```

6. **Enable audit logging** (see `LOGGING.md`)

7. **Regular security audits**:
   - Review failed login attempts
   - Monitor locked accounts
   - Check for suspicious patterns

8. **Backup strategies**:
   - Daily backups of metadata DB
   - Encrypted backup storage
   - Test restore procedures

---

## File Structure

```
backend/
├── app/
│   ├── api/
│   │   └── auth.py              # Auth endpoints
│   ├── core/
│   │   └── auth_core/           # Auth logic
│   │       ├── jwt_handler.py   # JWT utilities
│   │       └── auth_middleware.py  # Auth dependencies
│   ├── models/
│   │   └── user_registry.py     # Registry model
│   ├── repositories/
│   │   └── user_registry_repository.py  # Registry repo
│   ├── services/
│   │   └── auth_service.py      # Auth business logic
│   ├── metadata_db.py           # Metadata DB config
│   └── database.py              # Updated for auth
├── init_auth_system.py          # Setup script
└── env.example                  # Updated with auth vars

frontend/
├── src/
│   ├── pages/
│   │   ├── Login.jsx            # Login page
│   │   ├── Login.css
│   │   ├── UserManagement.jsx   # Admin user CRUD
│   │   └── UserManagement.css
│   ├── components/
│   │   └── ProtectedRoute.jsx   # Auth wrapper
│   ├── services/
│   │   └── api.js               # Updated with token refresh
│   └── store/
│       └── slices/
│           └── authSlice.js     # Updated auth state

docs/
├── AUTHENTICATION_SYSTEM.md     # This file
└── FIREBASE_SETUP_GUIDE.md      # Phase 2 guide
```

---

## Support

For issues or questions:
1. Check this documentation first
2. Review error messages carefully
3. Check backend logs: `tail -f backend.log`
4. Check browser console for frontend errors
5. Verify database connectivity

---

**Last Updated**: October 2, 2025  
**Version**: Phase 1.0  
**Next**: Phase 2 - Firebase Integration

