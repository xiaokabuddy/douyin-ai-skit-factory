#!/usr/bin/env python3
"""抖音发布后 24h / 72h 赛马数据复盘与下一集迭代诊断脚本。

对标基准线（源自「红色毛线球」3 条爆款真实数据）：
  - 赞粉比（新增粉 / 点赞）：标杆 9.0%–10.4%（普通搞笑号仅 0.5%–1.5%）
  - 90–150 秒剧情类完播率：> 15% 合格，> 22% 易进大流量池
  - 转发点赞比（转 / 赞）：> 15% 具备社交裂变势能（@兄弟看）

用法：
    python3 scripts/review_metrics.py \
      --views 120000 --likes 4500 --comments 260 --shares 880 --favorites 390 \
      --completion 0.24 --fans_before 500 --fans_after 920 --duration 110
"""
import argparse


def main() -> int:
    ap = argparse.ArgumentParser(description="Diagnose Douyin launch metrics against benchmark.")
    ap.add_argument("--views", type=int, required=True)
    ap.add_argument("--likes", type=int, required=True)
    ap.add_argument("--comments", type=int, default=0)
    ap.add_argument("--shares", type=int, default=0)
    ap.add_argument("--favorites", type=int, default=0)
    ap.add_argument("--completion", type=float, required=True, help="Completion rate as decimal, e.g. 0.22")
    ap.add_argument("--fans_before", type=int, required=True)
    ap.add_argument("--fans_after", type=int, required=True)
    ap.add_argument("--duration", type=float, default=100.0)
    args = ap.parse_args()

    new_fans = max(0, args.fans_after - args.fans_before)
    like_rate = args.likes / max(args.views, 1) * 100
    fan_per_like = new_fans / max(args.likes, 1) * 100
    share_to_like = args.shares / max(args.likes, 1) * 100
    comment_to_like = args.comments / max(args.likes, 1) * 100

    print("=== 抖音单集赛马复盘体检单 ===")
    print(f"播放：{args.views:,} | 赞：{args.likes:,} ({like_rate:.2f}%) | 评：{args.comments:,} | 转：{args.shares:,} | 藏：{args.favorites:,}")
    print(f"时长：{args.duration:.0f}s | 完播率：{args.completion*100:.1f}% | 新增粉：+{new_fans:,}（赞粉比 {fan_per_like:.2f}%）")
    print(f"互动结构：转赞比 {share_to_like:.1f}% | 评赞比 {comment_to_like:.1f}%")
    print("\n--- 精准诊断与下一集迭代动作 ---")

    # 完播诊断
    target_comp = 0.18 if args.duration >= 90 else 0.28
    if args.completion < target_comp:
        print(f"1. [完播偏低] 当前 {args.completion*100:.1f}% < 基准 {target_comp*100:.0f}%：检查前 5 秒是否磨蹭铺垫，砍掉前段说明白话，直接用反差客串或禁忌道具开场。")
    else:
        print(f"1. [完播健康] 当前 {args.completion*100:.1f}% 达到中长剧情爆池门槛，保持现有 2.5–3.2s 切镜节奏。")

    # 传播裂变诊断
    if share_to_like < 12.0:
        print("2. [社交裂变偏弱] 转赞比低于 12%：结尾缺少让人立刻转发给兄弟/同事的荒诞奇观，下集必须加一段 2D/像素风格突变高潮，并在置顶评论抛集体记忆暗号。")
    else:
        print("2. [裂变优秀] 转赞比达标，说明梗具备极强“@兄弟看”属性，直接把本集高赞评论区提到的童年场景做成下一集选题。")

    # 涨粉转化诊断
    if fan_per_like < 5.0:
        print(f"3. [赞粉比偏低] 当前 {fan_per_like:.2f}%（对标标杆 9%–10%）：观众看完笑完就划走了！下集必须在前 10 秒加跨集彩蛋（提上一集梗）、固定片尾悬念，并在发布文案加上「感谢我的 {args.fans_after} 位看官老爷」养成报数。")
    else:
        print(f"3. [涨粉极强] 赞粉比 {fan_per_like:.2f}% 已具备强 IP 追更心智，立刻锁定 3–5 天稳定周更节奏并做合集页。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
