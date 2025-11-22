# Feedback System Setup

## 💬 Primary Feedback Channels

- **Discord** (primary community forum): https://discord.gg/SwE7zq8fbF
- **GitHub**: @ab1nash
- **In-app feedback**: Technical setup instructions below (optional)

## ✅ What's Been Fixed

1. **Backend AttributeError Fixed**: Changed `auth_context.user_email` to `auth_context.email`
2. **Network Error Fixed**: Changed feedback to use relative URL (`/api/v1/feedback`) instead of absolute URL
3. **SMTP Password Added**: Added `SMTP_PASSWORD` to secrets in deploy workflow
4. **Security Hardening**: Removed `ALLOWED_ORIGINS=*` - no longer needed with relative URLs

---

## ⚠️ Note: Email Setup is Optional

The primary feedback channel is **Discord**. The email setup below is optional and only needed if you want in-app feedback to be forwarded via email.

## 🚀 One-Time Setup Required

### For Production (GCP):

**Create the SMTP password secret:**
```bash
echo -n "your-16-char-app-password-here" | gcloud secrets create smtp-password \
  --data-file=- \
  --replication-policy="automatic" \
  --project=pxyc-prod
```

**To get the Gmail app password:**
1. Log in to your Gmail account
2. Go to https://myaccount.google.com/apppasswords
3. Generate password for "Mail" → "Pxyc Feedback"
4. Copy the 16-character password
5. Use it in the command above

### For Local Development:

**Add to `backend/.env`:**
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
FEEDBACK_EMAIL=your-email@gmail.com
```

## 📋 How It Works

1. **All users** can click the feedback button (heart icon) in the sidebar
2. **Rate limit**: 3 feedback submissions per hour per user
3. **Email sent to**: Configured FEEDBACK_EMAIL (if SMTP is setup)
4. **Email includes**:
   - User name and email
   - Clinic ID
   - Feedback message
   - Timestamp

## 🔐 Security

- **Feedback requires authentication** (users must be logged in)
- **Rate limiting** prevents spam/abuse (3 per hour per user)
- **SMTP password** stored in GCP Secret Manager (secure)
- **User identity tracked** for accountability
- **No CORS issues**: Frontend uses relative URLs, both behind same load balancer
- **Restrictive CORS policy**: Only localhost (dev) and load balancer IP allowed

## ✨ UI Changes

- **Admin menu item**: Moved to bottom of sidebar (last item)
- **Billing Rules icon**: Changed to gavel (distinct from admin shield)
- **Feedback button**: Heart icon in grayscale, aligned with clinic name at bottom
- **Feedback dialog**: Clean modal with character counter and rate limit notice

## 🧪 Testing

**Local:**
1. Set up `.env` with SMTP credentials
2. Start backend: `cd backend && python main.py`
3. Start frontend: `cd frontend && npm start`
4. Log in and click feedback heart icon
5. Check your configured FEEDBACK_EMAIL for the email

**Production:**
1. Create the `smtp-password` secret in GCP
2. Deploy (credentials will persist forever)
3. Test from the deployed application

