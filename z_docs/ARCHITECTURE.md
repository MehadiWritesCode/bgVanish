# Architecture

## Overview

```
┌────────────┐   multipart upload    ┌────────────────────────────┐
│  Browser   │ ────────────────────▶ │  FastAPI (main.py)         │
│  UI / API  │                       │  POST /remove-bg/          │
│  client    │ ◀──────────────────── │                            │
└────────────┘   transparent PNG     │  1. validate + save temp   │
                                     │  2. preprocess (1024x1024) │
                                     │  3. BiRefNet inference     │
                                     │  4. mask -> alpha channel  │
                                     │  5. return PNG, cleanup    │
                                     └────────────────────────────┘
```

## Components

### `main.py`

| Section                | Responsibility                                                         |
|------------------------|------------------------------------------------------------------------|
| `resource_path()`      | Resolves bundled files, works in normal Python and inside PyInstaller  |
| Folder setup           | Creates `~/.bgvanish/checkpoints` and a temp folder                    |
| CORS middleware        | Allows the Vercel frontend and local origins                           |
| Checkpoint download    | `hf_hub_download` fetches `birefnet_best.pth` from Hugging Face        |
| Model loading          | Loads base `ZhengPeng7/BiRefNet`, then applies the fine-tuned weights  |
| `process_image()`      | Full inference pipeline (see below)                                    |
| Routes                 | `/`, `/api/health`, `/remove-bg/`, `/static`                           |

### `static/index.html`

Single-file UI with no build step or external dependencies. It uploads the image with
`fetch("/remove-bg/")`, shows the original next to the result on a checkerboard
background, and offers a download link. Supports light and dark mode.

### `launcher.py`

Starts uvicorn in a background thread, waits for `/api/health`, then opens a
`pywebview` window pointing at the local server. Falls back to the default browser if
the native window is unavailable. This is the entry point used for the `.exe` build.

## Inference pipeline

`process_image(input_path, output_path)`:

1. Open the image and convert to RGB; remember the original `(width, height)`.
2. Resize to **1024 x 1024**, convert to a tensor, normalize with ImageNet mean/std.
3. Run the model under `torch.no_grad()`; take the last output and apply `sigmoid`
   to get a probability map in `[0, 1]`.
4. Convert the map to a grayscale image and resize it back to the original size
   with bicubic interpolation.
5. Use it as the alpha channel of the original image (`putalpha`) and save as PNG.

Because the mask is resized rather than the image, the output keeps the full original
resolution. Aspect ratio is not preserved during inference (the image is squashed to
a square), which matches BiRefNet's default preprocessing.

## Checkpoint loading

The fine-tuned checkpoint is loaded on top of the base model:

1. Load `state_dict` (unwraps a nested `"state_dict"` key if present).
2. Strip the `module.` prefix that `DataParallel` training adds to keys.
3. Try a strict load; if keys mismatch, retry with `strict=False` and print the error.

If the checkpoint is missing, the app still runs using the base BiRefNet weights.

## Request lifecycle and file handling

- Each upload gets a random UUID filename, so concurrent requests never collide and
  user-supplied filenames are never used as paths (prevents path traversal).
- Inference runs via `run_in_threadpool`, so the async event loop is not blocked.
- Input and output temp files are deleted by a background task after the response is
  sent, or immediately if an error occurs.

## Packaging (PyInstaller)

- `resource_path()` reads `sys._MEIPASS` so `static/` is found inside the bundle.
- Writable data (checkpoint, temp files) goes to the user's home and temp folders,
  never inside the bundle.
- Model weights are **not** bundled; they download on first run.

## Design decisions

| Decision                          | Reason                                                       |
|-----------------------------------|--------------------------------------------------------------|
| Download weights at runtime       | Keeps the repo and installer small                           |
| Single-file HTML UI               | No Node/npm toolchain, easy to bundle                        |
| UUID temp filenames               | Security and concurrency                                     |
| Fallback to base model            | App stays usable if the checkpoint download fails            |
| `--onedir` PyInstaller build      | `--onefile` unpacks gigabytes of PyTorch on every launch     |
