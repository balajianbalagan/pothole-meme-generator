# Main.py Implementation Updates

## Phase 1: Imports (Add at the top)

```python
# Add these imports after existing imports
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from rate_limiter import limiter
from captcha import verify_captcha_token
from file_validator import validate_upload_file, sanitize_image
from duplicate_detector import check_duplicate_risk, DuplicateRisk
import os
import shutil
import logging
from slowapi.errors import RateLimitExceeded
```

## Phase 2: Rate Limiter Middleware (after CORS middleware)

```python
# Add after CORSMiddleware setup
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
```

## Phase 3: Update Upload Endpoint

Replace the entire `/api/complaints/upload` endpoint with:

```python
@app.post("/api/complaints/upload")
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

        # Sanitize image (remove metadata, re-encode)
        image_contents = await image.read()
        image_contents = sanitize_image(image_contents)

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

        # Step 7: Get or create councillor
        councillor = get_councillor_by_ward(ward_no)

        # Step 8: Generate meme (if enabled)
        generated_meme_filename = None
        if settings.ENABLE_IMAGE_GENERATION and councillor:
            try:
                # Delete old meme if exists
                if councillor.get("id"):
                    old_meme = crud.get_councillor(db, councillor["id"])
                    if old_meme and old_meme.latest_generated_meme:
                        meme_path = f"generated_images/{old_meme.latest_generated_meme}"
                        if os.path.exists(meme_path):
                            os.remove(meme_path)
                            logger.info(f"Deleted old meme: {meme_path}")

                # Generate new meme
                generated_meme_filename = await generate_councillor_card_image(
                    db,
                    councillor.get("name", "Unknown"),
                    ward_no,
                    councillor.get("image_url"),
                )

                # Update councillor in database
                if councillor and councillor.get("id"):
                    crud.update_councillor_meme(db, councillor["id"], generated_meme_filename)
                    crud.increment_councillor_complaint_count(db, councillor["id"])

                # Update complaint with meme filename
                db_complaint.generated_meme = generated_meme_filename
                db.commit()
                db.refresh(db_complaint)

            except Exception as e:
                logger.error(f"Meme generation error: {str(e)}")
                # Continue even if meme generation fails

        # Step 9: Build response
        councillor_simple = None
        if councillor:
            councillor_simple = CouncillorSimple(
                id=councillor.get("id"),
                ward_id=councillor.get("ward_id"),
                name=councillor.get("name"),
                image_url=councillor.get("image_url"),
                contact=councillor.get("contact"),
                zone=councillor.get("zone"),
                complaint_count=councillor.get("complaint_count", 0),
                latest_generated_meme=councillor.get("latest_generated_meme"),
            )

        response = ComplaintUploadResponse(
            complaint_id=db_complaint.complaint_id,
            ward_no=db_complaint.ward_no,
            address_json=address_data,
            councillor=councillor_simple,
            generated_meme=f"/api/images/{generated_meme_filename}" if generated_meme_filename else None,
            message="Complaint registered successfully! Share your meme to raise awareness.",
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
```

## Phase 4: Add Leaderboard Endpoints (add at the end before app.run())

```python
@app.get("/api/leaderboard", response_model=LeaderboardResponse)
@limiter.limit(settings.RATE_LIMIT_LEADERBOARD)
async def get_leaderboard(
    request: Request,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """
    Get leaderboard of councillors with most complaints.
    Public endpoint showing which councillors have the most potholes reported.
    """
    try:
        # Get councillors sorted by complaint count
        councillors = crud.get_leaderboard(db, limit=limit, offset=offset)

        # Build leaderboard entries with rank
        entries = [
            LeaderboardEntryResponse(
                rank=offset + idx + 1,
                councillor_id=c.id,
                councillor_name=c.name,
                councillor_zone=c.zone,
                complaint_count=c.complaint_count or 0,
                meme_image_url=f"/api/councillors/{c.id}/meme" if c.latest_generated_meme else None,
                contact=c.contact,
            )
            for idx, c in enumerate(councillors)
        ]

        total_councillors = crud.get_total_councillors(db)
        total_complaints = crud.get_total_complaints(db)

        return LeaderboardResponse(
            total_councillors=total_councillors,
            total_complaints=total_complaints,
            entries=entries,
        )
    except Exception as e:
        logger.error(f"Leaderboard error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch leaderboard")


@app.get("/api/councillors/{councillor_id}/meme")
@limiter.limit(settings.RATE_LIMIT_COUNCILLOR_MEME)
async def get_councillor_meme(
    request: Request,
    councillor_id: int,
    db: Session = Depends(get_db),
):
    """
    Get the latest generated meme for a councillor.
    Returns the PNG image file if available.
    """
    try:
        councillor = crud.get_councillor(db, councillor_id)

        if not councillor or not councillor.latest_generated_meme:
            raise HTTPException(
                status_code=404,
                detail="Meme not found for this councillor"
            )

        # Validate filename and serve
        filename = councillor.latest_generated_meme

        # Security check: prevent path traversal
        if ".." in filename or "/" in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")

        filepath = f"generated_images/{filename}"

        if not os.path.exists(filepath):
            logger.warning(f"Meme file not found: {filepath}")
            raise HTTPException(status_code=404, detail="Meme file not found")

        return FileResponse(filepath, media_type="image/png")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Meme fetch error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch meme")
```

## Phase 5: Restrict Old Endpoints

Comment out or remove these endpoints from main.py:
```python
# REMOVE or disable:
# @app.get("/api/complaints")
# @app.get("/api/complaints/{complaint_id}")
# @app.put("/api/complaints/{complaint_id}")
# @app.delete("/api/complaints/{complaint_id}")
# @app.get("/api/councillors")
# @app.get("/api/councillors/{id}")
# @app.post("/api/councillors")
# @app.put("/api/councillors/{id}")
# @app.delete("/api/councillors/{id}")
# @app.get("/api/test/generate-card")
```

## Integration Steps

1. Add all imports from Phase 1
2. Add rate limiter exception handler from Phase 2
3. Replace the upload endpoint with Phase 3
4. Add new leaderboard endpoints from Phase 4
5. Comment out old endpoints from Phase 5
6. Update requirements.txt to include slowapi
7. Test each endpoint

## Important Notes

- The upload endpoint now:
  ✅ Validates CAPTCHA token
  ✅ Validates file size, format, dimensions
  ✅ Checks for duplicate locations (proximity-based)
  ✅ Reverse geocodes to get address & ward
  ✅ Deletes old councillor meme before creating new one
  ✅ Increments councillor complaint count
  ✅ Stores latitude & longitude for future duplicate checks

- Rate limiting is per-IP using X-Forwarded-For header
- All endpoints return proper error codes and messages
- CAPTCHA, rate limiting, and duplicate detection can be disabled via config
