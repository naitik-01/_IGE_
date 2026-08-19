import os
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, Form, Request, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from image_utils import validate_image_file, pil_to_base64
from model_manager import get_model_manager
from generator import ImageGenerator

logger = logging.getLogger("ai_image_tool.app")

manager = get_model_manager()
generator = ImageGenerator()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pre-trigger hardware check and background model warmup on startup
    logger.info("Application starting up... Initializing CPU Hardware Detector.")
    asyncio.create_task(asyncio.to_thread(manager.load_model))
    yield
    logger.info("Application shutting down.")

app = FastAPI(
    title="CPU-First AI Image Studio",
    description="Minimal, local-first AI image transformation web application",
    lifespan=lifespan
)

# Mount static files and templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/api/status")
async def get_status():
    """
    Returns engine loading status and hardware profile.
    """
    return {
        "is_ready": manager.is_loaded(),
        "hardware": manager.hardware_info
    }

@app.post("/api/generate")
async def generate_image(
    image: UploadFile = File(None),
    prompt: str = Form(None)
):
    """
    Processes image transformation requests (Mode A, B, C).
    Returns JSON with base64 encoded PNG image string.
    """
    image_bytes = None
    if image is not None and image.filename:
        try:
            image_bytes = await image.read()
            validate_image_file(
                image_bytes=image_bytes,
                filename=image.filename,
                content_type=image.content_type
            )
        except ValueError as ve:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": str(ve)}
            )
        except Exception as e:
            logger.error(f"Failed reading uploaded image: {e}", exc_info=True)
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": f"Failed to read uploaded image ({str(e)}). Please try converting or uploading another image."}
            )

    has_prompt = prompt is not None and len(prompt.strip()) > 0
    if not image_bytes and not has_prompt:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Please upload an image or enter a prompt."}
        )

    try:
        # Execute CPU generation in thread pool to prevent blocking event loop
        result_pil = await asyncio.to_thread(
            generator.generate,
            image_bytes=image_bytes,
            prompt=prompt
        )

        base64_uri = pil_to_base64(result_pil, format="PNG")
        return {
            "success": True,
            "image": base64_uri
        }

    except MemoryError:
        logger.error("Out of Memory error during image generation", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_507_INSUFFICIENT_STORAGE,
            content={"error": "Not enough system memory to generate this image. Please close other applications and try again."}
        )
    except ValueError as ve:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": str(ve)}
        )
    except Exception as e:
        logger.error(f"Unexpected generation error: {e}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Image generation failed. Please try again."}
        )
