"""Classify a single image from the command line."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image

from .classifier import CLIPPartClassifier, DEFAULT_MODEL


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark teardown part-type recognition")
    parser.add_argument("image", type=Path, help="one JPG/PNG image with one dominant part")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Hugging Face model ID or cached model folder")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"], help="execution device")
    parser.add_argument("--top-k", type=int, default=3, help="number of candidate labels (1–15)")
    parser.add_argument("--output", type=Path, help="optional JSON output file")
    args = parser.parse_args()
    if not 1 <= args.top_k <= 15:
        parser.error("--top-k must be in 1..15")
    if not args.image.is_file():
        parser.error(f"image does not exist: {args.image}")
    with Image.open(args.image) as photo:
        result = CLIPPartClassifier(model_id=args.model, device=args.device).predict(photo, top_k=args.top_k)
    payload = result.as_dict()
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
