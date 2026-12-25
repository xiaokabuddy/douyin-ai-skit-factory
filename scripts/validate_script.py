#!/usr/bin/env python3
"""剧本与分镜 JSON 硬门禁质检器（在花钱生图/生视频前自动拦截烧钱废片坑）。

用法：
    python3 scripts/validate_script.py path/to/episode.json
退出码：
    0 = 通过（可进入 compile_prompts.py 编译）
    1 = 存在必须修复的硬拦截项（STOP）
    2 = 无硬拦截，但存在建议优化项（WARN）
"""
import json
import re
import sys
from pathlib import Path

UNSAFE_PATTERNS = [
    (r"大便|拉屎画面|屎喷|血浆|断肢|鲜血直流|裸露|擦边|自残", "涉及抖音高危低俗/血腥画面词，必须改写为安全视觉隐喻（如彩虹颜料/卡通物理/2D漫画）"),
]


def count_en_words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text or ""))


def count_zh_chars(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff0-9A-Za-z]", text or ""))


def validate(ep: dict) -> tuple[list[str], list[str]]:
    stops: list[str] = []
    warns: list[str] = []

    meta = ep.get("meta", {})
    shots = ep.get("shots", [])
    chars = ep.get("characters", [])

    if not shots:
        stops.append("shots 为空：缺少分镜列表")
        return stops, warns

    # 1. 画幅校验
    ratio = meta.get("aspect_ratio", "")
    if ratio != "3:4":
        warns.append(f"画幅为 {ratio or '未设置'}，推荐 3:4 竖屏以保证双人同框与低崩坏率")

    # 2. 角色锚点校验
    if len(chars) < 2:
        stops.append("固定主角不足 2 名：双人互动喜剧需至少配置 2 个完整角色视觉与声线档案")
    for c in chars:
        if not c.get("visual_anchor") or not c.get("voice_anchor"):
            stops.append(f"角色「{c.get('name', '未命名')}」缺少 visual_anchor 或 voice_anchor（跨镜极易变脸变声）")

    # 3. 总时长与平均镜头节奏校验
    total_dur = sum(float(s.get("duration_sec", 0)) for s in shots)
    if total_dur < 60:
        warns.append(f"总时长 {total_dur:.1f}s 偏短（爆款中短视频甜点区为 85–155s）")
    elif total_dur > 175:
        warns.append(f"总时长 {total_dur:.1f}s 偏长，注意中段完播流失风险")

    asl = total_dur / len(shots)
    if asl > 5.0:
        warns.append(f"平均单镜时长 {asl:.2f}s 过慢（对标爆款基准 2.6–3.2s，建议拆分正反打镜头）")

    # 4. 前 5 秒强钩子与契诃夫之枪校验
    first_5s_beats = []
    acc = 0.0
    for s in shots:
        if acc <= 5.0:
            first_5s_beats.append(s)
        acc += float(s.get("duration_sec", 0))
    if not any(s.get("hook_type") for s in first_5s_beats):
        stops.append("前 5 秒未标记 hook_type（冷开场必须在前 5 秒亮出反差客串/禁忌道具/危机求救）")

    if not meta.get("chekhov_gun"):
        stops.append("meta.chekhov_gun 缺失：缺少开场埋下、结尾必须回收的伏笔道具或警告台词")

    # 5. 连载彩蛋校验（第 2 集及以上强制）
    ep_num = int(meta.get("episode_number", 1))
    if ep_num >= 2 and not meta.get("series_callbacks"):
        stops.append(f"第 {ep_num} 集缺少 meta.series_callbacks（连载宇宙必须埋前作彩蛋以保 10% 赞粉比）")

    # 6. 风格突变高潮校验
    style_shifts = [s for s in shots if s.get("style_mode") and s.get("style_mode") != "ps2_gta"]
    if not style_shifts:
        stops.append("全片缺少风格突变高潮镜（style_mode != 'ps2_gta'），结尾爆发力与过审安全性不足")

    # 7. 逐镜台词字速、字幕长度、过审安全校验
    for idx, s in enumerate(shots, 1):
        sid = s.get("id", f"S{idx:02d}")
        dur = float(s.get("duration_sec", 0))
        if dur <= 0 or dur > 12:
            stops.append(f"{sid}: 单镜时长 {dur}s 异常（单次生成镜头建议 1.5–10s）")
        en = s.get("dialogue_en", "")
        zh = s.get("dialogue_zh", "")
        if en:
            words = count_en_words(en)
            wps = words / max(dur, 0.5)
            if wps > 3.4:
                stops.append(f"{sid}: 英文台词 {words} 词 / {dur}s（{wps:.1f} 词/秒 > 3.4 上限），AI 必快进崩口型，请拆镜或删词")
            elif wps > 2.8:
                warns.append(f"{sid}: 英文台词语速偏快（{wps:.1f} 词/秒），建议控制在 2.6 词/秒内")
            if len(en) > 68:
                warns.append(f"{sid}: 英文字幕 {len(en)} 字符偏长，3:4 竖屏可能折行，建议拆成 2 句")
        if zh and count_zh_chars(zh) > 22:
            warns.append(f"{sid}: 中文字幕偏长（{zh}），建议剪映内拆成两拍出现（每拍 ≤ 16 字）")

        visual_blob = f"{s.get('visual_prompt_en', '')} {s.get('action_zh', '')}"
        for pat, msg in UNSAFE_PATTERNS:
            if re.search(pat, visual_blob):
                if not s.get("censorship_metaphor"):
                    stops.append(f"{sid}: {msg}（若已做安全转译，请在镜头中标明 censorship_metaphor）")

    # 8. 发布包装校验
    pub = ep.get("publish_kit", {})
    if not pub.get("cover_headline") or not pub.get("douyin_caption"):
        warns.append("publish_kit 缺少封面大字或抖音发布文案")

    return stops, warns


def main() -> int:
    if len(sys.argv) < 2:
        print("用法：python3 scripts/validate_script.py <episode.json>")
        return 1
    path = Path(sys.argv[1])
    ep = json.loads(path.read_text(encoding="utf-8"))
    stops, warns = validate(ep)

    meta = ep.get("meta", {})
    shots = ep.get("shots", [])
    total = sum(float(s.get("duration_sec", 0)) for s in shots)
    print(f"=== 剧本门禁质检：{meta.get('title_zh', path.name)} ===")
    print(f"分镜数：{len(shots)} 镜 | 预计总时长：{total:.1f}s | 平均单镜：{total/max(len(shots),1):.2f}s | 画幅：{meta.get('aspect_ratio','?')}")
    for s in stops:
        print(f"[STOP 拦截] {s}")
    for w in warns:
        print(f"[WARN 提醒] {w}")
    if not stops and not warns:
        print("[PASS] 全部 8 项硬门禁通过，可直接进入 compile_prompts.py 编译。")
        return 0
    if not stops:
        print(f"[PASS WITH WARNS] 0 条硬拦截，{len(warns)} 条优化建议。")
        return 0
    print(f"[FAILED] 共 {len(stops)} 条硬拦截，请先修改剧本再花钱出片。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
