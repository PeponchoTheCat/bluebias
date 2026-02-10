"""Base interfaces for BlueBias effects."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict

import numpy as np


class EffectBase(ABC):
    """Simple block-based effect contract."""

    def __init__(self, sample_rate: float) -> None:
        self.sample_rate = float(sample_rate)

    @abstractmethod
    def process_block(self, block: np.ndarray) -> np.ndarray:
        """Process a mono block and return the transformed audio."""

    def set_parameters(self, **params: Dict[str, Any]) -> None:
        """Optional hook for runtime parameter updates."""
        raise NotImplementedError("Effect does not support parameter updates")
