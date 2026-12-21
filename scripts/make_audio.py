#!/usr/bin/env python3
"""Generate an original 7.033s stereo tick/bell soundtrack synced to the 211-frame cut map."""
import argparse
import math
import struct
import wave

SAMPLE_RATE = 44100
DURATION = 211 / 30.0  # 7.033333s
FPS = 30.0

# Exact scene-cut frames matching references/shot-map.md
CUT_FRAMES = [
    0, 2, 4, 8, 10, 12, 14, 16, 19, 22, 25, 29, 33, 37,
    42, 47, 58, 65, 72, 80, 89, 98, 109, 120, 133, 146,
    148, 153, 157, 161, 177,
]

# Typewriter ticks between F180 and F191
TYPE_FRAMES = [180, 181, 183, 184, 186, 187, 189, 190, 191]

# Final bell hit on the exact lockup frame
BELL_FRAME = 192


def add_tone(buf, start_sec, freq_start, freq_end, dur_sec, amp, pan=0.0):
    start_i = int(start_sec * SAMPLE_RATE)
    length = int(dur_sec * SAMPLE_RATE)
    left_g = amp * math.sqrt(0.5 * (1.0 - pan))
    right_g = amp * math.sqrt(0.5 * (1.0 + pan))
    phase = 0.0
    n_total = len(buf)
    for i in range(length):
        idx = start_i + i
        if idx >= n_total:
            break
        t = i / SAMPLE_RATE
        u = i / max(1, length - 1)
        freq = freq_start + (freq_end - freq_start) * u
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        attack = min(1.0, t / 0.0018)
        decay = math.exp(-t * (6.5 / dur_sec))
        val = math.sin(phase) * attack * decay
        buf[idx][0] += val * left_g
        buf[idx][1] += val * right_g


def add_click(buf, start_sec, base_freq, amp, pan=0.0):
    # Woody percussive tick: quick pitch drop + short harmonic pop
    add_tone(buf, start_sec, base_freq * 1.45, base_freq * 0.52, 0.055, amp, pan)
    add_tone(buf, start_sec, base_freq * 2.6, base_freq * 1.1, 0.022, amp * 0.35, -pan * 0.5)


def add_bell(buf, start_sec, amp=0.34):
    # Clean resonant ding + soft warm octave harmonic
    partials = [
        (740.0, 0.55, 0.62),
        (1480.0, 0.32, 0.42),
        (2220.0, 0.14, 0.28),
        (185.0, 0.30, 0.35),
    ]
    for freq, rel, dur in partials:
        add_tone(buf, start_sec, freq, freq * 0.998, dur, amp * rel, 0.0)


def main():
    parser = argparse.ArgumentParser(description="Synthesize beat-synced tick/bell audio.wav")
    parser.add_argument("--out", default="./audio.wav", help="Output WAV path")
    args = parser.parse_args()

    n_samples = int(round(DURATION * SAMPLE_RATE))
    buf = [[0.0, 0.0] for _ in range(n_samples)]

    # Main decelerating strobe hits
    for idx, frame in enumerate(CUT_FRAMES):
        t = frame / FPS
        # Subtle pitch rise into the midpoint, warm resolve toward finale
        freq = 320.0 + (idx % 5) * 42.0 + (120.0 if 33 <= frame <= 65 else 0.0)
        amp = 0.34 if frame >= 47 else 0.26
        pan = math.sin(idx * 1.1) * 0.28
        add_click(buf, t, freq, amp, pan)

    # Crisp soft typewriter clicks
    for idx, frame in enumerate(TYPE_FRAMES):
        add_click(buf, frame / FPS, 560.0 + (idx % 3) * 55.0, 0.16, (-1 if idx % 2 else 1) * 0.18)

    # Finale lockup bell ding at F192 (6.40s)
    add_bell(buf, BELL_FRAME / FPS, amp=0.42)

    # Soft limiter & 16-bit PCM write
    peak = max((max(abs(l), abs(r)) for l, r in buf), default=1.0)
    norm = 0.88 / peak if peak > 0.88 else 1.0

    with wave.open(args.out, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for l, r in buf:
            li = max(-32767, min(32767, int(round(l * norm * 32767.0))))
            ri = max(-32767, min(32767, int(round(r * norm * 32767.0))))
            frames += struct.pack("<hh", li, ri)
        wf.writeframes(frames)

    print(f"Wrote {args.out} ({DURATION:.3f}s, {n_samples} stereo frames)")


if __name__ == "__main__":
    main()
