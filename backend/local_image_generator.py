import os
import logging
from typing import Optional
from PIL import Image, ImageDraw, ImageFont
import httpx
from io import BytesIO
from sqlalchemy.orm import Session
from models import Complaint

logger = logging.getLogger(__name__)

# Template image path
TEMPLATE_IMAGE_PATH = os.path.join(os.path.dirname(__file__), "templates", "1_1.jpg")

# Colors (matching frontend)
COLOR_WARD_BLUE = (0, 112, 243)      # #0070f3
COLOR_NAME_RED = (211, 47, 47)       # #d32f2f
COLOR_PHONE_GREEN = (27, 94, 32)     # #1b5e20


async def download_image_bytes(image_url: str) -> Optional[bytes]:
    """Download image from URL and return bytes"""
    if not image_url:
        return None

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(image_url)
            response.raise_for_status()
            return response.content
    except Exception as e:
        logger.warning(f"Could not download image from {image_url}: {str(e)}")
        return None


def load_template_image(max_width: int = 1200) -> Optional[Image.Image]:
    """
    Load template image and optimize size for web/social media

    Args:
        max_width: Maximum width in pixels (default 1200 for optimal web size)
    """
    if not os.path.exists(TEMPLATE_IMAGE_PATH):
        logger.warning(f"Template image not found at: {TEMPLATE_IMAGE_PATH}")
        return None

    try:
        img = Image.open(TEMPLATE_IMAGE_PATH).convert("RGB")
        original_size = img.size
        logger.info(f"Template loaded: {original_size}")

        # Resize if image is larger than max_width to reduce file size
        if img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            logger.info(f"Template resized from {original_size} to {img.size} for optimization")

        return img
    except Exception as e:
        logger.error(f"Error loading template image: {str(e)}")
        return None


def crop_image_to_dimensions(
    img: Image.Image,
    target_width: int,
    target_height: int,
    bias: str = 'center'
) -> Image.Image:
    """
    Crop image to target dimensions.
    Matches frontend cropImageToDimensions logic.
    bias: 'center' or 'top' for vertical positioning
    """
    img_width, img_height = img.size

    # Calculate scale to cover the target area
    scale = max(target_width / img_width, target_height / img_height)
    scaled_width = int(img_width * scale)
    scaled_height = int(img_height * scale)

    # Calculate offset based on bias
    offset_x = (scaled_width - target_width) // 2
    if bias == 'top':
        offset_y = (scaled_height - target_height) // 5  # Higher bias for faces
    else:
        offset_y = (scaled_height - target_height) // 2

    # Resize image
    img = img.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)

    # Crop to target dimensions
    crop_box = (offset_x, offset_y, offset_x + target_width, offset_y + target_height)
    return img.crop(crop_box)


