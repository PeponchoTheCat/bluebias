# BD-2 DSP Architect Spec

## 1. Goal & References
- Model the Boss BD-2 Blues Driver character: touch-sensitive breakup, asymmetric clipping, glassy top end.
- Tie every block back to formulas in docs/theory.md (sections 2, 3, 4, 5, 8).
- Output should be suitable for offline block processing (256–2048 sample chunks) at 44.1–96 kHz.

## 2. Signal Flow Blueprint
1. **Input HPF** `H_hp(z)` (one-pole, fc ≈ 40 Hz) → prevents DC build-up before nonlinearity.
2. **Pre-emphasis Tilt** `T_pre(z)` (first-order shelving, +2 dB/decade) → mimics BD-2 bright front-end.
3. **Drive Gain** `G = 10^(drive_db/20)` with automation-ready smoothing constant `α ≈ 0.995` for block transitions.
4. **Dynamic Bias Detector**
   - Envelope follower `e[n] = (1 - β)|x[n]| + β e[n-1]` (β ≈ 0.95) to track pick intensity.
   - Bias term `b[n] = k_bias (e[n] - e0)` injecting pseudo single-ended compression.
5. **Asymmetric Soft Clipper**
   - Positive slope `g_p = g_base (1 + bias_mix b[n])`
   - Negative slope `g_n = g_base (1 - bias_mix b[n])`
   - Transfer `f(x) = tanh(g_p x)` for `x ≥ 0`, `tanh(g_n x)` otherwise.
6. **Post LPF** `H_lp(z)` (one-pole, fc ≈ 7 kHz) for harshness control plus an oversampling hook (1×/2×/4×) so the nonlinear core can run at a higher rate before returning to the nominal sample rate.
7. **Tone Tilt** `T_post(z)` knob (-6 to +6 dB at 1 kHz pivot) implemented as complementary shelving filters.
8. **Level Control** `L = 10^(level_db/20)`.

Full chain matches Eq. (8.1) in docs/theory.md with explicit bias term.

## 3. Parameters & Ranges
| Name | Range | Description |
| --- | --- | --- |
| `drive_db` | 0 → +40 dB | Input gain into waveshaper |
| `tone` | -1 → +1 | Negative darkens, positive brightens via shelving pair |
| `level_db` | -12 → +12 dB | Output trim |
| `bias_mix` | 0 → 0.5 | Blend between static asymmetry and dynamic bias |
| `g_base` | 3 → 8 | Base slope for tanh; higher = harder clip |
| `hpf_fc` | 20 → 80 Hz | HPF tuning |
| `lpf_fc` | 5 → 10 kHz | Post filter |
| `oversample` | {1, 2, 4} | Oversampling factor applied only to the nonlinear block |

## 4. Implementation Notes
- Use block-based stateful class storing last HPF/LFP states and envelope value.
- All parameter updates should call a `set_parameters(**kwargs)` method that recomputes coefficients with bilinear transform.
- Provide helper `_one_pole(alpha)` returning `(a0, b1)` coefficients from desired cutoff `fc` and sample rate.
- Keep NumPy vectorization for block ops; avoid per-sample Python loops except envelope/clip (can stay vectorized via numpy.where).
- Wrap the nonlinear core inside `_process_nonlinear(block)` and use `scipy.signal.resample_poly` for up/down sampling with proper low-pass filtering.

## 5. QA Hooks
- Unit: feed 1 kHz sine at multiple drive settings, verify harmonic ratios (even/odd mix grows with bias).
- Check DC offset after processing (should remain < -60 dBFS with HPF engaged).
- Plot transfer curve for static bias and dynamic input envelope to confirm asymmetry range.
- For alias check, run 5 kHz sine at 44.1 kHz, inspect spectrum with/without optional oversampling.

This spec satisfies the "DSP Architect" step so Implementation Engineer can proceed with module work inside the `dsp` conda env using pip-managed deps.