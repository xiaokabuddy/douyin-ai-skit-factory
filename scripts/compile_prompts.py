#!/usr/bin/env python3
"""将通过门禁校验的剧本分镜 JSON 一键编译为：
  1. 01_character_sheet_prompts.md  角色三视图与核心场景定妆提示词
  2. 02_video_prompts_<target>.md   按目标模型（seedance / kling / veo）适配的逐镜视频提示词
  3. 03_bilingual_subtitles.srt     可直接导入剪映的中英双语时间轴字幕
  4. 04_douyin_publish_kit.md       封面大字、发布文案、标签与 AI 声明检查清单

用法：
    python3 scripts/compile_prompts.py path/to/episode.json --target seedance --out ./build/ep01
"""
import argparse
import json
from pathlib import Path

STYLE_PRESETS = {
    "ps2_gta": (
        "Early-2000s PS2 video game cutscene style, GTA San Andreas retro low-poly 3D graphics, "
        "painted low-res textures, warm golden-hour sunlight with crisp shadows, subtle retro grain, "
        "3:4 vertical aspect ratio, no HUD, no on-screen UI text."
    ),
    "pixel_8bit": (
        "Sudden style shift into vibrant retro 8-bit NES Famicom pixel-art action game, "
        "chunky glowing sprites, arcade boss battle energy, dynamic pixel effects, 3:4 vertical frame."
    ),
    "cyber_comic": (
        "Sudden style shift into bold kinetic comic-book split panels, halftone print dots, "
        "high-contrast neon speed lines, dramatic stylized freeze-frame impact, 3:4 vertical frame."
    ),
    "manga_2d": (
        "Sudden style shift into hyper-expressive 2D Japanese manga & psychedelic anime sakuga animation, "
        "thick ink outlines, jagged speed lines, exaggerated comedic action frames, 3:4 vertical frame."
    ),
    "rainbow_2d": (
        "Sudden style shift into vibrant 2D hand-drawn psychedelic anime sakuga montage, "
        "Spider-Verse ink outlines, fluorescent neon rainbow paint flood, wide fish-eye distortion, 3:4 vertical frame."
    ),
}


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_char_prompts(ep: dict) -> str:
    meta = ep.get("meta", {})
    lines = [
        f"# 角色与场景资产定妆提示词 — {meta.get('title_zh', '')}",
        "",
        "> 先把下方每一张参考图生成出来并固定存档，后续所有视频镜头通过 `@Image`（即梦/Seedance）或主体参考（可灵/Flow）绑定，彻底锁死人物不换脸。",
        "",
        "## 一、角色三视图定妆（即梦 Seedream / Nano Banana / GPT Image 通用）",
        "",
    ]
    for idx, c in enumerate(ep.get("characters", []), 1):
        lines += [
            f"### @Image_Char{idx}｜{c['name']}（{c.get('role', '')}）",
            f"- **固定英文声线锚点**：`{c.get('voice_anchor', '')}`",
            "- **生图提示词**：",
            "```text",
            f"Character turnaround reference sheet (front, three-quarter, side full-body view), neutral studio background. {c['visual_anchor']}. {STYLE_PRESETS['ps2_gta']}",
            "```",
            "",
        ]

    if ep.get("locations"):
        lines += ["## 二、核心固定场景定妆（保证正反打背景连贯）", ""]
        for idx, loc in enumerate(ep["locations"], 1):
            lines += [
                f"### @Image_Loc{idx}｜{loc['name']}",
                "```text",
                f"Empty establishing environment shot, no characters. {loc['visual_anchor']}. {STYLE_PRESETS['ps2_gta']}",
                "```",
                "",
            ]
    return "\n".join(lines)


