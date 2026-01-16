import logging
import httpx
from typing import Optional
from config import settings
import hmac
import hashlib
import base64
import time
import random
import string
from urllib.parse import quote

# Setup logging
logger = logging.getLogger(__name__)

# Twitter API v2 endpoint
TWITTER_API_URL = "https://api.twitter.com/2/tweets"


def _generate_nonce():
    """Generate a random nonce for OAuth 1.0a"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=32))


def _generate_oauth_signature(
    method: str,
    url: str,
    oauth_params: dict,
    consumer_secret: str,
    access_token_secret: str,
) -> str:
    """
    Generate OAuth 1.0a signature using HMAC-SHA1
    """
    # Create parameter string
    params = sorted(oauth_params.items())
    param_string = '&'.join([f"{quote(str(k), safe='')}={quote(str(v), safe='')}" for k, v in params])

    # Create signature base string
    base_string = f"{method}&{quote(url, safe='')}&{quote(param_string, safe='')}"

    # Create signing key
    signing_key = f"{consumer_secret}&{access_token_secret}"

    # Generate signature
    signature = base64.b64encode(
        hmac.new(
            signing_key.encode('utf-8'),
            base_string.encode('utf-8'),
            hashlib.sha1
        ).digest()
    ).decode('utf-8')

    return signature


def _build_oauth_header(
    consumer_key: str,
    consumer_secret: str,
    access_token: str,
    access_token_secret: str,
    method: str = "POST",
) -> str:
    """
    Build OAuth 1.0a Authorization header
    """
    timestamp = str(int(time.time()))
    nonce = _generate_nonce()

    # OAuth parameters (for signature calculation)
    oauth_params = {
        'oauth_consumer_key': consumer_key,
        'oauth_token': access_token,
        'oauth_signature_method': 'HMAC-SHA1',
        'oauth_timestamp': timestamp,
        'oauth_nonce': nonce,
        'oauth_version': '1.0',
    }

    logger.debug(f"OAuth timestamp: {timestamp}")
    logger.debug(f"OAuth nonce: {nonce}")

    # Generate signature
    signature = _generate_oauth_signature(
        method,
        TWITTER_API_URL,
        oauth_params,
        consumer_secret,
        access_token_secret,
    )

    logger.debug(f"OAuth signature generated: {signature[:20]}...")

    # Add signature to OAuth params
    oauth_params['oauth_signature'] = signature

    # Build header
    auth_header = 'OAuth ' + ', '.join([
        f'{k}="{quote(str(v), safe="")}"'
        for k, v in sorted(oauth_params.items())
    ])

    logger.debug(f"Auth header built (length: {len(auth_header)})")

    return auth_header


async def post_pothole_complaint_tweet(
    complaint_id: str,
    ward_no: str,
    location: str,
    councillor_name: Optional[str] = None,
    councillor_contact: Optional[str] = None,
) -> Optional[str]:
    """
    Post a tweet about a pothole complaint to notify the councillor
    This is a notification system, not shaming - just informing about pothole reports
    Requires OAuth 1.0a User Context credentials
    Returns the tweet ID if successful, None otherwise
    """
    logger.info(f"🐦 Posting pothole report notification for {complaint_id}")

    # Check for required OAuth 1.0a credentials
    if not all([settings.X_API_KEY, settings.X_API_SECRET, settings.X_ACCESS_TOKEN, settings.X_ACCESS_TOKEN_SECRET]):
        logger.warning("⚠️ Twitter OAuth 1.0a credentials not configured, skipping tweet")
        logger.warning("   Required: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET")
        return None

    try:
        # Build the tweet text - professional, informative tone
        tweet_text = f"""🚨 Pothole Report Notification 🚨

Ward: {ward_no}
Location: {location}
Report ID: {complaint_id}
"""

        if councillor_name:
            tweet_text += f"\n📧 Notifying Councillor: {councillor_name}"

        if councillor_contact:
            tweet_text += f"\n📞 Contact: {councillor_contact}"

        tweet_text += "\n\nA citizen has reported a pothole in your ward. Please review and take appropriate action.\n#RoadMaintenance #CivicEngagement"

        # Build OAuth 1.0a Authorization header
        auth_header = _build_oauth_header(
            settings.X_API_KEY,
            settings.X_API_SECRET,
            settings.X_ACCESS_TOKEN,
            settings.X_ACCESS_TOKEN_SECRET,
        )

        payload = {
            "text": tweet_text,
        }

        headers = {
            "Authorization": auth_header,
            "Content-Type": "application/json",
        }

        logger.info(f"⏳ Posting notification tweet to Twitter API...")
        logger.debug(f"Tweet content: {tweet_text}")

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                TWITTER_API_URL,
                json=payload,
                headers=headers,
            )

            if response.status_code == 201:
                response_data = response.json()
                tweet_id = response_data.get("data", {}).get("id")
                logger.info(f"✅ Notification tweet posted! Tweet ID: {tweet_id}")
                return tweet_id
            else:
                logger.error(
                    f"❌ Failed to post tweet. Status: {response.status_code}"
                )
                logger.error(f"Response: {response.text}")
                return None

    except Exception as e:
        logger.error(f"❌ Error posting notification tweet: {str(e)}", exc_info=True)
        return None
