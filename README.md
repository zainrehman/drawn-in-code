# Drawn in Code

Source code for the Shorts on **[Drawn in Code](https://www.youtube.com/@drawn_in_code)**: small horror films made entirely in code.

The scripts generate every frame and every sound. No footage, no stock audio, no AI images. ASCII characters, simulations, software 3D, pixel art and synthesized sound are the whole toolkit.

## The Shorts

### ASCII and simulation (Python)

| Short | What the code does | Watch |
|---|---|---|
| [Ink in Water](shorts/ink) | A small fluid simulation, drawn in ASCII, where a drop of ink briefly forms a face | [▶ YouTube](https://youtube.com/shorts/7_bCSzTTlQg) |
| [The Lighthouse](shorts/lighthouse) | An ASCII night sea lit by a rotating beam, with figures moving closer between flashes | [▶ YouTube](https://youtube.com/shorts/KdAWNlCNSdo) |
| [Garden of Life](shorts/garden) | Conway's Game of Life, gently guided to grow flowers, then rot into a skull; every birth is a note | [▶ YouTube](https://youtube.com/shorts/eS2qFFZcIv8) |
| [The Self-Writing Script](shorts/selfwrite) | A fake code editor where a Python file types itself, runs, and talks back | [▶ YouTube](https://youtube.com/shorts/1BmURdQPJpc) |
| [Harmonograph Sigil](shorts/sigil) | Four simulated pendulums drive a pen, and the same pendulums are the soundtrack | [▶ YouTube](https://youtube.com/shorts/7yDl7bbC1U8) |
| [Rain on Glass](shorts/rain) | An ASCII rainy window with drops clearing the fog; every lightning flash shows the figure outside closer | [▶ YouTube](https://youtube.com/shorts/b5CMiMRa9lU) |

### Pixel art (Python)

| Short | What the code does | Watch |
|---|---|---|
| [PRESS START](shorts/press-start) | The channel as a cursed 8-bit game: 180×320 pixel art and an original chiptune, every cut on the beat | [▶ YouTube](https://youtube.com/shorts/kRtJWwyMpVs) |

### Canvas scenes (JavaScript + Python)

These draw in an HTML canvas (`render(t)` draws one frame). A Python script steps through them frame by frame with Playwright, and a Python `sound.py` makes the audio.

| Short | What the code does | Watch |
|---|---|---|
| [The Extra Floor](shorts/extra-floor) | PS2-style software 3D (low-res, Bayer dither, 15-bit colour): a lift gains a floor 10 that leads nowhere | [▶ YouTube](https://youtube.com/shorts/uBv2L-_ErOg) |
| [ARCHIVE_001](shorts/archive-001) | A raycast CCTV corridor played on a curved green-phosphor CRT, with a terminal log that knows you're watching | [▶ YouTube](https://youtube.com/shorts/IYIel4uPl8I) |

## Running them

You need Python 3.10+, **ffmpeg**, **espeak-ng** (for the voices) and the **DejaVu** fonts.

```bash
# Debian / Ubuntu
sudo apt install ffmpeg espeak-ng fonts-dejavu-core
pip install -r requirements.txt

python shorts/ink/ink.py          # writes shorts/ink/ink_in_water.mp4
```

The canvas scenes also need a headless browser, installed once:

```bash
playwright install chromium       # or set CHROME=/path/to/chrome to use your own
```

Each Short's README has its exact commands. Most render a 1080×1920, 30 fps video next to the script, and a render takes a few minutes on a normal CPU.

`shorts/common.py` holds the shared helpers for the ASCII Shorts: the ffmpeg video writer, fonts, captions, espeak voices and audio filters. Harmonograph Sigil, Rain on Glass and the newer Shorts are self-contained.

> **Windows/macOS:** the font paths in `common.py` point to the Linux DejaVu location. Change the `MONO`/`SERIF` paths at the top to wherever DejaVu is installed on your machine. The pixel-art and canvas Shorts bring their own fonts in `fonts/`.

New Shorts are added as they're released. Subscribe to the channel to see them first.

## License

The code is [MIT licensed](LICENSE): remix it, learn from it, make your own. A link back to the channel is appreciated.

The fonts in `shorts/*/fonts/` belong to their authors and are under the SIL Open Font License (see the license file next to each font).
