import React, { useState } from 'react';

const PasswordField = ({
  id,
  name,
  value,
  onChange,
  onKeyPress,
  placeholder = "Enter your password",
  disabled = false,
  autoComplete = "current-password",
  className = "",
  error = false,
  errorMessage = "",
  showStrengthIndicator = false,
  required = false,
  label = "Password",
  ...props
}) => {
  const [showPassword, setShowPassword] = useState(false);

  const togglePasswordVisibility = () => {
    setShowPassword(!showPassword);
  };

  const getPasswordStrength = (password) => {
    if (!password) return { strength: 0, label: '', color: '' };
    
    let strength = 0;
    if (password.length >= 8) strength++;
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/[0-9]/.test(password)) strength++;
    if (/[^A-Za-z0-9]/.test(password)) strength++;

    const strengthLabels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const strengthColors = ['#ef4444', '#f97316', '#eab308', '#22c55e', '#16a34a'];
    
    return {
      strength: strength,
      label: strengthLabels[Math.min(strength, 4)],
      color: strengthColors[Math.min(strength, 4)]
    };
  };

  const passwordStrength = showStrengthIndicator ? getPasswordStrength(value) : null;

  return (
    <div className="form-group">
      <label htmlFor={id}>
        {label}
        {required && <span className="required-asterisk"> *</span>}
      </label>
      
      <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
        <input
          type={showPassword ? "text" : "password"}
          id={id}
          name={name}
          value={value}
          onChange={onChange}
          onKeyPress={onKeyPress}
          placeholder={placeholder}
          disabled={disabled}
          autoComplete={autoComplete}
          className={error ? 'error' : ''}
          style={{
            flex: 1,
            ...props.style
          }}
          {...props}
        />
        
        <button
          type="button"
          onClick={togglePasswordVisibility}
          disabled={disabled}
          tabIndex={-1} // Prevent tab focus on the button
          aria-label={showPassword ? "Hide password" : "Show password"}
          style={{
            position: 'absolute',
            right: '2px',
            top: '50%',
            transform: 'translateY(-50%)',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            padding: '1em 1em',
            borderRadius: '4px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'inherit',
            zIndex: 1
          }}
        >
          {showPassword ? (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/>
              <line x1="1" y1="1" x2="23" y2="23"/>
            </svg>
          ) : (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
              <circle cx="12" cy="12" r="3"/>
            </svg>
          )}
        </button>
      </div>

      {showStrengthIndicator && value && (
        <div style={{ marginTop: '4px' }}>
          <div style={{ 
            width: '100%', 
            height: '4px', 
            backgroundColor: '#e5e7eb', 
            borderRadius: '2px', 
            overflow: 'hidden',
            marginBottom: '4px'
          }}>
            <div 
              style={{
                width: `${(passwordStrength.strength / 5) * 100}%`,
                height: '100%',
                backgroundColor: passwordStrength.color,
                transition: 'all 0.3s ease',
                borderRadius: '2px'
              }}
            />
          </div>
          <span 
            style={{ 
              fontSize: '12px', 
              fontWeight: '500', 
              color: passwordStrength.color,
              textAlign: 'right',
              display: 'block'
            }}
          >
            {passwordStrength.label}
          </span>
        </div>
      )}

      {error && errorMessage && (
        <span className="error-message">{errorMessage}</span>
      )}
    </div>
  );
};

export default PasswordField;
