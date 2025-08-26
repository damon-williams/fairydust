# resend_service.py
"""
Alternative email service using Resend's API instead of SMTP.
This is more reliable than SMTP, especially in cloud environments.
"""
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

# Resend API configuration
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
RESEND_ENABLED = os.getenv("RESEND_API_ENABLED", "false").lower() == "true"
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@fairydust.fun")


async def send_email_via_api(
    to_email: str, subject: str, body: str, html_body: Optional[str] = None
):
    """Send email using Resend's API instead of SMTP"""

    # Check if explicitly disabled
    logger.debug(f"RESEND_API_ENABLED env var: {os.getenv('RESEND_API_ENABLED', 'not set')}")
    if not RESEND_ENABLED:
        logger.info(
            f"📧 Resend API disabled (RESEND_API_ENABLED={os.getenv('RESEND_API_ENABLED', 'not set')})"
        )
        logger.info(f"   Would send email to {to_email}: {subject}")
        return False

    if not RESEND_API_KEY:
        logger.warning(f"⚠️ Resend API key not configured - Cannot send email to {to_email}")
        logger.warning(
            "   Set RESEND_API_KEY environment variable with your API key from https://resend.com/api-keys"
        )
        return False

    # Log that we have the API key (mask it for security)
    masked_key = (
        f"{RESEND_API_KEY[:7]}...{RESEND_API_KEY[-4:]}" if len(RESEND_API_KEY) > 11 else "***"
    )
    logger.info(f"🔑 Resend API key found: {masked_key}")

    try:
        import httpx

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": FROM_EMAIL,
                    "to": to_email,
                    "subject": subject,
                    "text": body,
                    "html": html_body if html_body else None,
                },
                timeout=30.0,
            )

            if response.status_code == 200:
                logger.info(f"✅ Successfully sent email via Resend API to {to_email}: {subject}")
                return True
            else:
                logger.error(f"❌ Resend API error ({response.status_code}): {response.text}")
                logger.error("   Request URL: https://api.resend.com/emails")
                logger.error(f"   From: {FROM_EMAIL}, To: {to_email}")
                return False

    except Exception as e:
        logger.error(f"❌ Error sending email via Resend API: {e}")
        return False


async def send_otp_email_via_api(email: str, otp: str):
    """Send OTP verification email via Resend API"""
    subject = "Your fairydust verification code"

    body = f"""
    Your verification code is: {otp}

    This code will expire in 10 minutes.

    If you didn't request this code, please ignore this email.

    - The fairydust team
    """

    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #667eea;">Your fairydust verification code</h2>
                <div style="background-color: #f4f4f4; padding: 20px; border-radius: 8px; text-align: center; margin: 20px 0;">
                    <h1 style="font-size: 36px; letter-spacing: 8px; color: #667eea; margin: 0;">{otp}</h1>
                </div>
                <p>This code will expire in 10 minutes.</p>
                <p style="color: #666; font-size: 14px;">If you didn't request this code, please ignore this email.</p>
                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #999; font-size: 12px; text-align: center;">- The fairydust team</p>
            </div>
        </body>
    </html>
    """

    return await send_email_via_api(email, subject, body, html_body)
