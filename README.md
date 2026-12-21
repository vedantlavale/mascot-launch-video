# Mascot Launch Video

Create punchy, 7-second beat-synced product launch videos (1920×1080 @ 30fps) — the kind where your brand mark stays locked dead-center while rapid scenes whip past in an accelerating strobe montage and resolve into a crisp typewriter lockup on the final hit.

Everything renders locally through headless Chrome and `ffmpeg` for razor-sharp typography and pixel-clean graphics. Custom brand artwork, music, and sound effects run through [Monid.ai](https://monid.ai/?fpr=vedant-1f4c87).

---

## Use It Straight From the Link

No installation needed. Just paste this repository link into your coding agent and ask it to make a launch video for your product or brand:

> Build a 7-second launch video for **[Your Product]** using `https://github.com/vedantlavale/mascot-launch-video`.

If you don't have [Monid.ai](https://monid.ai/?fpr=vedant-1f4c87) set up yet, go there first to get started.

---

## What You Get

- **20-scene HTML template (`templates/scene.html`)** — Swap in your brand via one `BRAND` config object and `getMascotSVG()`. Includes a built-in procedural pixel-cloud canvas fallback so it works out of the box with zero extra textures.
- **Procedural beat-synced audio (`scripts/make_audio.py`)** — Generates an original, copyright-free 7.033s stereo tick/bell soundtrack locked to every exact cut and the `F192` finale hit.
- **Frame-by-frame shot map (`references/shot-map.md`)** — Exact 211-frame (`7.033s`) timing table, sizing rules, and common gotchas.
- **Zero-dependency renderer (`scripts/render.mjs`)** — Drives local Google Chrome / Chromium over DevTools Protocol using Node's built-in `WebSocket`. Preloads every font before frame 0.
- **QA storyboard builder (`scripts/storyboard.py`)** — Exports a labeled contact sheet from the finished MP4 so you can inspect every cut at a glance.
- **Agent instructions (`SKILL.md`)** — Full end-to-end guide your agent follows directly from this repo.

---

## Prerequisites

- **Node.js 22+** (for native `WebSocket`)
- **Google Chrome** or **Chromium**
- **`ffmpeg`** and **`ffprobe`**
- **Python 3** with `opencv-python` and `numpy` (for the storyboard script; `make_audio.py` uses Python stdlib only)
- **`yt-dlp`** (optional, only if studying a reference video URL)
- **[Monid.ai](https://monid.ai/?fpr=vedant-1f4c87)** (for generating custom artwork and optional music/SFX)

---

## Manual Quick Start

```sh
git clone https://github.com/vedantlavale/mascot-launch-video.git
cd mascot-launch-video
mkdir -p render/assets
cp templates/scene.html render/scene.html
```

1. **Generate the synced soundtrack:**
   ```sh
   python3 scripts/make_audio.py --out ./render/audio.wav
   ```
2. **Add your custom artwork** (`./render/assets/hero-art.jpg` and `./render/assets/object-art.png`, generated via [Monid.ai](https://monid.ai/?fpr=vedant-1f4c87)) and customize `BRAND` + `getMascotSVG()` in `render/scene.html`.
3. **Render all 211 frames:**
   ```sh
   node scripts/render.mjs \
     --html ./render/scene.html \
     --out ./render/frames \
     --frames 211 \
     --width 1920 \
     --height 1080
   ```
4. **Mux video and audio:**
   ```sh
   ffmpeg -y -v error \
     -framerate 30 -i ./render/frames/frame_%04d.png \
     -i ./render/audio.wav \
     -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart \
     -c:a aac -b:a 192k -t 7.033333 \
     ./brand-launch.mp4
   ```
5. **Inspect the storyboard:**
   ```sh
   python3 scripts/storyboard.py --video ./brand-launch.mp4 --out ./storyboard.jpg
   ```

---

## Folder Structure

```text
mascot-launch-video/
├── README.md
├── SKILL.md
├── references/
│   └── shot-map.md
├── scripts/
│   ├── make_audio.py
│   ├── render.mjs
│   └── storyboard.py
└── templates/
    └── scene.html
```

---

## Powered by Monid.ai

Sign up, manage credits, and explore image, audio, SFX, and video endpoints at **[https://monid.ai/?fpr=vedant-1f4c87](https://monid.ai/?fpr=vedant-1f4c87)**.
