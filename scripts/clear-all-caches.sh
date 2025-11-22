#!/bin/bash
echo "🧹 Clearing ALL caches and rebuilds..."
echo ""

# 1. Frontend caches
echo "1. Clearing frontend caches..."
rm -rf frontend/node_modules/.cache
rm -rf frontend/build
rm -rf frontend/.docusaurus
echo "   ✅ Frontend cache cleared"

# 2. Docusaurus caches
echo "2. Clearing Docusaurus caches..."
rm -rf turtle-docs/.docusaurus
rm -rf turtle-docs/build
rm -rf turtle-docs/node_modules/.cache
echo "   ✅ Docusaurus cache cleared"

# 3. Clear the docs in frontend/public
echo "3. Clearing deployed docs..."
rm -rf frontend/public/docs
echo "   ✅ Deployed docs cleared"

# 4. Rebuild Docusaurus fresh
echo "4. Rebuilding Docusaurus from scratch..."
cd turtle-docs
npm run clear 2>&1 | grep -E "(SUCCESS|ERROR)" || true
npm run build 2>&1 | tail -5
cd ..
echo "   ✅ Docusaurus rebuilt"

# 5. Copy to frontend
echo "5. Deploying fresh docs to frontend..."
cp -r turtle-docs/build frontend/public/docs
echo "   ✅ Docs deployed"

echo ""
echo "✅ All caches cleared and rebuilt fresh!"
echo ""
echo "Now start your dev server (NOT build!):"
echo "  cd frontend && npm start"
echo ""
echo "This will run in DEVELOPMENT mode (no minification)"
