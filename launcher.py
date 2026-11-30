import sys
import time
import threading
import urllib.request
import webbrowser

import uvicorn

PORT = 8000
URL = f"http://127.0.0.1:{PORT}"


def run_server():
    from main import app  # model loads here
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")


def wait_until_ready(timeout=600):
    start = time.time()
    while time.time() - start < timeout:
        try:
            urllib.request.urlopen(f"{URL}/api/health", timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    print("Starting BgVanish... first run may take a few minutes (model download).")

    if not wait_until_ready():
        print("Server failed to start.")
        sys.exit(1)

    try:
        import webview
        webview.create_window("BgVanish", URL, width=1100, height=760)
        webview.start()
    except Exception as e:
        print(f"Desktop window unavailable ({e}), opening browser instead.")
        webbrowser.open(URL)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
