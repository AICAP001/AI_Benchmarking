"""Minimal local JSONL record persistence, keeping confidential photos out of git."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from threading import Lock
from PIL import Image, ImageOps

from .taxonomy import CATEGORY_BY_KEY, UNKNOWN_KEY, UNKNOWN_LABEL_ZH

_WRITE_LOCK = Lock()


def image_sha256(image: Image.Image) -> str:
    rgb = ImageOps.exif_transpose(image).convert("RGB")
    digest = hashlib.sha256()
    digest.update(f"{rgb.width}x{rgb.height}:".encode())
    digest.update(rgb.tobytes())
    return digest.hexdigest()


def save_confirmation(
    record: dict,
    confirmed_key: str,
    notes: str = "",
    output: str | Path = "records/recognitions.jsonl",
) -> Path:
    if confirmed_key not in CATEGORY_BY_KEY and confirmed_key != UNKNOWN_KEY:
        raise ValueError(f"unknown category: {confirmed_key}")
    if not record or not record.get("image_sha256") or not record.get("recognition"):
        raise ValueError("run recognition before saving a record")
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "image_sha256": record["image_sha256"],
        "image_size_px": record.get("image_size_px"),
        "model_output": record["recognition"],
        "confirmed_key": confirmed_key,
        "confirmed_label": (UNKNOWN_LABEL_ZH if confirmed_key == UNKNOWN_KEY
                            else CATEGORY_BY_KEY[confirmed_key].label_zh),
        "notes": notes[:1000],
    }
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _WRITE_LOCK:
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return path
