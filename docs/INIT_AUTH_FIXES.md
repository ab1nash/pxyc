# Authentication System Initialization Fixes

## Issues Identified

The `init_auth_system.py` script had several duplication and logic issues:

### 1. **Global Username Uniqueness Conflict**
- **Problem**: The `UserRegistry` model enforces globally unique usernames across ALL clinics
- **Script Bug**: The script tried to create a user named "admin" in every clinic
- **Result**: After the first clinic, subsequent admin creations failed with "Username 'admin' already exists"

### 2. **Inconsistent Validation Checks**
- **Problem**: The script checked if username existed in clinic DB but not in the central registry
- **Result**: Attempted to create users that would fail the global uniqueness check

### 3. **Orphaned Registry Entries**
- **Problem**: When user creation failed in clinic DB after registry entry was created
- **Result**: Registry entries without corresponding clinic users (9 registry entries vs 2 actual users)

## Fixes Applied

### 1. **Unique Admin Usernames Per Clinic**
```python
# Old: Same username for all clinics
'username': 'admin'

# New: Unique username per clinic
admin_username = f"admin_{clinic_id}" if clinic_id != "pine_valley_clinic" else "admin"
admin_email = f"admin@{clinic_id}.pxyc.local"
```

This ensures:
- `pine_valley_clinic` keeps the simple "admin" username (backwards compatible)
- Other clinics get `admin_oakwood_behavioral`, `admin_riverside_wellness`, etc.

### 2. **Pre-Flight Registry Check**
Added check against central registry before attempting user creation:

```python
# Check if username already exists in central registry
metadata_db = get_metadata_session()
try:
    registry_repo = UserRegistryRepository(metadata_db)
    if registry_repo.username_exists(admin_data['username']):
        print(f"⏭️  Username '{admin_data['username']}' already exists in central registry")
        continue
finally:
    metadata_db.close()
```

### 3. **Orphaned Entry Cleanup**
Added new `cleanup_orphaned_registry_entries()` function that:
- Scans all registry entries
- Verifies each has a corresponding clinic database user
- Removes orphaned entries

### 4. **Enhanced Verification**
Improved `verify_setup()` to:
- Show both registry count AND clinic DB count per clinic
- Detect mismatches between registry and actual users
- Warn when cleanup is needed

## Usage

### Run Full Initialization with Cleanup
```bash
python3 init_auth_system.py --all
```

This will:
1. Initialize metadata database
2. Clean up orphaned entries
3. Sync existing users
4. Create default admin users (with unique names)
5. Verify setup

### Run Individual Steps
```bash
# Just cleanup orphaned entries
python3 init_auth_system.py --cleanup

# Just sync users
python3 init_auth_system.py --sync

# Just create admin users
python3 init_auth_system.py --create-admins

# Force recreate metadata DB (WARNING: deletes all registry data)
python3 init_auth_system.py --force --all
```

## Login Credentials

After initialization, use these credentials:

**Pine Valley Clinic:**
- Username: `admin`
- Password: `admin123`

**Other Clinics:**
- Username: `admin_<clinic_id>` (e.g., `admin_oakwood_behavioral`)
- Password: `admin123`

⚠️ **IMPORTANT:** Change default passwords immediately in production!

## Technical Details

### Global Username Uniqueness
The system enforces global username uniqueness for security and simplicity:
- Easier to prevent username conflicts
- Simpler authentication flow (username uniquely identifies both user and clinic)
- Common pattern in SaaS applications

### Alternative Approach (Not Implemented)
If you need the same username across multiple clinics, you would need to:
1. Remove the `unique=True` constraint on `UserRegistry.username`
2. Add a composite unique constraint on `(username, clinic_id)`
3. Update all authentication logic to handle username collisions
4. Update login flow to require clinic selection before username

This is more complex and not recommended for this application.

## Verification

After running the script, you should see:

```
✅ All clinics are consistent
✅ Verification complete
```

If you see mismatches, run with `--cleanup` flag to fix orphaned entries.

## Files Modified

- `/home/bisco/github/pxyc/backend/init_auth_system.py`
  - Fixed admin username generation to be unique per clinic
  - Added pre-flight registry checks
  - Added cleanup function for orphaned entries
  - Enhanced verification with consistency checks
  - Updated documentation and help text
  - Added error handling for invalid clinic IDs

## Test Results

### Before Fix
```
❌ Error during initialization: No database configuration found for clinic: clinic_a
```

### After Fix
```
🧹 Cleaning up orphaned registry entries...
   🗑️  Removing entry with invalid clinic_id: doctor_a (clinic_a)
   🗑️  Removing entry with invalid clinic_id: doctor_b (clinic_b)
   🗑️  Removing entry with invalid clinic_id: user_a_0 (clinic_a)
   🗑️  Removing entry with invalid clinic_id: user_a_1 (clinic_a)
   🗑️  Removing entry with invalid clinic_id: user_a_2 (clinic_a)
   🗑️  Removing entry with invalid clinic_id: user_b_0 (clinic_b)
   🗑️  Removing entry with invalid clinic_id: user_b_1 (clinic_b)
   Removed 7 orphaned entries
✅ Cleanup complete

✅ All clinics are consistent
✅ Verification complete
```

### Final State
- **Total users in registry**: 5
- **pine_valley_clinic**: 2 users (admin, drtaylor)
- **oakwood_behavioral**: 1 user (admin_oakwood_behavioral)
- **riverside_wellness**: 1 user (admin_riverside_wellness)
- **default_clinic**: 1 user (admin)

All clinics are now consistent with no orphaned entries!

