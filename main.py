import os
import uuid
import tempfile

import torch
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool
from starlette.background import BackgroundTask
from huggingface_hub import hf_hub_download
from transformers import AutoModelForImageSegmentation
from PIL import Image
import torchvision.transforms as T


def resource_path(rel: str) -> str:
    """Path relative to this file, so it works from any working directory."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), rel)


# Writable folders (user home and system temp)
APP_DIR = os.path.join(os.path.expanduser("~"), ".bgvanish")
CKPT_DIR = os.path.join(APP_DIR, "checkpoints")
TMP_DIR = os.path.join(tempfile.gettempdir(), "bgvanish")
os.makedirs(CKPT_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

app = FastAPI(title="BgVanish")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://720x720pixel.vercel.app",  # no trailing slash
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Download fine-tuned checkpoint from Hugging Face
REPO_ID = "MehediHasan3262/bgvanish-model"
CKPT_NAME = "birefnet_best.pth"
CHECKPOINT_PATH = os.path.join(CKPT_DIR, CKPT_NAME)

print("Downloading model checkpoint from Hugging Face...")
try:
    CHECKPOINT_PATH = hf_hub_download(
        repo_id=REPO_ID, filename=CKPT_NAME, local_dir=CKPT_DIR
    )
    print("Checkpoint ready.")
except Exception as e:
    print(f"Could not download checkpoint: {e}")

# 2. Device + base model
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

print("Loading BiRefNet model...")
model = AutoModelForImageSegmentation.from_pretrained(
    "ZhengPeng7/BiRefNet", trust_remote_code=True
)
model.to(device)
model = model.float()

# 3. Load fine-tuned weights
if os.path.exists(CHECKPOINT_PATH):
    state_dict = torch.load(CHECKPOINT_PATH, map_location=device)
    if isinstance(state_dict, dict) and "state_dict" in state_dict:
        state_dict = state_dict["state_dict"]
    # remove DataParallel prefix if present
    state_dict = {k.replace("module.", "", 1): v for k, v in state_dict.items()}
    try:
        model.load_state_dict(state_dict)
        print("Fine-tuned checkpoint loaded.")
    except RuntimeError as e:
        print(f"Strict load failed, retrying with strict=False: {e}")
        model.load_state_dict(state_dict, strict=False)
else:
    print("Fine-tuned checkpoint not found, using base pretrained weights.")

model.eval()
print("Model ready for inference.")

IMG_SIZE = 1024
transform = T.Compose([
    T.Resize((IMG_SIZE, IMG_SIZE)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def process_image(input_path: str, output_path: str) -> None:
    original = Image.open(input_path).convert("RGB")
    orig_size = original.size  # (width, height)

    input_tensor = transform(original).unsqueeze(0).to(device)
    with torch.no_grad():
        preds = model(input_tensor)[-1].sigmoid().cpu()

    mask = preds[0].squeeze()
    mask_img = T.ToPILImage()(mask)
    mask_upscaled = mask_img.resize(orig_size, Image.BICUBIC)

    cutout = original.copy()
    cutout.putalpha(mask_upscaled)
    cutout.save(output_path, "PNG")


def _cleanup(*paths: str) -> None:
    for p in paths:
        try:
            os.remove(p)
        except OSError:
            pass


@app.get("/api/health")
def health():
    return {"message": "BgVanish API is running successfully!", "device": device}


@app.post("/remove-bg/")
async def remove_background(file: UploadFile = File(...)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file.")

    uid = uuid.uuid4().hex
    ext = os.path.splitext(file.filename or "")[1].lower() or ".jpg"
    input_path = os.path.join(TMP_DIR, f"{uid}{ext}")
    output_path = os.path.join(TMP_DIR, f"{uid}.png")

    with open(input_path, "wb") as buffer:
        buffer.write(await file.read())

    try:
        await run_in_threadpool(process_image, input_path, output_path)
    except Exception as e:
        _cleanup(input_path, output_path)
        raise HTTPException(status_code=500, detail=str(e))

    base = os.path.splitext(os.path.basename(file.filename or "image"))[0]
    return FileResponse(
        output_path,
        media_type="image/png",
        filename=f"bg_removed_{base}.png",
        background=BackgroundTask(_cleanup, input_path, output_path),
    )


@app.get("/")
def home():
    return FileResponse(resource_path("static/index.html"))


app.mount("/static", StaticFiles(directory=resource_path("static")), name="static")
