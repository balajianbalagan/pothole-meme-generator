import json
import os
from typing import Optional
from shapely.geometry import Point, shape


# Load GCC Division GeoJSON data once at module load
GCC_GEOJSON_PATH = os.path.join(os.path.dirname(__file__), "GCC_DIVISION.geojson")
_gcc_data = None


def _load_gcc_geojson():
    """Load GCC Division GeoJSON file"""
    global _gcc_data
    if _gcc_data is None:
        with open(GCC_GEOJSON_PATH, 'r', encoding='utf-8') as f:
            _gcc_data = json.load(f)
    return _gcc_data


async def reverse_geocode(latitude: float, longitude: float) -> Optional[dict]:
    """
    Reverse geocode coordinates using local GCC Division GeoJSON data
    Returns ward and zone information by checking if point is within polygon boundaries
    """
    try:
        # Load GeoJSON data
        gcc_data = _load_gcc_geojson()

        # Create point from coordinates
        point = Point(longitude, latitude)  # Note: GeoJSON uses (lon, lat) order

        # Search through all features to find which polygon contains the point
        for feature in gcc_data.get('features', []):
            # Convert ESRI JSON geometry to standard GeoJSON format
            # ESRI uses "rings" instead of "coordinates"
            geometry = feature.get('geometry', {})
            if 'rings' in geometry:
                # Convert ESRI format to GeoJSON format
                geojson_geometry = {
                    'type': 'Polygon',
                    'coordinates': geometry['rings']
                }
            else:
                geojson_geometry = geometry

            # Convert GeoJSON geometry to Shapely shape
            polygon = shape(geojson_geometry)

            # Check if point is within this polygon
            if polygon.contains(point):
                attributes = feature.get('attributes', {})
                ward_no = attributes.get('Ward')
                zone_no = attributes.get('Zone')

                # Return data in a format similar to what the app expects
                return {
                    'ward': ward_no,
                    'zone': zone_no,
                    'latitude': latitude,
                    'longitude': longitude,
                    'source': 'GCC_DIVISION',
                    'display_name': f"Ward {ward_no}, Zone {zone_no}, Greater Chennai Corporation",
                    'address': {
                        'ward': f"Ward {ward_no}",
                        'zone': f"Zone {zone_no}",
                        'city': 'Chennai',
                        'state': 'Tamil Nadu',
                        'country': 'India'
                    }
                }

        # Point not found in any ward
        return None

    except Exception as e:
        raise Exception(f"GCC GeoJSON lookup error: {str(e)}")


def extract_ward_number(geocode_response: dict) -> Optional[str]:
    """
    Extract ward number from geocode response
    Now works with GCC GeoJSON data instead of Nominatim
    """
    if not geocode_response:
        return None

    # Direct ward number from GCC data
    ward = geocode_response.get('ward')
    if ward is not None:
        return str(ward)

    # Fallback: try to extract from address
    address = geocode_response.get("address", {})
    if "ward" in address:
        ward_str = address["ward"]
        # Extract numeric part if present (e.g., "Ward 123" -> "123")
        import re
        match = re.search(r'\d+', ward_str)
        if match:
            return match.group()

    return None


def extract_address(geocode_response: dict) -> dict:
    """
    Extract address details from geocode response
    Returns a JSON-serializable dictionary
    """
    if not geocode_response:
        return {}

    address = geocode_response.get("address", {})
    display_name = geocode_response.get("display_name", "")

    return {
        "display_name": display_name,
        "ward": address.get("ward", ""),
        "zone": address.get("zone", ""),
        "city": address.get("city", "Chennai"),
        "state": address.get("state", "Tamil Nadu"),
        "country": address.get("country", "India"),
        "latitude": geocode_response.get("latitude"),
        "longitude": geocode_response.get("longitude"),
    }
