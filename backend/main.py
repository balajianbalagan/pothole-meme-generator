from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
import json
import uuid
import os
import logging
import shutil

# Setup logging
logger = logging.getLogger(__name__)

from config import settings
from database import Base, engine, get_db
from models import Complaint
from schemas import (
    ComplaintCreate,
    ComplaintResponse,
    ComplaintUpdate,
    ComplaintUploadResponse,
    ComplaintGalleryResponse,
    CouncillorSimple,
    # LeaderboardEntryResponse,  # DISABLED - Leaderboard temporarily disabled
    # LeaderboardResponse,  # DISABLED - Leaderboard temporarily disabled
)
import crud
from geolocation import reverse_geocode, extract_ward_number, extract_address
from councillor_data import get_councillor_by_ward
from local_image_generator import generate_councillor_card_image
from rate_limiter import limiter
from captcha import verify_captcha_token
from file_validator import validate_upload_file, sanitize_image
from duplicate_detector import check_duplicate_risk, DuplicateRisk
from slowapi.errors import RateLimitExceeded

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Backend API",
    description="FastAPI Backend Boilerplate with PostgreSQL",
    version="0.1.0",
)

# Configure CORS
origins = [
    "http://localhost:3000",
    "http://localhost",
    "http://localhost:8000",
    "https://potholememer.pages.dev",
    "https://broad-meadow-2479.vijibalaji2003.workers.dev",
]