def get_font(size: int) -> ImageFont.FreeTypeFont:
    """Get font with fallback to default"""
    font_names = ["arial.ttf", "Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]

    for font_name in font_names:
        try:
            return ImageFont.truetype(font_name, size)
        except:
            continue

    # Fallback to default
    return ImageFont.load_default()


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple,
    max_width: Optional[int] = None
) -> None:
    """Draw centered text (matches frontend drawCenteredText)"""
    if max_width is None:
        # Simple centered text
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        draw.text((x - text_width // 2, y), text, font=font, fill=fill)
    else:
        # Word-wrapped text
        words = text.split(' ')
        lines = []
        line = ''

        for word in words:
            test = f"{line} {word}" if line else word
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] > max_width:
                if line:
                    lines.append(line)
                line = word
            else:
                line = test

        if line:
            lines.append(line)

        # Calculate line height
        bbox = draw.textbbox((0, 0), "Test", font=font)
        line_height = int((bbox[3] - bbox[1]) * 1.15)

        # Draw centered lines
        start_y = y - ((len(lines) - 1) * line_height) // 2
        for i, line_text in enumerate(lines):
            bbox = draw.textbbox((0, 0), line_text, font=font)
            line_width = bbox[2] - bbox[0]
            draw.text((x - line_width // 2, start_y + i * line_height), line_text, font=font, fill=fill)


def get_outstanding_complaints_count(db: Session, ward_no: str) -> int:
    """Get count of outstanding complaints for a ward"""
    try:
        count = db.query(Complaint).filter(Complaint.ward_no == ward_no).count()
        return count
    except Exception as e:
        logger.warning(f"Could not get complaints count: {str(e)}")
        return 0


def create_councillor_card(
    template_image: Image.Image,
    councillor_name: str,
    ward_number: str,
    outstanding_complaints: int,
    councillor_image_bytes: Optional[bytes] = None,
    pothole_image_bytes: Optional[bytes] = None,
) -> Image.Image:
    """
    Create councillor card matching frontend meme generation.
    Layout:
    - Frame: 61% width, 42% height (centered)
    - Left half (50%): Councillor image
    - Right half (50%): Pothole image
    - Bottom text: Ward (Blue), Name (Red), Phone/Complaints (Green)
    """
    composite = template_image.copy()
    draw = ImageDraw.Draw(composite)
    width, height = composite.size

    logger.info(f"Creating card for {councillor_name}, Ward {ward_number} on canvas {width}x{height}")

    # ===== LAYOUT CONFIGURATION =====
    frame_w = int(width * 0.61)      # 61% width (narrower, cropped on sides)
    frame_h = int(height * 0.42)     # 42% height
    frame_x = (width - frame_w) // 2  # Centered horizontally
    frame_y = int(height * 0.29)     # Positioned at 29% from top

    half_w = frame_w // 2  # 50% split for councillor | pothole

    logger.info(f"Frame: {frame_w}x{frame_h} at ({frame_x}, {frame_y}), Half width: {half_w}")

    # ===== COUNCILLOR IMAGE (LEFT HALF) =====
    if councillor_image_bytes:
        try:
            councillor_img = Image.open(BytesIO(councillor_image_bytes)).convert("RGB")
            logger.info(f"Councillor image loaded: {councillor_img.size}")

            # Crop with 'top' bias for faces
            cropped = crop_image_to_dimensions(councillor_img, half_w, frame_h, bias='top')
            composite.paste(cropped, (frame_x, frame_y))
            logger.info(f"Councillor image pasted at ({frame_x}, {frame_y})")
        except Exception as e:
            logger.error(f"Failed to process councillor image: {str(e)}")
            # Draw placeholder
            draw.rectangle(
                [(frame_x, frame_y), (frame_x + half_w, frame_y + frame_h)],
                fill=(240, 240, 240)
            )
            draw.text((frame_x + half_w // 2, frame_y + frame_h // 2), "No Photo", fill=(0, 0, 0))
    else:
        # Draw placeholder
        draw.rectangle(
            [(frame_x, frame_y), (frame_x + half_w, frame_y + frame_h)],
            fill=(240, 240, 240)
        )

    # ===== POTHOLE IMAGE (RIGHT HALF) =====
    if pothole_image_bytes:
        try:
            pothole_img = Image.open(BytesIO(pothole_image_bytes)).convert("RGB")
            logger.info(f"Pothole image loaded: {pothole_img.size}")

            # Crop with 'center' bias
            cropped = crop_image_to_dimensions(pothole_img, half_w, frame_h, bias='center')
            logger.info(f"Pothole image cropped to: {cropped.size}")

            composite.paste(cropped, (frame_x + half_w, frame_y))
            logger.info(f"✓ Pothole image pasted at ({frame_x + half_w}, {frame_y})")
        except Exception as e:
            logger.error(f"✗ Failed to process pothole image: {str(e)}", exc_info=True)
            # Draw placeholder for pothole image
            draw.rectangle(
                [(frame_x + half_w, frame_y), (frame_x + frame_w, frame_y + frame_h)],
                fill=(240, 240, 240)
            )
            draw.text((frame_x + frame_w - half_w // 2, frame_y + frame_h // 2), "Pothole Error", fill=(255, 0, 0))
    else:
        logger.warning("No pothole image provided")
        # Draw placeholder for missing pothole image
        draw.rectangle(
            [(frame_x + half_w, frame_y), (frame_x + frame_w, frame_y + frame_h)],
            fill=(240, 240, 240)
        )

    # ===== INNER BORDER =====
    draw.rectangle(
        [(frame_x, frame_y), (frame_x + frame_w, frame_y + frame_h)],
        outline=(0, 0, 0),
        width=2
    )

    # ===== TEXT FIELDS =====
    base_font_size = max(int(height * 0.035), 16)
    text_box_y = int(height * 0.81)
    text_box_name_y = int(height * 0.79)

    # 1. WARD NUMBER (Left Box) - Blue
    ward_font = get_font(int(base_font_size * 1))
    ward_x = int(width * 0.27)
    draw_centered_text(draw, str(ward_number), ward_x, text_box_y, ward_font, COLOR_WARD_BLUE)
    logger.info(f"Ward number '{ward_number}' drawn at ({ward_x}, {text_box_y})")

    # 2. COUNCILLOR NAME (Center Box) - Red
    name_max_width = int(width * 0.15)
    name_length = len(councillor_name)

    # Dynamic font size multiplier based on name length
    if name_length > 25:
        name_font_multiplier = 0.55
    elif name_length > 20:
        name_font_multiplier = 0.65
    elif name_length > 15:
        name_font_multiplier = 0.75
    else:
        name_font_multiplier = 0.9

    name_font = get_font(int(base_font_size * name_font_multiplier))
    name_x = int(width * 0.50)
    draw_centered_text(draw, councillor_name, name_x, text_box_name_y, name_font, COLOR_NAME_RED, max_width=name_max_width)
    logger.info(f"Councillor name '{councillor_name}' drawn at ({name_x}, {text_box_y})")

    # 3. PHONE / COMPLAINTS (Right Box) - Dark Green
    phone_text = str(outstanding_complaints)
    phone_x = int(width * 0.73)
    phone_font = get_font(int(base_font_size * 0.8))
    draw_centered_text(draw, phone_text, phone_x, text_box_y, phone_font, COLOR_PHONE_GREEN)
    logger.info(f"Complaints count '{phone_text}' drawn at ({phone_x}, {text_box_y})")

    return composite

async def generate_councillor_card_image(
    db: Session,
    councillor_name: str,
    ward_number: str,
    councillor_image_url: Optional[str] = None,
    pothole_image_bytes: Optional[bytes] = None,
) -> Optional[str]:
    """
    Generate a councillor card image with template overlay
    Returns the filename if successful
    """
    try:
        logger.info(f"📸 Generating councillor card for: {councillor_name}, Ward {ward_number}")

        # Load template image
        template = load_template_image()
        if not template:
            logger.warning("Template image not found, skipping card generation")
            return None

        # Download councillor image if available
        councillor_image_bytes = None
        if councillor_image_url:
            image_bytes = await download_image_bytes(councillor_image_url)
            if image_bytes:
                councillor_image_bytes = image_bytes
                logger.info(f"✓ Downloaded councillor image: {len(image_bytes)} bytes")

        # Get outstanding complaints count
        outstanding_complaints = get_outstanding_complaints_count(db, ward_number)

        # Create composite image with both councillor and pothole images
        card_image = create_councillor_card(
            template,
            councillor_name,
            ward_number,
            outstanding_complaints,
            councillor_image_bytes,
            pothole_image_bytes,
        )

        # Save the generated image
        os.makedirs("generated_images", exist_ok=True)
        import uuid
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"councillor_card_{timestamp}_{uuid.uuid4().hex[:8]}.jpg"
        filepath = os.path.join("generated_images", filename)

        # Save as JPEG with optimization for much smaller file size (KB instead of MB)
        # quality: 1-95 (85 = good balance between quality and file size)
        # optimize: True enables additional compression passes
        # progressive: True for faster web loading (loads in passes)
        card_image.save(filepath, "JPEG", quality=85, optimize=True, progressive=True)

        # Log file size for monitoring
        file_size_kb = os.path.getsize(filepath) / 1024
        logger.info(f"✅ Councillor card saved: {filename} ({file_size_kb:.1f} KB)")

        return filename

    except Exception as e:
        logger.error(f"Error generating councillor card: {str(e)}", exc_info=True)
        return None
