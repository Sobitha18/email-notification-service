from pydantic import BaseModel, EmailStr

class SendEmailRequest(BaseModel):
    to_email: EmailStr
    subject: str
    body: str

class SendEmailResponse(BaseModel):
    status: str  # "sent" | "error"
    message_id: str | None = None
    status_code: int | None = None
    error: str | None = None
    details: str | None = None
    requires_credentials: bool = False

class ConfigurationResponse(BaseModel):
    has_api_key: bool
    sender_email: str
    sender_domain: str
    ready: bool
