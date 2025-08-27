# email_service.py
"""
Email service using Resend API
Completely removed SMTP support - use Resend API for all email sending
"""
import logging
import os
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

# Resend API configuration
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
RESEND_ENABLED = os.getenv("RESEND_API_ENABLED", "true").lower() == "true"
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@fairydust.fun")


async def send_email(to_email: str, subject: str, body: str, html_body: Optional[str] = None):
    """Send email using Resend API"""

    # Check if Resend is explicitly disabled
    if not RESEND_ENABLED:
        logger.info(
            f"📧 Resend API disabled (RESEND_API_ENABLED={os.getenv('RESEND_API_ENABLED', 'not set')})"
        )
        logger.info(f"   Would send email to {to_email}: {subject}")
        return

    if not RESEND_API_KEY:
        logger.warning(f"⚠️ Resend API key not configured - Cannot send email to {to_email}")
        logger.warning(
            "   Set RESEND_API_KEY environment variable with your API key from https://resend.com/api-keys"
        )
        return

    try:
        import httpx

        logger.info(f"📧 Sending email to {to_email} via Resend API: {subject}")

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
                logger.info(f"✅ Successfully sent email to {to_email}: {subject}")
                return True
            else:
                logger.error(f"❌ Resend API error ({response.status_code}): {response.text}")
                logger.error(f"   Request URL: https://api.resend.com/emails")
                logger.error(f"   From: {FROM_EMAIL}, To: {to_email}")
                return False

    except Exception as e:
        logger.error(f"❌ Error sending email via Resend API: {e}")
        return False




async def send_otp_email(email: str, otp: str):
    """Send OTP verification email"""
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

    await send_email(email, subject, body, html_body)


async def send_account_deletion_confirmation(email: str, fairyname: str, deletion_id: str):
    """Send account deletion confirmation email"""
    subject = "Your fairydust account has been deleted"

    body = f"""
    Hi {fairyname},

    This email confirms that your fairydust account has been permanently deleted.

    Deletion ID: {deletion_id}
    Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC

    What was deleted:
    • Your profile and account information
    • All recipes, stories, and generated images
    • Your DUST balance and transaction history
    • Photos of people in your life
    • All app data and preferences

    Thank you for being part of fairydust.

    - The fairydust team
    """

    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #667eea;">Account Deletion Confirmation</h2>
                <p>Hi {fairyname},</p>
                <p>This email confirms that your fairydust account has been permanently deleted.</p>

                <div style="background-color: #f9f9f9; padding: 15px; border-radius: 8px; margin: 20px 0;">
                    <p style="margin: 5px 0;"><strong>Deletion ID:</strong> <code style="background: #eee; padding: 2px 4px; border-radius: 3px;">{deletion_id}</code></p>
                    <p style="margin: 5px 0;"><strong>Date:</strong> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
                </div>

                <h3 style="color: #555;">What was deleted:</h3>
                <ul style="color: #666;">
                    <li>Your profile and account information</li>
                    <li>All recipes, stories, and generated images</li>
                    <li>Your DUST balance and transaction history</li>
                    <li>Photos of people in your life</li>
                    <li>All app data and preferences</li>
                </ul>

                <p>Thank you for being part of fairydust.</p>

                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #999; font-size: 12px; text-align: center;">- The fairydust team</p>
            </div>
        </body>
    </html>
    """

    await send_email(email, subject, body, html_body)
