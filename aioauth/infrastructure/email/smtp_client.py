from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from typing import Optional
from core.config.settings import settings
from core.logging.logger import logger


class EmailService:
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.username = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.EMAILS_FROM_EMAIL
        self.from_name = settings.EMAILS_FROM_NAME

    async def send_email(self, to_email: str, subject: str, body_html: str, body_text: Optional[str] = None):
        """Send email via SMTP with HTML content."""
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{self.from_name} <{self.from_email}>"
        msg["To"] = to_email

        if body_text:
            msg.attach(MIMEText(body_text, "plain"))
        msg.attach(MIMEText(body_html, "html"))

        try:
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                if self.username and self.password:
                    server.starttls()
                    server.login(self.username, self.password)
                server.sendmail(self.from_email, [to_email], msg.as_string())
            logger.info(f"Email sent successfully to {to_email} with subject '{subject}'")
        except Exception as e:
            logger.warning(f"Failed to send email to {to_email} (running in mock mode): {e}")

    async def send_verification_email(self, to_email: str, token: str):
        verify_url = f"{settings.APP_URL}/auth/verify-email?token={token}"
        html = f"""
        <div style="font-family: Arial, sans-serif; padding: 20px; background-color: #0A051B; color: #FFFFFF;">
          <h2 style="color: #A855F7;">Verify Your Email Address</h2>
          <p>Welcome to AioAuth! Please click the button below to verify your email address:</p>
          <p><a href="{verify_url}" style="background-color: #8B5CF6; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">Verify Email</a></p>
          <p>Or paste this URL in your browser: <code>{verify_url}</code></p>
          <p style="color: #888888; font-size: 12px;">This link will expire in 24 hours.</p>
        </div>
        """
        await self.send_email(to_email, "AioAuth - Verify Your Email", html)

    async def send_password_reset_email(self, to_email: str, token: str):
        reset_url = f"{settings.APP_URL}/auth/reset-password?token={token}"
        html = f"""
        <div style="font-family: Arial, sans-serif; padding: 20px; background-color: #0A051B; color: #FFFFFF;">
          <h2 style="color: #EC4899;">Password Reset Request</h2>
          <p>You requested a password reset for your AioAuth account. Click below to reset your password:</p>
          <p><a href="{reset_url}" style="background-color: #EC4899; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">Reset Password</a></p>
          <p>Or paste this URL in your browser: <code>{reset_url}</code></p>
          <p style="color: #888888; font-size: 12px;">If you did not request this, please ignore this email.</p>
        </div>
        """
        await self.send_email(to_email, "AioAuth - Reset Your Password", html)


email_service = EmailService()
