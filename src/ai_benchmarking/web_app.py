"""Local Gradio UI for human-in-the-loop teardown part classification."""
from __future__ import annotations

from functools import lru_cache

from .classifier import CLIPPartClassifier
from .records import image_sha256, save_confirmation
from .taxonomy import CATEGORIES, UNKNOWN_KEY, UNKNOWN_LABEL_ZH


@lru_cache(maxsize=1)
def get_classifier() -> CLIPPartClassifier:
    return CLIPPartClassifier()


def analyze(image):
    if image is None:
        return "请先上传单个零件照片。", "", None, {}
    try:
        result = get_classifier().predict(image)
    except Exception as exc:
        return f"识别失败：{type(exc).__name__}: {exc}", "", None, {}
    status = "⚠️ 排名接近或不明确，建议人工确认" if result.review_required else "✅ 已得到候选类别，仍需人工确认"
    lines = ["| 类别 | 相对匹配分数* |", "|---|---:|"]
    lines.extend(f"| {item['label_zh']} | {float(item['score']):.1%} |" for item in result.candidates)
    lines.append("\n*得分只在预设候选类别之间比较，不是识别正确率。*")
    record = {
        "image_sha256": image_sha256(image),
        "image_size_px": list(image.size),
        "recognition": result.as_dict(),
    }
    return f"### 推荐：{result.label}\n{status}", "\n".join(lines), result.key, record


def confirm(record, final_key, notes):
    try:
        path = save_confirmation(record, final_key, notes)
        return f"✅ 已写入本地 `{path.as_posix()}`。照片本身不会自动保存。"
    except Exception as exc:
        return f"⚠️ 保存失败：{exc}"


def build_app():
    import gradio as gr

    with gr.Blocks(title="AI Benchmarking · 零件类别识别") as demo:
        gr.Markdown("# AI Benchmarking · 零件类别识别 V0.1\n"
                    "上传**一张、一个主体零件**的照片，获取类别 Top 3。"
                    "由工程师确认后，保存本地识别记录。")
        record = gr.State({})
        with gr.Row():
            photo = gr.Image(type="pil", sources=["upload", "webcam"], label="零件照片（可拍照）")
            with gr.Column():
                prediction = gr.Markdown("请上传照片并点击识别。")
                candidates = gr.Markdown()
                final_key = gr.Dropdown(
                    choices=[(item.label_zh, item.key) for item in CATEGORIES]
                            + [(UNKNOWN_LABEL_ZH, UNKNOWN_KEY)],
                    label="人工确认类别（可修正）",
                )
                notes = gr.Textbox(label="备注（可选）", placeholder="例：竞争对手型号、拆解序号")
                recognize_btn = gr.Button("识别零件类型", variant="primary")
                save_btn = gr.Button("确认并保存记录")
                saved = gr.Markdown()
        recognize_btn.click(
            analyze, inputs=photo, outputs=[prediction, candidates, final_key, record]
        )
        save_btn.click(confirm, inputs=[record, final_key, notes], outputs=saved)
        gr.Markdown("**边界：** 这是预训练视觉模型的零样本基线，不保证工程级准确率；"
                    "不识别具体材料牌号，不测量尺寸，不估算重量；多件重叠照片暂不支持。")
    return demo


def main() -> None:
    build_app().launch(server_name="127.0.0.1", share=False)


if __name__ == "__main__":
    main()
