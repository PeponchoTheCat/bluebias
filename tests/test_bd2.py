"""Pytest-based sanity checks for the BD2Overdrive module."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from effects.bd2 import BD2Overdrive


@pytest.fixture(name="rng")
def _rng() -> np.random.Generator:
    return np.random.default_rng(0)


def test_silence_stays_quiet() -> None:
    effect = BD2Overdrive(sample_rate=48000.0)
    block = np.zeros(256, dtype=np.float32)
    out = effect.process_block(block)
    assert np.allclose(out, 0.0, atol=1e-6)


def test_asymmetry_generates_offset() -> None:
    effect = BD2Overdrive(sample_rate=48000.0, bias_mix=0.3)
    pos_block = np.full(256, 0.2, dtype=np.float32)
    neg_block = -pos_block
    out_pos = effect.process_block(pos_block)
    out_neg = effect.process_block(neg_block)
    assert np.mean(out_pos) > -np.mean(out_neg)


def test_stateful_processing(rng: np.random.Generator) -> None:
    effect = BD2Overdrive(sample_rate=44100.0)
    blk1 = rng.standard_normal(512).astype(np.float32) * 0.1
    blk2 = rng.standard_normal(512).astype(np.float32) * 0.1
    out1 = effect.process_block(blk1)
    out2 = effect.process_block(blk2)
    assert not np.isnan(out1).any()
    assert not np.isnan(out2).any()


def test_oversample_preserves_shape() -> None:
    effect = BD2Overdrive(sample_rate=44100.0, oversample=2)
    rng = np.random.default_rng(3)
    block = rng.standard_normal(256).astype(np.float32) * 0.05
    out = effect.process_block(block)
    assert out.shape == block.shape
    assert not np.isnan(out).any()


def test_invalid_oversample_rejected() -> None:
    with pytest.raises(ValueError):
        BD2Overdrive(oversample=3)
