import React, { useState, useEffect } from 'react';
import { useSelector } from 'react-redux';
import { userApi, authApi } from '../services/api';
import ColorSelector from '../components/ColorSelector';
import PasswordField from '../components/PasswordField';
import './UserManagement.css';

const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [modalMode, setModalMode] = useState('create'); // 'create' or 'edit'
  const [selectedUser, setSelectedUser] = useState(null);
  const [showChangePasswordModal, setShowChangePasswordModal] = useState(false);
  const [changePasswordData, setChangePasswordData] = useState({
    oldPassword: '',
    newPassword: '',
    confirmPassword: '',
  });
  const [changePasswordErrors, setChangePasswordErrors] = useState({});
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    full_name: '',
    role: 'doctor',
    password: '',
    phone: '',
    license_number: '',
    specialization: '',
  });
  const [formErrors, setFormErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [changingPassword, setChangingPassword] = useState(false);

  const currentUser = useSelector((state) => state.auth.user);
  const isAdmin = currentUser?.role === 'admin';

  useEffect(() => {
    if (!isAdmin) {
      setError('Unauthorized: Admin access required');
      setLoading(false);
      return;
    }
    fetchUsers();
  }, [isAdmin]);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const response = await userApi.getUsers();
      setUsers(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  const handleOpenModal = (mode, user = null) => {
    setModalMode(mode);
    setSelectedUser(user);
    if (mode === 'create') {
      setFormData({
        username: '',
        email: '',
        full_name: '',
        role: 'doctor',
        password: '',
        phone: '',
        license_number: '',
        specialization: '',
      });
    } else {
      setFormData({
        username: user.username,
        email: user.email,
        full_name: user.full_name,
        role: user.role,
        password: '', // Don't pre-fill password
        phone: user.phone || '',
        license_number: user.license_number || '',
        specialization: user.specialization || '',
      });
    }
    setFormErrors({});
    setShowModal(true);
  };

  const handleCloseModal = () => {
    setShowModal(false);
    setSelectedUser(null);
    setFormErrors({});
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    // Clear error for this field
    if (formErrors[name]) {
      setFormErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  const validateForm = () => {
    const errors = {};
    if (!formData.username.trim()) {
      errors.username = 'Username is required';
    } else if (formData.username.length < 3) {
      errors.username = 'Username must be at least 3 characters';
    }
    if (!formData.email.trim()) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Email is invalid';
    }
    if (!formData.full_name.trim()) {
      errors.full_name = 'Full name is required';
    }
    if (modalMode === 'create' && !formData.password) {
      errors.password = 'Password is required';
    }
    if (modalMode === 'create' && formData.password && formData.password.length < 8) {
      errors.password = 'Password must be at least 8 characters';
    }
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    setSubmitting(true);
    try {
      if (modalMode === 'create') {
        await userApi.createUser(formData);
      } else {
        const updateData = { ...formData };
        delete updateData.username; // Can't update username
        delete updateData.password; // Password changed separately
        await userApi.updateUser(selectedUser.id, updateData);
      }
      await fetchUsers();
      handleCloseModal();
    } catch (err) {
      setFormErrors({
        submit: err.response?.data?.detail || 'Operation failed',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeactivate = async (userId) => {
    if (!window.confirm('Are you sure you want to deactivate this user?')) {
      return;
    }
    try {
      await userApi.deleteUser(userId);
      await fetchUsers();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to deactivate user');
    }
  };

  const handleOpenChangePassword = (user) => {
    setSelectedUser(user);
    setChangePasswordData({
      oldPassword: '',
      newPassword: '',
      confirmPassword: '',
    });
    setChangePasswordErrors({});
    setShowChangePasswordModal(true);
  };

  const handleCloseChangePassword = () => {
    setShowChangePasswordModal(false);
    setSelectedUser(null);
    setChangePasswordData({
      oldPassword: '',
      newPassword: '',
      confirmPassword: '',
    });
    setChangePasswordErrors({});
  };

  const handleChangePasswordInputChange = (e) => {
    const { name, value } = e.target;
    setChangePasswordData(prev => ({ ...prev, [name]: value }));
    
    // Clear field-specific error
    if (changePasswordErrors[name]) {
      setChangePasswordErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  const validateChangePassword = () => {
    const errors = {};

    if (!changePasswordData.oldPassword.trim()) {
      errors.oldPassword = 'Current password is required';
    }

    if (!changePasswordData.newPassword.trim()) {
      errors.newPassword = 'New password is required';
    } else if (changePasswordData.newPassword.length < 8) {
      errors.newPassword = 'New password must be at least 8 characters long';
    }

    if (!changePasswordData.confirmPassword.trim()) {
      errors.confirmPassword = 'Please confirm your new password';
    } else if (changePasswordData.newPassword !== changePasswordData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }

    if (changePasswordData.oldPassword === changePasswordData.newPassword) {
      errors.newPassword = 'New password must be different from current password';
    }

    setChangePasswordErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleChangePasswordSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateChangePassword()) {
      return;
    }

    setChangingPassword(true);
    setChangePasswordErrors({});

    try {
      await authApi.changePassword({
        old_password: changePasswordData.oldPassword,
        new_password: changePasswordData.newPassword,
      });

      alert('Password changed successfully!');
      handleCloseChangePassword();

    } catch (error) {
      console.error('Password change failed:', error);
      setChangePasswordErrors({
        submit: error.response?.data?.detail || 'Failed to change password. Please try again.'
      });
    } finally {
      setChangingPassword(false);
    }
  };

  const getRoleBadgeClass = (role) => {
    switch (role) {
      case 'admin':
        return 'role-badge role-admin';
      case 'doctor':
        return 'role-badge role-doctor';
      case 'biller':
        return 'role-badge role-biller';
      default:
        return 'role-badge';
    }
  };

  if (!isAdmin) {
    return (
      <div className="user-management">
        <div className="error-message">
          <h2>Unauthorized</h2>
          <p>You must be an administrator to access this page.</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="user-management">
        <div className="loading">Loading users...</div>
      </div>
    );
  }

  return (
    <div className="user-management">
      <div className="page-header">
        <div>
          <h1>Manage</h1>
          <p>Manage clinic users, roles, and system settings</p>
        </div>
        <div className="header-actions">
          {isAdmin && <ColorSelector />}
          <button className="btn btn-primary" onClick={() => handleOpenModal('create')}>
            + Add New User
          </button>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="users-grid">
        {users.map((user) => (
          <div key={user.id} className="user-card">
            <div className="user-header">
              <div className="user-avatar">
                {user.full_name.charAt(0).toUpperCase()}
              </div>
              <div className="user-info">
                <h3>{user.full_name}</h3>
                <p className="username">@{user.username}</p>
              </div>
              <span className={getRoleBadgeClass(user.role)}>
                {user.role}
              </span>
            </div>
            
            <div className="user-details">
              <div className="detail-row">
                <span className="label">Email:</span>
                <span className="value">{user.email}</span>
              </div>
              {user.phone && (
                <div className="detail-row">
                  <span className="label">Phone:</span>
                  <span className="value">{user.phone}</span>
                </div>
              )}
              {user.license_number && (
                <div className="detail-row">
                  <span className="label">License:</span>
                  <span className="value">{user.license_number}</span>
                </div>
              )}
              {user.specialization && (
                <div className="detail-row">
                  <span className="label">Specialization:</span>
                  <span className="value">{user.specialization}</span>
                </div>
              )}
              <div className="detail-row">
                <span className="label">Status:</span>
                <span className={`status ${user.is_active ? 'active' : 'inactive'}`}>
                  {user.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
            </div>

            <div className="user-actions">
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => handleOpenModal('edit', user)}
              >
                Edit
              </button>
              <button
                className="btn btn-warning btn-sm"
                onClick={() => handleOpenChangePassword(user)}
                disabled={user.id !== currentUser?.id}
                title={user.id !== currentUser?.id ? "You can only change your own password" : "Change Password"}
              >
                Change Password
              </button>
              <button
                className="btn btn-danger btn-sm"
                onClick={() => handleDeactivate(user.id)}
                disabled={user.id === currentUser?.id}
              >
                Deactivate
              </button>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={handleCloseModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{modalMode === 'create' ? 'Add New User' : 'Edit User'}</h2>
              <button className="close-btn" onClick={handleCloseModal}>
                ×
              </button>
            </div>

            <form onSubmit={handleSubmit} className="modal-form">
              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="username">Username *</label>
                  <input
                    type="text"
                    id="username"
                    name="username"
                    value={formData.username}
                    onChange={handleInputChange}
                    disabled={modalMode === 'edit' || submitting}
                    className={formErrors.username ? 'error' : ''}
                  />
                  {formErrors.username && (
                    <span className="error-text">{formErrors.username}</span>
                  )}
                </div>

                <div className="form-group">
                  <label htmlFor="email">Email *</label>
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    disabled={submitting}
                    className={formErrors.email ? 'error' : ''}
                  />
                  {formErrors.email && (
                    <span className="error-text">{formErrors.email}</span>
                  )}
                </div>
              </div>

              <div className="form-group">
                <label htmlFor="full_name">Full Name *</label>
                <input
                  type="text"
                  id="full_name"
                  name="full_name"
                  value={formData.full_name}
                  onChange={handleInputChange}
                  disabled={submitting}
                  className={formErrors.full_name ? 'error' : ''}
                />
                {formErrors.full_name && (
                  <span className="error-text">{formErrors.full_name}</span>
                )}
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="role">Role *</label>
                  <select
                    id="role"
                    name="role"
                    value={formData.role}
                    onChange={handleInputChange}
                    disabled={submitting}
                  >
                    <option value="admin">Admin</option>
                    <option value="doctor">Doctor</option>
                    <option value="biller">Biller</option>
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="phone">Phone</label>
                  <input
                    type="tel"
                    id="phone"
                    name="phone"
                    value={formData.phone}
                    onChange={handleInputChange}
                    disabled={submitting}
                  />
                </div>
              </div>

              {modalMode === 'create' && (
                <PasswordField
                  id="password"
                  name="password"
                  value={formData.password}
                  onChange={handleInputChange}
                  disabled={submitting}
                  error={!!formErrors.password}
                  errorMessage={formErrors.password}
                  required
                  label="Password"
                />
              )}

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="license_number">License Number</label>
                  <input
                    type="text"
                    id="license_number"
                    name="license_number"
                    value={formData.license_number}
                    onChange={handleInputChange}
                    disabled={submitting}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="specialization">Specialization</label>
                  <input
                    type="text"
                    id="specialization"
                    name="specialization"
                    value={formData.specialization}
                    onChange={handleInputChange}
                    disabled={submitting}
                  />
                </div>
              </div>

              {formErrors.submit && (
                <div className="error-banner">{formErrors.submit}</div>
              )}

              <div className="modal-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleCloseModal}
                  disabled={submitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={submitting}
                >
                  {submitting ? 'Saving...' : modalMode === 'create' ? 'Create User' : 'Update User'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Change Password Modal */}
      {showChangePasswordModal && (
        <div className="modal-overlay" onClick={handleCloseChangePassword}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Change Password - {selectedUser?.full_name}</h2>
              <button className="close-btn" onClick={handleCloseChangePassword}>
                ×
              </button>
            </div>

            <form onSubmit={handleChangePasswordSubmit} className="modal-form">
              <PasswordField
                id="oldPassword"
                name="oldPassword"
                value={changePasswordData.oldPassword}
                onChange={handleChangePasswordInputChange}
                disabled={changingPassword}
                error={!!changePasswordErrors.oldPassword}
                errorMessage={changePasswordErrors.oldPassword}
                required
                label="Current Password"
              />

              <PasswordField
                id="newPassword"
                name="newPassword"
                value={changePasswordData.newPassword}
                onChange={handleChangePasswordInputChange}
                disabled={changingPassword}
                error={!!changePasswordErrors.newPassword}
                errorMessage={changePasswordErrors.newPassword}
                required
                label="New Password"
                showStrengthIndicator={true}
              />

              <PasswordField
                id="confirmPassword"
                name="confirmPassword"
                value={changePasswordData.confirmPassword}
                onChange={handleChangePasswordInputChange}
                disabled={changingPassword}
                error={!!changePasswordErrors.confirmPassword}
                errorMessage={changePasswordErrors.confirmPassword}
                required
                label="Confirm New Password"
              />

              {changePasswordErrors.submit && (
                <div className="error-banner">{changePasswordErrors.submit}</div>
              )}

              <div className="modal-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleCloseChangePassword}
                  disabled={changingPassword}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={changingPassword}
                >
                  {changingPassword ? 'Changing...' : 'Change Password'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default UserManagement;

