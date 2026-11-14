"""End-to-end classifier grouping test with fake Transformers; no model downloads."""
from types import SimpleNamespace
import sys
import types

from PIL import Image
import torch

from ai_benchmarking.taxonomy import CATEGORIES


class FakeProcessor:
    @classmethod
    def from_pretrained(cls, _):
        return cls()

    def __call__(self, text=None, images=None, return_tensors=None, padding=False):
        if text is not None:
            return {"input_ids": torch.ones((len(text), 3), dtype=torch.long)}
        return {"pixel_values": torch.ones((1, 3, 2, 2))}


class FakeModel:
    @classmethod
    def from_pretrained(cls, _):
        return cls()

    def to(self, _):
        return self

    def eval(self):
        return self

    def __call__(self, input_ids, pixel_values):
        num_prompts = input_ids.shape[0]
        scores = torch.zeros((1, num_prompts))
        # Give PCB (category 1) both strong prompt logits.
        scores[0, 2:4] = 8.0
        return SimpleNamespace(logits_per_image=scores)


def test_fake_classifier_output(monkeypatch):
    fake_transformers = types.ModuleType("transformers")
    fake_transformers.CLIPModel = FakeModel
    fake_transformers.CLIPProcessor = FakeProcessor
    monkeypatch.setitem(sys.modules, "transformers", fake_transformers)
    from ai_benchmarking.classifier import CLIPPartClassifier
    classifier = CLIPPartClassifier()
    out = classifier.predict(Image.new("RGB", (30, 40), "white"))
    assert out.key == "pcb"
    assert len(out.candidates) == 3
    assert out.candidates[0]["score"] > 0.9
    assert out.model == "openai/clip-vit-base-patch32"
