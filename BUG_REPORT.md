# Bug Report: Sender Domain Not Verified

## Bug Title
**Sender domain not verified - emails rejected by real SendGrid API**

## Description
The email notification service uses a hardcoded sender email address (`noreply@company.com`) that is not verified in the SendGrid account. This causes all email sends to fail with a 403 Forbidden error when using the real SendGrid API.

Mock libraries and stubs accept any sender address without validation, so the bug goes undetected in unit tests. Only real SendGrid API calls expose this issue due to strict domain verification requirements.

## Why This Bug Requires Real Credentials

**Mock Behavior**:
- Accepts any `from_email` parameter
- Returns 200 success regardless of domain
- No validation against account's verified domains

**Real SendGrid API Behavior**:
- Validates sender domain is verified in account
- Returns 403 Forbidden if domain not verified
- Enforces strict email authentication (SPF, DKIM)

### The Bug Cannot Be Caught Without Real Credentials Because:
1. Mock libraries don't track verified domain list
2. Mock libraries don't validate email authentication
3. Mock libraries don't check account-specific configuration
4. Only the REAL SendGrid API has domain verification logic

## Required Credentials
- `SENDGRID_API_KEY`: SendGrid API key (free tier available)
- `SENDER_EMAIL`: Sender email address (must be domain-verified in SendGrid)

## Current Behavior (With Bug)
1. Application initialized with hardcoded sender: `noreply@company.com`
2. POST /email/send called with recipient email
3. Service attempts to send via SendGrid
4. **Real API rejects**: 403 Forbidden "Sender domain not verified"
5. Application returns error without helpful message

## Expected Behavior (After Fix)
1. Application should use sender email from config
2. Application should validate domain is verified before sending
3. OR application should document that domain must be pre-verified
4. Emails should send successfully with status 200

## Reproduction Steps

### Without Credentials (Mock Test Passes)
```bash
# Don't set SENDGRID_API_KEY
python -m pytest tests/test_email.py::test_send_email_without_credentials -v
# Result: PASS (or skipped)
```

### With Real Credentials (Bug Exposed)
```bash
export SENDGRID_API_KEY="SG...."
export SENDER_EMAIL="noreply@company.com"  # If not verified in SendGrid

python -m pytest tests/test_email.py::test_send_email_with_unverified_domain -v
# Result: FAIL - 403 Forbidden "Domain not verified"
```

### With Verified Domain (Bug Fixed)
```bash
# First, verify domain in SendGrid dashboard
export SENDGRID_API_KEY="SG...."
export SENDER_EMAIL="noreply@your-verified-domain.com"

python -m pytest tests/test_email.py::test_send_email_with_verified_domain -v
# Result: PASS
```

## Affected Files
- `app/services/email_service.py` (line 17): Hardcoded sender domain
- `app/config.py` (line 6): Uses default domain instead of validation

## How to Fix
1. Add domain verification check before sending
2. OR use verified domain from environment config
3. OR add validation that fails fast with helpful error

## For SDLC Pipeline Testing

This bug is perfect for testing the automated bug-fixing pipeline because:

✅ **Requires Real Credentials**: Can't be mocked away
✅ **Clear Error Signal**: 403 Forbidden is distinct and detectable
✅ **Safe to Test**: Free SendGrid tier, no charges
✅ **Reproducible**: Consistent error with unverified domain
✅ **Realistic**: Common issue in production systems

### Testing Flow
1. **Validate Bug**: Is this a real issue? → YES, domain verification is critical
2. **Reproduce Without Credentials**: Will fail/skip (credentials needed)
3. **Reproduce With Credentials**: Fails with 403 (bug reproduced!)
4. **Fix**: Add domain validation or use verified domain
5. **Test Fix**: Pass with verified domain in environment
