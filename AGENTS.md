# AGENTS.md — Instructions for Codex / Coding Agents

## Coding Governance V1.0 — Mandatory Human Approval Gates

**Authority:** G0–G5 apply to every coding task. Adopting CG-001 does not approve future feature development. User approval is task-specific. Existing local-first, data confidentiality, test and engineering review requirements continue to apply.

### G0 — Read-only discovery / 只读发现
- Read relevant source, tests, `README.md`, `PLAN.md`, `PROMPT.md` and `PONYTAIL.md`, plus Git history and dependencies as needed.
- Until G1 approval, do not modify files, create branches or PRs, install/change dependencies, push, deploy, train a model or run potentially state-changing commands. Record proposed changes in conversation, not in the repository.

### G1 — Plan and request human authorization / 提案与人工授权
- Present a task-specific proposal: Task ID, goal and baseline, in-scope and non-goals, planned changed files, phases, acceptance criteria, test method, risks and unresolved decisions.
- Use a brief plan for small fixes and a detailed plan for algorithm, model, data, architecture, privacy or metrology changes.
- **STOP** before implementation. Only explicit user authorization for the particular task/plan revision permits G2. AI recommendations, past unrelated approvals, successful checks and silence do not count.

### G2 — Implement approved scope / 批准后实施
- Create a task branch only after G1 authorization. Persist/update the approved `PROMPT.md`, `PLAN.md` and `PONYTAIL.md` where appropriate, referencing existing specifications instead of duplicating them.
- Change only what the approved scope allows. Preserve stable taxonomy keys and the existing offline interface unless specifically approved to change them.
- Do not modify `main` directly. STOP for revised G1 approval if scope expands materially, a new model/cloud provider is proposed, private data handling changes, or architectural assumptions fail.

### G3 — Verify and hand off / 验证与交接
- Run applicable tests (`python -m compileall -q src tests`; `pytest -q`), or report exact reason they could not run. Record actual results; never invent passing evidence.
- Verify `git diff`, acceptance criteria, privacy boundaries, UI category behavior and any actual model evaluation data. Do not report CLIP relative similarity as calibrated confidence or verified accuracy.
- Update `PONYTAIL.md` with verified current state, branch or commit, tests, blockers and exactly one next action. Do not claim real-world accuracy without representative labeled samples.

### G4 — PR review and separate promotion approval / PR 审查
- Submit a PR to `main` with Task ID, G1 approved scope, Plan Revision, changed files, actual tests and risks. **STOP** pending the user's separate G4 promotion approval.
- CI, AI code review, self-declared approval text or a checkbox never counts as the user's merge authorization.

### G5 — Authorized promotion / 批准后合并或发布
- Merge, tag or release only after an explicit user instruction for the specific PR/revision. Do not self-approve. `AGENTS.md` is a procedural instruction, not a GitHub server-side branch lock.

### Document roles and token efficiency / 文档职责及令牌控制
- `AGENTS.md` = permanent policy; `PROMPT.md` = current task instruction; `PLAN.md` = product roadmap plus task-specific stage/approval tracking; `PONYTAIL.md` = verified checkpoint, blockers and resumption.
- For successive tasks, append or replace only the active task section; do not delete the existing product roadmap. Keep references concise. Avoid cross-document duplication of detailed design.
- When multiple tasks are active, use unique Task IDs to prevent overwriting another active task's context.

### AI_Benchmarking-specific scope and data boundaries
- V0.1 remains a local-first, **single dominant part per image** CLIP zero-shot part-type classifier. Outputs are suggestions requiring human confirmation.
- Do not add YOLO, SAM, model fine-tuning/training, multi-instance segmentation, automatic material grading, XY/XYZ geometry, mass estimation, background collection or cloud inference without a separately approved G1 plan.
- Human corrections may be stored locally as currently designed but must not automatically trigger retraining, model downloads or external transfer.
- Never commit confidential teardown images, BOMs, model weights, tokens or proprietary labels/datasets. Test with permission-cleared fixtures only.
- Report `BLOCKED` on missing approval, data-rights questions, failed mandatory verification or unsupported accuracy claims.

---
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
