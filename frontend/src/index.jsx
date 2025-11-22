import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

// Don't mount the React app if we're on the /docs path
// The docs are a separate Docusaurus app served as static files
if (!window.location.pathname.startsWith('/docs')) {
  const root = ReactDOM.createRoot(
    document.getElementById('root')
  );
  root.render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
}
