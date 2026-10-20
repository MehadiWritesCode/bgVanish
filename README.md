# bgRemove-Model

AI-powered background removal API. BgVanish takes an image, segments the foreground with a fine-tuned **BiRefNet** model, and returns a transparent PNG cutout. It is built with **PyTorch** and served through **FastAPI**, with the model weights hosted on the **Hugging Face Hub**.

---

## Features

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

```bash
curl -X POST "http://localhost:8000/remove-bg/" \
  -F "file=@photo.jpg" \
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
