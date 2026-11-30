# Setup Guide

## 1. Prerequisites

- Python 3.10 or 3.11 (3.12 may work but some packages lag behind)
- `pip`
- Internet access for the first run
- Optional: NVIDIA GPU with a recent driver

Check your Python version:

```bash
python --version
```

## 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

### GPU support

`pip install torch` may install a CPU-only build on some systems. For NVIDIA GPUs,
install PyTorch using the command from <https://pytorch.org/get-started/locally/> first,
then run `pip install -r requirements.txt`.

Verify CUDA is available:

```bash
python -c "import torch; print(torch.cuda.is_available())"
```

## 4. Run the server

```bash
uvicorn main:app --port 8000
```

Development mode with auto reload:

```bash
uvicorn main:app --reload --port 8000
```

Windows shortcut: double-click `run.bat`.

Expected startup output:

```
Downloading model checkpoint from Hugging Face...
Checkpoint ready.
Using device: cuda
Loading BiRefNet model...
Fine-tuned checkpoint loaded.
Model ready for inference.
```

If you see `Fine-tuned checkpoint not found, using base pretrained weights.`, the
checkpoint download failed and the base BiRefNet model is being used instead. See
[Troubleshooting](TROUBLESHOOTING.md).

## 5. Use it

| What            | URL                                  |
|-----------------|--------------------------------------|
| Web UI          | http://localhost:8000                |
| Health check    | http://localhost:8000/api/health     |
| Swagger UI      | http://localhost:8000/docs           |

## 6. Desktop mode

```bash
python launcher.py
```

This starts the server on `127.0.0.1:8000` and opens a native window. If `pywebview`
cannot create a window, it falls back to your default browser.

## Where files are stored

| Data                  | Location                                   |
|-----------------------|--------------------------------------------|
| Fine-tuned checkpoint | `~/.bgvanish/checkpoints/birefnet_best.pth`|
| Base BiRefNet model   | Hugging Face cache (`~/.cache/huggingface`)|
| Temporary uploads     | System temp folder, `bgvanish/` (auto-deleted after each request) |

On Windows `~` is your user folder, for example `C:\Users\YourName`.
