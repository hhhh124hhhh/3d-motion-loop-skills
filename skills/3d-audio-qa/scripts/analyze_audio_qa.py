"""Engine-agnostic offline audio QA analyzer using ffmpeg + numpy."""
import argparse
import json
import subprocess as sp
from pathlib import Path

import numpy as np


def decode_mono_float(path: Path, sample_rate: int = 48000) -> np.ndarray:
    pcm = sp.check_output(
        [
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
            "-vn", "-ac", "1", "-ar", str(sample_rate), "-f", "f32le", "-",
        ]
    )
    samples = np.frombuffer(pcm, dtype="<f4")
    if samples.size == 0:
        raise ValueError(f"No audio samples decoded from {path}")
    return samples


def analyze(path: Path, sample_rate: int = 48000) -> dict:
    x = decode_mono_float(path, sample_rate)
    duration = len(x) / sample_rate
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x ** 2)))
    peak_dbfs = round(20.0 * np.log10(max(peak, 1e-9)), 2)
    rms_dbfs = round(20.0 * np.log10(max(rms, 1e-9)), 2)
    clipped = int(np.sum(np.abs(x) >= 0.999))
    dc_offset = round(float(np.mean(x)), 6)

    # Silence ratio over 20 ms windows below -50 dBFS
    win = max(1, int(sample_rate * 0.02))
    n_win = len(x) // win
    if n_win > 0:
        frames = x[: n_win * win].reshape(n_win, win)
        win_rms = np.sqrt(np.mean(frames ** 2, axis=1))
        silence_ratio = round(float(np.mean(win_rms < 10 ** (-50 / 20))), 4)
    else:
        silence_ratio = 0.0

    # High-frequency energy share (>4 kHz) as a harshness proxy
    spec = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), d=1.0 / sample_rate)
    total_energy = float(np.sum(spec))
    hf_energy = float(np.sum(spec[freqs >= 4000.0]))
    hf_ratio = round(hf_energy / total_energy, 4) if total_energy > 0 else 0.0

    warnings: list[str] = []
    if clipped > 0:
        warnings.append(f"clipping detected: {clipped} samples >= 0.999")
    if peak_dbfs > -0.5:
        warnings.append(f"very high peak: {peak_dbfs} dBFS (risk of distortion)")
    if abs(dc_offset) > 0.005:
        warnings.append(f"elevated DC offset: {dc_offset}")
    if silence_ratio > 0.95:
        warnings.append(f"mostly silent ({silence_ratio * 100:.1f}%)")
    if hf_ratio > 0.45:
        warnings.append(f"high >4kHz energy share ({hf_ratio * 100:.1f}%): check for harshness")

    return {
        "file": str(path.resolve()),
        "sample_rate": sample_rate,
        "duration_sec": round(duration, 4),
        "peak_dbfs": peak_dbfs,
        "rms_dbfs": rms_dbfs,
        "clipped_samples": clipped,
        "dc_offset": dc_offset,
        "silence_ratio": silence_ratio,
        "hf_ratio_above_4khz": hf_ratio,
        "warnings": warnings,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True, help="Audio or video file (.wav/.ogg/.mp3/.mp4)")
    p.add_argument("--sample-rate", type=int, default=48000, help="Decode sample rate (Hz)")
    p.add_argument("--json-out", type=Path, help="Optional path to write JSON report")
    args = p.parse_args()

    report = analyze(args.input, args.sample_rate)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    print(text)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text, encoding="utf8")


if __name__ == "__main__":
    main()
