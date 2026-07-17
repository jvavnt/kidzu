import logging

logger = logging.getLogger("kidzu.email")


def send_email(to: str, subject: str, body: str) -> None:
    """Dev-mode email 'delivery': logs the message instead of sending it.

    Swap this out for a real provider (SMTP/SendGrid/Postmark) behind the
    same signature once credentials are available.
    """
    logger.info("EMAIL to=%s subject=%r\n%s", to, subject, body)


def send_verification_email(to: str, frontend_url: str, token: str) -> None:
    link = f"{frontend_url}/verify-email?token={token}"
    send_email(
        to=to,
        subject="Verify your Kidzu AI account",
        body=f"Welcome to Kidzu AI! Verify your email by visiting:\n{link}",
    )


def send_password_reset_email(to: str, frontend_url: str, token: str) -> None:
    link = f"{frontend_url}/reset-password?token={token}"
    send_email(
        to=to,
        subject="Reset your Kidzu AI password",
        body=f"Reset your password by visiting:\n{link}\nIf you didn't request this, ignore this email.",
    )
