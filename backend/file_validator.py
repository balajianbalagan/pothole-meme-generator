"""
Image file validation service
Validates file size, format, dimensions, and MIME type
"""

import logging
from io import BytesIO
from PIL import Image
from fastapi import UploadFile
from config import settings

logger = logging.getLogger(__name__)

# Allowed image MIME types
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}

# Magic bytes for image formats (file signatures)
MAGIC_BYTES = {
    b"\xFF\xD8\xFF": "JPEG",
    b"\x89\x50\x4E\x47": "PNG",
    b"\x52\x49\x46\x46": "WEBP",  # Simplified check
}


def validate_file_size(file_size_bytes: int, max_mb: float = 5.0) -> tuple[bool, str]:
    """
    Validate file size.

    Args:
        file_size_bytes: Size of file in bytes
        max_mb: Maximum allowed size in megabytes

    Returns:
        Tuple of (valid: bool, message: str)
    """
    max_bytes = max_mb * 1024 * 1024

    if file_size_bytes > max_bytes:
        return False, f"File size must be less than {max_mb}MB (current: {file_size_bytes / (1024 * 1024):.2f}MB)"

    if file_size_bytes == 0:
        return False, "File is empty"

    return True, "File size is valid"


def validate_image_magic_bytes(file_bytes: bytes) -> tuple[bool, str]:
    """
    Validate image format using magic bytes (file signature).
    This prevents uploading non-image files with image extensions.

    Args:
        file_bytes: Raw file bytes

    Returns:
        Tuple of (valid: bool, format: str or error_message: str)
    """
    if len(file_bytes) < 4:
        return False, "File is too small to be a valid image"

    # Check JPEG
    if file_bytes[:3] == b"\xFF\xD8\xFF":
        return True, "JPEG"

    # Check PNG
    if file_bytes[:4] == b"\x89\x50\x4E\x47":
        return True, "PNG"

    # Check WebP (RIFF....WEBP)
    if file_bytes[:4] == b"\x52\x49\x46\x46" and file_bytes[8:12] == b"\x57\x45\x42\x50":
        return True, "WEBP"

    return False, "File format not supported. Allowed: JPEG, PNG, WebP"


def validate_image_dimensions(file_bytes: bytes) -> tuple[bool, str]:
    """
    Validate image dimensions.
    Prevents both extremely small and extremely large images.

    Args:
        file_bytes: Raw file bytes

    Returns:
        Tuple of (valid: bool, message: str)
    """
    try:
        image = Image.open(BytesIO(file_bytes))
        width, height = image.size

        min_width = getattr(settings, "MIN_IMAGE_WIDTH", 320)
        min_height = getattr(settings, "MIN_IMAGE_HEIGHT", 240)
        max_width = getattr(settings, "MAX_IMAGE_WIDTH", 4096)
        max_height = getattr(settings, "MAX_IMAGE_HEIGHT", 4096)

        if width < min_width or height < min_height:
            return False, f"Image too small: {width}x{height} (minimum: {min_width}x{min_height})"

        if width > max_width or height > max_height:
            return False, f"Image too large: {width}x{height} (maximum: {max_width}x{max_height})"

        return True, f"Image dimensions valid: {width}x{height}"

    except Exception as e:
        logger.error(f"Error validating image dimensions: {str(e)}")
        return False, "Could not read image file"


async def validate_upload_file(file: UploadFile) -> tuple[bool, str]:
    """
    Comprehensive file validation.

    Args:
        file: UploadFile from FastAPI

    Returns:
        Tuple of (valid: bool, message: str)
    """
    max_size_mb = getattr(settings, "MAX_IMAGE_SIZE_MB", 5)

    # Read file contents
    contents = await file.read()

    # Validate file size
    valid, message = validate_file_size(len(contents), max_size_mb)
    if not valid:
        return False, message

    # Validate magic bytes / format
    valid, message = validate_image_magic_bytes(contents)
    if not valid:
        return False, message

    # Validate dimensions
    valid, message = validate_image_dimensions(contents)
    if not valid:
        return False, message

    return True, "File validation successful"


def sanitize_image(file_bytes: bytes) -> bytes:
    """
    Sanitize and compress image by re-encoding to JPEG with quality setting.
    Removes metadata and optimizes file size for pothole photos.

    Args:
        file_bytes: Raw image bytes

    Returns:
        Sanitized JPEG bytes (compressed)
    """
    try:
        image = Image.open(BytesIO(file_bytes))

        # Convert to RGB if necessary (removes alpha channel)
        if image.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            background.paste(image, mask=image.split()[-1] if image.mode == "RGBA" else None)
            image = background
        elif image.mode != "RGB":
            image = image.convert("RGB")

        # Save to JPEG with quality 85 (good quality + significant compression)
        # Quality 85: ~50-70% file size reduction vs lossless PNG
        output = BytesIO()
        image.save(output, format="JPEG", quality=85, optimize=True)
        output.seek(0)
        return output.getvalue()

    except Exception as e:
        logger.error(f"Error sanitizing image: {str(e)}")
        # Return original if sanitization fails
        return file_bytes
