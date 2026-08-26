import os
import torch
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from huggingface_hub import hf_hub_download
from transformers import AutoModelForImageSegmentation
from PIL import Image
import torchvision.transforms as T
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://720x720pixel.vercel.app/",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# 1. Automatically download model checkpoints from Hugging Face repository
repo_id = "MehediHasan3262/bgvanish-model"

print("📥 Downloading model checkpoints from Hugging Face...")
os.makedirs("checkpoints", exist_ok=True)
try:
    # If you saved your weights as 'birefnet_best.pth' in the HF repo, it will download here:
    model_path = hf_hub_download(repo_id=repo_id, filename="birefnet_best.pth", local_dir="checkpoints")
    print("✅ Model checkpoints downloaded successfully!")
except Exception as e:
    print(f"⚠️ Could not download checkpoint automatically: {e}")

# Ensure directories exist for temporary input/output images
os.makedirs("/kaggle/working/inputs", exist_ok=True)
os.makedirs("/kaggle/working/outputs", exist_ok=True)

# Setup device and load the BiRefNet model
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

print("🔄 Loading BiRefNet model...")
model = AutoModelForImageSegmentation.from_pretrained(
    "ZhengPeng7/BiRefNet", trust_remote_code=True
)
model.to(device)
model = model.float()

# Load fine-tuned weights if available locally
CHECKPOINT_PATH = "checkpoints/birefnet_best.pth"
if os.path.exists(CHECKPOINT_PATH):
    state_dict = torch.load(CHECKPOINT_PATH, map_location=device)
    model.load_state_dict(state_dict)
    print(f"✅ Fine-tuned checkpoint loaded from {CHECKPOINT_PATH}")
else:
    print("⚠️ Fine-tuned checkpoint not found, using base pretrained model weights.")

model.eval()
print("✅ Model ready for inference")

# Preprocessing transformation (BiRefNet default resolution)
IMG_SIZE = 1024
transform = T.Compose([
    T.Resize((IMG_SIZE, IMG_SIZE)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

@app.get("/")
def home():
    return {"message": "BgVanish API is running successfully!"}

@app.post("/remove-bg/")
async def remove_background(file: UploadFile = File(...)):
    # 2. Process the uploaded image from the user
    input_image_path = f"/kaggle/working/inputs/{file.filename}"
    output_image_path = f"/kaggle/working/outputs/output_{file.filename}"

    with open(input_image_path, "wb") as buffer:
        buffer.write(await file.read())

    # --- 3. Run your core background removal pipeline here ---
    try:
        original = Image.open(input_image_path).convert("RGB")
        orig_size = original.size  # (width, height)

        # Prepare input tensor
        input_tensor = transform(original).unsqueeze(0).to(device)

        with torch.no_grad():
            preds = model(input_tensor)[-1].sigmoid().cpu()

        mask = preds[0].squeeze()
        mask_img = T.ToPILImage()(mask)

        # Upscale mask back to original image size
        mask_upscaled = mask_img.resize(orig_size, Image.BICUBIC)

        # Apply alpha channel for transparent background cutout
        cutout = original.copy()
        cutout.putalpha(mask_upscaled)

        # Save output image as PNG to support transparency
        output_image_path = output_image_path.rsplit(".", 1)[0] + ".png"
        cutout.save(output_image_path, "PNG")

    except Exception as e:
        return {"error": str(e)}

    # 4. Return the background-removed image response
    return FileResponse(output_image_path, media_type="image/png", filename=f"bg_removed_{file.filename}")
