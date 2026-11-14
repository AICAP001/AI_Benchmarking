# AGENTS.md — Instructions for Codex / Coding Agents

## Intent
Build a practical **local-first automotive teardown part-type classifier**. Restrict scope to image-based part category recognition in V0.1.

## Ground rules
- Read `README.md`, `PLAN.md` and `PONYTAIL.md` first.
- Keep category keys stable across revisions; update `src/ai_benchmarking/taxonomy.py` and tests together.
- Every nontrivial change should include tests and instructions for manual verification.
- Never commit teardown photos, internal BOM files, tokens, proprietary training datasets or model weights.
- Treat predictions as suggestions; require a user confirmation.
- Do not add internet image upload endpoints; run inference locally.
- Keep new development focused and avoid unrelated refactors.

## Validation
- `python -m compileall -q src tests`
- `pytest -q`
- Test image classification integration on permission-cleared sample images only.
