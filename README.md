# AI_Benchmarking

**Benchmark 竞品拆解 · 零件类型识别与二维尺寸测量（V0.1 / PoC）**

中文 | Local-first | Human-in-the-loop | Python

> **当前阶段处理单个拆解件：本地类别候选 + 人工确认，以及带同平面标定物的自动外轮廓和手动两点尺寸测量。**
> 暂不进行材料牌号判定、自动孔位/CAD 对比、无标定尺寸、透视或镜头畸变补偿、三维尺寸、体积及质量估算。

## Coding Governance V1.0 / AI 开发审批制度

全部代码任务执行 **G0 只读检查 → G1 计划及用户批准 → G2 在任务分支实施 → G3 验证及交接 → G4 PR 人工审查 → G5 经独立批准后合并/发布**。没有 G1 授权不得修改仓库；没有针对 PR 的独立 G4 授权不得合并到 `main`。

- [AGENTS.md](AGENTS.md)：Codex 持续规则和 V0.1 本地识别/隐私边界。
- [PLAN.md](PLAN.md)：保留现有 V0.1–V0.6 路线图，同时记录当前任务批准状态和验收标准。
- [PROMPT.md](PROMPT.md)：当前获批任务指令；后续 AI 模型评估只是待批准候选任务。
- [PONYTAIL.md](PONYTAIL.md)：当前已核实进度、风险与下一步接续点。
- [.github/pull_request_template.md](.github/pull_request_template.md)：PR 审查、验证证据与独立合并授权字段。

**Note:** These instructions are procedural safeguards, not GitHub server-side branch protection. They do not certify model accuracy or permit confidential image uploads.

---
## 1. 功能范围

- 从本地电脑选择照片。
- 使用预训练 **CLIP** 模型进行**零样本（zero-shot）分类**，首版无需自行训练模型。
- 输出最可能的类别及 **Top 3** 候选、相对匹配得分。
- 工程师人工确认/修改最终类别，也可选择「其他 / 无法识别」，并在本地记录到 `records/recognitions.jsonl`。
- 支持命令行批处理的基础接口：每次输入一张照片，输出 JSON。
- 源码包含单元测试；不需要在线模型服务进行推理。
- 使用 PyQt6 原生桌面界面；尺寸页要求照片内有同平面的已知长度标定物（默认 50 mm），可自动提取单个主要零件的外轮廓并输出水平宽/高、旋转长/短边和角度，也保留四点手动测量。

**不代表已达到工程级识别精度。** CLIP 的相对得分不是校准后的准确率；对于新型或未覆盖的零件类别，应人工纠正或扩充类别词表。

## 2. 当前零件类型（15 类）

| Key | 中文类型 | Key | 中文类型 |
|---|---|---|---|
| `busbar` | 铜排 / 母排 | `pcb` | PCB 电路板 |
| `connector` | 电气连接器 | `wire_harness` | 线束 / 电缆 |
| `cooler` | 散热器 / 冷板 | `housing` | 壳体 / 外壳 |
| `cover` | 盖板 / 面板 | `bracket` | 安装支架 |
| `sheet_metal` | 冲压板件 / 平板件 | `screw_bolt` | 螺钉 / 螺栓 |
| `nut_washer` | 螺母 / 垫圈 | `gasket_seal` | 密封圈 / 垫片 |
| `bearing` | 轴承 | `shaft_gear` | 轴 / 齿轮 |
| `plastic_clip` | 塑料卡扣 / 固定夹 |  |  |

修改类别和英文语义提示词：`src/ai_benchmarking/taxonomy.py`。

## 3. 快速开始（Windows 10/11，建议 Python 3.11）

```powershell
# 下载工程 ZIP 并解压；或在仓库创建后 git clone
cd AI_Benchmarking
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

# 运行原生桌面界面
ai-benchmarking-desktop
```

界面不启动浏览器或公网服务。识别模型首次运行可能需要从 Hugging Face 下载并缓存权重；图片本身始终在本机。

首次运行需要从 Hugging Face 下载 `openai/clip-vit-base-patch32` 的模型文件，建议在允许访问模型仓库的环境**先下载并缓存**。后续可使用本地缓存离线识别。GPU 非必需；CPU 可运行，但速度视电脑而定。

**命令行运行：**

```powershell
ai-benchmarking "C:\images\part_001.jpg" --top-k 3 --output "records\part_001.json"
# 可选 Nvidia CUDA 运行（需正确安装 CUDA 版 PyTorch）
ai-benchmarking "C:\images\part_001.jpg" --device cuda
```

**测试（无须下载模型权重）：**

```powershell
pip install -r requirements-dev.txt
pytest -q
```

## 4. 图像采集要求（影响识别结果）

