# CI/CD Status Badges

Add these badges to your main README.md to show the status of your CI/CD pipeline:

## Main CI Pipeline
```markdown
![CI Pipeline](https://github.com/your-username/pxyc/workflows/CI%20Pipeline/badge.svg)
```

## E2E Tests
```markdown
![E2E Tests](https://github.com/your-username/pxyc/workflows/E2E%20Tests/badge.svg)
```

## Security Scan
```markdown
![Security Scan](https://github.com/your-username/pxyc/workflows/Security%20Scan/badge.svg)
```

## Code Quality
```markdown
![Code Quality](https://github.com/your-username/pxyc/workflows/Code%20Quality/badge.svg)
```

## Performance Tests
```markdown
![Performance Tests](https://github.com/your-username/pxyc/workflows/Performance%20Tests/badge.svg)
```

## All Badges Combined
```markdown
[![CI Pipeline](https://github.com/your-username/pxyc/workflows/CI%20Pipeline/badge.svg)](https://github.com/your-username/pxyc/actions/workflows/ci.yml)
[![E2E Tests](https://github.com/your-username/pxyc/workflows/E2E%20Tests/badge.svg)](https://github.com/your-username/pxyc/actions/workflows/e2e-tests.yml)
[![Security Scan](https://github.com/your-username/pxyc/workflows/Security%20Scan/badge.svg)](https://github.com/your-username/pxyc/actions/workflows/security.yml)
[![Code Quality](https://github.com/your-username/pxyc/workflows/Code%20Quality/badge.svg)](https://github.com/your-username/pxyc/actions/workflows/code-quality.yml)
[![Performance Tests](https://github.com/your-username/pxyc/workflows/Performance%20Tests/badge.svg)](https://github.com/your-username/pxyc/actions/workflows/performance.yml)
```

## Custom Badge URLs

Replace `your-username` with your actual GitHub username in the URLs above.

The badges will show:
- 🟢 Green: All tests passing
- 🔴 Red: Tests failing
- 🟡 Yellow: Tests running/in progress
- ⚫ Gray: No recent runs

## Badge Configuration

You can customize the badges by adding parameters:
- `?branch=main` - Show status for specific branch
- `?event=push` - Show status for specific event
- `?style=flat` - Change badge style (flat, flat-square, plastic, for-the-badge)

Example:
```markdown
![CI Pipeline](https://github.com/your-username/pxyc/workflows/CI%20Pipeline/badge.svg?branch=main&style=flat-square)
```
