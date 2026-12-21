# Mascot Launch Video

Create punchy, 7-second beat-synced product launch videos (1920×1080 @ 30fps) — the kind where your brand mark stays locked dead-center while rapid scenes whip past in an accelerating strobe montage and resolve into a crisp typewriter lockup on the final hit.

Everything renders locally through headless Chrome and `ffmpeg` for razor-sharp typography and pixel-clean graphics. Custom brand artwork, music, and sound effects are powered by [Monid.ai](https://monid.ai/?fpr=vedant-1f4c87).

---

## What You Get

- **20-scene HTML template (`templates/scene.html`)** — Swap in your brand via one `BRAND` config object and a `getMascotSVG()` helper: opening grid, command bar, keycap dock, hex matrix, CRT readout, verb flashes, orbiting badge ring, live activity queue, phone mockups, dot-grid lockup, cipher-block scramble, and typewriter finale.
- **Frame-by-frame shot map (`references/shot-map.md`)** — Exact 211-frame (`7.033s`) timing table, sizing rules, and common gotchas.
- **Zero-dependency renderer (`scripts/render.mjs`)** — Drives local Google Chrome / Chromium over DevTools Protocol using Node's built-in `WebSocket`. Preloads every font before frame 0.
- **QA storyboard builder (`scripts/storyboard.py`)** — Exports a labeled contact sheet from the finished MP4 so you can inspect every cut at a glance.
- **Agent skill (`SKILL.md`)** — Drop it into your agent's skills folder to automate the whole pipeline end to end.

---

## Prerequisites

- **Node.js 22+** (for native `WebSocket`)
- **Google Chrome** or **Chromium**
- **`ffmpeg`** and **`ffprobe`**
- **Python 3** with `opencv-python` and `numpy` (for the storyboard script)
- **`yt-dlp`** (optional, only if studying a reference video URL)
- **[Monid.ai](https://monid.ai/?fpr=vedant-1f4c87) account & API key** (for generating artwork, audio, and SFX)

---

## Quick Start

### 1. Set up Monid.ai

Create an account, grab an API key, and manage your credits at **[monid.ai](https://monid.ai/?fpr=vedant-1f4c87)**.

```sh
npm install -g @monid-ai/cli@latest
monid keys add -k <your-api-key> -l main
monid balance
```

### 2. Install as an agent skill (optional)

Copy this folder into your skills directory:

```sh
cp -R mascot-launch-video ~/.gemini/config/skills/mascot-launch-video
```

Then ask your agent to make a launch video for any product or brand.

### 3. Build a video manually

1. **Customize the brand** — Copy `templates/scene.html` into a working `render/` folder, add your local assets (`hero-art.jpg`, `object-art.png`, `clouds.png`, optional `.woff2` fonts), and update the `BRAND` object and `getMascotSVG()`.
2. **Render the 211 frames:**
   ```sh
   node scripts/render.mjs \
     --html ./render/scene.html \
     --out ./render/frames \
     --frames 211 \
     --width 1920 \
     --height 1080
   ```
3. **Mux your audio track:**
   ```sh
   ffmpeg -y -v error \
     -framerate 30 -i ./render/frames/frame_%04d.png \
     -i ./audio.wav \
     -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart \
     -c:a aac -b:a 192k -t 7.033333 \
     ./brand-launch.mp4
   ```
4. **Inspect the storyboard:**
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
│   ├── render.mjs
│   └── storyboard.py
└── templates/
    └── scene.html
```

---

## Monid.ai Credits & Tools

New users can sign up, generate API keys, top up balance, and explore image, audio, SFX, and video endpoints at **[https://monid.ai/?fpr=vedant-1f4c87](https://monid.ai/?fpr=vedant-1f4c87)**.
