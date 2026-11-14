# PONYTAIL — Project Handoff / AI Development Brief

> 按项目发起人指定的 `ponytail` 名称保留本文件。暂按“项目交接与 AI 开发指令”定义；如果原意是某款特定工具/文件约定，后续再重命名或补充其规范。

## Project context

AI_Benchmarking is an engineering tool for automotive competitor teardown. The FIRST milestone is **recognize what type of mechanical/electrical part is present in a single image**, not material grade detection, metrology or mass calculation.

## Coding agent instructions

1. Read `README.md`, `PLAN.md` and `AGENTS.md` before modifying the code.
2. Keep everything local-first: never upload proprietary teardown photos to a cloud inference API.
3. Preserve Python 3.10+ compatibility and Chinese labels in the UI.
4. Maintain the **single dominant part per image** limitation explicitly unless instance detection is implemented and verified.
5. Add or revise categories in `src/ai_benchmarking/taxonomy.py` together with tests.
6. All reported CLIP scores are **relative ranking scores**, not calibrated confidences.
7. Do not claim geometry, material identification, density or weight estimation in V0.1.
8. Run `pytest -q`; no test may download model weights or include confidential images.
9. Before a PR, document inputs/outputs, failure modes and reproducible validation.

## First useful iteration

Gather real, permission-cleared part photographs; record an independent human label; compute a confusion matrix; select the most frequent confused classes; then improve prompts or fine-tune a classifier.

## Definition of done for MVP

A user uploads one photo, receives the Top 3 part categories in Chinese, edits the final category, and saves a traceable local record. All offline unit tests pass. Real-world accuracy remains unverified until a representative dataset is available.
