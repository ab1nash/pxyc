const express = require('express');
const path = require('path');

module.exports = function(app) {
  // Serve /docs as static files, letting Docusaurus handle its own routing
  // This runs BEFORE Create React App's dev server middleware
  const docsPath = path.join(__dirname, '../public/docs');
  
  // Serve static files (JS, CSS, images, etc.)
  app.use('/docs', express.static(docsPath, {
    index: false,  // Don't auto-serve index.html
    setHeaders: (res, filePath) => {
      // Ensure proper content types and no caching in dev
      if (filePath.endsWith('.js')) {
        res.setHeader('Content-Type', 'application/javascript; charset=UTF-8');
      } else if (filePath.endsWith('.css')) {
        res.setHeader('Content-Type', 'text/css; charset=UTF-8');
      }
      // Disable caching in dev mode
      res.setHeader('Cache-Control', 'no-cache, no-store, must-revalidate');
    }
  }));
  
  // Fallback: serve index.html for all /docs routes (client-side routing)
  app.get('/docs*', (req, res) => {
    res.setHeader('Content-Type', 'text/html; charset=UTF-8');
    res.setHeader('Cache-Control', 'no-cache, no-store, must-revalidate');
    res.sendFile(path.join(docsPath, 'index.html'));
  });
};

