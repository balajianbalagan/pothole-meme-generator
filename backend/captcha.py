"""
Cloudflare Turnstile CAPTCHA validation service
"""

import httpx
import logging
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)

TURNSTILE_VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


async def verify_captcha_token(token: str, secret_key: Optional[str] = None) -> tuple[bool, str]:
    """
    Verify a Cloudflare Turnstile CAPTCHA token.

    Args:
        token: The CAPTCHA token from the client
        secret_key: Optional override for the secret key (uses settings.TURNSTILE_SECRET_KEY if not provided)

    Returns:
        Tuple of (success: bool, message: str)
    """
    if not token:
        return False, "CAPTCHA token is missing"

    secret = secret_key or settings.TURNSTILE_SECRET_KEY
    if not secret:
        logger.error("TURNSTILE_SECRET_KEY not configured")
        return False, "CAPTCHA validation not configured on server"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                TURNSTILE_VERIFY_URL,
                json={
                    "secret": secret,
                    "response": token,
                },
                timeout=10.0,
            )

            if response.status_code != 200:
                logger.error(f"Cloudflare CAPTCHA API error: {response.status_code}")
                return False, "CAPTCHA verification service error"

            data = response.json()

            if data.get("success"):
                logger.debug("CAPTCHA verification successful")
                return True, "CAPTCHA verified successfully"
            else:
                error_codes = data.get("error-codes", [])
                logger.warning(f"CAPTCHA verification failed with errors: {error_codes}")
                return False, "CAPTCHA verification failed"

    except httpx.TimeoutException:
        logger.error("CAPTCHA verification timeout")
        return False, "CAPTCHA verification timed out"
    except Exception as e:
        logger.error(f"CAPTCHA verification error: {str(e)}")
        return False, f"CAPTCHA verification error: {str(e)}"


async def validate_captcha(token: str) -> bool:
    """
    Quick validation function that just returns True/False.
    Use verify_captcha_token() for detailed error messages.
    """
    success, _ = await verify_captcha_token(token)
    return success