# Add custom CORS origins from environment variable
if settings.CORS_ORIGINS:
    origins.extend(settings.CORS_ORIGINS)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure rate limiter
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Handle rate limit exceeded errors"""
    return JSONResponse(
        status_code=429,
        content={
            "success": False,
            "message": "Too many requests. Please try again later.",
            "error": "RATE_LIMIT_EXCEEDED",
        },
        headers={"Retry-After": "3600"},  # 1 hour
    )


class Message(BaseModel):
    message: str


# Root endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to FastAPI Backend"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# @app.get("/api/test/generate-card")
# async def test_generate_card(db: Session = Depends(get_db)):
#     """Test endpoint to generate a sample councillor card"""
#     try:
#         sample_card_url = await generate_councillor_card_image(
#             db,
#             "Test Councillor",
#             "84",
#             None,  # No image URL for testing
#         )
#
#         if sample_card_url:
#             return {
#                 "success": True,
#                 "message": "Test card generated successfully",
#                 "image_url": f"/api/images/{sample_card_url}",
#                 "filename": sample_card_url,
#             }
#         else:
#             return {
#                 "success": False,
#                 "message": "Failed to generate test card",
#             }
#     except Exception as e:
#         logger.error(f"Error in test endpoint: {str(e)}", exc_info=True)
#         return {
#             "success": False,
#             "message": f"Error: {str(e)}",
#         }


@app.get("/api/images/{filename}")
@limiter.limit("200/hour")
async def get_image(request: Request, filename: str):
    """Serve generated images"""
    # Security: only allow valid filenames (.png and .jpg)
    if (not filename.endswith('.png') and not filename.endswith('.jpg')) or '..' in filename or '/' in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    filepath = os.path.join("generated_images", filename)

    # Security: ensure file is within generated_images directory
    if not os.path.abspath(filepath).startswith(os.path.abspath("generated_images")):
        raise HTTPException(status_code=400, detail="Invalid file path")

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Image not found")

    # Set correct media type based on file extension
    media_type = "image/jpeg" if filename.endswith('.jpg') else "image/png"
    return FileResponse(filepath, media_type=media_type)



@app.get("/api/config")
@limiter.limit("60/hour")
async def get_config(request: Request):
    """Get public configuration flags"""
    return {
        "enable_frontend_meme_generation": settings.ENABLE_FRONTEND_MEME_GENERATION,
        "enable_image_generation": settings.ENABLE_IMAGE_GENERATION,
        "enable_rate_limiting": settings.ENABLE_RATE_LIMITING,
        "enable_captcha": settings.ENABLE_CAPTCHA,
    }


@app.get("/api/reverse-geocode")
@limiter.limit("100/hour")
async def reverse_geocode_endpoint(request: Request, latitude: float, longitude: float):
    """Reverse geocode coordinates - acts as CORS proxy for OpenStreetMap."""
    try:
        address = await reverse_geocode(latitude, longitude)
        ward_number = extract_ward_number(address)
        return {
            "address": address,
            "ward_no": ward_number,
            "lat": latitude,
            "lon": longitude,
            "success": True
        }
    except Exception as e:
        logger.warning(f"Reverse geocoding failed: {str(e)}")
        return {
            "address": None,
            "ward_no": None,
            "lat": latitude,
            "lon": longitude,
            "success": False,
            "error": str(e)
        }

# Upload endpoint

@app.post("/api/complaints/upload", response_model=ComplaintUploadResponse)
@limiter.limit(settings.RATE_LIMIT_UPLOAD)
async def upload_complaint(
    request: Request,
    latitude: float = Form(...),
    longitude: float = Form(...),
    image: UploadFile = File(...),
    captcha_token: str = Form(None),
    db: Session = Depends(get_db),
):
    """
    Upload a pothole complaint with image and GPS location.

    Required fields:
    - latitude, longitude: GPS coordinates
    - image: Pothole image (JPEG, PNG, or WebP)
    - captcha_token: Cloudflare Turnstile token
    """
    try:
        # Step 1: CAPTCHA Validation
        if settings.ENABLE_CAPTCHA:
            if not captcha_token:
                raise HTTPException(
                    status_code=400,
                    detail="CAPTCHA token is required"
                )

            success, message = await verify_captcha_token(captcha_token)
            if not success:
                raise HTTPException(
                    status_code=400,
                    detail=f"CAPTCHA verification failed: {message}"
                )

        # Step 2: File Validation
        valid, message = await validate_upload_file(image)
        if not valid:
            raise HTTPException(status_code=400, detail=message)

        # IMPORTANT: Seek back to start after validation read the file
        await image.seek(0)

        # Read image bytes BEFORE sanitization
        # (Keep original bytes for meme generation in case sanitization fails)
        image_contents = await image.read()
        logger.info(f"📸 Image uploaded: filename={image.filename}, size={len(image_contents)} bytes")

        image_contents_original = image_contents  # Store original for meme generation

        # Sanitize image (remove metadata, re-encode) for database storage
        logger.info(f"🔧 Sanitizing image for database storage...")
        image_contents = sanitize_image(image_contents)
        logger.info(f"✓ Image sanitized: {len(image_contents)} bytes")

        # Step 3: Location Duplicate Detection
        if settings.ENABLE_RATE_LIMITING:
            risk_level, risk_message = await check_duplicate_risk(
                db, latitude, longitude, None
            )

            if risk_level == DuplicateRisk.SPAM:
                logger.warning(f"SPAM risk detected: {risk_message}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Multiple complaints in this location. {risk_message}"
                )

        # Step 4: Reverse Geocoding
        geocode_result = await reverse_geocode(latitude, longitude)
        if not geocode_result:
            raise HTTPException(
                status_code=400,
                detail="Could not determine location. Please try again."
            )

        # Step 5: Extract address and ward
        address_data = extract_address(geocode_result)
        ward_no = extract_ward_number(geocode_result)

        if not ward_no:
            raise HTTPException(
                status_code=400,
                detail="Could not determine ward number for this location."
            )

        # Step 6: Create complaint with GPS data
        complaint_id = f"COMPLAINT-{str(uuid.uuid4())[:8]}"
        complaint = ComplaintCreate(
            complaint_id=complaint_id,
            pothole_image=image_contents,
            ward_no=ward_no,
            address_json=json.dumps(address_data),
        )

        db_complaint = crud.create_complaint(db, complaint)

        # Store latitude and longitude
        db_complaint.latitude = latitude
        db_complaint.longitude = longitude
        db.commit()
        db.refresh(db_complaint)

        # Step 7: Get councillor data from JSON file
        councillor_data = get_councillor_by_ward(ward_no)

        # Step 8: Generate meme (if enabled and not using frontend generation)
        generated_meme_filename = None
        if settings.ENABLE_IMAGE_GENERATION and not settings.ENABLE_FRONTEND_MEME_GENERATION and councillor_data:
            try:
                # Delete old meme if exists (get latest meme for this ward)
                old_meme = crud.get_latest_meme_for_ward(db, ward_no)
                if old_meme:
                    meme_path = f"generated_images/{old_meme}"
                    if os.path.exists(meme_path):
                        os.remove(meme_path)
                        logger.info(f"Deleted old meme: {meme_path}")

                # Generate new meme with pothole image (use original bytes before sanitization)
                generated_meme_filename = await generate_councillor_card_image(
                    db,
                    councillor_data.get("name", "Unknown"),
                    ward_no,
                    councillor_data.get("image_url"),
                    image_contents_original,  # Use original bytes, not sanitized
                )

                # Update complaint with meme filename
                db_complaint.generated_meme = generated_meme_filename
                db.commit()
                db.refresh(db_complaint)

            except Exception as e:
                logger.error(f"Meme generation error: {str(e)}")
                # Continue even if meme generation fails

        # Step 9: Build response
        councillor = None
        if councillor_data:
            councillor = CouncillorSimple(
                id=councillor_data.get("id"),
                ward_id=councillor_data.get("ward_id"),
                name=councillor_data.get("name"),
                image_url=councillor_data.get("image_url"),
                contact=councillor_data.get("contact"),
                zone=councillor_data.get("zone"),
                complaint_count=councillor_data.get("complaint_count", 0),
                latest_generated_meme=councillor_data.get("latest_generated_meme"),
            )

        # Generate shareable content
        location_name = address_data.get("display_name", "Unknown Location")
        twitter_share_text = f"Help fix potholes in Ward {ward_no}! A pothole has been reported at {location_name}. Councillor: {councillor.name if councillor else 'Unknown'}. Let's make our roads safer! @chennaicorp #PotholeReport #RoadSafety"
        whatsapp_share_text = f"Pothole Alert: Ward {ward_no}\n\nLocation: {location_name}\nCouncillor: {councillor.name if councillor else 'Unknown'}\nComplaint ID: {db_complaint.complaint_id}\n\nHelp fix potholes in our area!"

        return ComplaintUploadResponse(
            complaint_id=db_complaint.complaint_id,
            ward_no=db_complaint.ward_no,
            address_json=address_data,
            councillor=councillor,
            generated_meme=f"/api/images/{generated_meme_filename}" if generated_meme_filename else None,
            message="Complaint registered successfully! Share your meme to raise awareness.",
            twitter_share_text=twitter_share_text,
            whatsapp_share_text=whatsapp_share_text,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/complaints/{complaint_id}")
@limiter.limit(settings.RATE_LIMIT_LEADERBOARD)
async def get_complaint(complaint_id: str, request: Request, db: Session = Depends(get_db)):
    """
    Get complaint details by ID.
    Returns complaint info with councillor details and meme URL.
    """
    try:
        db_complaint = crud.get_complaint_by_id(db, complaint_id)
        if not db_complaint:
            raise HTTPException(status_code=404, detail="Complaint not found")

        # Get councillor data
        councillor_data = get_councillor_by_ward(db_complaint.ward_no)
        councillor = None
        if councillor_data:
            councillor = CouncillorSimple(
                id=councillor_data.get("id"),
                ward_id=councillor_data.get("ward_id"),
                name=councillor_data.get("name"),
                image_url=councillor_data.get("image_url"),
                contact=councillor_data.get("contact"),
                zone=councillor_data.get("zone"),
            )

        address_data = json.loads(db_complaint.address_json) if db_complaint.address_json else {}

        # Generate share texts
        location = address_data.get("road") or address_data.get("display_name", "").split(",")[0] or "Chennai"
        councillor_name = councillor.name if councillor else "Ward Councillor"

        twitter_share_text = (
            f"🚨 Pothole Alert - Ward {db_complaint.ward_no}\n\n"
            f"📍 {location}\n"
            f"👤 Councillor: {councillor_name}\n\n"
            f"Reported via PotholeMemer.com\n\n"
            f"#FixOurRoads #Chennai #PotholeAlert"
        )

        whatsapp_share_text = (
            f"🚨 Pothole Alert - Ward {db_complaint.ward_no}\n\n"
            f"📍 Location: {location}\n"
            f"👤 Councillor: {councillor_name}\n\n"
            f"Help us demand accountability! Reported via PotholeMemer.com"
        )

        return {
            "complaint_id": db_complaint.complaint_id,
            "ward_no": db_complaint.ward_no,
            "address_json": address_data,
            "councillor": councillor,
            "generated_meme": f"/api/images/{db_complaint.generated_meme}" if db_complaint.generated_meme else None,
            "message": f"Complaint details for Ward {db_complaint.ward_no}",
            "twitter_share_text": twitter_share_text,
            "whatsapp_share_text": whatsapp_share_text,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching complaint: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Complaint endpoints (DISABLED - Use only /api/complaints/upload)

# @app.post("/api/complaints", response_model=ComplaintResponse)
# async def create_complaint_endpoint(complaint: ComplaintCreate, db: Session = Depends(get_db)):
#     """Create a new complaint"""
#     db_complaint = crud.get_complaint_by_complaint_id(db, complaint.complaint_id)
#     if db_complaint:
#         raise HTTPException(status_code=400, detail="Complaint ID already exists")
#     return crud.create_complaint(db, complaint)
#
#
# @app.get("/api/complaints", response_model=list[ComplaintResponse])
# async def get_complaints_endpoint(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
#     """Get all complaints"""
#     return crud.get_all_complaints(db, skip=skip, limit=limit)
#
#
# @app.get("/api/complaints/{complaint_id}", response_model=ComplaintResponse)
# async def get_complaint_endpoint(complaint_id: int, db: Session = Depends(get_db)):
#     """Get complaint by ID"""
#     db_complaint = crud.get_complaint(db, complaint_id)
#     if not db_complaint:
#         raise HTTPException(status_code=404, detail="Complaint not found")
#     return db_complaint
#
#
# @app.get("/api/complaints/ward/{ward_no}", response_model=list[ComplaintResponse])
# async def get_complaints_by_ward_endpoint(ward_no: str, db: Session = Depends(get_db)):
#     """Get complaints by ward number"""
#     return crud.get_complaints_by_ward(db, ward_no)
#
#
# @app.get("/api/complaints/with-memes/all", response_model=list[ComplaintGalleryResponse])
# async def get_complaints_with_memes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
#     """Get all complaints that have generated memes (from Freepik or Gemini)"""
#     complaints = db.query(Complaint).filter(
#         Complaint.generated_meme.isnot(None)
#     ).offset(skip).limit(limit).all()
#     return complaints
#
#
# @app.put("/api/complaints/{complaint_id}", response_model=ComplaintResponse)
# async def update_complaint_endpoint(complaint_id: int, complaint: ComplaintUpdate, db: Session = Depends(get_db)):
#     """Update complaint"""
#     db_complaint = crud.update_complaint(db, complaint_id, complaint)
#     if not db_complaint:
#         raise HTTPException(status_code=404, detail="Complaint not found")
#     return db_complaint
#
#
# @app.delete("/api/complaints/{complaint_id}")
# async def delete_complaint_endpoint(complaint_id: int, db: Session = Depends(get_db)):
#     """Delete complaint"""
#     success = crud.delete_complaint(db, complaint_id)
#     if not success:
#         raise HTTPException(status_code=404, detail="Complaint not found")
#     return {"message": "Complaint deleted successfully"}


# Councillor endpoints (DISABLED - Use /api/leaderboard instead)

# @app.post("/api/councillors", response_model=CouncillorResponse)
# async def create_councillor_endpoint(councillor: CouncillorCreate, db: Session = Depends(get_db)):
#     """Create a new councillor"""
#     return crud.create_councillor(db, councillor)
#
#
# @app.get("/api/councillors", response_model=list[CouncillorResponse])
# async def get_councillors_endpoint(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
#     """Get all councillors"""
#     return crud.get_all_councillors(db, skip=skip, limit=limit)
#
#
# @app.get("/api/councillors/{councillor_id}", response_model=CouncillorResponse)
# async def get_councillor_endpoint(councillor_id: int, db: Session = Depends(get_db)):
#     """Get councillor by ID"""
#     db_councillor = crud.get_councillor(db, councillor_id)
#     if not db_councillor:
#         raise HTTPException(status_code=404, detail="Councillor not found")
#     return db_councillor
#
#
# @app.get("/api/councillors/ward/{ward_id}", response_model=list[CouncillorResponse])
# async def get_councillors_by_ward_endpoint(ward_id: str, db: Session = Depends(get_db)):
#     """Get councillors by ward ID"""
#     return crud.get_councillors_by_ward(db, ward_id)
#
#
# @app.put("/api/councillors/{councillor_id}", response_model=CouncillorResponse)
# async def update_councillor_endpoint(councillor_id: int, councillor: CouncillorUpdate, db: Session = Depends(get_db)):
#     """Update councillor"""
#     db_councillor = crud.update_councillor(db, councillor_id, councillor)
#     if not db_councillor:
#         raise HTTPException(status_code=404, detail="Councillor not found")
#     return db_councillor
#
#
# @app.delete("/api/councillors/{councillor_id}")
# async def delete_councillor_endpoint(councillor_id: int, db: Session = Depends(get_db)):
#     """Delete councillor"""
#     success = crud.delete_councillor(db, councillor_id)
#     if not success:
#         raise HTTPException(status_code=404, detail="Councillor not found")
#     return {"message": "Councillor deleted successfully"}


# DISABLED - Leaderboard feature temporarily disabled
# @app.get("/api/leaderboard", response_model=LeaderboardResponse)
# @limiter.limit(settings.RATE_LIMIT_LEADERBOARD)
# async def get_leaderboard(
#     request: Request,
#     limit: int = 50,
#     offset: int = 0,
#     db: Session = Depends(get_db),
# ):
#     """
#     Get leaderboard of wards with most complaints.
#     Public endpoint showing which wards have the most potholes reported.
#     """
#     try:
#         # Get wards sorted by complaint count
#         ward_stats = crud.get_leaderboard(db, limit=limit, offset=offset)
#
#         # Build leaderboard entries with councillor info from JSON
#         entries = []
#         for idx, ward_stat in enumerate(ward_stats):
#             ward_no = ward_stat['ward_no']
#             complaint_count = ward_stat['complaint_count']
#             latest_meme = ward_stat['latest_generated_meme']
#
#             # Get councillor data from JSON file
#             councillor_data = get_councillor_by_ward(ward_no)
#
#             if councillor_data:
#                 entry = LeaderboardEntryResponse(
#                     rank=offset + idx + 1,
#                     ward_no=ward_no,
#                     councillor_name=councillor_data.get('name', 'Unknown'),
#                     councillor_zone=councillor_data.get('zone', 'N/A'),
#                     complaint_count=complaint_count,
#                     meme_image_url=f"/api/wards/{ward_no}/meme" if latest_meme else None,
#                     contact=councillor_data.get('contact'),
#                 )
#                 entries.append(entry)
#
#         total_wards = crud.get_total_unique_wards(db)
#         total_complaints = crud.get_total_complaints(db)
#
#         return LeaderboardResponse(
#             total_councillors=total_wards,
#             total_complaints=total_complaints,
#             entries=entries,
#         )
#     except Exception as e:
#         logger.error(f"Leaderboard error: {str(e)}")
#         raise HTTPException(status_code=500, detail="Failed to fetch leaderboard")


@app.get("/api/wards/{ward_no}/meme")
@limiter.limit(settings.RATE_LIMIT_COUNCILLOR_MEME)
async def get_ward_meme(
    request: Request,
    ward_no: str,
    db: Session = Depends(get_db),
):
    """
    Get the latest generated meme for a ward.
    Returns the PNG image file if available.
    """
    try:
        # Get the latest meme filename for this ward
        meme_filename = crud.get_latest_meme_for_ward(db, ward_no)

        if not meme_filename:
            raise HTTPException(
                status_code=404,
                detail="Meme not found for this ward"
            )

        # Security check: prevent path traversal
        if ".." in meme_filename or "/" in meme_filename:
            raise HTTPException(status_code=400, detail="Invalid filename")

        filepath = f"generated_images/{meme_filename}"

        if not os.path.exists(filepath):
            logger.warning(f"Meme file not found: {filepath}")
            raise HTTPException(status_code=404, detail="Meme file not found")

        return FileResponse(filepath, media_type="image/png")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Meme fetch error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch meme")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
