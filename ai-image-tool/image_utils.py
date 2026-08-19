import io
import base64
from PIL import Image, ImageOps, ImageFile

# Enable PIL to load truncated/progressive JPEGs (common in WhatsApp & social media uploads)
ImageFile.LOAD_TRUNCATED_IMAGES = True

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_MIME_TYPES = {
    "image/jpeg", "image/png", "image/webp", "image/jpg", 
    "image/jfif", "image/pjpeg", "image/bmp", "application/octet-stream"
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".jfif", ".bmp"}


def validate_image_file(image_bytes: bytes, filename: str = "", content_type: str = "") -> None:
    """
    Validates uploaded image file size, format, and decodability safely.
    Raises ValueError with user-friendly message if invalid.
    """
    file_bytes = image_bytes
    if not file_bytes or len(file_bytes) == 0:
        raise ValueError("The uploaded image file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise ValueError("Image is too large. Maximum allowed size is 10 MB.")

    if filename:
        ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext and ext not in ALLOWED_EXTENSIONS and content_type and content_type.lower() not in ALLOWED_MIME_TYPES:
            raise ValueError(f"Unsupported file extension '{ext}'. Please upload JPG, PNG, or WEBP.")

    try:
        # Safely test image load without stream invalidation
        img = Image.open(io.BytesIO(file_bytes))
        img.load()
    except Exception as e:
        raise ValueError(f"Unable to process image data ({str(e)}). Please try another image file.")


def load_and_preprocess_image(image_bytes: bytes, max_dim: int = 512) -> Image.Image:
    """
    Safely opens an image, applies EXIF transposition, converts to RGB,
    and resizes so dimensions are multiples of 8 and capped at max_dim.
    """
    file_bytes = image_bytes
    img = Image.open(io.BytesIO(file_bytes))
    
    # Auto-rotate image according to EXIF orientation tag
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass

    # Ensure RGB mode (handles RGBA, Palette, CMYK, etc.)
    if img.mode != "RGB":
        img = img.convert("RGB")

    width, height = img.size

    # Calculate scale factor to keep max dimension <= max_dim
    scale = min(1.0, float(max_dim) / max(width, height))
    new_w = int(round(width * scale))
    new_h = int(round(height * scale))

    # Round to nearest multiple of 8 (required for Stable Diffusion UNet/VAE)
    new_w = max(64, (new_w // 8) * 8)
    new_h = max(64, (new_h // 8) * 8)

    if (new_w, new_h) != (width, height):
        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    return img


def pil_to_base64(pil_img: Image.Image, format: str = "PNG") -> str:
    """
    Converts a PIL Image object to a base64 encoded data URI string.
    """
    buffer = io.BytesIO()
    pil_img.save(buffer, format=format)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/{format.lower()};base64,{encoded}"
