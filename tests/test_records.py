import json
from PIL import Image
import pytest

from ai_benchmarking.records import image_sha256, save_confirmation


def test_image_digest_stable_for_same_pixels():
    a = Image.new("RGB", (20, 30), "white")
    b = Image.new("RGB", (20, 30), "white")
    assert image_sha256(a) == image_sha256(b)
    assert image_sha256(a) != image_sha256(Image.new("RGB", (30, 20), "white"))


def test_confirmation_jsonl(tmp_path):
    base = {"image_sha256": "test123", "image_size_px": [20, 30], "recognition": {"key": "connector"}}
    dst = tmp_path / "records" / "recognitions.jsonl"
    save_confirmation(base, "bracket", "verified", dst)
    saved = json.loads(dst.read_text(encoding="utf-8").strip())
    assert saved["confirmed_key"] == "bracket"
    assert saved["model_output"]["key"] == "connector"
    assert saved["notes"] == "verified"
    assert "timestamp_utc" in saved


def test_reject_bad_confirmations(tmp_path):
    with pytest.raises(ValueError):
        save_confirmation({"image_sha256": "a", "recognition": {"key": "pcb"}}, "nonexistent", output=tmp_path / "a")
    with pytest.raises(ValueError):
        save_confirmation({}, "pcb", output=tmp_path / "a")


def test_unknown_manual_choice(tmp_path):
    record = {"image_sha256": "test123", "recognition": {"key": "housing"}}
    path = save_confirmation(record, "other_unknown", output=tmp_path / "out.jsonl")
    assert json.loads(path.read_text(encoding="utf-8"))["confirmed_label"] == "其他 / 无法识别"
