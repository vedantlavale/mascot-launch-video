#!/usr/bin/env python3
"""Build a labeled QA storyboard contact sheet from a rendered MP4."""
import argparse
import cv2
import numpy as np

DEFAULT_PICKS = [
    0, 1, 2, 5, 8, 10, 12, 14, 17, 20, 23, 26, 30, 34, 39, 44,
    52, 61, 68, 75, 84, 93, 103, 114, 126, 139, 146, 150, 155,
    158, 170, 184, 192, 204,
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cols", type=int, default=5)
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.video)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    print(f"Video: {args.video} | frames={total} | fps={fps:.3f}")

    imgs = []
    for f in DEFAULT_PICKS:
        if f >= total:
            continue
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok, frame = cap.read()
        if not ok:
            continue
        small = cv2.resize(frame, (384, 216))
        cv2.putText(
            small,
            f"F{f} ({f/fps:.2f}s)",
            (8, 26),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 140),
            2,
        )
        imgs.append(small)

    cols = args.cols
    rows = (len(imgs) + cols - 1) // cols
    sheet = np.zeros((rows * 216, cols * 384, 3), dtype=np.uint8)
    for idx, im in enumerate(imgs):
        r, c = divmod(idx, cols)
        sheet[r * 216 : (r + 1) * 216, c * 384 : (c + 1) * 384] = im

    cv2.imwrite(args.out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"Saved storyboard: {args.out} ({sheet.shape[1]}x{sheet.shape[0]})")

if __name__ == "__main__":
    main()
