# Deployment

The frontend (`https://720x720pixel.vercel.app`) is hosted on Vercel, but Vercel cannot
run this backend (PyTorch is too large and there is no GPU). Host the FastAPI backend
elsewhere and point the frontend at its URL.

## Hosting options

| Platform                    | Hardware     | Notes                                              |
|-----------------------------|--------------|----------------------------------------------------|
| Hugging Face Spaces (Docker)| CPU free, GPU paid | Easy, fits well since the model is on HF      |
| Render / Railway            | CPU          | Works but slow (several seconds to 30+ per image)  |
| RunPod / Vast.ai / AWS GPU  | GPU          | Best speed, pay per hour                           |
| Your own PC + tunnel        | Your hardware| Cloudflare Tunnel or ngrok for a public URL        |

## Example Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
# pywebview and pyinstaller are desktop-only, skip them on a server
RUN grep -v -E "pywebview|pyinstaller" requirements.txt > server-requirements.txt \
 && pip install --no-cache-dir -r server-requirements.txt

COPY main.py .
COPY static ./static

EXPOSE 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
```

Port `7860` is the Hugging Face Spaces default. Use whichever port your host expects.

## Checklist before going public

- Add your frontend origin to `allow_origins` in `main.py` (no trailing slash).
- Put the API behind HTTPS (most hosts do this for you).
- Add authentication or rate limiting. The API is open by default.
- Limit upload size (for example with a reverse proxy) to avoid memory abuse.
- Pre-download model weights at build time or use a persistent volume so cold starts
  do not re-download them.
- Use a GPU instance if response time matters.

## Frontend integration

From the Vercel frontend, call your deployed backend URL:

```javascript
const res = await fetch("https://YOUR-BACKEND-URL/remove-bg/", {
  method: "POST",
  body: formData,
});
```
