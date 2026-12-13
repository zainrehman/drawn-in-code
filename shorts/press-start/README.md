# PRESS START

▶ [Watch on YouTube](https://youtube.com/shorts/kRtJWwyMpVs)

The channel as a cursed 8-bit game. A title screen, PRESS START, a world map and five short worlds (a haunted house, cursed tapes, a rogue AI, endless halls and the void). Then WARNING: FINAL BOSS, a fight with a giant cosmic eye, and a CONTINUE? countdown that loops back to the title.

**How it works**
- **Real pixel art, made with Pillow.** Every frame is drawn at 180×320 in a small NES-style palette, then scaled 6× with nearest-neighbour to 1080×1920, with a light scanline on every sixth row.
- **Everything follows the music.** The video is 20 bars at 128 BPM (37.5 s), and every scene change, hop and hit falls on a beat in the score.
- **Each world is one function** (`sc_house`, `sc_tape`, `sc_argus`, `sc_liminal`, `sc_void`), and they share helpers for the eye, the hero sprite, the HUD and banners. Swap a function to make your own world.
- **`sound.py` writes an original D-minor chiptune** without any samples. It has a pulse-wave lead with vibrato and echo, a fast arpeggio, a triangle bass and noise drums. The boss section runs at double time, and the sound effects are made the same way.

The font is Press Start 2P (SIL Open Font License), in `fonts/`.

```bash
python shorts/press-start/render.py preview   # key frames + contact sheet -> preview/
python shorts/press-start/render.py render    # silent video -> video.mp4 (about 30 s to render)
python shorts/press-start/sound.py            # -> score.wav
cd shorts/press-start && ffmpeg -i video.mp4 -i score.wav -c:v copy -c:a aac -shortest press_start.mp4
```
