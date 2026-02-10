"""Simple block-based pedalboard wrapper for chaining effects."""

from __future__ import annotations

from typing import Iterable, List, Sequence

import numpy as np

from effects.base import EffectBase


class Pedalboard:
    """Applies a list of effects to a mono buffer using fixed block sizes."""

    def __init__(self, effects: Sequence[EffectBase] | None = None, block_size: int = 512) -> None:
        self.block_size = int(block_size)
        self.effects: List[EffectBase] = list(effects or [])

    def add_effect(self, effect: EffectBase) -> None:
        self.effects.append(effect)

    def extend(self, effects: Iterable[EffectBase]) -> None:
        for effect in effects:
            self.add_effect(effect)

    def process(self, audio: np.ndarray) -> np.ndarray:
        if not self.effects:
            return np.asarray(audio, dtype=np.float32)
        block_size = self.block_size
        buffer = np.asarray(audio, dtype=np.float32)
        output = np.zeros_like(buffer)
        for start in range(0, buffer.size, block_size):
            end = min(start + block_size, buffer.size)
            chunk = buffer[start:end]
            processed = chunk
            for effect in self.effects:
                processed = effect.process_block(processed)
            output[start:end] = processed
        return output
