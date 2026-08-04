# Email Notification Service

A FastAPI application that sends notifications via SendGrid. This project is designed to test the SDLC bug-fixing pipeline with a bug that **requires real SendGrid API credentials** to reproduce.

## Setup

### 1. Create SendGrid Account (Free)
- Go to https://sendgrid.com/free
- Sign up (no credit card needed)
- Generate API key in Settings → API Keys
- Verify a sender domain in Settings → Sender Authentication

### 2. Install Dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Set Environment Variables
```bash
export SENDGRID_API_KEY="your-sendgrid-api-key-here"
export SENDER_EMAIL="noreply@your-verified-domain.com"  # Must be verified in SendGrid
export BACKEND_PORT=8001
```

### 4. Run the Application
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

The API will be available at http://localhost:8001

## Known Bug

**Bug Title**: "Sender domain not verified - emails rejected by SendGrid"

**Issue**: The email service attempts to send emails using a hardcoded sender address (`noreply@company.com`) that is NOT verified in the SendGrid account. When real SendGrid API is called, it rejects the email with a 403 Forbidden error.

**Current Behavior**:
- Mock tests pass (mock doesn't validate domain verification)
- Real SendGrid API returns: 403 Forbidden "Invalid sender domain"

**Expected Behavior**:
- Code should verify that sender domain is configured in environment
- Or SendGrid account should have the domain pre-verified
- Emails should send successfully with 200 OK response

## Testing the Bug

### Phase 1: Without Credentials (Mock)
```bash
curl -X POST http://localhost:8001/send-email \
  -H "Content-Type: application/json" \
  -d '{
    "to_email": "test@example.com",
    "subject": "Test",
    "body": "Test email"
  }'
# Response: 200 OK (mock succeeds)
```

### Phase 2: With Real SendGrid Credentials
Set `SENDGRID_API_KEY` and try again:
```bash
export SENDGRID_API_KEY="SG...."
# Same request will fail with 403 Forbidden
# "Invalid Sender Domain"
```

## Project Structure

```
email-notification-service/
├── app/
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Configuration
│   ├── models.py               # Database models
│   ├── schemas.py              # Request/response schemas
│   ├── services/
│   │   └── email_service.py    # SendGrid integration
│   └── routers/
│       └── email.py            # Email endpoints
├── tests/
│   └── test_email.py           # Test suite
├── requirements.txt
└── README.md
```

## API Endpoints

### POST /send-email
Send an email notification.

**Request**:
```json
{
  "to_email": "recipient@example.com",
  "subject": "Email Subject",
  "body": "Email body content"
}
```

**Response** (Success):
```json
{
  "status": "sent",
  "message_id": "...",
  "timestamp": "2026-08-04T..."
}
```

**Response** (Failure - Domain Not Verified):
```json
{
  "status": "error",
  "error": "403 Forbidden: Invalid Sender Domain",
  "reason": "Sender domain not verified in SendGrid account"
}
```

## For SDLC Testing

This project is designed to test the autonomous bug-fixing pipeline:

1. **Validation**: Bug is VALID_REPRODUCIBLE (domain verification is a real issue)
2. **Reproduction WITHOUT credentials**: Test might pass (depends on mock)
3. **Reproduction WITH credentials**: Test fails with KeyError: SENDGRID_API_KEY or 403 error
4. **Credentials Detection**: Pipeline detects NEEDS_SENDGRID_API_KEY
5. **With Real Credentials**: Test reproduces the domain verification bug

Use this with the SDLC agent pipeline to validate the credentials workflow!
# email-notification-service
