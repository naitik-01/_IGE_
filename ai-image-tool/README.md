# AI Image Studio — CPU-First Image Transformer

A minimal, local-first web application for AI image transformation and variation. Designed specifically for **ordinary CPU-only computers**. 

> **NO API KEY REQUIRED** • **NO GPU REQUIRED** • **NO PAID SERVICES REQUIRED**

---

## Features

- **100% Local Inference**: Runs open-source Stable Diffusion directly on your CPU without sending data to external APIs.
- **Three Simple Input Modes**:
  - **Mode A (Image + Prompt)**: Transform an uploaded image according to text instructions.
  - **Mode B (Image Only)**: Upload an image without a prompt to generate an automatic creative variation (lighting, artistic style, cinematic rendering).
  - **Mode C (Prompt Only)**: Generate a new image strictly from a text description.
- **Exactly ONE Output Image**: Streamlined flow without clutter, dashboards, or multi-grid candidate distraction.
- **Direct Local Download**: One-click download of the generated `generated-image.png`.
- **Drag-and-Drop Interface**: Custom file upload supporting JPG, JPEG, PNG, and WEBP formats up to 10MB.
- **Automatic Hardware Tuning**: Auto-detects CPU core count and system RAM to configure optimal memory-safe working resolution and step count.
- **One-Click Startup**: Includes native `run.bat` (Windows) and `run.sh` (Linux/macOS) launcher scripts.
- **Hosting Ready**: Complete `Dockerfile` and `docker-compose.yml` for CPU VPS or server hosting.

---

## Technical Architecture & Model Specs

| Metric | Details |
| :--- | :--- |
| **Model Name** | [`segmind/tiny-sd`](https://huggingface.co/segmind/tiny-sd) |
| **Model License** | Apache-2.0 / OpenRAIL-M |
| **Download Size** | ~1.2 GB (Downloaded once on initial run & cached locally) |
| **RAM Footprint** | ~2.5 GB – 3.5 GB system memory |
| **Target Hardware** | Standard consumer laptops/desktops (8 GB RAM recommended) |
| **CPU Generation Time** | ~5 to 15 seconds (varies by CPU core count & step count) |
| **Backend Framework** | Python 3.10+, FastAPI, Uvicorn, PyTorch (CPU), HF Diffusers |
| **Frontend Framework** | Vanilla HTML5, Modern CSS3 (Dark Theme), Vanilla JavaScript |

---

## Quick Start (One-Click Launch)

### Windows
1. Double-click **`run.bat`**.
2. The launcher will automatically set up a virtual environment, install PyTorch CPU dependencies, check for model files, launch FastAPI, and open `http://localhost:8000` in your web browser.

### Linux / macOS
1. Open terminal in the project directory and grant execution permissions:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```
2. The script will initialize dependencies and launch the browser at `http://localhost:8000`.

---

## Docker Hosting & Deployment

You can host AI Image Studio on any standard Linux CPU server or cloud virtual machine.

### Using Docker Compose
```bash
docker-compose up --build -d
```
Access the application at `http://<server-ip>:8000`.

### Manual Docker Build
```bash
docker build -t ai-image-studio .
docker run -p 8000:8000 ai-image-studio
```

---

## Troubleshooting & FAQ

#### 1. First-run takes a few minutes to start?
On your first launch, Hugging Face `diffusers` downloads the ~1.2 GB model weights from Hugging Face Hub. Future launches load instantly from the local `.cache` folder without re-downloading.

#### 2. What if my machine has lower RAM (e.g. 4GB - 6GB)?
The application's `model_manager.py` dynamically queries system RAM using `psutil`. If RAM is below 6 GB, the internal working resolution automatically scales to 384x384 and reduces step count to prevent out-of-memory errors.

#### 3. How do I stop the server?
Press `Ctrl + C` in the command prompt or terminal window running the server.

---

## License

This application code is open-source. The underlying AI model `segmind/tiny-sd` is licensed under the Apache 2.0 / OpenRAIL license.
