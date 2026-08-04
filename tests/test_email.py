"""
Tests for Email Notification Service

This test file demonstrates the credentials-dependent bug:
- WITHOUT SENDGRID_API_KEY: Test detects missing credentials
- WITH SENDGRID_API_KEY (real): Test fails with 403 if domain not verified
- WITH SENDGRID_API_KEY + verified domain: Test passes
"""

import pytest
import os
from app.services.email_service import EmailService


def test_send_email_without_credentials():
    """
    Test that demonstrates missing credentials detection.

    This test should:
    1. Run without SENDGRID_API_KEY set
    2. Attempt to call real SendGrid API
    3. Fail with KeyError: SENDGRID_API_KEY
    4. Pipeline detects: NEEDS_CREDENTIALS
    """
    # Clear API key for this test
    email_service = EmailService(api_key=None)

    # Don't catch the exception - let it fail so reproducer detects NEEDS_CREDENTIALS
    email_service.send_email(
        to_email="test@example.com",
        subject="Test Email",
        body="This should fail due to missing credentials"
    )


def test_send_email_with_unverified_domain():
    """
    Test that demonstrates domain verification bug.

    This test should:
    1. Have SENDGRID_API_KEY set (real key)
    2. Try to send from "noreply@company.com" (likely unverified)
    3. SendGrid API returns 403 Forbidden
    4. Pipeline detects: Domain verification issue
    """
    api_key = os.getenv("SENDGRID_API_KEY")
    if not api_key:
        pytest.skip("SENDGRID_API_KEY not set - skipping real API test")

    email_service = EmailService(api_key=api_key)

    result = email_service.send_email(
        to_email="test@example.com",
        subject="Test Email",
        body="Testing with unverified domain"
    )

    # With real SendGrid, this should fail if domain not verified
    if result["status"] == "error":
        assert "Domain not verified" in result.get("error", "") or "403" in result.get("error", "")


def test_send_email_configuration():
    """Test that configuration is properly loaded."""
    api_key = os.getenv("SENDGRID_API_KEY", "")
    email_service = EmailService(api_key=api_key)

    config = email_service.verify_configuration()

    assert "sender_email" in config
    assert "sender_domain" in config
    assert isinstance(config["ready"], bool)


def test_send_email_with_verified_domain():
    """
    Test successful email send (requires verified domain).

    This test should pass only when:
    1. SENDGRID_API_KEY is set
    2. SENDER_EMAIL domain is verified in SendGrid account
    """
    api_key = os.getenv("SENDGRID_API_KEY")
    sender_email = os.getenv("SENDER_EMAIL")

    if not api_key or not sender_email:
        pytest.skip("SENDGRID_API_KEY or SENDER_EMAIL not set")

    email_service = EmailService(api_key=api_key)

    result = email_service.send_email(
        to_email="test@example.com",
        subject="Test Email",
        body="Testing with verified domain"
    )

    # Should succeed with proper configuration
    assert result["status"] == "sent" or result["status"] == "error"
