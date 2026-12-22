"""Analyze any 3D motion recording (engine-agnostic) with Godot & Blender capture adapters."""
import argparse
import csv
import json
import re
import subprocess as sp
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np


def record_godot(args, out: Path) -> Path:
    command = [
        args.godot,
        "--path", str(args.project.resolve()),
        "--resolution", args.size,
        "--fixed-fps", str(args.fps),
        "--quit-after", str(args.frames),
        "--write-movie", str(out / "raw.avi"),
        args.scene,
        "--",
        *args.game_arg,
    ]
    (out / "command.json").write_text(json.dumps(command, ensure_ascii=False, indent=2), encoding="utf8")
    log = out / "godot.log"
    with log.open("wb") as stream:
        sp.run(command, stdout=stream, stderr=sp.STDOUT, timeout=args.timeout, check=True)
    data = log.read_text(encoding="utf8", errors="replace")
    if re.search(r"\bERROR:|Assertion failed", data, re.I) or (args.marker and args.marker not in data):
        raise SystemExit(f"Godot errors or missing completion marker. Inspect {log}")
    movie = out / "take.mp4"
    sp.run(
        [
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(out / "raw.avi"),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p", "-c:a", "aac", str(movie),
        ],
        check=True,
        timeout=args.timeout,
    )
    return movie


def record_blender(args, out: Path) -> Path:
    if not args.blend:
        raise SystemExit("--engine blender requires --blend <path/to/file.blend>")
    w, h = args.size.lower().split("x", 1)
    frame_pattern = out / "blender_frames" / "frame_#####"
    frame_pattern.parent.mkdir(parents=True, exist_ok=True)
    expr = (
        f"import bpy; s=bpy.context.scene; "
        f"s.render.resolution_x={int(w)}; s.render.resolution_y={int(h)}; "
        f"s.render.fps={int(args.fps)}; "
        f"s.frame_start={int(args.frame_start)}; "
        f"s.frame_end={int(args.frame_start + max(1, args.frames) - 1)}; "
        f"s.render.image_settings.file_format='PNG'; "
        f"s.render.filepath=r'{frame_pattern}'"
    )
    command = [
        args.blender,
        "--background",
        str(args.blend.resolve()),
        "--python-expr", expr,
        "--render-anim",
    ]
    (out / "command.json").write_text(json.dumps(command, ensure_ascii=False, indent=2), encoding="utf8")
    log = out / "blender.log"
    with log.open("wb") as stream:
        sp.run(command, stdout=stream, stderr=sp.STDOUT, timeout=args.timeout, check=True)
    movie = out / "take.mp4"
    sp.run(
        [
            "ffmpeg", "-y", "-v", "error", "-nostdin",
            "-framerate", str(args.fps),
            "-start_number", str(args.frame_start),
            "-i", str(frame_pattern.parent / "frame_%05d.png"),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p", str(movie),
        ],
        check=True,
        timeout=args.timeout,
    )
    return movie


def inspect_video(path: Path, out: Path) -> dict:
    info = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)])
    )
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or fps <= 0:
        raise ValueError(f"Cannot decode {path}")

    frames, prev, motion = 0, None, []
    with (out / "motion.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "seconds", "mean_gray_delta"])
        while True:
            ok, im = cap.read()
            if not ok:
                break
            gray = cv2.cvtColor(
                cv2.resize(im, (320, 180), interpolation=cv2.INTER_AREA),
                cv2.COLOR_BGR2GRAY,
            )
            if prev is not None:
                delta = float(cv2.absdiff(gray, prev).mean())
                motion.append(delta)
                writer.writerow([frames, round(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0, 5), round(delta, 4)])
            frames += 1
            prev = gray
    cap.release()

    if frames < 2 or ("nb_frames" in v and int(v["nb_frames"]) != frames):
        raise ValueError(f"Incomplete video {path}: decoded {frames}")

    result = {
        "video": str(path.resolve()),
        "frames": frames,
        "pairs": len(motion),
        "fps": fps,
        "seconds": round(float(v.get("duration", frames / fps)), 4),
        "audio": audio,
        "width": v["width"],
        "height": v["height"],
        "median_delta": round(float(np.median(motion)), 4),
        "peak_delta": round(max(motion), 4),
        "peak_frame": int(np.argmax(motion)) + 1,
    }

    if audio:
        pcm = sp.check_output(
            [
                "ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-",
            ]
        )
        samples = np.frombuffer(pcm, dtype="<i2").astype(float)
        if not samples.size:
            raise ValueError("Empty audio stream")
        with (out / "audio.csv").open("w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["seconds", "rms_10ms"])
            for i in range(0, len(samples), 160):
                writer.writerow([round(i / 16000.0, 4), round(float(np.sqrt(np.mean(samples[i:i + 160] ** 2))), 3)])

    (out / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf8")
    print(json.dumps(result, ensure_ascii=False))
    return result


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    select = p.add_mutually_exclusive_group(required=True)
    select.add_argument("--video", type=Path, help="Analyze any existing video recording (engine-agnostic)")
    select.add_argument("--scene", help="Record a Godot scene (--engine godot)")
    select.add_argument("--blend", type=Path, help="Render a Blender animation (--engine blender)")

    p.add_argument("--engine", choices=["godot", "blender"], default="godot", help="Capture engine adapter")
    p.add_argument("--before", type=Path, help="Optional baseline video for before/after comparison")
    p.add_argument("--out", type=Path, default=Path("captures"), help="Output root directory")
    p.add_argument("--project", type=Path, default=Path.cwd(), help="Engine project root (for capture mode)")
    p.add_argument("--godot", default="godot", help="Godot executable path")
    p.add_argument("--blender", default="blender", help="Blender executable path")
    p.add_argument("--frame-start", type=int, default=1, help="Start frame for Blender capture")
    p.add_argument("--size", default="1280x720", help="Capture resolution WxH")
    p.add_argument("--fps", type=int, default=60, help="Fixed FPS for capture mode")
    p.add_argument("--frames", type=int, default=1020, help="Max frames to capture")
    p.add_argument("--timeout", type=int, default=240, help="Subprocess timeout in seconds")
    p.add_argument("--marker", help="Required stdout/log marker confirming scene completion")
    p.add_argument("--game-arg", action="append", default=[], help="Extra argument forwarded after --")
    args = p.parse_args()

    out = args.out.resolve() / datetime.now().strftime("motion-%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True)
    print(out, flush=True)

    if args.video:
        movie = args.video
    elif args.blend or args.engine == "blender":
        movie = record_blender(args, out)
    elif args.engine == "godot":
        movie = record_godot(args, out)
    else:
        raise SystemExit(f"Unsupported capture engine: {args.engine}")

    inspect_video(movie, out)
    if args.before:
        before_dir = out / "before"
        before_dir.mkdir()
        inspect_video(args.before, before_dir)


if __name__ == "__main__":
    main()