1. **单张照片一个主体零件**，尽量不遮挡、不叠放。
2. 零件尽量占据照片 50%–85% 画面，背景整洁。
3. 避免强反光、眩光、严重阴影和虚焦；可以用柔和漫射光。
4. 黑色塑料建议使用浅灰背景；高反光金属应避免镜面反射。
5. 壳体/折弯件等复杂几何可补拍背面/侧面；V0.1 暂时一次只识别一张。
6. 自动轮廓要求主体与边框背景有足够的明暗对比；仅有颜色差异但灰度接近时可能无法分割。标定尺、阴影、反光、遮挡或多个相近物体也可能被误选为主体。

## 5. 输出数据说明

```json
{
  "model": "openai/clip-vit-base-patch32",
  "label": "安装支架",
  "key": "bracket",
  "review_required": true,
  "candidates": [
    {"key": "bracket", "label_zh": "安装支架", "score": 0.41}
  ],
  "score_note": "Scores are relative to configured candidate categories, not calibrated confidence."
}
```

上方为**格式示例**，数字不是实测数据。最终确认后的 `recognitions.jsonl` 每行包含 UTC 时间、照片像素哈希、预测结果、人工确认类别和备注。照片默认不自动复制到仓库。

## 6. 架构与文件结构

```text
AI_Benchmarking/
├── README.md                   # 安装 / 功能 / 边界
├── PLAN.md                     # 开发计划、验收、后续阶段
├── PONYTAIL.md                 # 项目开发交接说明（按用户指定文件名保留）
├── PROMPT.md                   # 后续 Codex 开发任务提示
├── AGENTS.md                   # Codex / AI Coding Agent 约束
├── .github/pull_request_template.md # 人工审批与 PR 证据模板
├── pyproject.toml              # Python 项目和依赖
├── requirements.txt           # 一键安装
├── requirements-dev.txt       # 测试依赖
├── src/ai_benchmarking/
│   ├── taxonomy.py            # 类别与语义提示词
│   ├── classifier.py          # CLIP 零样本分类
│   ├── scoring.py             # 候选排名 + 人工复核标记
│   ├── records.py             # 本地识别记录
│   ├── cli.py                 # CLI
│   ├── qt_app.py              # PyQt6 desktop UI
│   └── measurement.py         # 2D calibration, manual distance and OpenCV contour kernel
└── tests/                      # 不需下载模型的测试
```

### 为什么首版不用 YOLO？

YOLO 更适合**多物体检测与定位**，通常需要针对目标零件类别提供标注数据来训练/微调。首版需求是**单件类型分类**且暂时没有训练集，先用 CLIP 零样本快速验证类别体系与拍摄规范。待有足够人工纠正的图片及标注后，再评估专用分类器或 YOLO 检测模型。

## 7. 隐私 / 公司数据

- **强烈建议仓库设为 Private。** 竞品拆解图片、供应商数据、产品 BOM、权重缓存不得提交到公开仓库。
- 推理、OpenCV 轮廓分析和界面均在本地进程内完成；不启动 Web 服务或公网分享链接。
- 首次**下载模型权重**需要外网，图片不会提交至第三方在线推理 API；同时请遵守公司的开源软件和模型许可证审批流程。
- PyQt6 只读取用户选择的本地图片；如有公司保密要求，应按 IT 策略管理工作站及本地缓存。
- `records/`、`data/` 被 `.gitignore` 排除。不要把保密图片放进源代码目录。

## 8. 二维尺寸测量

在“二维尺寸”页选择照片后，输入标定物真实长度（默认 50 mm），再点击标定物两个端点（蓝色）。点击“自动外轮廓”后，界面使用边框背景估计、Otsu 阈值和形态学清理选择最大有效前景轮廓，并叠加绿色轮廓、橙色水平框和紫色旋转框。结果同时给出：

- 照片坐标系的水平宽 / 高；
- 最小旋转外接矩形的长边 / 短边 / 相对照片水平线的角度（图像坐标中顺时针为正）；近似正方形的长边方向不稳定；
- 像素值、`mm/px` 标定比例和换算后的毫米值。

若自动轮廓失败，可继续点击待测尺寸两个端点（红色），使用原有四点手动测量作为回退。

标定物与待测零件必须处于相同平面。自动算法只适用于一个主要零件且主体与背景对比充分的照片；标定尺、阴影、反光、遮挡、多个相近物体、倾斜拍摄、镜头畸变或不共面都可能产生错误轮廓或尺寸。该功能不是计量认证结果。

## 9. 本地标注清单评估

准备 UTF-8 CSV；图片路径可以是相对清单文件的路径，也可以是绝对路径：

```csv
image,label_key
photos/part_001.jpg,busbar
photos/part_002.jpg,connector
```

运行第一阶段评估并把逐图预测保存在本地：

```powershell
ai-benchmarking-eval .\data\manifest.csv --output .\records\evaluation.json
```

清单会在加载模型前校验列名、类别 key 和图片是否存在。命令只读取本地图片，不上传图片；当前输出逐图真值、Top-1、Top-3 和人工复核标记，尚不计算汇总准确率或混淆矩阵。

## 10. 后续

见 [PLAN.md](PLAN.md)。自动孔位、CAD 轮廓比较、透视/镜头畸变补偿、XYZ、测量误差与不确定度验证仍未实现。
