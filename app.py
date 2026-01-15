import time
from flask import Flask, request, jsonify, render_template
from yt_dlp import YoutubeDL

app = Flask(__name__)

LAST_REQUEST = {}
RATE_LIMIT_SECONDS = 10

def rate_limited(ip):
    now = time.time()
    if ip in LAST_REQUEST and now - LAST_REQUEST[ip] < RATE_LIMIT_SECONDS:
        return True
    LAST_REQUEST[ip] = now
    return False

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/extract", methods=["POST"])
def extract():
    ip = request.remote_addr
    if rate_limited(ip):
        return jsonify({"error": "Too many requests. Slow down."}), 429

    data = request.json
    url = data.get("url")
    mode = data.get("mode")

    ydl_opts = {
        "quiet": True,
        "force_ipv4": True,
        "noplaylist": True,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 10; Mobile) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Mobile Safari/537.36"
            )
        },
        "extractor_args": {
            "tiktok": {"webpage_download": True}
        }
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        if mode == "mp3":
            return jsonify({
                "title": info.get("title"),
                "thumbnail": info.get("thumbnail"),
                "audio": info["url"]
            })

        return jsonify({
            "title": info.get("title"),
            "thumbnail": info.get("thumbnail"),
            "video": info["url"]
        })

    except Exception:
        return jsonify({"error": "Private or restricted video"}), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
