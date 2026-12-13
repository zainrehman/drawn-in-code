"""Render scene.html frames. Usage:
  python3 render.py stills 3 8 10 12.5          -> stills/t_*.jpg
  python3 render.py video START END OUT.mp4      -> encoded scene file (30 fps)
"""
import sys, base64, subprocess, os, pathlib, time
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
FPS = 30
def page_ctx(p):
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--disable-gpu-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: print("pageerror:", e))
    pg.goto((HERE / "scene.html").as_uri())
    pg.wait_for_function("window.ready === true", timeout=120000)
    return b, pg
def grab(pg, t):
    url = pg.evaluate(f"(render({t}), document.getElementById('c').toDataURL('image/jpeg', 0.93))")
    return base64.b64decode(url.split(",", 1)[1])
def main():
    mode = sys.argv[1]
    with sync_playwright() as p:
        b, pg = page_ctx(p)
        if mode == "stills":
            os.makedirs(HERE / "stills", exist_ok=True)
            for t in sys.argv[2:]:
                t0 = time.time(); (HERE / "stills" / f"t_{t}.jpg").write_bytes(grab(pg, float(t))); print("wrote", t, round(time.time() - t0, 2), "s")
        else:
            start, end, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
            tmp = out[:-4] + ".part.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            n = round((end - start) * FPS)
            for i in range(n):
                ff.stdin.write(grab(pg, start + i / FPS))
                if i % 90 == 0: print(f"{out}: frame {i}/{n}", flush=True)
            ff.stdin.close()
            if ff.wait() == 0: os.replace(tmp, out); print("done", out)
            else: print("ffmpeg failed"); sys.exit(1)
        b.close()
main()
