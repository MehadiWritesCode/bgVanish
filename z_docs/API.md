# API Reference

Base URL (local): `http://localhost:8000`

Interactive documentation is generated automatically at `/docs` (Swagger UI) and
`/redoc`.

---

## `GET /`

Serves the web UI (`static/index.html`).

---

## `GET /api/health`

Checks that the server is running.

**Response `200`**

```json
{
  "message": "BgVanish API is running successfully!",
  "device": "cuda"
}
```

`device` is `cuda` or `cpu`.

---

## `POST /remove-bg/`

Removes the background from an uploaded image.

**Request**

- Content type: `multipart/form-data`
- Field: `file` (required), an image file (`image/jpeg`, `image/png`, `image/webp`, ...)

**Success response `200`**

- Content type: `image/png`
- Body: the cutout as a PNG with an alpha channel, at the original image resolution
- `Content-Disposition` filename: `bg_removed_<original name>.png`

**Error responses**

| Status | When                                   | Body example                                         |
|--------|----------------------------------------|------------------------------------------------------|
| `400`  | Uploaded file is not an image          | `{"detail": "Please upload an image file."}`         |
| `422`  | `file` field is missing                | FastAPI validation error                             |
| `500`  | Inference or image decoding failed     | `{"detail": "<error message>"}`                      |

### Examples

**curl**

```bash
curl -X POST "http://localhost:8000/remove-bg/" \
  -F "file=@photo.jpg" \
  --output result.png
```

**Python (requests)**

```python
import requests

with open("photo.jpg", "rb") as f:
    r = requests.post("http://localhost:8000/remove-bg/", files={"file": f})

r.raise_for_status()
with open("result.png", "wb") as out:
    out.write(r.content)
```

**JavaScript (browser)**

```javascript
const form = new FormData();
form.append("file", fileInput.files[0]);

const res = await fetch("http://localhost:8000/remove-bg/", {
  method: "POST",
  body: form,
});

if (!res.ok) throw new Error((await res.json()).detail);
const url = URL.createObjectURL(await res.blob());
document.querySelector("img").src = url;
```

---

## CORS

Browsers may call the API only from these origins (configured in `main.py`):

- `https://720x720pixel.vercel.app`
- `http://localhost:3000`
- `http://localhost:8000`
- `http://127.0.0.1:8000`

Origins must be written **without a trailing slash**. To allow another frontend, add
its origin to the `allow_origins` list.

## Notes

- Requests are processed in a worker thread, so the server stays responsive, but the
  model itself handles one image at a time per process. For many concurrent users, run
  multiple workers or use a GPU server.
- There is no authentication or rate limiting. Add them before exposing the API publicly.
