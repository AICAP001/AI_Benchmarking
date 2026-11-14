"""One-image/one-dominant-part CLIP zero-shot recognizer.

No proprietary photos are uploaded to an external inference API. Initial model
weights are downloaded from Hugging Face unless cached in advance.
"""
from __future__ import annotations

from dataclasses import dataclass
from PIL import Image, ImageOps

from .scoring import needs_human_review, rank_scores
from .taxonomy import CATEGORIES

DEFAULT_MODEL = "openai/clip-vit-base-patch32"


@dataclass
class Recognition:
    model: str
    label: str
    key: str
    review_required: bool
    candidates: list[dict[str, str | float]]

    def as_dict(self) -> dict:
        return {
            "model": self.model,
            "label": self.label,
            "key": self.key,
            "review_required": self.review_required,
            "candidates": self.candidates,
            "score_note": "Scores are relative to configured candidate categories, not calibrated confidence.",
        }


class CLIPPartClassifier:
    def __init__(self, model_id: str = DEFAULT_MODEL, device: str = "cpu") -> None:
        # Delayed import keeps taxonomy, output and record tests network-free.
        import torch
        from transformers import CLIPModel, CLIPProcessor

        self.torch = torch
        self.model_id = model_id
        self.device = torch.device(device)
        self.processor = CLIPProcessor.from_pretrained(model_id)
        self.model = CLIPModel.from_pretrained(model_id).to(self.device).eval()
        self.prompts = [text for item in CATEGORIES for text in item.prompts]
        self.prompt_lengths = [len(item.prompts) for item in CATEGORIES]
        self.text_inputs = self.processor(text=self.prompts, return_tensors="pt", padding=True)
        self.text_inputs = {k: v.to(self.device) for k, v in self.text_inputs.items()}

    def predict(self, image: Image.Image, top_k: int = 3) -> Recognition:
        if image is None:
            raise ValueError("image is required")
        photo = ImageOps.exif_transpose(image).convert("RGB")
        image_inputs = self.processor(images=photo, return_tensors="pt")
        inputs = {**self.text_inputs, **{k: v.to(self.device) for k, v in image_inputs.items()}}
        with self.torch.inference_mode():
            logits = self.model(**inputs).logits_per_image[0]
            group_logits = []
            offset = 0
            for group_length in self.prompt_lengths:
                group_logits.append(logits[offset:offset + group_length].mean())
                offset += group_length
            relative = self.torch.softmax(self.torch.stack(group_logits), dim=0)
        candidates = rank_scores(relative.detach().cpu().tolist(), top_k=top_k)
        first = candidates[0]
        return Recognition(
            model=self.model_id,
            label=str(first["label_zh"]),
            key=str(first["key"]),
            review_required=needs_human_review(candidates),
            candidates=candidates,
        )
