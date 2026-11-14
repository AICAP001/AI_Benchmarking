"""Local evaluation of permission-cleared, human-labeled part images."""
from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from .classifier import CLIPPartClassifier, DEFAULT_MODEL
from .taxonomy import CATEGORY_BY_KEY


@dataclass(frozen=True)
class EvaluationItem:
    image: Path
    label_key: str


def load_manifest(path: Path) -> list[EvaluationItem]:
    """Read a UTF-8 CSV with image,label_key columns and validate every row."""
    if not path.is_file():
        raise ValueError(f"manifest does not exist: {path}")
    items: list[EvaluationItem] = []
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or not {"image", "label_key"} <= set(reader.fieldnames):
            raise ValueError("manifest must contain image and label_key columns")
        for line, row in enumerate(reader, start=2):
            image_text = (row.get("image") or "").strip()
            label_key = (row.get("label_key") or "").strip()
            if label_key not in CATEGORY_BY_KEY:
                raise ValueError(f"line {line}: unknown label_key: {label_key}")
            image = Path(image_text).expanduser()
            if not image.is_absolute():
                image = path.parent / image
            image = image.resolve()
            if not image.is_file():
                raise ValueError(f"line {line}: image does not exist: {image}")
            items.append(EvaluationItem(image=image, label_key=label_key))
    if not items:
        raise ValueError("manifest contains no data rows")
    return items


def evaluate(items: list[EvaluationItem], classifier: CLIPPartClassifier) -> list[dict]:
    results = []
    for item in items:
        with Image.open(item.image) as photo:
            prediction = classifier.predict(photo, top_k=3)
        results.append({
            "image": str(item.image),
            "label_key": item.label_key,
            "predicted_key": prediction.key,
            "top3_keys": [candidate["key"] for candidate in prediction.candidates],
            "review_required": prediction.review_required,
        })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate local teardown images from a labeled CSV manifest"
    )
    parser.add_argument("manifest", type=Path, help="UTF-8 CSV with image,label_key columns")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="model ID or cached model folder")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--output", type=Path, help="optional local JSON result file")
    args = parser.parse_args()
    try:
        items = load_manifest(args.manifest)
    except ValueError as exc:
        parser.error(str(exc))
    classifier = CLIPPartClassifier(model_id=args.model, device=args.device)
    text = json.dumps(evaluate(items, classifier), ensure_ascii=False, indent=2)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
