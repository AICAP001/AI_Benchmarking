# AI_Benchmarking — Development Plan

**Version:** 0.1 / PoC  | **Date:** 2026-11-14  | **Owner:** Benchmark Engineering

## CG-004 — Automatic contour and dual dimensions

**Task ID:** CG-004 · **Plan Revision:** 1.1 · **G1 authorization:** the user approved CG-004 Rev 1.0 and explicitly authorized Rev 1.1 to fix measurement image display, add a pixel regression check, update verification records and submit the feature branch for review.

**Scope:** extend the merged PyQt6 measurement page with local OpenCV foreground extraction after the existing same-plane two-point calibration. Select the largest valid external contour after border-background estimation, Otsu thresholding and morphological cleanup; report axis-aligned width/height plus minimum-area-rectangle long side/short side/angle in pixels and millimetres; draw the contour and both boxes over the image. Keep the existing four-point manual measurement as a fallback.

**Rev 1.1:** give Qt an owned copy of the display pixels, verify pixel stability after the Pillow buffer can be reused, and recheck the native canvas using a synthetic rotated part.

**Non-goals:** no cloud or Web service, training/model change, multi-part segmentation, hole detection, CAD comparison, perspective/lens-distortion compensation, 3D measurement or metrology certification.

**Acceptance criteria:** synthetic rectangle, rotated rectangle and blank-image tests cover the contour kernel and failure path; scale conversion matches the known reference; the offscreen Qt test exposes the automatic-contour control and dual-result area; `python -m compileall -q src tests` and `pytest -q` pass; a native window is inspected with a permission-cleared synthetic image.

**Promotion status:** implementation and PR creation are authorized. Merge, tag and release remain **PENDING** until separate explicit approval.

CG-004 is a single-dominant-part PoC, not completion of the V0.4 engineering milestone: hole position, measurement-error validation and uncertainty evidence remain outstanding.

---
## CG-003 — PyQt6 desktop recognition and 2D measurement

**Task ID:** CG-003 · **Plan Revision:** 1.0 · **G1 authorization:** user approved PyQt6 UI implementation and removal of Web functionality in this ChatGPT conversation.

**Scope:** replace the Gradio UI with a PyQt6 desktop command; retain local CLIP type suggestions and manual confirmation; add pure-Python same-plane calibration and two-point distance conversion. The default reference length is 50 mm and is editable.

**Non-goals:** no Web service, cloud photo upload, camera stream, automatic contour or hole detection, uncalibrated dimensions, perspective/lens correction, XYZ, metrology certification, model training or taxonomy change.

**Acceptance evidence:** unit tests cover calibration math and an offscreen PyQt6 window; compile and full test suite pass; the desktop window starts and shows both tabs.

---
## CG-002 — Local labeled-manifest evaluation entry point

**Task ID:** CG-002 · **Plan Revision:** 1.0 · **G1/G4 authorization:** user requested implementation of the first evaluation step and creation of a PR in this ChatGPT conversation.

**Scope:** add a local-only CSV manifest reader, per-image evaluation output, a console command, tests and user instructions. The CSV contains `image,label_key`; image paths are validated before the model loads. No image, model weight, dataset, cloud endpoint, training or taxonomy change is included.

**Acceptance evidence:** `python -m compileall -q src tests` and `pytest -q` pass; the new CLI shows help; test fixtures do not download model weights.

**Known limits:** CG-002 does not calculate aggregate accuracy, confusion matrix or latency, and does not establish real-world accuracy. **G5 promotion remains pending** until a separate explicit PR-specific merge instruction.

---
## Coding Governance / CG-001 — Current governance task

**Task ID:** CG-001 · **Plan Revision:** 1.0 · **Project roadmap version:** V0.1/PoC (unchanged).

**G1 authorization:** In the current ChatGPT conversation on 2026-11-14, user approved governance-document changes on separate task branches for Mechanical_Tools and AI_Benchmarking; prohibited business-code edits, direct `main` writes and merges. This approval statement is an agent summary of a private chat, not GitHub-verified evidence.

