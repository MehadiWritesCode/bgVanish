# Troubleshooting

## Startup

### `ModuleNotFoundError: No module named 'timm'` (or `einops`, `kornia`)

BiRefNet's remote code needs these packages.

```bash
pip install timm einops kornia
```

### `Fine-tuned checkpoint not found, using base pretrained weights`

The checkpoint download failed. Check:

- Internet connection
- The repo `MehediHasan3262/bgvanish-model` exists and the file is named exactly
  `birefnet_best.pth`
- If the repo is private, log in first: `huggingface-cli login`

You can also place the file manually at `~/.bgvanish/checkpoints/birefnet_best.pth`.

### `RuntimeError: Error(s) in loading state_dict ...`

Keys in your checkpoint do not match the model. The app already strips `module.` and
retries with `strict=False`. If the output quality is bad, the checkpoint was probably
trained with a different BiRefNet version or config than the one downloaded from
`ZhengPeng7/BiRefNet`.

### `_pickle.UnpicklingError` / `weights_only` error from `torch.load`

Newer PyTorch versions default to `weights_only=True`. If your checkpoint contains
non-tensor objects, change the load line in `main.py` to:

```python
state_dict = torch.load(CHECKPOINT_PATH, map_location=device, weights_only=False)
```

Only do this for checkpoints you trust.

### `Address already in use` / port 8000 busy

Use another port:

```bash
uvicorn main:app --port 8001
```

For `launcher.py`, change `PORT` at the top of the file.

### Startup is very slow

The first run downloads the base model and checkpoint. Later runs load from cache. On
CPU, loading the model itself takes a while.

## Inference

### `CUDA out of memory`

BiRefNet at 1024x1024 needs several GB of VRAM. Options:

- Close other GPU programs
- Reduce `IMG_SIZE` in `main.py` (for example 768 or 512), at the cost of edge quality
- Force CPU: set `device = "cpu"` in `main.py`

### Very slow processing

You are probably running on CPU.

```bash
python -c "import torch; print(torch.cuda.is_available())"
```

If this prints `False` on a machine with an NVIDIA GPU, install a CUDA build of PyTorch
(see [SETUP.md](SETUP.md)).

### Output has rough or missing edges

- The fine-tuned model may not cover that kind of subject. Compare with the base model
  by temporarily renaming the checkpoint file.
- Very small or very low-resolution inputs lose detail when resized.

### `400 Please upload an image file.`

The uploaded file's content type is not `image/*`. Make sure you are sending an image,
and that your client sets the multipart content type correctly.

## Browser / CORS

### `blocked by CORS policy`

- Add the exact origin to `allow_origins` in `main.py`.
- Origins have **no trailing slash**: `https://720x720pixel.vercel.app`, not
  `https://720x720pixel.vercel.app/`.
- A page served over `https://` cannot call an `http://` backend (mixed content). Host
  the backend with HTTPS.
- Restart the server after changing the list.

### UI shows an error but the server log is clean

Open the browser dev tools (Network tab) and check the response of `/remove-bg/`. The
`detail` field contains the server's error message.

## Desktop launcher

### Window does not open, browser opens instead

`pywebview` could not create a native window. On Linux install a backend, for example
`pip install pywebview[qt]` or the GTK packages. On Windows make sure the WebView2
runtime is installed.

### Launcher reports `Server failed to start`

Check the console for the underlying error (usually a missing package or failed model
download). Run `uvicorn main:app` directly to see the full traceback.

## PyInstaller

See [BUILD_EXE.md](BUILD_EXE.md#known-issues).

## Still stuck?

Collect this information when asking for help:

- OS and Python version (`python --version`)
- PyTorch version and `torch.cuda.is_available()` result
- The full error message or traceback
- Whether you run via `uvicorn`, `launcher.py` or the `.exe`
