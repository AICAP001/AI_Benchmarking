# PONYTAIL — AI_Benchmarking Handoff / 当前任务交接

**Task ID:** CG-001 · **Plan:** `PLAN.md` Rev 1.0  
**Branch:** `docs/cg-001-ai-benchmarking-governance` → `main` (PR only)  
**User-authorized scope:** governance documents only; no business code, no main write or merge. Approval asserted from 2026-11-14 private ChatGPT conversation; reviewer verification required.  
**G4 promotion:** **PENDING — no merge/release approval**.

## Verified product baseline

- V0.1 implements single-dominant-part CLIP zero-shot classification, Chinese category names, Top 3 relative matching scores and human confirmation with local JSONL records.
- `PLAN.md` retains the V0.1–V0.6 roadmap. Real-image Top-1/Top-3 metrics and confusion matrix are **not yet validated**.
- Private teardown photos, BOMs, annotations, model weights and credentials must not be committed or uploaded. See `AGENTS.md` for mandatory agent rules.

## CG-001 verified state and evidence

- Scope: six Markdown governance files listed in `PLAN.md`.
- Expected change: introduce G0–G5 approval stops, align task prompt and handoff docs, add PR review template.
- Final file list, commit SHA, test/CI results and PR URL must be verified in GitHub; do not infer that tests passed from a documentation change.
- No application-code or model behavior changes are authorized. Product evaluation remains a separately gated future task.

## Blockers / Risks

- No GitHub-level branch protection is established by Markdown instructions; human must verify G4 approval.
- No permission-cleared real teardown photo dataset is included for V0.1 field validation.
- Do not treat this CG-001 approval as authorization for feature development.

## Next action (single)

Inspect the CG-001 PR diff, changed-file list and checks; present it for the owner's separate G4 review and STOP before merge.
