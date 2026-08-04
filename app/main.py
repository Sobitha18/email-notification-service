from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import email
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Email Notification Service",
    description="SendGrid-based email notification service with intentional bug for SDLC testing",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(email.router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {
        "service": "Email Notification Service",
        "version": "0.1.0",
        "bug": "Sender domain not verified - requires real SendGrid credentials to catch",
        "docs": "/docs"
    }
