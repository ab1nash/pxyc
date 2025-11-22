# 🏗️ Multi-App Routing Architecture

## Overview: Two Separate React Apps on One Domain

You have **TWO completely independent React applications** running on the same domain:

```
http://localhost:3000/
├── Main RCM App (React + React Router)
│   └── Mounts on <div id="root">
│
└── /docs/
    └── Docusaurus App (Separate React app)
        └── Mounts on <div id="__docusaurus">
```

## How It Works: Step by Step

### 1. **Browser Requests a Page**

When you navigate to a URL, here's what happens:

```
User types URL → Browser requests from server → Server decides what to serve
```

### 2. **Server-Side Routing (Development)**

The `setupProxy.js` file intercepts requests BEFORE they reach Create React App:

```javascript
// In: frontend/src/setupProxy.js

app.get('/docs*', (req, res) => {
  // ANY path starting with /docs gets Docusaurus HTML
  res.sendFile('frontend/public/docs/index.html');
});

// ALL other paths → CRA handles it (serves your main app)
```

**Example flows:**

```
Request: http://localhost:3000/
→ setupProxy doesn't match /docs*
→ Falls through to CRA
→ CRA serves frontend/public/index.html (main app)
✅ Main app loads, mounts on <div id="root">

Request: http://localhost:3000/dashboard
→ setupProxy doesn't match /docs*
→ Falls through to CRA  
→ CRA serves frontend/public/index.html (main app)
✅ Main app loads, React Router handles /dashboard

Request: http://localhost:3000/docs/
→ setupProxy MATCHES /docs*
→ Serves frontend/public/docs/index.html (Docusaurus)
✅ Docusaurus loads, mounts on <div id="__docusaurus">

Request: http://localhost:3000/docs/getting-started
→ setupProxy MATCHES /docs*
→ Serves frontend/public/docs/index.html (Docusaurus)
✅ Docusaurus loads, handles /getting-started client-side
```

### 3. **Client-Side Prevention**

The `index.jsx` file prevents the main app from trying to mount on docs pages:

```javascript
// In: frontend/src/index.jsx

if (!window.location.pathname.startsWith('/docs')) {
  // Only mount main app if NOT on /docs
  const root = ReactDOM.createRoot(document.getElementById('root'));
  root.render(<App />);
}
```

**Why this matters:**

```
Page: http://localhost:3000/docs/

1. Server sends: public/docs/index.html (Docusaurus HTML)
   → Contains: <div id="__docusaurus">
   → Contains: <script src="/docs/assets/js/main.xxx.js"> (Docusaurus JS)

2. Browser loads the HTML
   → Finds <div id="__docusaurus"> ✅
   → Does NOT find <div id="root"> ✅

3. Docusaurus scripts run
   → Mount on #__docusaurus ✅
   → React hydration works ✅

4. Your main app's index.jsx loads (because it's included in the HTML)
   → Checks: window.location.pathname.startsWith('/docs')
   → Returns true, so SKIPS mounting ✅
   → Doesn't look for #root ✅
```

### 4. **Two HTML Templates**

You have two completely different HTML files:

**Main App:** `frontend/public/index.html`
```html
<!DOCTYPE html>
<html>
  <head>...</head>
  <body>
    <div id="root"></div>  ← Main app mounts here
    <script src="/static/js/main.js"></script>
  </body>
</html>
```

**Docusaurus:** `frontend/public/docs/index.html`
```html
<!DOCTYPE html>
<html>
  <head>...</head>
  <body>
    <div id="__docusaurus">  ← Docusaurus mounts here
      <!-- Pre-rendered content -->
    </div>
    <script src="/docs/assets/js/runtime~main.xxx.js"></script>
    <script src="/docs/assets/js/main.xxx.js"></script>
  </body>
</html>
```

## Why They Don't Interfere

### Separate DOM Mounting Points
```
Main app:    document.getElementById('root')
Docusaurus:  document.getElementById('__docusaurus')
```

### Separate JavaScript Bundles
```
Main app:    /static/js/main.js (CRA build)
Docusaurus:  /docs/assets/js/main.xxx.js (Docusaurus build)
```

### Separate Routing Systems
```
Main app:    React Router (client-side only)
Docusaurus:  Docusaurus Router (client-side only)
```

### Path-Based Activation
```
Main app:    Loads on all paths EXCEPT /docs*
Docusaurus:  Loads ONLY on /docs*
```

## Production Deployment

In production, you'd configure your web server (nginx/Apache/Cloud Run) similarly:

```nginx
# nginx example
location /docs {
    alias /var/www/app/docs;
    try_files $uri $uri/ /docs/index.html;
}

location / {
    root /var/www/app;
    try_files $uri /index.html;
}
```

## Why This Is Safe

1. **Isolated by Path**: /docs vs everything else
2. **Isolated by DOM**: Different mounting points
3. **Isolated by Code**: Different JS bundles
4. **Isolated by Router**: Different routing systems

**If /docs breaks:** Your main app still works perfectly ✅
**If main app breaks:** Your docs still work perfectly ✅

## The Hooks Bug You Found

The ViewCounter was calling `useState` AFTER a conditional return:

```javascript
// ❌ BROKEN
if (loading) return null;
const [isDark, setIsDark] = useState(false); // Hook after return!

// ✅ FIXED
const [isDark, setIsDark] = useState(false); // Hook before any returns
if (loading) return null;
```

This caused React hydration to fail, making it seem like updates weren't working.

## Summary

Think of it like a apartment building:
- **Main entrance (/)**: Your main RCM app lives here
- **Side entrance (/docs)**: Docusaurus lives here
- **Same address**: Same domain (localhost:3000)
- **Separate spaces**: They never see each other

