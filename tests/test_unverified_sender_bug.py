"""
Reproduction test for: Hardcoded Unverified Sender Email Bug

Bug Description:
    The email notification service uses a hardcoded sender email address
    (noreply@company.com) that is not verified in the SendGrid account.
    This causes all email sends to fail with a 403 Forbidden error when
    using the real SendGrid API.

How this test reproduces the bug:
    1. Uses REAL SendGrid API (no mocks, no patches)
    2. Attempts to send email with hardcoded unverified sender (noreply@company.com)
    3. Real SendGrid API rejects with 403 Forbidden if domain not verified
    4. Test FAILS if bug exists (receives 403 error → assertion fails)
    5. Test PASSES if bug is fixed (receives 200 success → assertion passes)

Expected behavior (after fix):
    - send_email() returns status="sent" with status_code=202
    - Application successfully sends the email

Actual behavior (with bug):
    - send_email() returns status="error" with status_code=403
    - error message: "Sender domain not verified in SendGrid account"
    - or: "Invalid Sender Domain" / "Domain not verified"
"""

import pytest
import os
from app.services.email_service import EmailService


def test_hardcoded_unverified_sender_domain_reproduction():
    """
    Direct reproduction of the unverified sender domain bug.

    This test calls the REAL SendGrid API and will:
    - FAIL (AssertionError) if bug exists: receives 403 Forbidden
    - PASS if bug is fixed: receives 200 OK (202 Accepted)
    - FAIL (KeyError) if SENDGRID_API_KEY is missing

    The KeyError is expected - pipeline will detect NEEDS_CREDENTIALS.
    """
    # Get real SendGrid API key from environment
    # This will raise KeyError if not set - that's correct behavior
    api_key = os.getenv("SENDGRID_API_KEY")
    if not api_key:
        raise KeyError("SENDGRID_API_KEY environment variable not set. Credentials required.")

    # Initialize service with real credentials
    # Service will use hardcoded sender: "noreply@company.com"
    email_service = EmailService(api_key=api_key)

    # Attempt to send email with hardcoded unverified sender
    # Real SendGrid API will reject if domain not verified
    result = email_service.send_email(
        to_email="test@example.com",
        subject="Bug Reproduction: Unverified Sender",
        body="This email tests the hardcoded unverified sender domain bug."
    )

    # BUG PROOF: This assertion proves if the bug exists
    # If bug exists: result["status"] == "error" (403) → assertion fails → test fails ✓
    # If bug fixed: result["status"] == "sent" → assertion passes → test passes ✓
    assert result["status"] == "sent", (
        f"FAILED - Bug reproduced! Expected status='sent' but got '{result['status']}'. "
        f"Error: {result.get('error')}. "
        f"Status code: {result.get('status_code')}. "
        f"Details: {result.get('details')}"
    )

    # SendGrid returns 202 Accepted on successful send
    assert result["status_code"] == 202, (
        f"Expected status_code=202 but got {result.get('status_code')}"
    )

    # Message ID should be present on successful send
    assert result.get("message_id"), "Expected message_id to be present on successful send"


def test_sender_email_configuration():
    """
    Verify the hardcoded sender email configuration.

    This test checks that the service is configured with the
    hardcoded unverified sender "noreply@company.com".
    """
    api_key = os.getenv("SENDGRID_API_KEY", "dummy_key")
    email_service = EmailService(api_key=api_key)

    config = email_service.verify_configuration()

    # This verifies the hardcoded sender is being used
    assert config["sender_email"] == "noreply@company.com", (
        f"Expected sender_email='noreply@company.com' but got '{config['sender_email']}'. "
        f"Bug may already be partially fixed if this changed."
    )

    assert config["sender_domain"] == "company.com", (
        f"Expected sender_domain='company.com' but got '{config['sender_domain']}'"
    )


def test_unverified_domain_error_detection():
    """
    Test that domain verification errors are properly detected.

    When using real SendGrid API with unverified domain, the service
    should return an error dict with status="error" and status_code=403.
    """
    api_key = os.getenv("SENDGRID_API_KEY")
    if not api_key:
        raise KeyError("SENDGRID_API_KEY environment variable not set")

    email_service = EmailService(api_key=api_key)

    result = email_service.send_email(
        to_email="test@example.com",
        subject="Domain Verification Test",
        body="Testing domain verification error handling"
    )

    # If this runs with a real SendGrid key and unverified domain:
    # - result["status"] should be "error"
    # - result["status_code"] should be 403
    # If bug is fixed (domain is verified):
    # - result["status"] should be "sent"
    # - result["status_code"] should be 202

    if result["status"] == "error":
        # Bug exists: domain verification failed
        assert result["status_code"] == 403, (
            f"Unverified domain should return 403, got {result['status_code']}"
        )
        assert "Domain not verified" in result.get("error", "") or \
               "Invalid Sender Domain" in result.get("error", ""), (
            f"Expected domain verification error, got: {result.get('error')}"
        )
    else:
        # Bug is fixed: email sent successfully
        assert result["status"] == "sent"
        assert result["status_code"] == 202
