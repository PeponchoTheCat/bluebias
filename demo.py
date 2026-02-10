"""CLI tool to run WAV files through the BD-2 pedalboard chain."""

from __future__ import annotations

import argparse
from pathlib import Path

from audio_io import load_wav_mono, save_wav_mono
from effects.bd2 import BD2Overdrive
from pedalboard import Pedalboard


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Path to the input WAV file")
    parser.add_argument("output", type=Path, help="Destination for the processed WAV")
    parser.add_argument("--block-size", type=int, default=512, help="Processing block size")
    parser.add_argument("--drive-db", type=float, default=20.0)
    parser.add_argument("--tone", type=float, default=0.0)
    parser.add_argument("--level-db", type=float, default=0.0)
    parser.add_argument("--bias-mix", type=float, default=0.2)
    parser.add_argument("--g-base", type=float, default=5.0)
    parser.add_argument("--oversample", type=int, default=2, choices=(1, 2, 4))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.input.exists():
        raise FileNotFoundError(f"Input file not found: {args.input}")

    sample_rate, audio = load_wav_mono(args.input)
    effect = BD2Overdrive(
        sample_rate=sample_rate,
        block_size=args.block_size,
        drive_db=args.drive_db,
        tone=args.tone,
        level_db=args.level_db,
        bias_mix=args.bias_mix,
        g_base=args.g_base,
        oversample=args.oversample,
    )
    board = Pedalboard([effect], block_size=args.block_size)
    processed = board.process(audio)
    save_wav_mono(args.output, sample_rate, processed)
    print(f"Processed file saved to {args.output}")


if __name__ == "__main__":  # pragma: no cover
    main()
