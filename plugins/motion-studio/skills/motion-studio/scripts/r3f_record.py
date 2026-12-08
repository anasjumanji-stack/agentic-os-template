#!/usr/bin/env python3
"""Record a React Three Fiber / Rapier page frame by frame into an MP4.

The page must run in capture mode: it exposes window.__advance() (step physics one
frame and render) and sets window.__ready (the Brand Drop template in
assets/r3f-rapier does this with ?capture=1). Frames are exact: no dropped frames,
the same video every run.

  python3 r3f_record.py --dist assets/r3f-rapier/dist --size 1080x1920 --seconds 6 \
      --params "text=Your Brand&color=#1F6FEB&count=90" --out brand_drop.mp4
  python3 r3f_record.py --url http://localhost:5173 ...   # a running dev server instead
"""
import argparse
import functools
import http.server
import os
import shutil
import socketserver
import subprocess
import threading
import urllib.parse

from playwright.sync_api import sync_playwright


def serve(folder):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=folder)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/index.html"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", help="built folder (npm run build) to serve")
    ap.add_argument("--url", help="or a page that is already running")
    ap.add_argument("--params", default="", help="URL params for the scene, e.g. 'text=Hi&color=#ff0'")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--seconds", type=float, default=6)
    ap.add_argument("--audio", help="optional music/SFX to mux in")
    ap.add_argument("--out", default="r3f.mp4")
    a = ap.parse_args()

    w, h = (int(v) for v in a.size.lower().split("x"))
    httpd = None
    if a.dist:
        httpd, base = serve(os.path.abspath(a.dist))
    elif a.url:
        base = a.url
    else:
        ap.error("give --dist or --url")
    query = urllib.parse.urlencode(dict(urllib.parse.parse_qsl(a.params)) | {"capture": "1", "fps": str(a.fps)})
    url = f"{base}{'&' if '?' in base else '?'}{query}"

    chrome = shutil.which("google-chrome") or shutil.which("chromium") or None
    n = int(round(a.seconds * a.fps))
    ff = [shutil.which("ffmpeg") or "ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe",
          "-framerate", str(a.fps), "-i", "-"]
    if a.audio:
        ff += ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"]
    ff += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", a.out]
    enc = subprocess.Popen(ff, stdin=subprocess.PIPE)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, args=[
            "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="networkidle")
        try:
            page.wait_for_function("window.__ready === true", timeout=60000)
        except Exception:
            raise SystemExit(f"page never became ready: {errors or 'no window.__ready'}")
        page.wait_for_timeout(300)  # fonts / textures settle
        canvas = page.locator("canvas").first
        for i in range(n):
            page.evaluate("window.__advance()")
            enc.stdin.write(canvas.screenshot(type="jpeg", quality=92))
            if i % 30 == 0:
                print(f"frame {i}/{n}", flush=True)
        browser.close()
    enc.stdin.close()
    enc.wait()
    if httpd:
        httpd.shutdown()
    print(f"wrote {a.out}: {n} frames at {a.fps} fps, {w}x{h}" + (f"; page errors: {errors}" if errors else ""))


if __name__ == "__main__":
    main()
