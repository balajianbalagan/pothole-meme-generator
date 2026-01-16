import httpx
import logging
import io
import tempfile
from pathlib import Path
from typing import Optional
from PIL import Image
from openai import OpenAI, APIError, APIConnectionError, RateLimitError
from config import settings

# Setup logging
logger = logging.getLogger(__name__)


def download_and_convert_image(image_url: str) -> Optional[bytes]:
    """
    Download image from URL and convert to PNG format if needed
    Returns PNG bytes that are < 4MB and square
    """
    if not image_url:
        logger.warning("❌ Image URL is empty or None")
        return None

    logger.info(f"📥 Downloading councillor image from: {image_url}")

    try:
        # Download image
        response = httpx.get(image_url, timeout=10)
        response.raise_for_status()
        image_data = response.content

        logger.info(f"✓ Downloaded {len(image_data)} bytes")
        logger.debug(f"   Content-Type: {response.headers.get('content-type', 'unknown')}")

        # Open image
        img = Image.open(io.BytesIO(image_data))
        logger.info(f"✓ Image format: {img.format}, Size: {img.size}, Mode: {img.mode}")

        # Resize to square (max 1024x1024 for DALL-E)
        size = min(img.width, img.height)
        if size > 1024:
            size = 1024

        # Crop to square first
        left = (img.width - size) // 2
        top = (img.height - size) // 2
        img_cropped = img.crop((left, top, left + size, top + size))
        logger.info(f"✓ Cropped to square: {img_cropped.size}")

        # Convert to RGB if needed (DALL-E requires RGB or RGBA)
        if img_cropped.mode in ('RGBA', 'LA', 'P'):
            rgb_img = Image.new('RGB', img_cropped.size, (255, 255, 255))
            rgb_img.paste(img_cropped, mask=img_cropped.split()[-1] if img_cropped.mode == 'RGBA' else None)
            img_cropped = rgb_img
        elif img_cropped.mode != 'RGB':
            img_cropped = img_cropped.convert('RGB')

        logger.info(f"✓ Converted to RGB mode")

        # Save as PNG
        png_buffer = io.BytesIO()
        img_cropped.save(png_buffer, format='PNG', quality=95)
        png_data = png_buffer.getvalue()

        file_size_mb = len(png_data) / (1024 * 1024)
        logger.info(f"✅ Converted to PNG: {len(png_data)} bytes ({file_size_mb:.2f} MB)")

        if file_size_mb > 4:
            logger.error(f"❌ Image too large: {file_size_mb:.2f} MB (max 4 MB)")
            return None

        return png_data

    except httpx.HTTPStatusError as e:
        logger.error(f"❌ HTTP Error {e.response.status_code}: {e.response.text}")
        return None
    except httpx.TimeoutException:
        logger.error(f"❌ Timeout downloading image from: {image_url}")
        return None
    except Image.UnidentifiedImageError:
        logger.error(f"❌ Unable to identify image format from: {image_url}")
        return None
    except Exception as e:
        logger.error(f"❌ Error processing image: {str(e)}", exc_info=True)
        return None


async def generate_councillor_variation(councillor_image_url: str, councillor_name: str) -> Optional[str]:
    """
    Generate a realistic variation of councillor image using DALL-E
    Takes councillor image and creates a realistic variation
    """
    logger.info(f"🎨 Starting image variation for: {councillor_name}")
    logger.debug(f"   Image URL: {councillor_image_url}")

    if not settings.OPENAI_API_KEY:
        logger.error("❌ OPENAI_API_KEY not configured")
        return None

    logger.debug(f"✓ OpenAI API Key configured")

    # Download and convert image
    logger.info("⏳ Step 1: Downloading and converting councillor image...")
    png_data = download_and_convert_image(councillor_image_url)

    if not png_data:
        logger.error("❌ Failed to download or convert councillor image")
        return None

    # Create OpenAI client
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    try:
        logger.info("⏳ Step 2: Sending request to OpenAI DALL-E API...")
        logger.debug(f"   Model: dall-e-2")
        logger.debug(f"   Action: create image variation")
        logger.debug(f"   Size: 1024x1024")
        logger.debug(f"   Count: 1")

        # Create a temporary file for the image
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_file:
            tmp_file.write(png_data)
            tmp_path = tmp_file.name

        try:
            # Call DALL-E variations endpoint
            response = client.images.create_variation(
                image=open(tmp_path, "rb"),
                model="dall-e-2",
                n=1,
                size="1024x1024",
                response_format="url",
            )

            logger.info(f"✓ OpenAI API Response received")
            logger.debug(f"   Response created timestamp: {response.created}")

            # Extract image URL
            if response.data and len(response.data) > 0:
                image_url = response.data[0].url
                logger.info(f"✅ Image variation generated successfully!")
                logger.info(f"   URL: {image_url}")
                logger.debug(f"   URL length: {len(image_url)} characters")
                return image_url
            else:
                logger.error(f"❌ No image data in response")
                logger.error(f"   Response: {response}")
                return None

        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)
            logger.debug("✓ Temporary file cleaned up")

    except RateLimitError:
        logger.error(f"❌ OpenAI Rate limit exceeded - try again in a moment")
        return None
    except APIConnectionError as e:
        logger.error(f"❌ OpenAI API connection error: {str(e)}")
        return None
    except APIError as e:
        logger.error(f"❌ OpenAI API error ({e.status_code}): {e.message}")
        logger.error(f"   Details: {e.response}")
        return None
    except Exception as e:
        logger.error(f"❌ Error generating image variation: {str(e)}", exc_info=True)
        return None