def build_video_prompts(ep: dict, target: str) -> str:
    meta = ep.get("meta", {})
    char_map = {c["id"]: (f"@Image_Char{i}", c) for i, c in enumerate(ep.get("characters", []), 1)}
    loc_map = {l["id"]: f"@Image_Loc{i}" for i, l in enumerate(ep.get("locations", []), 1)}

    lines = [
        f"# 逐镜视频生成提示词（目标模型：{target.upper()}）— {meta.get('title_zh', '')}",
        "",
        f"- **全局画幅**：`{meta.get('aspect_ratio', '3:4')}`",
        f"- **核心 BGM 建议**：{meta.get('bgm_cue', '98–106 BPM 复古 Funk / G-Funk 律动纯音乐，首钩后切入')}",
        f"- **伏笔（契诃夫之枪）**：{meta.get('chekhov_gun', '')}",
        "",
    ]

    cur = 0.0
    for idx, s in enumerate(ep.get("shots", []), 1):
        dur = float(s.get("duration_sec", 4.0))
        start, end = cur, cur + dur
        cur = end
        style_key = s.get("style_mode", "ps2_gta")
        style_str = STYLE_PRESETS.get(style_key, STYLE_PRESETS["ps2_gta"])

        refs = []
        voice_notes = []
        for cid in s.get("cast", []):
            if cid in char_map:
                tag, cobj = char_map[cid]
                refs.append(f"{tag}({cobj['name']})")
                if s.get("speaker") == cid:
                    voice_notes.append(cobj["voice_anchor"])
        if s.get("location") in loc_map:
            refs.append(loc_map[s["location"]])

        speaker_name = ""
        if s.get("speaker") in char_map:
            speaker_name = char_map[s["speaker"]][1]["name"]

        dialogue_part = ""
        if s.get("dialogue_en"):
            tone = s.get("emotion_tone", "expressive comedic timing")
            v_desc = f" ({voice_notes[0]})" if voice_notes else ""
            dialogue_part = f' Spoken English dialogue by {speaker_name or "character"}{v_desc}, tone [{tone}]: "{s["dialogue_en"]}".'

        sfx_part = f" Sound effects: {s['sfx_en']}." if s.get("sfx_en") else ""

        if target == "seedance":
            ref_prefix = f"Reference subjects/scene: {', '.join(refs)}. " if refs else ""
            prompt = (
                f"{ref_prefix}[{dur:.0f}s | 3:4 | {s.get('camera', 'Medium shot')}] "
                f"{s['visual_prompt_en']}.{dialogue_part}{sfx_part} {style_str}"
            )
        elif target == "veo":
            prompt = (
                f"Vertical 3:4 video clip ({dur:.0f}s). Camera: {s.get('camera', 'Medium shot')}. "
                f"Visual action: {s['visual_prompt_en']}.{dialogue_part}{sfx_part} "
                f"Style: {style_str} Keep natural lip-sync and crisp ambient foley."
            )
        else:  # kling
            prompt = (
                f"[{s.get('camera', 'Medium shot')}, {dur:.0f}s, 3:4] {s['visual_prompt_en']}. "
                f"{style_str} (Attach subject refs: {', '.join(refs) or 'none'}; lip-sync dialogue: "
                f"{s.get('dialogue_en', 'none')}; SFX: {s.get('sfx_en', 'ambient')})"
            )

        lines += [
            f"## 镜 {idx:02d}｜`{start:05.1f}s – {end:05.1f}s`（{dur:.1f}s）｜{s.get('beat', '')}",
            f"- **中文动作与对白**：{s.get('action_zh', '')}" + (f" ｜台词：`{s['dialogue_zh']}`" if s.get("dialogue_zh") else ""),
            f"- **绑定参考资产**：{', '.join(refs) if refs else '纯风格/特写镜'}",
            "```text",
            prompt,
            "```",
            "",
        ]
    return "\n".join(lines)


def build_srt(ep: dict) -> str:
    blocks = []
    cur = 0.0
    n = 1
    for s in ep.get("shots", []):
        dur = float(s.get("duration_sec", 4.0))
        zh = (s.get("dialogue_zh") or "").strip()
        en = (s.get("dialogue_en") or "").strip()
        if zh or en:
            t0 = cur + 0.15
            t1 = max(t0 + 0.6, cur + dur - 0.1)
            body = f"{zh}\n{en}" if (zh and en) else (zh or en)
            blocks.append(f"{n}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{body}\n")
            n += 1
        cur += dur
    return "\n".join(blocks)


def build_publish_kit(ep: dict) -> str:
    meta = ep.get("meta", {})
    pub = ep.get("publish_kit", {})
    tags = " ".join(pub.get("hashtags", ["#90后", "#搞笑", "#AI动画", "#AI创作浪潮计划"]))
    lines = [
        f"# 抖音发布与封面素材包 — {meta.get('title_zh', '')}",
        "",
        f"- **封面定格帧建议**：{pub.get('cover_frame_tip', '截取高潮反差或客串角色最夸张表情特写')}",
        f"- **封面双行大字（黄+红撞色）**：`{pub.get('cover_headline', '')}` / `{pub.get('cover_subline', '')}`",
        f"- **抖音发布文案（发布前把 {{粉丝数}} 换成当前真实数字）**：",
        "```text",
        f"{pub.get('douyin_caption', '')} {tags}",
        "```",
        "- **置顶评论引导（诱导 @兄弟 或连载追更）**：",
        "```text",
        pub.get("pinned_comment", "你们小时候干过比这更离谱的事吗？评论区报案"),
        "```",
        "- **合规发布必查**：",
        "  1. 勾选抖音「AI 创作自主声明」标签；",
        "  2. 核对封面大字不被底部标题栏遮挡；",
        "  3. 如参与即梦/抖音扶持，确认带上 `#AI创作浪潮计划` 话题。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile episode JSON into multi-model prompts & CapCut SRT.")
    ap.add_argument("episode_json", help="Path to structured episode JSON")
    ap.add_argument("--target", choices=["seedance", "kling", "veo"], default="seedance")
    ap.add_argument("--out", required=True, help="Output directory")
    args = ap.parse_args()

    ep = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    (out / "01_character_sheet_prompts.md").write_text(build_char_prompts(ep), encoding="utf-8")
    (out / f"02_video_prompts_{args.target}.md").write_text(build_video_prompts(ep, args.target), encoding="utf-8")
    (out / "03_bilingual_subtitles.srt").write_text(build_srt(ep), encoding="utf-8")
    (out / "04_douyin_publish_kit.md").write_text(build_publish_kit(ep), encoding="utf-8")

    print(f"[OK] 已输出 4 份生产包至：{out}")
    for fn in sorted(out.iterdir()):
        print(f"  - {fn.name} ({fn.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
