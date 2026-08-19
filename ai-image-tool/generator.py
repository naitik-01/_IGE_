import random
import torch
from PIL import Image
from model_manager import get_model_manager
from image_utils import load_and_preprocess_image

# Creative default variations for Mode B (Image Only)
DEFAULT_VARIATION_PROMPTS = [
    "cinematic lighting, artistic masterpiece, highly detailed portrait, 8k resolution, elegant composition",
    "soft studio lighting, vibrant color grading, fine art photography, vivid details",
    "oil painting style, rich textures, expressive brush strokes, masterpiece artwork",
    "dramatic atmospheric lighting, hyperrealistic details, masterpiece quality, cinematic look"
]

class ImageGenerator:
    """
    Handles image transformation requests (Mode A, B, C) using local CPU inference.
    """
    def __init__(self):
        self.manager = get_model_manager()

    def generate(self, image_bytes: bytes = None, prompt: str = None) -> Image.Image:
        """
        Generates EXACTLY ONE image based on provided inputs.
        
        Mode A: Image + Prompt -> Instructed Image-to-Image transformation
        Mode B: Image Only -> Automatic creative image variation
        Mode C: Prompt Only -> Text-to-Image generation
        """
        # Ensure model is initialized
        if not self.manager.is_loaded():
            self.manager.load_model()

        has_image = image_bytes is not None and len(image_bytes) > 0
        has_prompt = prompt is not None and len(prompt.strip()) > 0

        if not has_image and not has_prompt:
            raise ValueError("Please upload an image or enter a prompt.")

        steps = self.manager.num_inference_steps
        max_dim = self.manager.max_dimension

        with torch.inference_mode():
            if has_image:
                # Preprocess input image to optimal CPU resolution
                input_pil = load_and_preprocess_image(image_bytes, max_dim=max_dim)
                
                if has_prompt:
                    # MODE A: Image + Prompt (Photo Relevant Transformation)
                    user_p = prompt.strip()
                    final_prompt = f"{user_p}, preserving original photo subject and composition, highly detailed, sharp focus, 8k resolution"
                    strength = 0.38  # Preserves key facial/subject structure while applying prompt style
                else:
                    # MODE B: Image Only (Photo Enhancement)
                    final_prompt = "high quality photorealistic photo enhancement, sharp focus, natural lighting, vivid details, 8k masterpiece"
                    strength = 0.32  # Preserves subject identity and photo contents with high fidelity

                result = self.manager.img2img_pipe(
                    prompt=final_prompt,
                    image=input_pil,
                    strength=strength,
                    guidance_scale=7.0,
                    num_inference_steps=steps,
                    num_images_per_prompt=1
                )
            else:
                # MODE C: Prompt Only (Text-to-Image)
                final_prompt = prompt.strip()
                result = self.manager.text2img_pipe(
                    prompt=final_prompt,
                    guidance_scale=7.5,
                    num_inference_steps=steps,
                    num_images_per_prompt=1
                )

        # Enforce returning EXACTLY ONE image
        generated_image = result.images[0]
        import gc
        gc.collect()
        return generated_image
