"""Utility helpers for loading and saving mono WAV files."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
from scipy.io import wavfile

FloatArray = np.ndarray


def load_wav_mono(path: str | Path) -> Tuple[int, FloatArray]:
    """Load a WAV file, fold-down to mono, and return normalized float32 audio."""
    sr, data = wavfile.read(Path(path))
    audio = _to_float32(data)
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)
    return int(sr), np.asarray(audio, dtype=np.float32)


def save_wav_mono(path: str | Path, sample_rate: int, audio: FloatArray) -> None:
    """Save a mono float32 signal to disk, clipping to [-1, 1] for safety."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(np.asarray(audio, dtype=np.float32), -1.0, 1.0)
    wavfile.write(path, int(sample_rate), clipped)


def _to_float32(data: np.ndarray) -> FloatArray:
    if data.dtype.kind in {"i", "u"}:
        info = np.iinfo(data.dtype)
        scale = max(abs(info.min), info.max)
        return data.astype(np.float32) / float(scale)
    if data.dtype.kind == "f":
        return data.astype(np.float32)
    raise TypeError(f"Unsupported WAV dtype: {data.dtype}")
