# PROMPT — Active Approved Task

## Active task: CG-003 (approved for implementation, NOT promotion)

**Repository:** AI_Benchmarking · **Plan:** `PLAN.md` CG-003 Rev 1.0 · **Branch:** `feat/cg-003-pyqt-part-measurement`.

**Goal:** replace Gradio Web UI with a PyQt6 native desktop interface for local type recognition and calibrated 2D two-point measurement.

1. Keep inference and images local. Remove Web UI source, Web command and Gradio dependency.
2. Use a known same-plane reference length (default 50 mm) plus two reference clicks and two target clicks; output only a 2D segment length.
3. Do not claim uncalibrated, 3D, contour, hole-position or certified metrology capability.
4. Add pure measurement tests and an offscreen PyQt6 smoke test. Record actual verification in `PONYTAIL.md` before a PR.
5. Submit a PR with G4 pending; do not merge, tag or release.

---

# Previous task — CG-001 governance baseline

## Active task: CG-001 (approved for implementation, NOT promotion)

**Repository:** AI_Benchmarking · **Plan:** `PLAN.md` CG-001 Rev 1.0 · **Branch:** `docs/cg-001-ai-benchmarking-governance`.

**Goal:** Add Coding Governance V1.0 by editing only the six documentation paths approved in PLAN. Keep V0.1 code and AI behavior unchanged.

1. Read `AGENTS.md`, `PLAN.md`, `PONYTAIL.md`, `README.md`. Follow G0–G5 and all local-first/data restrictions.
2. Change only `AGENTS.md`, `PLAN.md`, `PROMPT.md`, `PONYTAIL.md`, `README.md`, `.github/pull_request_template.md`, and only on the CG-001 task branch.
3. Verify the diff against this exact allowlist, check Markdown references, report what tests did and did not run.
4. Submit a PR into `main` for human review, with G4 marked PENDING. Do not merge, tag, deploy or begin classifier improvements.

## Candidate next iteration — NOT APPROVED

After a separate task-specific G1 review, consider a **local-only model evaluation** on user-labeled, permission-cleared Benchmark photos. Potential deliverables are Top-1/Top-3 accuracy, per-class confusion matrix, latency, ambiguous/out-of-taxonomy cases and baseline preservation. Only implement the approved subset of that future plan.

Do not add YOLO, SAM, training/fine-tuning, material identification, metrology or cloud photo uploads under CG-001. Never claim measured accuracy without actual labeled images.
