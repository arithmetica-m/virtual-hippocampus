"""Check which Gemini models actually answer right now (one tiny request each).

    python scripts/gemini_probe.py
Then pick a working one:   setx GEMINI_MODEL "model-name"   (and reopen the terminal)
"""
import json
import os
import time
import urllib.error
import urllib.request

MODELS = ["gemini-2.5-flash-lite", "gemini-flash-lite-latest", "gemini-3.1-flash-lite",
          "gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-3.5-flash", "gemini-2.5-flash"]

if __name__ == "__main__":
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": 'Reply with JSON {"ok": true}'}]}],
                       "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for m in MODELS:
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
            data=body, method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": key})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                r.read()
            print(f"{m:<28} OK      ({time.time() - t:.1f}s)")
        except urllib.error.HTTPError as e:
            note = {429: "rate/quota limit", 503: "busy", 404: "not available to this key"}.get(e.code, "")
            print(f"{m:<28} error {e.code} {note}")
        except Exception as e:
            print(f"{m:<28} {type(e).__name__}")
        time.sleep(2)
