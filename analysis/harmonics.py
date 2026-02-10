"""Generate quick harmonic/spectrum plots for the BD-2 overdrive."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np

from effects.bd2 import BD2Overdrive


def _process_blocks(effect: BD2Overdrive, signal: np.ndarray, block_size: int) -> np.ndarray:
    """Run a mono signal through the effect using block-based processing."""
    output = np.zeros_like(signal)
    for start in range(0, signal.size, block_size):
        end = start + block_size
        chunk = signal[start:end]
        if chunk.size == 0:
            break
        output[start:end] = effect.process_block(chunk)
    return output


def _compute_fft(signal: np.ndarray, sample_rate: float) -> tuple[np.ndarray, np.ndarray]:
    window = np.hanning(signal.size)
    windowed = signal * window
    spectrum = np.fft.rfft(windowed)
    mag = np.abs(spectrum) / window.sum()
    freqs = np.fft.rfftfreq(signal.size, d=1.0 / sample_rate)
    return freqs, mag


def _plot_results(
    t: np.ndarray,
    dry: np.ndarray,
    wet: np.ndarray,
    freqs: np.ndarray,
    mag: np.ndarray,
    sample_rate: float,
    output_dir: Path,
) -> Path:
    out_path = output_dir / "bd2_harmonics.png"
    fig, axes = plt.subplots(2, 1, figsize=(10, 8))
    max_window = min(5e-3, t[-1]) if t.size else 0.0
    mask = t <= max_window
    axes[0].plot(t[mask] * 1e3, dry[mask], label="Input", alpha=0.7)
    axes[0].plot(t[mask] * 1e3, wet[mask], label="Processed", alpha=0.7)
    axes[0].set_title("Waveform (first 5 ms)")
    axes[0].set_xlim(0, 5)
    axes[0].set_xlabel("Time (ms)")
    axes[0].set_ylabel("Amplitude")
    axes[0].legend()

    axes[1].plot(freqs / 1000.0, 20 * np.log10(np.maximum(mag, 1e-9)))
    axes[1].set_title("Magnitude Spectrum")
    axes[1].set_xlabel("Frequency (kHz)")
    axes[1].set_ylabel("Magnitude (dBFS)")
    axes[1].grid(alpha=0.3)
    axes[1].set_xlim(0, sample_rate / 2000.0)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-rate", type=float, default=44100.0)
    parser.add_argument("--duration", type=float, default=0.5, help="Seconds of test audio")
    parser.add_argument("--freq", type=float, default=440.0, help="Input sine frequency in Hz")
    parser.add_argument("--drive-db", type=float, default=20.0)
    parser.add_argument("--tone", type=float, default=0.0)
    parser.add_argument("--level-db", type=float, default=0.0)
    parser.add_argument("--bias-mix", type=float, default=0.2)
    parser.add_argument("--g-base", type=float, default=5.0)
    parser.add_argument("--oversample", type=int, default=2, choices=(1, 2, 4))
    parser.add_argument("--block-size", type=int, default=256)
    parser.add_argument("--output-dir", type=Path, default=Path("analysis/output"))
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> Path:
    args = parse_args(argv)
    sr = args.sample_rate
    n_samples = int(sr * args.duration)
    t = np.arange(n_samples) / sr
    dry = 0.2 * np.sin(2 * np.pi * args.freq * t)

    effect = BD2Overdrive(
        sample_rate=sr,
        block_size=args.block_size,
        drive_db=args.drive_db,
        tone=args.tone,
        level_db=args.level_db,
        bias_mix=args.bias_mix,
        g_base=args.g_base,
        oversample=args.oversample,
    )
    wet = _process_blocks(effect, dry.astype(np.float32), args.block_size)

    freqs, mag = _compute_fft(wet, sr)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    out_path = _plot_results(t, dry, wet, freqs, mag, sr, args.output_dir)
    return out_path


if __name__ == "__main__":  # pragma: no cover
    path = main()
    print(f"Saved harmonic plot to {path}")
