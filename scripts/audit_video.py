#!/usr/bin/env python3
"""成片节奏、画幅与音频响度自动体检脚本（对标「红色毛线球」三条爆款基准线）。

依赖：系统已安装 ffprobe 与 ffmpeg（macOS 可 brew install ffmpeg）。
用法：
    python3 scripts/audit_video.py path/to/video.mp4
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path


def probe_video(path: Path) -> dict:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
            "-of", "json", str(path),
        ],
        text=True,
    )
    info = json.loads(raw)
    vstream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = float(info.get("format", {}).get("duration", 0))
    w, h = int(vstream.get("width", 0)), int(vstream.get("height", 0))

    scene_out = subprocess.check_output(
        ["ffmpeg", "-i", str(path), "-filter:v", "select='gt(scene,0.28)',showinfo", "-f", "null", "-"],
        stderr=subprocess.STDOUT, text=True, errors="ignore",
    )
    cuts = [float(m.group(1)) for m in re.finditer(r"pts_time:([0-9.]+)", scene_out)]

    # 合并 <0.45s 闪烁切镜，得到叙事镜头序列，同时单独统计最后 18 秒高潮切镜密度
    times = [0.0] + cuts + [dur]
    merged = [0.0]
    for t in times[1:]:
        if t - merged[-1] >= 0.45:
            merged.append(t)
    if dur - merged[-1] > 0.1:
        merged.append(dur)
    shot_durs = [merged[i + 1] - merged[i] for i in range(len(merged) - 1)]
    finale_cuts = [t for t in cuts if t >= max(0.0, dur - 18.0)]

    vol_out = subprocess.check_output(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.STDOUT, text=True, errors="ignore",
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)", vol_out)
    max_m = re.search(r"max_volume:\s*([-\d.]+)", vol_out)

    return {
        "file": path.name,
        "width": w,
        "height": h,
        "ratio": round(w / h, 3) if h else 0,
        "duration": round(dur, 2),
        "raw_cuts": len(cuts),
        "narrative_shots": len(shot_durs),
        "asl": round(statistics.mean(shot_durs), 2) if shot_durs else 0,
        "median_shot": round(statistics.median(shot_durs), 2) if shot_durs else 0,
        "finale_cuts_last_18s": len(finale_cuts),
        "mean_db": float(mean_m.group(1)) if mean_m else None,
        "max_db": float(max_m.group(1)) if max_m else None,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("用法：python3 scripts/audit_video.py <video1.mp4> [video2.mp4 ...]")
        return 1
    for arg in sys.argv[1:]:
        p = Path(arg)
        m = probe_video(p)
        print("=" * 60)
        print(f"成片体检：{m['file']} ({m['width']}x{m['height']}, ratio={m['ratio']})")
        print(f"  总时长：{m['duration']}s | 叙事镜头：{m['narrative_shots']} | 总切点：{m['raw_cuts']}")
        print(f"  平均单镜 ASL：{m['asl']}s（中位 {m['median_shot']}s）| 尾段 18s 切点数：{m['finale_cuts_last_18s']}")
        print(f"  音频响度：均值 {m['mean_db']} dB / 峰值 {m['max_db']} dB")

        notes = []
        if abs(m["ratio"] - 0.75) > 0.03:
            notes.append(f"WARN 画幅非 3:4（当前 {m['ratio']}），双人同框构图容易被裁")
        if m["asl"] > 3.8:
            notes.append(f"WARN 节奏偏慢（ASL={m['asl']}s，爆款基准 2.6–3.2s），建议剪掉首尾空镜气口")
        if m["mean_db"] is not None and m["mean_db"] < -24.0:
            notes.append(f"WARN 音量偏小（{m['mean_db']} dB），建议剪映导出前响度提到 -20 dB 左右")
        if m["finale_cuts_last_18s"] < 4:
            notes.append("INFO 尾段 18 秒切镜偏少，检查高潮爆点是否足够干脆")
        if not notes:
            print("  判定：[PASS] 画幅、切镜节奏与音频响度全面达标爆款基准线！")
        else:
            for n in notes:
                print(f"  - {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
