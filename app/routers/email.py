from fastapi import APIRouter, HTTPException, Depends
from app.schemas import SendEmailRequest, SendEmailResponse, ConfigurationResponse
from app.services.email_service import EmailService
from app.config import get_settings

router = APIRouter(prefix="/email", tags=["email"])

def get_email_service(settings = Depends(get_settings)):
    return EmailService(api_key=settings.sendgrid_api_key)

@router.post("/send", response_model=SendEmailResponse)
def send_email(
    request: SendEmailRequest,
    email_service: EmailService = Depends(get_email_service)
):
    """
    Send an email notification.

    This endpoint exposes the SendGrid domain verification bug:
    - Without SENDGRID_API_KEY: Returns error "Credentials required"
    - With invalid domain: Returns 403 "Domain not verified"
    - With valid credentials + verified domain: Returns 200 "sent"
    """
    try:
        result = email_service.send_email(
            to_email=request.to_email,
            subject=request.subject,
            body=request.body
        )
    except KeyError as e:
        # Credentials required error
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    if result["status"] == "error":
        raise HTTPException(
            status_code=result.get("status_code", 500),
            detail=result["error"]
        )

    return SendEmailResponse(**result)

@router.get("/config", response_model=ConfigurationResponse)
def get_configuration(
    email_service: EmailService = Depends(get_email_service)
):
    """Get current email service configuration."""
    return email_service.verify_configuration()

@router.post("/test")
def test_send(email_service: EmailService = Depends(get_email_service)):
    """
    Test endpoint that tries to send a test email.
    Use this to verify if SendGrid is properly configured.
    """
    return email_service.send_email(
        to_email="test@example.com",
        subject="Test Email",
        body="This is a test email from the notification service."
    )
