# email_service.py
import asyncio
import logging
import os
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

import aiosmtplib

logger = logging.getLogger(__name__)

# Email configuration
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@fairydust.fun")

# Timeout configuration (in seconds)
SMTP_TIMEOUT = int(os.getenv("SMTP_TIMEOUT", "30"))  # 30 second timeout
SMTP_CONNECTION_TIMEOUT = int(
    os.getenv("SMTP_CONNECTION_TIMEOUT", "10")
)  # 10 second connection timeout

# Retry configuration
MAX_RETRIES = int(os.getenv("SMTP_MAX_RETRIES", "3"))
RETRY_DELAY = int(os.getenv("SMTP_RETRY_DELAY", "5"))  # 5 seconds between retries

# Feature flag to disable emails (useful for local development)
SMTP_ENABLED = os.getenv("SMTP_ENABLED", "true").lower() == "true"


async def send_email(to_email: str, subject: str, body: str, html_body: Optional[str] = None):
    """Send email - now uses Resend API directly since SMTP is broken on Railway"""

    # Use Resend API directly (SMTP doesn't work on Railway)
    try:
        # Check if we have API key
        api_key = os.getenv("RESEND_API_KEY")
        if not api_key:
            # Fallback to SMTP if no API key (for backwards compatibility)
            logger.warning(
                "⚠️ No RESEND_API_KEY configured, trying SMTP (likely to fail on Railway)"
            )
            await send_email_via_smtp(to_email, subject, body, html_body)
            return

        # Use Resend API
        logger.info(f"📧 Sending email to {to_email} via Resend API")

        import httpx

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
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
            else:
                logger.error(f"❌ Resend API error ({response.status_code}): {response.text}")
                # Don't retry - Resend API errors are usually permanent (bad API key, etc.)

    except Exception as e:
        logger.error(f"❌ Error sending email: {e}")
        # Try SMTP as last resort
        logger.info("🔄 Attempting SMTP as last resort...")
        await send_email_via_smtp(to_email, subject, body, html_body)


async def send_email_via_smtp(
    to_email: str, subject: str, body: str, html_body: Optional[str] = None
):
    """Legacy SMTP sending - kept for backwards compatibility but doesn't work on Railway"""

    # Check if SMTP is disabled
    if not SMTP_ENABLED:
        logger.info(f"📧 SMTP disabled - Would send email to {to_email}: {subject}")
        return

    # Check if credentials are configured
    if not SMTP_USERNAME or not SMTP_PASSWORD:
        logger.warning(
            f"⚠️ SMTP credentials not configured - Skipping email to {to_email}: {subject}"
        )
        return

    message = MIMEMultipart("alternative")
    message["From"] = FROM_EMAIL
    message["To"] = to_email
    message["Subject"] = subject

    # Add plain text part
    message.attach(MIMEText(body, "plain"))

    # Add HTML part if provided
    if html_body:
        message.attach(MIMEText(html_body, "html"))

    # Retry logic
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(
                f"📧 Attempting to send email via SMTP to {to_email} (attempt {attempt + 1}/{MAX_RETRIES})"
            )

            # Send email with timeout
            await asyncio.wait_for(
                aiosmtplib.send(
                    message,
                    hostname=SMTP_HOST,
                    port=SMTP_PORT,
                    username=SMTP_USERNAME,
                    password=SMTP_PASSWORD,
                    start_tls=True,
                    timeout=SMTP_CONNECTION_TIMEOUT,  # Connection timeout
                ),
                timeout=SMTP_TIMEOUT,  # Overall operation timeout
            )

            logger.info(f"✅ Successfully sent email via SMTP to {to_email}: {subject}")
            return

        except asyncio.TimeoutError:
            logger.warning(
                f"⏱️ Timeout sending email to {to_email} (attempt {attempt + 1}/{MAX_RETRIES})"
            )
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY)

        except aiosmtplib.errors.SMTPConnectTimeoutError as e:
            logger.warning(
                f"🔌 SMTP connection timeout to {SMTP_HOST}:{SMTP_PORT} (attempt {attempt + 1}/{MAX_RETRIES}): {e}"
            )
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY)

        except aiosmtplib.errors.SMTPException as e:
            logger.error(f"❌ SMTP error sending email to {to_email}: {e}")
            # Don't retry for authentication or other SMTP errors
            break

        except Exception as e:
            logger.error(f"❌ Unexpected error sending email to {to_email}: {e}")
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY)

    # If we get here, all retries failed
    logger.error(
        f"❌ Failed to send email via SMTP to {to_email} after {MAX_RETRIES} attempts. "
        f"Subject: {subject}"
    )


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
