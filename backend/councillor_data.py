import json
import os
from typing import Optional, List


def normalize_councillor(councillor: dict) -> dict:
    """
    Normalize councillor data from scrape format to app format
    Handles both old and new JSON formats
    """
    # If already normalized, return as is
    if "ward_id" in councillor:
        return councillor

    # Normalize from scraped format
    normalized = {
        "id": councillor.get("id"),
        "ward_id": f"W{councillor.get('ward_number', 0):03d}" if councillor.get('ward_number') else None,
        "ward_number": councillor.get("ward_number"),  # Keep for reference
        "name": councillor.get("name", ""),
        "image_url": councillor.get("image_url"),
        "contact": councillor.get("phone", councillor.get("contact")),
        "email": councillor.get("email"),
        "zone": councillor.get("zone"),
        "zone_number": councillor.get("zone_number"),
    }

    return normalized


def load_councillors() -> List[dict]:
    """Load councillors from JSON file (supports both formats)"""
    # Try multiple possible paths in order of preference
    possible_paths = [
        "../councillors.json",
        "../../councillors.json",
    ]

    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Normalize all councillors to standard format
                    if isinstance(data, list):
                        return [normalize_councillor(c) for c in data]
                    return [normalize_councillor(data)]
            except (json.JSONDecodeError, OSError):
                continue

    # Fallback to default empty list
    return []


def get_councillor_by_ward(ward_id: str) -> Optional[dict]:
    """
    Get councillor details by ward number/ID
    Supports matching both:
    - Ward number as string: "4", "58"
    - Ward ID as string: "W004", "W058"
    """
    councillors = load_councillors()

    # Normalize input ward_id (remove leading zeros and W prefix)
    try:
        ward_num = str(ward_id).strip().lstrip('W').lstrip('0') or "0"
    except:
        ward_num = str(ward_id)

    for councillor in councillors:
        # Match against both ward_number and ward_id
        council_ward_num = str(councillor.get("ward_number", "")).strip().lstrip('0') or "0"
        council_ward_id = str(councillor.get("ward_id", "")).strip().lstrip('W').lstrip('0') or "0"

        if ward_num == council_ward_num or ward_num == council_ward_id:
            return councillor

    return None


def get_councillors_by_zone(zone: str) -> List[dict]:
    """Get all councillors in a specific zone"""
    councillors = load_councillors()

    return [
        c for c in councillors
        if str(c.get("zone", "")).lower() == str(zone).lower()
        or str(c.get("zone_number", "")).lower() == str(zone).lower()
    ]
