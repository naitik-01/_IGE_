import os
import logging
import psutil
import torch

logger = logging.getLogger("ai_image_tool.model_manager")
logging.basicConfig(level=logging.INFO)

# Primary CPU-optimized model: segmind/tiny-sd
# Size: ~1.2 GB | License: Apache-2.0 / OpenRAIL | CPU RAM: ~2.5 - 3.5 GB
MODEL_ID = "segmind/tiny-sd"

class ModelManager:
    """
    Manages loading, optimization, and caching of open-source PyTorch CPU inference pipelines.
    Runs entirely local without any external API keys or GPU requirements.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.img2img_pipe = None
        self.text2img_pipe = None
        self.device = "cpu"
        self.max_dimension = 512
        self.num_inference_steps = 10
        self.hardware_info = self._detect_hardware()

    def _detect_hardware(self) -> dict:
        """
        Detects system hardware resources (RAM, CPU cores) and adjusts
        inference resolution & step settings safely for CPU safety.
        """
        total_ram_gb = psutil.virtual_memory().total / (1024 ** 3)
        cpu_cores = os.cpu_count() or 4

        # Configure CPU thread count for optimal multi-threading
        torch.set_num_threads(cpu_cores)
        
        # Adaptive settings based on system memory
        if total_ram_gb < 6.0:
            # Low memory hardware environment
            self.max_dimension = 384
            self.num_inference_steps = 8
        else:
            # Normal 8GB+ desktop/laptop environment
            self.max_dimension = 512
            self.num_inference_steps = 10

        info = {
            "ram_gb": round(total_ram_gb, 2),
            "cpu_cores": cpu_cores,
            "max_dimension": self.max_dimension,
            "num_inference_steps": self.num_inference_steps,
            "device": self.device,
            "model_id": MODEL_ID
        }
        logger.info(f"Detected Hardware Profile: {info}")
        return info

    def is_loaded(self) -> bool:
        return self.img2img_pipe is not None and self.text2img_pipe is not None

    def load_model(self):
        """
        Loads Hugging Face Diffusers pipelines onto CPU.
        Downloads model once on initial run and caches locally.
        """
        if self.is_loaded():
            return

        logger.info("Initializing CPU Image Engine...")
        logger.info(f"Loading local open-source model: {MODEL_ID}")

        try:
            from diffusers.pipelines.stable_diffusion import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline
            from diffusers.schedulers import DPMSolverMultistepScheduler

            # Load Text-to-Image pipeline
            self.text2img_pipe = StableDiffusionPipeline.from_pretrained(
                MODEL_ID,
                torch_dtype=torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Use DPMSolverMultistepScheduler for fast CPU convergence
            self.text2img_pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                self.text2img_pipe.scheduler.config
            )
            
            # CPU memory optimizations
            self.text2img_pipe.to("cpu")
            if hasattr(self.text2img_pipe, "enable_attention_slicing"):
                self.text2img_pipe.enable_attention_slicing()
            if hasattr(self.text2img_pipe.vae, "enable_slicing"):
                self.text2img_pipe.vae.enable_slicing()
            if hasattr(self.text2img_pipe.vae, "enable_tiling"):
                self.text2img_pipe.vae.enable_tiling()

            # Reuse components for Image-to-Image pipeline to eliminate duplicate memory
            self.img2img_pipe = StableDiffusionImg2ImgPipeline(
                vae=self.text2img_pipe.vae,
                text_encoder=self.text2img_pipe.text_encoder,
                tokenizer=self.text2img_pipe.tokenizer,
                unet=self.text2img_pipe.unet,
                scheduler=self.text2img_pipe.scheduler,
                safety_checker=None,
                feature_extractor=None,
                requires_safety_checker=False
            )
            self.img2img_pipe.to("cpu")
            if hasattr(self.img2img_pipe, "enable_attention_slicing"):
                self.img2img_pipe.enable_attention_slicing()

            import gc
            gc.collect()

            logger.info("CPU Image Engine successfully loaded with ultra-low memory optimizations!")

        except Exception as e:
            logger.error(f"Failed to load AI model '{MODEL_ID}': {e}", exc_info=True)
            raise RuntimeError(
                f"Model initialization failed: {str(e)}. "
                "Ensure sufficient system memory and internet access for initial download."
            )

# Global singleton accessor
get_model_manager = ModelManager
