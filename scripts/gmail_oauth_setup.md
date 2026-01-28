# Gmail OAuth Setup Guide

## Overview

To connect your Gmail account, you need to set up OAuth 2.0 credentials with Google Cloud Platform.

## Prerequisites

- Google account
- Gmail account to monitor
- Admin access to Google Cloud Console

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name your project (e.g., "local-agentic-services")
4. Click "Create"

## Step 2: Enable Gmail API

1. In your project, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on it and press "Enable"

## Step 3: Configure OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen"
2. Choose "External" (unless you have a Google Workspace)
3. Fill in required fields:
   - App name: "local-agentic-services"
   - User support email: Your email
   - Developer contact: Your email
4. Click "Save and Continue"
5. On "Scopes" screen, click "Add or Remove Scopes"
6. Add these scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.modify`
7. Click "Save and Continue"
8. Add yourself as a test user
9. Click "Save and Continue"

## Step 4: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Application type: "Desktop app"
4. Name: "local-agentic-services-client"
5. Click "Create"
6. Download the JSON file
7. Rename it to `gmail_credentials.json`
8. Move it to `./config/gmail_credentials.json` in your project

## Step 5: First-Time Authorization

Run the authorization script:

```powershell
python scripts/authorize_gmail.py
```

This will:
1. Open your browser
2. Ask you to sign in to Google
3. Request permissions
4. Save the token to `./config/gmail_token.json`

**Note**: The token is saved locally and allows the app to access Gmail without repeated logins.

## Step 6: Update .env

```
GMAIL_CREDENTIALS_PATH=./config/gmail_credentials.json
GMAIL_TOKEN_PATH=./config/gmail_token.json
GMAIL_POLL_INTERVAL=300
GMAIL_MAX_RESULTS=50
GMAIL_ENABLED=true
```

## Security Notes

- **Credentials file**: Contains your client ID and secret. Keep it secure.
- **Token file**: Contains access/refresh tokens. Keep it secure.
- **Scopes**: We request read and modify (for labels). We do NOT request send permissions by default.
- **Data storage**: All emails are stored locally in your SQLite database.

## Token Refresh

The OAuth token expires after 1 hour, but the refresh token (valid for months) automatically renews it. If you get authentication errors:

1. Delete `./config/gmail_token.json`
2. Run `python scripts/authorize_gmail.py` again

## Scope Permissions

### gmail.readonly
- Read emails
- Read labels
- Read threads

### gmail.modify
- Create/modify labels
- Mark as read/unread
- Move to trash

### gmail.send (NOT requested by default)
- Send emails on your behalf
- Add this only if you explicitly enable the "send_email" feature

## Troubleshooting

### "Access blocked: This app's request is invalid"

- Ensure you added yourself as a test user
- Make sure OAuth consent screen is configured

### "invalid_grant: Token has been expired or revoked"

- Delete `gmail_token.json` and re-authorize

### "insufficient permission"

- Check scopes in OAuth consent screen
- Ensure you selected the correct scopes
- Re-authorize after changing scopes

## Production Deployment

For production (non-test) access:

1. Complete "OAuth consent screen" verification
2. Fill out privacy policy and terms of service
3. Submit for Google verification (may take days/weeks)
4. Once approved, any Google user can authorize

For local/small business use, staying in "Testing" mode is fine (limit: 100 users).

## References

- [Google Cloud Console](https://console.cloud.google.com/)
- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [OAuth 2.0 Guide](https://developers.google.com/identity/protocols/oauth2)
