<<<<<<< HEAD
# bgRemove-Model

AI-powered background removal API. BgVanish takes an image, segments the foreground with a fine-tuned **BiRefNet** model, and returns a transparent PNG cutout. It is built with **PyTorch** and served through **FastAPI**, with the model weights hosted on the **Hugging Face Hub**.
=======
# BgVanish

AI-powered background removal. Upload an image, get back a transparent PNG.

BgVanish is a small [FastAPI](https://fastapi.tiangolo.com/) service built on
[BiRefNet](https://github.com/ZhengPeng7/BiRefNet) with a custom fine-tuned checkpoint.
It ships with a browser UI, a REST API, and a desktop launcher with one-click start scripts.
>>>>>>> bdd4b3c (feat: add pywebview , license , z_docs , run.bat)

---

## Features

<<<<<<< HEAD
- Removes the background from any image and returns a transparent PNG
- Fine-tuned BiRefNet checkpoint, downloaded automatically from Hugging Face
- Falls back to the base pretrained BiRefNet weights if the fine-tuned checkpoint is not available
- Runs on GPU (CUDA) when available, otherwise on CPU
- Mask is upscaled back to the original image resolution, so output size matches the input
- Simple REST API with automatic interactive docs (Swagger UI)
- CORS enabled for the frontend and local development

---

## Tech Stack

| Area            | Tools                                     |
| --------------- | ----------------------------------------- |
| Language        | Python                                    |
| Deep learning   | PyTorch, torchvision                      |
| Model           | BiRefNet (image segmentation)             |
| Model hosting   | Hugging Face Hub, Transformers            |
| API             | FastAPI                                   |
| Image handling  | Pillow                                    |

---

## How It Works

1. On startup, the server downloads the fine-tuned checkpoint (`birefnet_best.pth`) from the Hugging Face repository `MehediHasan3262/bgvanish-model` into `checkpoints/`.
2. The base `ZhengPeng7/BiRefNet` model is loaded, then the fine-tuned weights are applied on top of it.
3. When an image is uploaded to `/remove-bg/`:
   - The image is converted to RGB and resized to **1024 × 1024**, then normalized.
   - The model predicts a foreground mask, which is passed through a sigmoid.
   - The mask is resized back to the original image size.
   - The mask is applied as the alpha channel, producing a transparent PNG.
4. The PNG is returned as the response.

---

## Getting Started

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-repository-folder>
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

> Replace `main` with your file name if the application file is named differently.

On the first run, the model checkpoint and the base BiRefNet model are downloaded, so startup can take a while. A GPU is recommended for faster inference.

Once running, open the interactive docs at `http://localhost:8000/docs`.

---

## API Reference

### `GET /`

Health check.

**Response**

```json
{ "message": "BgVanish API is running successfully!" }
```

### `POST /remove-bg/`

Removes the background from an uploaded image.

**Request**

- Content type: `multipart/form-data`
- Field: `file` (the image to process)

**Example**
=======
- High-quality background removal using a fine-tuned BiRefNet model
- Transparent PNG output at the **original image resolution**
- Built-in web UI with drag and drop, before/after preview and download
- REST API (`POST /remove-bg/`) with interactive Swagger docs at `/docs`
- Automatic checkpoint download from Hugging Face on first run
- GPU (CUDA) support with automatic CPU fallback
- Desktop mode (`launcher.py`) with one-click start scripts for Windows

## Preview

### Dashboard

![BgVanish dashboard](assets/images/dashboard.png)

### Results

![Result 1](assets/images/1st.png)

![Result 2](assets/images/2nd.png)

![Result 3](assets/images/3rd.png)

```bash
# 1. Clone / copy the project, then install dependencies
pip install -r requirements.txt

# 2. Start the server
uvicorn main:app --port 8000

# 3. Open the UI
#    http://localhost:8000
```

On Windows you can simply double-click **`start.bat`**.

> The first start downloads the base BiRefNet model and the fine-tuned checkpoint,
> so it can take a few minutes. Later starts use the local cache.

## Project structure

```
bgvanish/
├── main.py            # FastAPI app, model loading, inference, API routes
├── launcher.py        # Desktop launcher (server + native window)
├── requirements.txt   # Python dependencies
├── start.bat          # One-click start for Windows (console visible)
├── start_hidden.bat   # One-click start for Windows (console hidden)
├── static/
│   └── index.html     # Web UI (single file, no build step)
└── docs/
    ├── SETUP.md           # Installation and running
    ├── API.md             # REST API reference
    ├── ARCHITECTURE.md    # How it works internally
    ├── DEPLOYMENT.md      # Hosting the backend online
    └── TROUBLESHOOTING.md # Common errors and fixes
```

## Usage

### Web UI

Open `http://localhost:8000`, drop an image, click **Remove background**, then download
the PNG.

### API
>>>>>>> bdd4b3c (feat: add pywebview , license , z_docs , run.bat)

```bash
curl -X POST "http://localhost:8000/remove-bg/" \
  -F "file=@photo.jpg" \
<<<<<<< HEAD
  --output bg_removed.png
```

**Response**

- `200 OK`: transparent PNG image (`image/png`)
- On failure: JSON with the error message

```json
{ "error": "error message here" }
```

---

## Project Structure

```
.
├── main.py              # FastAPI app and inference pipeline
├── requirements.txt     # Python dependencies
├── checkpoints/         # Downloaded model weights (auto-created)
├── inputs/              # Temporary uploaded images (auto-created)
└── outputs/             # Generated cutouts (auto-created)
```

---

## Model

- **Base model:** [ZhengPeng7/BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet)
- **Fine-tuned weights:** [MehediHasan3262/bgvanish-model](https://huggingface.co/MehediHasan3262/bgvanish-model) (`birefnet_best.pth`)

Credit to the BiRefNet authors for the original architecture and pretrained weights.

---

## Author

**Mehadi Hasan**
CSE Student & Full Stack Developer, Dhaka, Bangladesh

- GitHub: [@MehadiWritesCode](https://github.com/MehadiWritesCode)
- LinkedIn: [MehadiWritesCode](https://linkedin.com/in/MehadiWritesCode)

---

## Copyright

Copyright © 2026 Mehadi Hasan. All rights reserved.
=======
  --output result.png
```

Full reference: [docs/API.md](docs/API.md)

### Desktop app

```bash
python launcher.py
```

On Windows, double-click `start.bat` (or `start_hidden.bat` to hide the console).

## Requirements

| Item    | Recommended                                    |
| ------- | ---------------------------------------------- |
| Python  | 3.10 or 3.11                                   |
| OS      | Windows 10/11, Linux, macOS                    |
| RAM     | 8 GB or more                                   |
| GPU     | NVIDIA GPU with CUDA (optional, much faster)   |
| Disk    | About 3 GB for model files and PyTorch         |
| Network | Required on first run (Hugging Face downloads) |

## Configuration

| Setting              | Where                                      | Default                          |
| -------------------- | ------------------------------------------ | -------------------------------- |
| Port                 | `uvicorn --port` / `PORT` in `launcher.py` | `8000`                           |
| Hugging Face repo    | `REPO_ID` in `main.py`                     | `MehediHasan3262/bgvanish-model` |
| Checkpoint file      | `CKPT_NAME` in `main.py`                   | `birefnet_best.pth`              |
| Checkpoint folder    | `CKPT_DIR` in `main.py`                    | `~/.bgvanish/checkpoints`        |
| Input resolution     | `IMG_SIZE` in `main.py`                    | `1024`                           |
| Allowed CORS origins | `allow_origins` in `main.py`               | Vercel site + localhost          |

## Performance

| Hardware          | Typical time per image            |
| ----------------- | --------------------------------- |
| NVIDIA GPU (CUDA) | under 1 second                    |
| Modern CPU        | several seconds up to 30+ seconds |

Inference always runs at 1024x1024 internally, so the input size mostly affects
upload time and the final mask resize.

## Documentation

- [Setup guide](docs/SETUP.md)
- [API reference](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## Credits

- [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) by Zheng Peng et al. (base model and architecture)
- Fine-tuned weights: `MehediHasan3262/bgvanish-model` on Hugging Face
- [FastAPI](https://fastapi.tiangolo.com/), [PyTorch](https://pytorch.org/), [pywebview](https://pywebview.flowrl.com/)

## License

Add your license here. Check the license terms of the BiRefNet base model before
using BgVanish commercially.
>>>>>>> bdd4b3c (feat: add pywebview , license , z_docs , run.bat)
