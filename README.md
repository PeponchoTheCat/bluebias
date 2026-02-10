# BlueBias 🎸  

## **A Python-based guitar overdrive & effects modeling lab**

BlueBias is a **DSP-first experimental project** focused on modeling classic guitar overdrive pedals  
— starting with a **Boss BD-2 Blues Driver–inspired circuit** — using **Python**.

The goal is not to build a DAW-ready plugin, but to **bridge DSP theory and real code**, providing
clear, inspectable implementations of nonlinear audio effects.

---

## ✨ Features

- 🎛️ Grey-box modeling of analog guitar pedals  
- 🔊 Focus on **nonlinear DSP** (clipping, waveshaping, dynamics)
- 🧠 Clear mapping between **DSP formulas and code**
- 🧩 Modular, pedalboard-style architecture
- 📁 Offline processing (WAV → WAV) for fast iteration
- 🧪 Designed as a **research & prototyping lab**
- 📊 Built-in harmonic analysis plots for rapid voicing checks

Current focus:

- BD-2–style blues overdrive (asymmetric soft clipping, dynamic response)

---

## 🔍 Why Python?

Python is used intentionally for:

- rapid DSP prototyping
- parameter exploration and tuning
- offline A/B testing
- clarity over raw performance

Real-time constraints and plugin formats are **explicitly out of scope** for now  
(but the architecture is designed to migrate cleanly to Rust or C++ later).

---

## 🧠 DSP Concepts Covered

- Block-based audio processing
- Gain staging and headroom management
- Asymmetric nonlinearities
- Harmonic generation (even vs odd)
- Pre/post filtering (HPF / LPF)
- Tone shaping (tilt-style controls)
- State-based effects (filters, delay lines)

---

## 📂 Project Structure

bluebias/
├── AGENTS.md
├── README.md
├── requirements.txt
├── docs/
│   ├── theory.md # DSP background
│   └── bd2_spec.md # BD-2 architect spec
├── effects/
│   ├── __init__.py
│   ├── base.py # Effect base class
│   └── bd2.py # BD-2 style overdrive
├── analysis/
│   └── harmonics.py # Harmonic/spectrum plots
└── tests/
	└── test_bd2.py # Pytest suite


## 🚀 Quick Start

### Requirements


```bash
pip install -r requirements.txt

# Run the regression suite
pytest

# Generate BD-2 harmonic plots
python -m analysis.harmonics --drive-db 25 --tone 0.2 --oversample 4

---

## 📈 Analysis Utilities

- `analysis/harmonics.py` plots input/output waveforms plus the processed spectrum for the BD-2 model.
- Perfect for verifying even vs. odd harmonic balance, tone knob response, and alias suppression when tweaking parameters from `docs/bd2_spec.md`.
- Outputs land in `analysis/output/` by default; pass `--output-dir` to organize experiment batches.
