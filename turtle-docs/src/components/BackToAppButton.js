import React from 'react';

/**
 * Simple "Back to App" button that links to home
 */
function BackToAppButton() {
  return (
    <a
      href="/"
      style={{
        color: 'inherit',
        textDecoration: 'none',
        padding: '0.5rem 0.75rem',
        display: 'flex',
        alignItems: 'center',
        gap: '4px',
      }}
    >
      ← Back to App
    </a>
  );
}

export default BackToAppButton;