**G4 promotion approval:** **PENDING — DO NOT MERGE**. Approval to submit a PR is not merge authorization.

### Objective and authorized change list

Implement G0 Read-only Discovery → G1 Plan & Human Approval → G2 Scoped Implementation → G3 Verification & Handoff → G4 PR Review → G5 Separately Approved Promotion without changing the image-classifier behavior.

**Authorized paths only:** `AGENTS.md`, `PLAN.md`, `PROMPT.md`, `PONYTAIL.md`, `README.md`, `.github/pull_request_template.md`.

**Non-goals:** no edits to `src/`, `tests/`, dependency manifests, weight files, datasets, images, model selection, taxonomy, Gradio behavior, cloud services or `main`; no merge, tag or release.

| Stage | Expected evidence | Status at plan approval |
|---|---|---|
| G0 / baseline | Read existing governance and classification documents | COMPLETE |
| G1 / plan approval | User-authorized CG-001 scope for AI_Benchmarking | APPROVED |
| G2 / documentation implementation | Six allowlisted documents on isolated branch | AUTHORIZED |
| G3 / verification | PR diff, path allowlist, Markdown links/sections and preservation checks | TO VERIFY |
| G4 / PR review | PR to `main` with approval provenance, scope, real checks | PENDING |
| G5 / promotion | Separate explicit PR-specific user approval | NOT AUTHORIZED |

### Acceptance criteria

- Both human gates are explicit: no repository mutations before G1; no merge/publish before G4 authorization.
- Existing V0.1 roadmap, evaluation targets and privacy controls remain intact and unclaimed as completed.
- `PROMPT.md` distinguishes the approved documentation task from the next unapproved evaluation/feature task.
- `PONYTAIL.md` contains branch, evidence, blockers and next action, not repeated agent operating policy.
- PR changes only six authorized Markdown paths, without application/source/test/dependency changes.
- Static documentation checks are reported separately from actual unit tests, model-quality measurements and GitHub CI.

### Risks / Constraints

- AGENTS and PR templates are guidance; they do not enforce GitHub server-side merge protection.
- Private-chat human approval is not publicly verifiable; the owner must confirm it during review.
- Evaluation with confidential photos requires local, permission-cleared data; no automated model-quality claims.

---
## WHY｜问题定义

竞品拆解后的零件类别目前依靠人工观察、命名和登记；不同拆解人员使用的名称与粒度不同，难以形成统一的可检索零件数据库。分类主链仍是**单件照片 → 零件类别候选 → 人工确认 → 标准化记录**；获批的 CG-003/CG-004 在独立页面提供带同平面标定的二维测量 PoC，不与分类模型、材料鉴定或估重耦合。

## WHAT｜V0.1 MVP 交付范围

- [x] 15 类拆解零件 taxonomy（中文类名 + 英文视觉提示词）
- [x] CLIP 零样本识别推理接口
- [x] 本地图片文件输入、PyQt6 原生桌面界面
- [x] Top 3 相对匹配得分、人工复核标志
- [x] 人工修改和确认，保存 JSONL
- [x] CLI JSON 输出
- [x] 本地无模型权重单元测试
- [ ] 通过真实 Benchmark 零件照片完成验收测试（需要真实图像数据）
- [ ] 真正的模型精度/运行时间/混淆矩阵报告（不可仅从示例推断）

### Non-goals（当前明确不做）

- 不做多件自动分割、图中多零件目标检测
- 不做金属/塑料材料判断、合金/聚合物牌号识别
- 不做无标定 X/Y/Z、孔径、孔位或 CAD 简图；CG-004 仅做有同平面标定的单主体外轮廓包络尺寸 PoC
- 不做密度、体积及质量计算
- 不上传公司图片至在线模型推理服务

## HOW｜系统处理链

