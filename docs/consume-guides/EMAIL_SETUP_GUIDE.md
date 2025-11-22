# Email Setup for Feedback System (Optional)

## 💬 Primary Feedback Channels

- **Discord** (primary community forum): https://discord.gg/SwE7zq8fbF
- **GitHub**: @ab1nash

---

## ⚠️ Note: SMTP Setup is Optional

The email feedback system is **optional**. Discord is the primary feedback channel. Only set up SMTP if you want in-app feedback to be forwarded via email.

If you choose to set up email forwarding, here are your options:

## Option 1: Gmail SMTP (Recommended for Quick Setup)

### Steps:

1. **Enable 2-Factor Authentication** on your Gmail account
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Generate App-Specific Password**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "Pxyc Feedback"
   - Copy the 16-character password

3. **Add to your `.env` file**:
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-gmail@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx  # The app password from step 2
FEEDBACK_EMAIL=your-email@gmail.com
```

4. **For GCP Cloud Run deployment**, add these as environment variables:
```bash
gcloud run services update pxyc-backend-prod \
  --region=us-central1 \
  --set-env-vars="SMTP_HOST=smtp.gmail.com,SMTP_PORT=587,SMTP_USER=your-gmail@gmail.com,SMTP_PASSWORD=your-app-password,FEEDBACK_EMAIL=your-email@gmail.com"
```

## Option 2: SendGrid (Recommended for Production)

SendGrid offers a free tier (100 emails/day) which is perfect for feedback:

1. **Sign up at** https://sendgrid.com/

2. **Create API Key**:
   - Go to Settings > API Keys
   - Create API Key with "Mail Send" permissions
   - Copy the API key

3. **Add to your `.env` file**:
```bash
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=YOUR_SENDGRID_API_KEY
FEEDBACK_EMAIL=your-email@gmail.com
```

4. **For GCP Cloud Run deployment**:
```bash
gcloud run services update pxyc-backend-prod \
  --region=us-central1 \
  --set-env-vars="SMTP_HOST=smtp.sendgrid.net,SMTP_PORT=587,SMTP_USER=apikey,SMTP_PASSWORD=your-sendgrid-key,FEEDBACK_EMAIL=your-email@gmail.com"
```

## Option 3: Google Workspace SMTP Relay (If you have Google Workspace)

If you have Google Workspace, you can use their SMTP relay:

1. Configure SMTP relay in Google Admin Console
2. Use settings:
```bash
SMTP_HOST=smtp-relay.gmail.com
SMTP_PORT=587
SMTP_USER=your-workspace-email@yourdomain.com
SMTP_PASSWORD=your-workspace-password
FEEDBACK_EMAIL=your-email@gmail.com
```

## Rate Limiting

The feedback system is configured to prevent abuse:
- **3 feedback submissions per hour per user**
- Rate limiting is tracked in-memory (resets on server restart)
- Users will see a clear error message when rate limit is exceeded

## Security Notes

- Never commit `.env` files with real credentials to version control
- Use GCP Secret Manager for production credentials (future enhancement)
- The feedback endpoint requires authentication (user must be logged in)
- All feedback includes user identity, clinic, and timestamp for accountability

## Testing

To test the feedback system locally:

1. Set up your `.env` file with one of the above configurations
2. Start the backend: `cd backend && python main.py`
3. Start the frontend: `cd frontend && npm start`
4. Log in to the application
5. Click the "Feedback" button at the bottom of the sidebar
6. Submit a test message
7. Check your configured FEEDBACK_EMAIL for the feedback email

