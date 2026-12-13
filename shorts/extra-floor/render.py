#!/usr/bin/env python3
"""THE EXTRA FLOOR — frame renderer.

  python3 render.py stills t1 t2 ...        -> stills/t_<t>.jpg
  python3 render.py video START END out.mp4 -> silent 1080x1920 30 fps H.264
"""
import base64
import os
import subprocess
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = "file://" + os.path.join(HERE, "scene.html")
# Uses Playwright's own Chromium unless CHROME points at a Chrome binary.
CHROME = os.environ.get("CHROME") or None
ARGS = ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist", "--disable-dev-shm-usage", "--hide-scrollbars",
        "--force-color-profile=srgb", "--allow-file-access-from-files"]
FPS, W, H = 30, 1080, 1920
GRAB = "(t)=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.95).slice(23);}"


def open_page(p):
    browser = p.chromium.launch(executable_path=CHROME, headless=True, args=ARGS)
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(SCENE)
    page.wait_for_function("window.ready===true", timeout=60000)
    return browser, page, errors


def stills(times):
    out = os.path.join(HERE, "stills")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        browser, page, errors = open_page(p)
        for ts in times:
            t = float(ts)
            data = base64.b64decode(page.evaluate(GRAB, t))
            path = os.path.join(out, "t_%s.jpg" % ts)
            with open(path, "wb") as f:
                f.write(data)
            print("wrote", path)
        browser.close()
    for e in errors:
        print("PAGE ERROR:", e, file=sys.stderr)
    if errors:
        sys.exit(1)


def video(start, end, outpath):
    n0, n1 = int(round(start * FPS)), int(round(end * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
           "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", outpath]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        browser, page, errors = open_page(p)
        for n in range(n0, n1):
            ff.stdin.write(base64.b64decode(page.evaluate(GRAB, n / FPS)))
            if (n - n0) % 60 == 0:
                print("frame %d / %d" % (n - n0, n1 - n0), flush=True)
        browser.close()
    ff.stdin.close()
    rc = ff.wait()
    for e in errors:
        print("PAGE ERROR:", e, file=sys.stderr)
    if rc != 0 or errors:
        sys.exit(1)
    print("wrote", outpath)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "stills":
        stills(sys.argv[2:])
    elif len(sys.argv) == 5 and sys.argv[1] == "video":
        video(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    else:
        print(__doc__)
        sys.exit(2)
