# PROMPT — Active Approved Task

## Active task: CG-004 (approved for implementation and PR, NOT merge)

**Repository:** AI_Benchmarking · **Plan:** `PLAN.md` CG-004 Rev 1.1 · **Branch:** `feat/cg-004-auto-contour-dimensions`.

**Goal:** add local automatic outer-contour detection and dual calibrated dimensions to the existing PyQt6 2D measurement page.

1. Require two blue calibration points and the configured known length before reporting millimetres.
2. Use OpenCV border-background estimation, Otsu thresholding, morphological cleanup and the largest valid external contour.
3. Report and draw the axis-aligned width/height and minimum-area-rectangle long side/short side/angle; preserve manual four-point measurement as fallback.
4. Keep all image processing local. Add no Web service, upload, model training, hole/CAD analysis, perspective correction, 3D or certified-metrology claim.
5. Cover the pure kernel with synthetic fixtures and the Qt surface with an offscreen test; run the full local suite and inspect the native window.
6. Preserve the displayed image after the temporary Pillow buffer is released. Verify representative image pixels and recheck the native overlay.
7. Submit a PR with merge authorization pending; do not merge, tag or release.

---

# Previous task — CG-003 PyQt6 desktop baseline

CG-003 replaced the Web UI with a native PyQt6 desktop, retained local CLIP suggestions and added same-plane four-click manual measurement. It was merged into `main` before CG-004 began.

---

# Earlier task — CG-001 governance baseline

## Historical task: CG-001 (implemented under its original approval)

**Repository:** AI_Benchmarking · **Plan:** `PLAN.md` CG-001 Rev 1.0 · **Branch:** `docs/cg-001-ai-benchmarking-governance`.

**Goal:** Add Coding Governance V1.0 by editing only the six documentation paths approved in PLAN. Keep V0.1 code and AI behavior unchanged.

1. Read `AGENTS.md`, `PLAN.md`, `PONYTAIL.md`, `README.md`. Follow G0–G5 and all local-first/data restrictions.
2. Change only `AGENTS.md`, `PLAN.md`, `PROMPT.md`, `PONYTAIL.md`, `README.md`, `.github/pull_request_template.md`, and only on the CG-001 task branch.
3. Verify the diff against this exact allowlist, check Markdown references, report what tests did and did not run.
4. Submit a PR into `main` for human review, with G4 marked PENDING. Do not merge, tag, deploy or begin classifier improvements.

## Candidate next iteration — NOT APPROVED

After a separate task-specific G1 review, consider a **local-only model evaluation** on user-labeled, permission-cleared Benchmark photos. Potential deliverables are Top-1/Top-3 accuracy, per-class confusion matrix, latency, ambiguous/out-of-taxonomy cases and baseline preservation. Only implement the approved subset of that future plan.

Do not add YOLO, SAM, training/fine-tuning, material identification, metrology or cloud photo uploads under CG-001. Never claim measured accuracy without actual labeled images.
