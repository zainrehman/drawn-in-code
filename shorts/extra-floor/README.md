# The Extra Floor

▶ [Watch on YouTube](https://youtube.com/shorts/uBv2L-_ErOg)

An old lift that only goes to floor 9. Tonight the panel has a 10. The doors open on no building at all, just a fog plain and something on the horizon that opens one eye. Then every button turns into 10, and the video loops back to the start.

**How it works**
- **PS2-era software 3D in a canvas.** The lift, the corridor and the reveal are drawn at 270×480 and scaled up 4× with nearest-neighbour, so the pixels stay chunky. Quads are sorted back to front, clipped at the near plane and shaded with distance fog and per-light falloff.
- **The early-2000s look.** A 4×4 Bayer dither, colour cut to 15-bit (`>>3<<3`), a soft bloom made from a blurred copy, and scanlines with a vignette on top. The dither and colour crush get stronger as the ride goes wrong.
- **Captions are drawn at full resolution** over the scaled image, in English and Japanese, so they stay sharp.
- **It's deterministic and loops.** A seeded RNG is used everywhere, and the last frame matches the first.
- **`sound.py` is numpy and scipy only.** It makes the motor hum, the floor ticks, the door rumbles, two DINGs (the second slow and detuned), light flicker, the cosmic drone, a sting when the eye opens and the door slam.

The scene is `scene.html` (a global `render(t)` draws one frame), and `render.py` steps it frame by frame with Playwright.

```bash
pip install playwright && playwright install chromium   # once
python shorts/extra-floor/render.py stills 1 12.8 26.5    # check frames -> stills/
python shorts/extra-floor/render.py video 0 34 video.mp4  # silent video
python shorts/extra-floor/sound.py                        # -> sound.wav
ffmpeg -i video.mp4 -i shorts/extra-floor/sound.wav -c:v copy -c:a aac -shortest the_extra_floor.mp4
```
