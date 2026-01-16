"""
Rate limiting configuration using slowapi
Supports IP-based rate limiting with X-Forwarded-For header support for proxies
"""

from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request
import logging
from config import settings

logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    """
    Extract client IP address from request.
    Supports X-Forwarded-For header for reverse proxy scenarios.
    """
    # Check X-Forwarded-For header first (set by reverse proxies like nginx, CloudFlare)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # X-Forwarded-For can contain multiple IPs, take the first one
        client_ip = forwarded_for.split(",")[0].strip()
        return client_ip

    # Fallback to direct connection
    if request.client:
        return request.client.host

    # Default fallback
    return "unknown"


# Initialize limiter with custom key function
limiter = Limiter(
    key_func=get_client_ip,
    enabled=settings.ENABLE_RATE_LIMITING  # Respect the feature flag
)


# Rate limit definitions (can be overridden from config)
RATE_LIMITS = {
    "upload": "3/hour",           # 3 complaints per hour per IP
    "leaderboard": "60/hour",     # 60 leaderboard views per hour per IP
    "councillor_meme": "30/hour", # 30 meme views per hour per IP
    "reverse_geocode": "100/hour", # 100 geocode requests per hour per IP
    "config": "60/hour",          # 60 config checks per hour per IP
    "images": "200/hour",         # 200 image downloads per hour per IP
    "health": None,               # Unlimited
}


def get_rate_limit(endpoint: str) -> str:
    """Get rate limit for a specific endpoint"""
    return RATE_LIMITS.get(endpoint, "100/hour")
