"""BD-2 style overdrive effect derived from docs/bd2_spec.md."""

from __future__ import annotations

from typing import Dict

import numpy as np
from scipy.signal import resample_poly

from .base import EffectBase


class BD2Overdrive(EffectBase):
    """Block-based BD-2 emulation with asymmetric soft clipping."""

    _DEFAULTS: Dict[str, float] = {
        "drive_db": 20.0,
        "tone": 0.0,
        "level_db": 0.0,
        "bias_mix": 0.2,
        "g_base": 5.0,
        "hpf_fc": 40.0,
        "lpf_fc": 7000.0,
        "oversample": 1,
    }

    def __init__(self, sample_rate: float = 44100.0, block_size: int = 256, **params: float) -> None:
        super().__init__(sample_rate)
        self.block_size = int(block_size)
        self._drive_smoothing = 0.995
        self._env_tau = 4.5e-4  # seconds, matches ~0.95 smoothing at 44.1 kHz
        self._env_beta = 0.95
        self._bias_center = 0.18
        self._bias_gain = 2.2
        self._pre_tilt_strength = 0.18
        self._tone_strength = 0.75
        self._level_lin = 1.0
        self._oversample_factor = 1
        self._drive_target = 10 ** (self._DEFAULTS["drive_db"] / 20)
        self._drive_state = self._drive_target
        self._env_state = 0.0
        self._hpf_state = {"x_prev": 0.0, "y_prev": 0.0}
        self._lpf_state = 0.0
        self._pre_tilt_state = 0.0
        self._tone_lp_state = 0.0
        self._params = dict(self._DEFAULTS)
        self._alphas = {
            "hpf": self._alpha_from_fc(self._params["hpf_fc"]),
            "lpf": self._alpha_from_fc(self._params["lpf_fc"]),
            "tilt": self._alpha_from_fc(1000.0),
        }
        self._update_env_beta()
        self.set_parameters(**params)

    def _alpha_from_fc(self, fc: float) -> float:
        fc = max(1.0, float(fc))
        return float(np.exp(-2.0 * np.pi * fc / self.sample_rate))

    def set_parameters(self, **params: float) -> None:
        for key, value in params.items():
            if key not in self._params:
                raise KeyError(f"Unknown parameter '{key}'")
            self._params[key] = float(value)
        oversample = int(self._params["oversample"])
        if oversample not in (1, 2, 4):
            raise ValueError("oversample must be one of {1, 2, 4}")
        self._oversample_factor = oversample
        self._drive_target = 10 ** (self._params["drive_db"] / 20)
        self._level_lin = 10 ** (self._params["level_db"] / 20)
        self._g_base = max(0.5, self._params["g_base"])
        self._bias_mix = np.clip(self._params["bias_mix"], 0.0, 0.5)
        self._alphas["hpf"] = self._alpha_from_fc(self._params["hpf_fc"])
        self._alphas["lpf"] = self._alpha_from_fc(self._params["lpf_fc"])
        self._update_env_beta()

    def process_block(self, block: np.ndarray) -> np.ndarray:
        audio = np.asarray(block, dtype=np.float32)
        if audio.ndim != 1:
            raise ValueError("BD2Overdrive expects mono blocks")
        hp = self._process_hpf(audio)
        pre_emph = self._apply_tilt(hp, self._pre_tilt_strength, state_key="_pre_tilt_state")
        driven = self._apply_drive(pre_emph)
        shaped = self._process_nonlinear(driven)
        lpf = self._process_lpf(shaped)
        toned = self._apply_tone_control(lpf)
        return toned * self._level_lin

    def _process_nonlinear(self, block: np.ndarray) -> np.ndarray:
        factor = self._oversample_factor
        if factor == 1:
            return self._waveshape(block)
        upsampled = resample_poly(block, factor, 1, padtype="line")
        shaped = self._waveshape(upsampled)
        downsampled = resample_poly(shaped, 1, factor, padtype="line")
        if downsampled.size > block.size:
            downsampled = downsampled[: block.size]
        elif downsampled.size < block.size:
            downsampled = np.pad(downsampled, (0, block.size - downsampled.size))
        return downsampled.astype(block.dtype, copy=False)

    def _process_hpf(self, block: np.ndarray) -> np.ndarray:
        alpha = self._alphas["hpf"]
        x_prev = self._hpf_state["x_prev"]
        y_prev = self._hpf_state["y_prev"]
        out = np.empty_like(block)
        for i, sample in enumerate(block):
            y_val = sample - x_prev + alpha * y_prev
            out[i] = y_val
            x_prev = sample
            y_prev = y_val
        self._hpf_state["x_prev"] = x_prev
        self._hpf_state["y_prev"] = y_prev
        return out

    def _process_lpf(self, block: np.ndarray) -> np.ndarray:
        alpha = self._alphas["lpf"]
        y_prev = self._lpf_state
        out = np.empty_like(block)
        for i, sample in enumerate(block):
            y_prev = (1.0 - alpha) * sample + alpha * y_prev
            out[i] = y_prev
        self._lpf_state = y_prev
        return out

    def _apply_tilt(self, block: np.ndarray, amount: float, state_key: str) -> np.ndarray:
        alpha = self._alphas["tilt"]
        prev = getattr(self, state_key, 0.0)
        lp = np.empty_like(block)
        for i, sample in enumerate(block):
            prev = (1.0 - alpha) * sample + alpha * prev
            lp[i] = prev
        setattr(self, state_key, prev)
        hp = block - lp
        return (1.0 - amount) * lp + (1.0 + amount) * hp

    def _apply_drive(self, block: np.ndarray) -> np.ndarray:
        drive = self._drive_state
        target = self._drive_target
        alpha = self._drive_smoothing
        gains = np.empty_like(block)
        for i in range(block.size):
            drive = alpha * drive + (1.0 - alpha) * target
            gains[i] = drive
        self._drive_state = drive
        return block * gains

    def _waveshape(self, block: np.ndarray) -> np.ndarray:
        env = np.empty_like(block)
        env_prev = self._env_state
        beta = self._env_beta
        for i, sample in enumerate(block):
            env_prev = (1.0 - beta) * abs(sample) + beta * env_prev
            env[i] = env_prev
        self._env_state = env_prev
        bias = self._bias_gain * (env - self._bias_center)
        bias = np.clip(bias, -1.0, 1.0) * self._bias_mix
        g_pos = self._g_base * (1.0 + bias)
        g_neg = self._g_base * (1.0 - bias)
        out = np.empty_like(block)
        pos_mask = block >= 0.0
        out[pos_mask] = np.tanh(g_pos[pos_mask] * block[pos_mask])
        out[~pos_mask] = np.tanh(g_neg[~pos_mask] * block[~pos_mask])
        return out

    def _apply_tone_control(self, block: np.ndarray) -> np.ndarray:
        tilt_amount = self._tone_strength * np.clip(self._params["tone"], -1.0, 1.0)
        return self._apply_tilt(block, tilt_amount, state_key="_tone_lp_state")

    def _update_env_beta(self) -> None:
        eff_rate = max(self.sample_rate * self._oversample_factor, 1.0)
        tau = max(self._env_tau, 1e-6)
        self._env_beta = float(np.exp(-1.0 / (eff_rate * tau)))
