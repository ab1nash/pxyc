#!/bin/bash

# Build Docusaurus and copy to frontend/public/docs
# This script replaces the old Docsify documentation with Docusaurus

echo "🐢 Building Turtle RCM Documentation with Docusaurus..."

# Build Docusaurus
npm run build

if [ $? -eq 0 ]; then
    echo "✅ Build successful!"
    echo "📦 Copying build to frontend/public/docs..."
    
    # Backup old Docsify docs
    if [ -d "../frontend/public/docs-docsify-backup" ]; then
        rm -rf ../frontend/public/docs-docsify-backup
    fi
    mv ../frontend/public/docs ../frontend/public/docs-docsify-backup
    
    # Copy Docusaurus build
    cp -r build ../frontend/public/docs
    
    echo "✅ Documentation deployed to frontend/public/docs"
    echo "🔗 Access at: http://localhost:3000/docs/"
    echo ""
    echo "📝 Note: Old Docsify docs backed up to frontend/public/docs-docsify-backup"
else
    echo "❌ Build failed!"
    exit 1
fi

