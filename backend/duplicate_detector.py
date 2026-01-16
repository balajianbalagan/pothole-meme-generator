"""
Location-based duplicate detection service
Uses haversine formula to calculate distance between complaints
"""

import logging
from datetime import datetime, timedelta
from enum import Enum
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models import Complaint
import math
from config import settings

logger = logging.getLogger(__name__)


class DuplicateRisk(str, Enum):
    """Risk level for duplicate complaints"""
    SAFE = "SAFE"
    WARNING = "WARNING"
    SPAM = "SPAM"


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees).

    Returns distance in meters.
    """
    # Radius of earth in meters
    R = 6371000

    # Convert decimal degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    # Haversine formula
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    distance = R * c

    return distance


async def find_nearby_complaints(
    db: Session,
    latitude: float,
    longitude: float,
    radius_m: float = 50.0,
    days: int = 7,
) -> list[Complaint]:
    """
    Find complaints near the given location within the specified time period.

    Args:
        db: Database session
        latitude: Latitude of complaint
        longitude: Longitude of complaint
        radius_m: Search radius in meters (default: 50m)
        days: Look back period in days (default: 7 days)

    Returns:
        List of nearby complaints
    """
    cutoff_date = datetime.utcnow() - timedelta(days=days)

    # Get all complaints from the time period
    recent_complaints = db.query(Complaint).filter(
        and_(
            Complaint.latitude.isnot(None),
            Complaint.longitude.isnot(None),
            Complaint.created_at >= cutoff_date,
        )
    ).all()

    nearby = []
    for complaint in recent_complaints:
        distance = haversine_distance(
            latitude,
            longitude,
            complaint.latitude,
            complaint.longitude,
        )
        if distance <= radius_m:
            nearby.append(complaint)

    return nearby


async def check_duplicate_risk(
    db: Session,
    latitude: float,
    longitude: float,
    ward_no: str,
) -> tuple[DuplicateRisk, str]:
    """
    Check if this complaint is a duplicate based on location proximity.

    Args:
        db: Database session
        latitude: Latitude of new complaint
        longitude: Longitude of new complaint
        ward_no: Ward number for context

    Returns:
        Tuple of (risk_level: DuplicateRisk, message: str)
    """
    if not latitude or not longitude:
        return DuplicateRisk.SAFE, "Location data incomplete, cannot check duplicates"

    # Get configuration
    radius_m = getattr(settings, "LOCATION_DUPLICATE_RADIUS_M", 50)
    days = getattr(settings, "LOCATION_DUPLICATE_DAYS", 7)
    spam_threshold = 3  # Number of complaints to trigger SPAM

    # Find nearby complaints
    nearby = await find_nearby_complaints(db, latitude, longitude, radius_m, days)

    if len(nearby) == 0:
        return DuplicateRisk.SAFE, "No recent complaints in this location"

    if len(nearby) >= spam_threshold:
        message = f"{len(nearby)} complaints in this location within {days} days. This area may need immediate attention!"
        logger.warning(f"SPAM risk detected: {message}")
        return DuplicateRisk.SPAM, message

    if len(nearby) >= 1:
        message = f"{len(nearby)} recent complaint(s) within {radius_m}m. Thanks for reporting!"
        return DuplicateRisk.WARNING, message

    return DuplicateRisk.SAFE, "No duplicate complaints detected"
