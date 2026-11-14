import csv
from pathlib import Path

import pytest
from PIL import Image

from ai_benchmarking.classifier import Recognition
from ai_benchmarking.evaluation import evaluate, load_manifest


def write_manifest(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=["image", "label_key"])
        writer.writeheader()
        writer.writerows(rows)


def test_load_manifest_and_evaluate_without_model_download(tmp_path):
    image = tmp_path / "part.png"
    Image.new("RGB", (8, 8), "white").save(image)
    manifest = tmp_path / "manifest.csv"
    write_manifest(manifest, [{"image": "part.png", "label_key": "pcb"}])

    class FakeClassifier:
        def predict(self, photo, top_k=3):
            assert photo.size == (8, 8)
            assert top_k == 3
            return Recognition("fake", "PCB 电路板", "pcb", False, [
                {"key": "pcb", "label_zh": "PCB 电路板", "score": .8},
                {"key": "cover", "label_zh": "盖板 / 面板", "score": .1},
                {"key": "busbar", "label_zh": "铜排 / 母排", "score": .1},
            ])

    items = load_manifest(manifest)
    result = evaluate(items, FakeClassifier())
    assert items[0].image == image.resolve()
    assert result[0]["label_key"] == "pcb"
    assert result[0]["top3_keys"] == ["pcb", "cover", "busbar"]


@pytest.mark.parametrize("rows, message", [
    ([], "no data rows"),
    ([{"image": "missing.png", "label_key": "pcb"}], "image does not exist"),
    ([{"image": "missing.png", "label_key": "not_a_category"}], "unknown label_key"),
])
def test_manifest_validation(tmp_path, rows, message):
    manifest = tmp_path / "manifest.csv"
    write_manifest(manifest, rows)
    with pytest.raises(ValueError, match=message):
        load_manifest(manifest)
