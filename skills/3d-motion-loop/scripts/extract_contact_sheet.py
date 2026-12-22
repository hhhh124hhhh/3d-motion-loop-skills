"""Extract timestamped contact sheets (and optional slow-mo clips) from 3D motion videos."""
import argparse
import csv
import math
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np


def pick_peak_windows(motion_csv: Path, top_peaks: int, window_sec: float, duration: float) -> list[tuple[float, float]]:
    rows: list[tuple[float, float]] = []
    with motion_csv.open("r", encoding="utf8", newline="") as stream:
        for r in csv.DictReader(stream):
            rows.append((float(r["seconds"]), float(r["mean_gray_delta"])))
    if not rows:
        return [(0.0, duration)]
    rows.sort(key=lambda item: item[1], reverse=True)
    half = window_sec / 2.0
    chosen: list[tuple[float, float]] = []
    for sec, _ in rows:
        start = max(0.0, sec - half)
        end = min(duration, sec + half)
        if any(not (end < a or start > b) for a, b in chosen):
            continue
        chosen.append((start, end))
        if len(chosen) >= top_peaks:
            break
    chosen.sort(key=lambda item: item[0])
    return chosen


def save_contact_sheet(
    video: Path,
    start: float,
    end: float,
    count: int,
    cols: int,
    tile_width: int,
    out_path: Path,
) -> dict:
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if not cap.isOpened() or fps <= 0 or total < 1:
        raise ValueError(f"Cannot decode {video}")

    duration = total / fps
    start = max(0.0, min(start, duration))
    end = max(start, min(end, duration))
    if count < 1:
        raise ValueError("--count must be >= 1")

    times = [start] if count == 1 or end == start else [
        start + (end - start) * i / (count - 1) for i in range(count)
    ]

    tiles: list[np.ndarray] = []
    for t in times:
        frame_idx = min(total - 1, max(0, round(t * fps)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if not ok:
            continue
        h, w = frame.shape[:2]
        tile_h = max(1, round(h * (tile_width / w)))
        tile = cv2.resize(frame, (tile_width, tile_h), interpolation=cv2.INTER_AREA)
        label = f"f{frame_idx}  {t:.3f}s"
        cv2.rectangle(tile, (0, 0), (min(tile_width, 190), 28), (16, 16, 16), -1)
        cv2.putText(tile, label, (8, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
    cap.release()

    if not tiles:
        raise RuntimeError(f"No frames extracted from {video} in [{start:.3f}, {end:.3f}]")

    th, tw = tiles[0].shape[:2]
    cols = max(1, min(cols, len(tiles)))
    rows = math.ceil(len(tiles) / cols)
    canvas = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
    for idx, tile in enumerate(tiles):
        r, c = divmod(idx, cols)
        canvas[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = tile

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), canvas)
    return {"output": str(out_path.resolve()), "frames": len(tiles), "start": round(start, 4), "end": round(end, 4)}


def export_slowmo(video: Path, start: float, end: float, factor: float, out_path: Path) -> None:
    duration = max(0.05, end - start)
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-ss", f"{start:.4f}", "-t", f"{duration:.4f}",
        "-i", str(video),
        "-vf", f"setpts={factor:.4f}*PTS",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", str(out_path),
    ]
    sp.run(cmd, check=True)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video", type=Path, required=True, help="Source MP4/MOV/AVI video")
    p.add_argument("--out-dir", type=Path, default=Path("captures/sheets"), help="Output directory")
    p.add_argument("--start", type=float, help="Manual window start (seconds)")
    p.add_argument("--end", type=float, help="Manual window end (seconds)")
    p.add_argument("--from-motion-csv", type=Path, help="Auto-select peak windows from analyze_take.py motion.csv")
    p.add_argument("--top-peaks", type=int, default=3, help="Number of non-overlapping peak windows")
    p.add_argument("--window-sec", type=float, default=1.2, help="Window duration around each peak (seconds)")
    p.add_argument("--count", type=int, default=12, help="Frames per contact sheet")
    p.add_argument("--cols", type=int, default=4, help="Grid columns")
    p.add_argument("--tile-width", type=int, default=360, help="Tile width in pixels")
    p.add_argument("--slowmo", type=float, default=0.0, help="If >1, also export slow-mo MP4 (e.g. 4 for 0.25x)")
    args = p.parse_args()

    cap = cv2.VideoCapture(str(args.video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    if fps <= 0 or total < 1:
        raise SystemExit(f"Cannot read video metadata: {args.video}")
    duration = total / fps

    if args.from_motion_csv:
        windows = pick_peak_windows(args.from_motion_csv, args.top_peaks, args.window_sec, duration)
    else:
        s = 0.0 if args.start is None else args.start
        e = duration if args.end is None else args.end
        windows = [(s, e)]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for idx, (s, e) in enumerate(windows, 1):
        png = args.out_dir / f"sheet_{idx:02d}_{s:.2f}-{e:.2f}s.png"
        info = save_contact_sheet(args.video, s, e, args.count, args.cols, args.tile_width, png)
        print(info)
        if args.slowmo and args.slowmo > 1.0:
            mp4 = args.out_dir / f"slowmo_{idx:02d}_{s:.2f}-{e:.2f}s.mp4"
            export_slowmo(args.video, s, e, args.slowmo, mp4)
            print({"slowmo": str(mp4.resolve()), "factor": args.slowmo})


if __name__ == "__main__":
    main()
