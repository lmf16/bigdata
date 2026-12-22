from flask import Flask, render_template
from collections import defaultdict
import os

app = Flask(__name__)
CACHE = None

def load_stats():
    global CACHE
    if CACHE is not None:
        return CACHE

    stats = {
        "ip": defaultdict(int),
        "url": defaultdict(int),
        "status": defaultdict(int),
        "hour": defaultdict(int),
    }

    # errors="ignore" 避免 NASA 日志里的非 UTF-8 字节导致崩溃
    with open("mr_result.txt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if not (
                line.startswith("ip:")
                or line.startswith("url:")
                or line.startswith("status:")
                or line.startswith("hour:")
            ):
                continue
            if "\t" not in line:
                continue
            k, v = line.rstrip("\n").split("\t", 1)
            typ, val = k.split(":", 1)
            try:
                stats[typ][val] += int(v)
            except (ValueError, KeyError):
                continue

    top_ip = sorted(stats["ip"].items(), key=lambda x: -x[1])[:10]
    top_url = sorted(stats["url"].items(), key=lambda x: -x[1])[:10]
    hours = [(f"{h:02d}", stats["hour"].get(f"{h:02d}", 0)) for h in range(24)]
    status = sorted(stats["status"].items(), key=lambda x: -x[1])

    recs = []
    if os.path.exists("recommend_result.txt"):
        with open("recommend_result.txt", encoding="utf-8", errors="ignore") as f:
            recs = [x.strip() for x in f if x.strip()]

    CACHE = (top_ip, top_url, status, hours, recs)
    return CACHE

@app.route("/")
def index():
    top_ip, top_url, status, hours, recs = load_stats()
    return render_template(
        "index.html",
        top_ip=top_ip,
        top_url=top_url,
        status=status,
        hours=hours,
        recs=recs,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)