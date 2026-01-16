"""
Minimal temporary backend for frontend meme generation
Provides only essential endpoints:
- /api/config - Configuration flags
- /api/reverse-geocode - Ward lookup from coordinates
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
import httpx
import re

app = FastAPI(
    title="Pothole Temp Backend",
    description="Minimal backend for meme generation",
    version="0.1.0",
)

# CORS Configuration
origins = [
    "http://localhost:3000",
    "http://localhost:8000",
    "https://broad-meadow-2479.vijibalaji2003.workers.dev",
    "https://potholememer.pages.dev",
    os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else [],
]
# Flatten the list
origins = [o.strip() for o in origins if isinstance(o, str) and o.strip()] + [o.strip() for sublist in [o for o in origins if isinstance(o, list)] for o in sublist if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load councillor data
councillors_data = []
try:
    with open("../frontend/public/councillors_scraped.json", "r") as f:
        councillors_data = json.load(f)
        if isinstance(councillors_data, dict) and "councillors" in councillors_data:
            councillors_data = councillors_data["councillors"]
except Exception as e:
    print(f"Warning: Could not load councillors data: {e}")
    councillors_data = []

# Ward boundaries (approximated)
ward_boundaries = {
    1: {"min_lat": 13.10, "max_lat": 13.15, "min_lon": 80.25, "max_lon": 80.30},
    2: {"min_lat": 13.05, "max_lat": 13.10, "min_lon": 80.25, "max_lon": 80.30},
    3: {"min_lat": 13.00, "max_lat": 13.05, "min_lon": 80.25, "max_lon": 80.30},
    # Add more as needed - these are approximations
}


class ConfigResponse(BaseModel):
    enable_frontend_meme_generation: bool
    status: str


class ReverseGeocodeRequest(BaseModel):
    latitude: float
    longitude: float


class ReverseGeocodeResponse(BaseModel):
    success: bool
    ward_no: str | None
    display_name: str
    address: dict | None = None


def extract_ward_from_address(address: str) -> str | None:
    """
    Extract ward number from OpenStreetMap address string.
    Looks for patterns like "Ward 123", "ward 123", etc.
    """
    if not address:
        return None

    print(f"[DEBUG] Extracting ward from: {address}")

    # Try various patterns - Ward number comes first in Chennai addresses
    patterns = [
        r'Ward\s+(\d+)',      # "Ward 84"
        r'ward\s+(\d+)',      # "ward 84"
        r'WARD\s+(\d+)',      # "WARD 84"
        r'(\d+)\s+Ward',      # "84 Ward"
        r'(\d+)\s+ward',      # "84 ward"
    ]

    for pattern in patterns:
        match = re.search(pattern, address)
        if match:
            ward_num = match.group(1)
            print(f"[DEBUG] Ward found: {ward_num} (pattern: {pattern})")
            return ward_num

    print("[DEBUG] No ward pattern matched")
    return None


async def get_ward_by_coordinates(lat: float, lon: float) -> str | None:
    """
    Determine ward number based on coordinates using OpenStreetMap Nominatim.
    Queries the actual address and extracts ward number from the response.
    """
    try:
        # Query OpenStreetMap Nominatim API
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={
                    "lat": lat,
                    "lon": lon,
                    "format": "json",
                    "zoom": 18,
                },
                headers={"User-Agent": "Pothole-Memer/1.0"}
            )

            if response.status_code == 200:
                data = response.json()
                address = data.get("address", {})

                # Try to extract ward from various address components
                display_name = data.get("display_name", "")

                # Try ward patterns in display_name first
                ward = extract_ward_from_address(display_name)
                if ward:
                    return ward

                # Try in structured address components
                for key in ["ward", "neighbourhood", "suburb", "village"]:
                    if key in address:
                        ward = extract_ward_from_address(address[key])
                        if ward:
                            return ward
    except Exception as e:
        print(f"Error querying Nominatim: {e}")

    # Fallback: Return None so frontend can handle gracefully
    return None


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Pothole Temp Backend - Meme Generation Support"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "temp_backend"}


@app.get("/api/config")
async def get_config() -> ConfigResponse:
    """
    Return configuration flags for frontend.
    Frontend meme generation is enabled by default in temp backend.
    """
    return ConfigResponse(
        enable_frontend_meme_generation=True,
        status="operational"
    )


@app.get("/api/reverse-geocode")
async def reverse_geocode(latitude: float, longitude: float) -> ReverseGeocodeResponse:
    """
    Reverse geocode coordinates to ward number.
    Uses OpenStreetMap Nominatim to get actual address and ward info.
    """
    try:
        print(f"\n[API] reverse_geocode called with lat={latitude}, lon={longitude}")

        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Invalid coordinates")

        # Query Nominatim for the actual address
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "format": "json",
                        "zoom": 18,
                    },
                    headers={"User-Agent": "Pothole-Memer/1.0"}
                )

                print(f"[DEBUG] Nominatim response status: {response.status_code}")

                if response.status_code == 200:
                    data = response.json()
                    display_name = data.get("display_name", "Unknown Location")
                    address_data = data.get("address", {})

                    print(f"[DEBUG] Display name: {display_name}")
                    print(f"[DEBUG] Address data: {address_data}")

                    # Extract ward number from the response
                    ward_no = extract_ward_from_address(display_name)
                    if not ward_no:
                        # Try structured address components
                        print("[DEBUG] Trying address components...")
                        for key in ["ward", "neighbourhood", "suburb", "village"]:
                            if key in address_data:
                                value = address_data[key]
                                print(f"[DEBUG] Trying key '{key}': {value}")
                                ward_no = extract_ward_from_address(value)
                                if ward_no:
                                    print(f"[DEBUG] Ward found in key '{key}'")
                                    break

                    print(f"[DEBUG] Final ward_no: {ward_no}")

                    return ReverseGeocodeResponse(
                        success=True,
                        ward_no=ward_no,
                        display_name=display_name,
                        address={
                            "state": address_data.get("state", "Tamil Nadu"),
                            "country": address_data.get("country", "India"),
                            "city": address_data.get("city", address_data.get("town", "Chennai"))
                        }
                    )
                else:
                    print(f"[DEBUG] Nominatim returned status {response.status_code}")

        except Exception as e:
            print(f"[ERROR] Nominatim query error: {e}")
            import traceback
            traceback.print_exc()

        # Fallback response
        return ReverseGeocodeResponse(
            success=False,
            ward_no=None,
            display_name="Location lookup failed",
            address=None
        )

    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return ReverseGeocodeResponse(
            success=False,
            ward_no=None,
            display_name="Unknown Location",
            address=None
        )


@app.get("/api/councillors/ward/{ward_number}")
async def get_councillor_by_ward(ward_number: str):
    """
    Get councillor data for a ward.
    Returns councillor information if available.
    """
    try:
        # Search by ward_number
        for councillor in councillors_data:
            if (str(councillor.get("ward_number", "")) == ward_number or
                str(councillor.get("ward_id", "")) == ward_number or
                str(councillor.get("id", "")) == ward_number):
                return {
                    "success": True,
                    "councillor": councillor
                }

        # Not found - return placeholder
        return {
            "success": True,
            "councillor": {
                "name": f"Councillor Ward {ward_number}",
                "ward_number": ward_number,
                "contact": "Not Available",
                "image_url": None
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
