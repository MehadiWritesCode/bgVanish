# BgVanish

AI-powered background removal. Upload an image, get back a transparent PNG.

BgVanish is a small [FastAPI](https://fastapi.tiangolo.com/) service built on
[BiRefNet](https://github.com/ZhengPeng7/BiRefNet) with a custom fine-tuned checkpoint.
It ships with a browser UI, a REST API, and a desktop launcher with one-click start scripts.

---

## Features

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

## Quick start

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

```bash
curl -X POST "http://localhost:8000/remove-bg/" \
  -F "file=@photo.jpg" \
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

## 📄 License

[![License: AGPL v3](https://img.shields.io/badge/License-AGPLv3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

Copyright © 2026 **Md. Mehadi Hasan**.

bgVanish is licensed under the [GNU Affero General Public License v3.0](./LICENSE) (AGPL-3.0-only), with additional attribution and naming terms under Section 7 of the AGPL-3.0. See the [NOTICE.md](./NOTICE.md) file for details.

## Created by **Md. Mehadi Hasan**.
