import httpx
import base64
import json
import logging
from typing import Optional
from config import settings

# Setup logging
logger = logging.getLogger(__name__)


async def download_image_as_base64(image_url: str) -> Optional[str]:
    """
    Download image from URL and convert to base64
    """
    if not image_url:
        logger.warning("❌ Image URL is empty or None")
        return None

    logger.info(f"📥 Downloading councillor image from: {image_url}")
    logger.debug(f"   URL length: {len(image_url)} characters")

    try:
        async with httpx.AsyncClient() as client:
            logger.debug(f"⏳ Sending HTTP GET request...")
            response = await client.get(image_url, timeout=10)
            response.raise_for_status()

            logger.info(f"✓ HTTP {response.status_code} - Image downloaded successfully")
            logger.debug(f"   Content-Type: {response.headers.get('content-type', 'unknown')}")
            logger.debug(f"   Content-Length: {len(response.content)} bytes")

            image_base64 = base64.b64encode(response.content).decode('utf-8')
            logger.info(f"✅ Image converted to base64 ({len(image_base64)} characters)")
            return image_base64

    except httpx.HTTPStatusError as e:
        logger.error(f"❌ HTTP Error {e.response.status_code}: {e.response.text}")
        return None
    except httpx.TimeoutException:
        logger.error(f"❌ Timeout downloading image from: {image_url}")
        return None
    except Exception as e:
        logger.error(f"❌ Error downloading image: {str(e)}", exc_info=True)
        return None


async def generate_pothole_meme(councillor_image_url: str, councillor_name: str) -> Optional[str]:
    """
    Generate a meme image using Freepik Reimagine Flux API
    Takes councillor image and creates a funny pothole-related meme
    """
    logger.info(f"🎨 Starting meme generation for: {councillor_name}")
    logger.debug(f"   Image URL: {councillor_image_url}")

    if not settings.FREEPIK_API_KEY:
        logger.error("❌ FREEPIK_API_KEY not configured")
        return None

    logger.debug(f"✓ Freepik API Key configured (length: {len(settings.FREEPIK_API_KEY)} chars)")

    # Download and convert councillor image to base64
    logger.info("⏳ Step 1: Downloading and encoding councillor image...")
    image_base64 = await download_image_as_base64(councillor_image_url)

    if not image_base64:
        logger.error("❌ Failed to download councillor image")
        return None

    # Create prompt for the meme
    prompt = f"Transform this image of {councillor_name} into a hilarious troll meme where they are the 'King/Queen of Potholes'. Make it funny and satirical, showing them as a pothole royalty with a crown made of broken road pieces. Keep the face recognizable but add pothole-themed elements like broken asphalt, warning signs, and humorous text overlays. Maintain gender based on source photo"

    logger.debug(f"✓ Meme prompt created (length: {len(prompt)} characters)")

    try:
        url = "https://api.freepik.com/v1/ai/beta/text-to-image/reimagine-flux"

        headers = {
            "x-freepik-api-key": settings.FREEPIK_API_KEY,
            "Content-Type": "application/json",
        }

        payload = {
            "image": image_base64,
            "prompt": prompt,
            "imagination": "wild",
            "aspect_ratio": "original",
        }

        logger.info("⏳ Step 2: Sending request to Freepik API...")
        logger.debug(f"   Endpoint: {url}")
        logger.debug(f"   Payload size: {len(json.dumps(payload))} bytes")

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(url, json=payload, headers=headers)

            logger.info(f"✓ Freepik API Response: {response.status_code}")

            if response.status_code != 200:
                logger.error(f"❌ Freepik API error: {response.status_code}")
                logger.error(f"   Response: {response.text}")
                return None

            result = response.json()
            logger.debug(f"✓ Response parsed (keys: {list(result.keys())})")

            # Handle nested data structure
            data = result.get("data", result)
            logger.debug(f"✓ Extracted data (keys: {list(data.keys())})")

            # Extract the generated image URL
            if data.get("status") == "COMPLETED" and data.get("generated"):
                meme_url = data["generated"][0]
                logger.info(f"✅ Meme generated successfully!")
                logger.info(f"   URL: {meme_url}")
                logger.debug(f"   URL length: {len(meme_url)} characters")
                return meme_url

            elif data.get("status") in ["CREATED", "IN_PROGRESS"]:
                task_id = data.get('task_id')
                logger.warning(f"⏳ Image generation in progress (Task ID: {task_id})")
                logger.warning(f"   Status: {data.get('status')}")
                logger.warning("   Note: Polling would be needed in production")
                return None

            else:
                logger.error(f"❌ Unexpected response from Freepik:")
                logger.error(f"   Status: {data.get('status')}")
                logger.error(f"   Full response: {result}")
                return None

    except httpx.TimeoutException:
        logger.error(f"❌ Timeout calling Freepik API")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse Freepik response: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"❌ Error generating meme: {str(e)}", exc_info=True)
        return None
