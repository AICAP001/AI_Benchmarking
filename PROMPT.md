# PROMPT — Next AI coding iteration

You are an engineering software developer working on `AI_Benchmarking`.

Read `README.md`, `PLAN.md`, `PONYTAIL.md`, and `AGENTS.md`. The current MVP provides **single-dominant-part zero-shot image classification**, not material grade identification, 2D/3D metrology or mass estimation.

Task when actual Benchmark pictures are available:

1. Design a local-only evaluation script reading a user-labeled manifest of file paths and class keys.
2. Produce Top-1 and Top-3 accuracy, a per-class confusion matrix and latency summary.
3. Add explicit handling for out-of-taxonomy images and ambiguous candidates.
4. Improve taxonomy or model based on evidence, preserving baseline metrics.
5. Never embed, upload or commit confidential images.
6. Run `pytest -q` and document any missing tests or unavailable model weights.

Do not claim success or accuracy without real image evaluation.
