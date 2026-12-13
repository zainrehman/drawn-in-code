# ARCHIVE_001

▶ [Watch on YouTube](https://youtube.com/shorts/IYIel4uPl8I)

A beige 1980s monitor in a dark tape archive plays a recovered security tape from 1987. A terminal log types over the footage, and something walks down the corridor towards the camera. Then the log reports a second camera that was never installed. It's pointed at the room you're watching from.

**How it works**
- **The CCTV footage is a raycast corridor.** It renders in greyscale at 256×195. The camera never moves, so the geometry is baked once and only the flickering light changes. The figure is a silhouette projected through the same camera.
- **The screen is a tape copy.** Tape is copied in 6 px strips with line jitter, a rolling tracking band and glitch tears. The terminal text is drawn sharp on top. Then a barrel warp per pixel, scanlines, a vignette, a green phosphor tint and a blurred glow pass make it look like it's on curved glass.
- **The story is data.** `LOG` drives the terminal lines, `GLITCH` drives the tears and corrupted text, and `CAPTIONS` are the typed lines under the monitor.
- **The second feed** is a code-drawn room seen from a high corner: a viewer at a monitor, lit by the screen.
- **`sound.py`** makes the CRT hum and flyback whine, tape hiss, reel motor, fluorescent buzz, typing ticks matched to the log, alert beeps, footsteps that grow louder as the figure gets closer, glitch bursts and the tape stop.

Fonts (VT323, IBM Plex Mono and Oswald, all under the SIL Open Font License) are in `fonts/`. `build.py` puts them inside the HTML file.

```bash
pip install playwright soundfile && playwright install chromium   # once
cd shorts/archive-001
python build.py                          # scene.src.html + fonts -> scene.html
python render.py stills 2 14 28          # check frames -> stills/
python render.py video 0 31.6 video.mp4  # silent video
python sound.py                          # -> sound.wav
ffmpeg -i video.mp4 -i sound.wav -c:v copy -c:a aac -shortest archive_001.mp4
```