```text
单件照片 (本地文件)
    ↓ 图像 EXIF 纠正、RGB 归一化
CLIP (开源预训练视觉-文本模型)
    ↓ 图像与 15 类英文 prompt 的相似度
类别级 prompt 聚合 + Top K 排名
    ↓
工程师确认或改正类别
    ↓
JSONL 记录 (预测/修正/时间/图片 SHA256/模型ID)
    ↓
后续可进入 Benchmark BOM / Part Library
```

## V0.1 风险与设计决策

| 风险 | 影响 | 应对 |
|---|---|---|
| CLIP 不具备特定零件专业知识 | 母排/支架/板件容易混淆 | Top 3 + 人工确认；后续用标注数据微调 |
| 不在 taxonomy 中的零件 | 也会被强制排到已有类别 | 明确为“候选推荐”；允许人工备注并扩增类别 |
| 相似度分数并非准确率 | 用户误读 80% 为识别正确率 80% | UI 中标注“相对匹配分数”，加复核标志 |
| 光照、背景、反光、尺度变化 | 准确率波动 | 建立图像采集 SOP，盲样验证 |
| 多件重叠照片 | V0.1 不支持实例检测 | 一图一件，后续引入目标检测/分割 |
| 公司涉密图像和模型供应链 | 数据外传/合规风险 | 本地推理、私有仓库、模型许可证审查 |

## 验收方法与 KPI（建议门槛，**非实测结果**）

1. **样本设计**：覆盖实际高频类别；每类建议至少 20–30 张不同零件/光照/尺寸图片，确保训练/测试不混用同一零件的多角度照片。
2. **定量指标**：Top-1 Accuracy、Top-3 Accuracy、按类 Precision/Recall、混淆矩阵、需人工修正比例、CPU 单张端到端延迟。
3. **首轮目标**：Top-3 ≥ 90%；Top-1 ≥ 75%；必须记录“类别不在当前 taxonomy 中”的样本和失败案例。该值是 PoC 目标，待真实验证后根据类别划分调整。
4. **基线对照**：人工记录时间 vs AI 候选 + 确认时间，区分模型误判与 taxonomy 定义歧义。
5. **安全门禁**：含保密图片的数据必须保持本地，不进入公开 CI 与测试样例。

## Roadmap

| 阶段 | 目标 | 前置条件 | Exit Criteria |
|---|---|---|---|
| V0.1（当前） | 单零件图片类别推荐 | 本地 Python，模型可下载 | 程序启动、输出 Top 3、可人工确认与保存 |
| V0.2 | 工程图片验证、taxonomy 优化 | 真实拆解图片 + 人工标签 | 统计混淆矩阵、修正率、改进方案 |
| V0.3 | 多零件检测 + 实例分割 | 标注的 bounding boxes / masks | 每个零件独立定位与计数 |
| V0.4 | 尺寸测量（XY）+ 简图 | 标定板、正交拍摄、基准定义 | 外轮廓、孔位与尺寸误差完成验证 |
| V0.5 | 双视图/深度与 XYZ | 侧拍工装或深度传感器 | 3 轴包络尺寸和不确定性 |
| V0.6 | 材料确认、称重、BOM | 天平接口、材料数据表 | 可追溯材料质量统计 |

## Next Actions

- [ ] 用 15–30 张真实拆解件照片进行首轮 smoke test（仅保存在本地）。
- [ ] 与 Benchmark 团队统一零件命名粒度、同义词、无法分类的处理规则。
- [ ] 对黑色件、镀层件、高反光铜排、半遮挡件建立专门失败集。
- [ ] 做一次 CPU 模型运行性能测试，决定是否需要 GPU。
- [ ] 根据真实数据决定是否采用微调 CLIP / YOLO / segmentation。

## 参考

- CLIP: https://huggingface.co/docs/transformers/en/model_doc/clip
- Model: https://huggingface.co/openai/clip-vit-base-patch32
