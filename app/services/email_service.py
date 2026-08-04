"""Email notification service using SendGrid.

BUG: The sender_email is hardcoded to "noreply@company.com" which may not be
verified in the SendGrid account. Real SendGrid API will reject this with 403
Forbidden. Mock libraries won't catch this error.
"""

import os
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, Content, To

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self, api_key: str = None):
        # BUG: If SENDGRID_API_KEY is not set, this will fail
        # When running without credentials, it uses mock/stub
        # When running with real API, it validates domain verification
        self.api_key = api_key or os.getenv("SENDGRID_API_KEY")
        self.sg_client = SendGridAPIClient(self.api_key) if self.api_key else None

        # BUG: Hardcoded sender email - must be verified in SendGrid account
        self.sender_email = os.getenv("SENDER_EMAIL", "noreply@company.com")

    def send_email(self, to_email: str, subject: str, body: str) -> dict:
        """
        Send email using SendGrid.

        This method REQUIRES real SendGrid credentials to work properly.
        - Without credentials: Will fail with auth error
        - With invalid domain: Will fail with 403 Forbidden "Domain not verified"
        - With real credentials + verified domain: Will succeed
        """

        if not self.api_key:
            # First attempt without credentials - test will fail
            raise KeyError("SENDGRID_API_KEY environment variable not set. Credentials required.")

        try:
            # Create email message
            message = Mail(
                from_email=self.sender_email,  # BUG: This domain might not be verified!
                to_emails=To(to_email),
                subject=subject,
                plain_text_content=Content("text/plain", body)
            )

            # Send via real SendGrid API
            # This is where the bug manifests:
            # - Mock: Accepts any sender domain
            # - Real SendGrid: Returns 403 if domain not verified
            response = self.sg_client.send(message)

            return {
                "status": "sent",
                "status_code": response.status_code,
                "message_id": response.headers.get("X-Message-Id", "unknown"),
                "error": None
            }

        except Exception as e:
            error_msg = str(e)
            # Detect domain verification error
            if "403" in error_msg or "Domain not verified" in error_msg or "Invalid Sender Domain" in error_msg:
                return {
                    "status": "error",
                    "status_code": 403,
                    "error": "Sender domain not verified in SendGrid account",
                    "details": error_msg,
                    "requires_credentials": True
                }

            return {
                "status": "error",
                "status_code": 500,
                "error": str(e),
                "requires_credentials": False
            }

    def verify_configuration(self) -> dict:
        """Check if SendGrid is properly configured."""
        return {
            "has_api_key": bool(self.api_key),
            "sender_email": self.sender_email,
            "sender_domain": self.sender_email.split("@")[1] if "@" in self.sender_email else "unknown",
            "ready": bool(self.api_key) and "@" in self.sender_email
        }
