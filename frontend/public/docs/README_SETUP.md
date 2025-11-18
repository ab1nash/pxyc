# Turtle RCM Documentation Setup

This directory contains the user documentation for Turtle RCM, powered by [Docsify](https://docsify.js.org/).

## Structure

```
/public/docs/
├── index.html           # Docsify configuration & anti-scraper protection
├── README.md            # Home page (what you see first)
├── _sidebar.md          # Navigation sidebar
├── getting-started.md   # Quick start guide
├── ai-features.md       # Complete AI transparency & disclaimers
├── security.md          # HIPAA, FHIR, Safe Harbor details
├── faq.md               # Common questions
└── [other .md files]    # Additional documentation pages
```

## Features

### ✅ Lightweight & Fast
- **No build step** - Docsify serves markdown files directly
- **~20KB gzipped** - Minimal JavaScript footprint
- **Real-time markdown** rendering in browser

### ✅ Anti-Scraper Protection
- `robots` meta tags (noindex, nofollow, noarchive)
- Text selection disabled (except code blocks)
- Console warnings for developers
- Proprietary disclaimer on every page

### ✅ User-Friendly
- **Full-text search** - Searches all pages
- **Pagination** - Previous/Next buttons
- **Responsive** - Works on mobile/tablet
- **Syntax highlighting** - For code examples

## How to Add/Edit Documentation

### 1. Edit Existing Pages

Simply edit the `.md` files in this directory. Changes are live immediately (refresh browser).

```bash
# Example: Edit the FAQ
nano /public/docs/faq.md
```

### 2. Add New Pages

1. Create a new `.md` file in `/public/docs/`
2. Add it to `_sidebar.md` for navigation
3. Link to it from other pages

```markdown
<!-- _sidebar.md -->
* **New Section**
  * [My New Page](my-new-page.md)
```

### 3. Update Sidebar Navigation

Edit `_sidebar.md` to change the navigation structure:

```markdown
* [🏠 Home](/)
* **Section Name**
  * [Page Title](page-file.md)
  * [Another Page](another-page.md#anchor)
```

## Markdown Features

### Callout Boxes

Use custom CSS classes for styled notices:

```html
<div class="disclaimer">
<strong>⚠️ Warning</strong><br><br>
Your important message here.
</div>

<div class="ai-notice">
<strong>🤖 AI Usage</strong><br><br>
Information about AI features.
</div>

<div class="technical-feat">
<strong>🔒 Technical Achievement</strong><br><br>
Technical compliance details.
</div>
```

### Links

```markdown
[External Link](https://example.com)
[Internal Page](other-page.md)
[Section Anchor](security.md#hipaa-compliance)
```

### Code Blocks

````markdown
```python
# Python code example
def hello():
    print("Hello, world!")
```

```bash
# Bash commands
cd /path/to/docs
ls -la
```
````

### Tables

```markdown
| Column 1 | Column 2 |
|----------|----------|
| Data 1   | Data 2   |
| Data 3   | Data 4   |
```

## Configuration

Edit `index.html` to configure Docsify:

```javascript
window.$docsify = {
  name: 'Turtle RCM Documentation',  // Site title
  loadSidebar: true,            // Use _sidebar.md
  subMaxLevel: 3,               // Sidebar depth
  homepage: 'README.md',        // Landing page
  
  // Search configuration
  search: {
    maxAge: 86400000,           // Cache for 1 day
    paths: 'auto',              // Index all pages
    placeholder: 'Search...',
    depth: 3                    // Search heading depth
  }
};
```

## Anti-Scraper Measures

Current protections (can be enhanced):

1. **Meta tags**: `robots`, `googlebot`, `X-Robots-Tag`
2. **CSS**: `user-select: none` (except code blocks)
3. **Console warning**: Alerts developers in browser console
4. **Footer disclaimer**: On every page

### To Add More Protection

**Option 1: Require Login**
- Move `/docs` inside protected routes in `App.jsx`
- Change `<Route path="/docs" element={<Docs />} />` to use `<ProtectedRoute>`

**Option 2: IP Whitelisting**
- Configure at nginx/load balancer level
- Only allow clinic IPs to access `/docs/`

**Option 3: Token-Based Access**
- Add bearer token check in Docsify
- Token embedded in URL or session storage

## Deployment

### Development

Documentation is automatically served by React dev server:

```bash
cd frontend
npm start
# Visit: http://localhost:3000/docs
```

### Production

Build and deploy as part of React app:

```bash
cd frontend
npm run build
# Deploy build/ directory
# Docs available at: https://your-domain.com/docs
```

## Maintenance

### Regular Tasks

- **Monthly**: Review and update FAQ based on support tickets
- **Quarterly**: Update AI features page if models change
- **Annually**: Review security/compliance documentation
- **As needed**: Add new feature documentation

### Content Guidelines

1. **Be transparent** - Especially about AI usage
2. **Use disclaimers** - For legal/compliance content
3. **Be concise** - Users skim, don't read everything
4. **Use examples** - Show, don't just tell
5. **Keep updated** - Outdated docs are worse than no docs

## Troubleshooting

### Docs not loading

1. Check console for JavaScript errors
2. Verify markdown files are in `/public/docs/`
3. Clear browser cache
4. Check file permissions

### Search not working

- Verify `docsify-search` plugin loaded in `index.html`
- Check browser console for errors
- Try clearing site data and reload

### Sidebar not showing

- Verify `_sidebar.md` exists
- Check `loadSidebar: true` in `index.html`
- Verify markdown syntax in `_sidebar.md`

### Styles not applied

- Check custom CSS in `<style>` tag in `index.html`
- Verify HTML class names match CSS
- Clear browser cache

## Resources

- **Docsify Documentation**: https://docsify.js.org/
- **Markdown Guide**: https://www.markdownguide.org/
- **Docsify Plugins**: https://docsify.js.org/#/plugins
- **Docsify Themes**: https://docsify.js.org/#/themes

## Support

For help with documentation:
- **Technical issues**: Contact dev team
- **Content questions**: Contact clinic administrator
- **Suggestions**: Submit via feedback form

---

<small>Last updated: November 2025</small>

