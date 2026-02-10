"""Tests for the simple Pedalboard chain."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from effects.base import EffectBase
from pedalboard import Pedalboard


class GainEffect(EffectBase):
    def __init__(self, gain: float) -> None:
        super().__init__(sample_rate=48000.0)
        self.gain = gain

    def process_block(self, block: np.ndarray) -> np.ndarray:
        return np.asarray(block, dtype=np.float32) * self.gain


class BiasEffect(EffectBase):
    def __init__(self, offset: float) -> None:
        super().__init__(sample_rate=48000.0)
        self.offset = offset

    def process_block(self, block: np.ndarray) -> np.ndarray:
        return np.asarray(block, dtype=np.float32) + self.offset


def test_chain_applies_effects_in_order() -> None:
    board = Pedalboard([GainEffect(2.0), BiasEffect(0.1)], block_size=128)
    signal = np.ones(256, dtype=np.float32) * 0.25
    out = board.process(signal)
    np.testing.assert_allclose(out, 0.25 * 2.0 + 0.1)


def test_empty_board_returns_input() -> None:
    signal = np.linspace(-1.0, 1.0, 100, dtype=np.float32)
    board = Pedalboard(block_size=64)
    out = board.process(signal)
    np.testing.assert_array_equal(out, signal)
