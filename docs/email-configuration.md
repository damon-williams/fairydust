# Email Configuration Guide

fairydust supports multiple email delivery methods with automatic fallback.

## Configuration Options

### Method 1: SMTP (Default)

Configure these environment variables:

```bash
# SMTP Server Settings
SMTP_HOST=smtp.resend.com  # or smtp.gmail.com, etc.
SMTP_PORT=587
SMTP_USERNAME=resend  # or your email
SMTP_PASSWORD=your-password

# Sender Settings
FROM_EMAIL=noreply@fairydust.fun

# Timeout Settings (optional)
SMTP_TIMEOUT=30  # Overall operation timeout in seconds
SMTP_CONNECTION_TIMEOUT=10  # Connection timeout in seconds

# Retry Settings (optional)
SMTP_MAX_RETRIES=3  # Number of retry attempts
SMTP_RETRY_DELAY=5  # Seconds between retries

# Feature Flag (optional)
SMTP_ENABLED=true  # Set to false to disable emails (useful for local dev)
```

### Method 2: Resend API (Fallback)

For better reliability, especially in cloud environments:

```bash
# Enable Resend API
RESEND_API_ENABLED=true
RESEND_API_KEY=re_xxxxxxxxxxxxx  # Your Resend API key

# This will be used as automatic fallback if SMTP fails
```

## Common Issues & Solutions

### SMTP Connection Timeout

**Error**: `SMTPConnectTimeoutError: Timed out connecting to smtp.resend.com on port 587`

**Possible Causes**:
1. **Firewall blocking outbound SMTP**: Many cloud providers block port 587/25
2. **Network connectivity issues**: Check if you can reach the SMTP server
3. **Resend service issues**: Check Resend status page

**Solutions**:

1. **Use Resend API instead of SMTP**:
   ```bash
   RESEND_API_ENABLED=true
   RESEND_API_KEY=your-api-key
   ```

2. **Increase timeouts**:
   ```bash
   SMTP_TIMEOUT=60
   SMTP_CONNECTION_TIMEOUT=30
   ```

3. **Check firewall rules**:
   ```bash
   # Test connection
   telnet smtp.resend.com 587
   ```

4. **For Railway/Cloud deployments**:
   - Use Resend API instead of SMTP
   - Or use a different SMTP provider that uses port 465 (SSL)

### Local Development

For local development without email:

```bash
SMTP_ENABLED=false  # Disables email sending, logs what would be sent
```

## Testing Email Configuration

```python
# Test script
from shared.email_service import send_email
import asyncio

async def test():
    await send_email(
        "test@example.com",
        "Test Subject",
        "Test body",
        "<h1>Test HTML</h1>"
    )

asyncio.run(test())
```

## Monitoring

The email service logs detailed information:
- 📧 Email send attempts
- ✅ Successful sends
- ⏱️ Timeouts
- 🔌 Connection issues
- ❌ Failures
- 🔄 Fallback attempts

Check logs for troubleshooting:
```bash
grep "📧\|✅\|❌\|⏱️\|🔌\|🔄" your-logs.log
```