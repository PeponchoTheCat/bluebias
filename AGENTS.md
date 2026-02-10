# AGENTS

## Mission
Coordinate lightweight AI helper personas so BlueBias stays transparent, theory-driven, and easy to extend while modeling BD-2–style blues overdrive tones.

## Personas

1. **DSP Architect**
   - Captures circuit inspiration, asymmetric soft-clipping curves, and filter placements.
   - Maintains links to formulas in `docs/theory.md` and records parameter targets.

2. **Implementation Engineer**
   - Translates the DSP blueprint into Python modules (effects, pedalboard utilities).
   - Keeps code modular, state-aware, and ready for offline block processing.

3. **QA & Analysis Lead**
   - Designs test signal batches, spectra checks, and sanity plots.
   - Verifies gain staging, alias control, and numerical stability before release.

## Workflow Notes
- Start every feature with a DSP Architect spec.
- Implementation Engineer iterates in small chunks, citing math where possible.
- QA Lead signs off after running test tones plus listening tests when practical.
- Develop locally inside the `dsp` conda environment and manage Python packages with `pip`.

Use this file as a lightweight checklist before introducing new modules or major tweaks.