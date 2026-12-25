---
name: douyin-ai-skit-factory
description: >-
  End-to-end Douyin/TikTok AI retro-3D comedy short-drama account launch and
  production Skill. Reverse-engineered from the 3-video / 19K-follower /
  193K-like viral formula (PS2/GTA retro visual lock + English dub / bilingual
  slang subtitles + 3-stage escalation + censorship-safe style-shift climax).
  Covers positioning, topic ideation, scripting, shot-by-shot storyboarding,
  multi-model prompt compilation (Seedance/Kling/Veo), edit pacing QA, and
  post-publish Douyin metrics review.
---

# Douyin AI Skit Factory（3 条起号全流程导演 Skill）

本 Skill 将「3 条视频起号 1.9 万粉、赞粉比近 10%」的爆款打法封装为可直接执行的 **7 步工业化闭环**，配套 4 个零依赖 Python 脚本，可直接检验剧本、编译多模型视频提示词、生成剪映双语 SRT 字幕、用 `ffmpeg` 体检成片节奏，并复盘发布数据。

## 目录与配套资产

- `references/style_bible.md`：PS2/GTA × 中式 90 后视觉锁死规范、声音分层、双语字幕与过审替换表
- `references/hook_and_escalation.md`：前 3 秒钩子公式、四拍戏剧升级结构、跨集连载彩蛋库
- `references/tool_chains.md`：即梦 Seedance / 可灵 / Google Flow (Veo 3) / 剪映三档实操工具链与避坑
- `scripts/validate_script.py`：剧本与分镜 JSON 门禁质检器（防超速棒读、防缺钩子、防审核踩雷）
- `scripts/compile_prompts.py`：一键编译多模型分镜提示词（`seedance` / `kling` / `veo`）+ 剪映双语 `.srt` + 发布素材包
- `scripts/audit_video.py`：`ffprobe`/`ffmpeg` 成片节奏与响度自动体检（对标爆款基准线）
- `scripts/review_metrics.py`：抖音发布后 24h/72h 赛马数据诊断与下一集迭代动作

---

## 7 步标准执行流程

### Step 1｜账号定位与最小连载宇宙建档（IP Canon）
先锁定“**2 主角 + 1 固定主场景 + 1 高识别视觉锚点 + 2 句固定口头禅**”，切忌每集换人设：
1. **双主角互补模板**：
   - 角色 A（鬼点子策划者）：瘦高、戴反扣帽/标志校服、表情冷面反差（坏笑/死鱼眼/漫画颜艺）。
   - 角色 B（高情绪受气包）：壮实/鲜明撞色服装（如红球衣）、易轻信、嗓门大、破防反应极度夸张。
2. **视觉风格指纹**：主动选用 **PS2 / 2004 怀旧 3D 游戏过场画风**（低多边形、暖黄斜阳光、复古材质），把 AI 写实瑕疵转化为“怀旧游戏感”护城河；画幅默认锁死 **`3:4` 竖屏**（保双人同框不切脸）。
3. **听觉与字幕指纹**：全片采用**高表现力美式英语原声 + 上中下英双语字幕**（中文字幕必须做国内热梗意译，如 `Godfather`→`义父`、`Big Fool`→`扎啤`）。

### Step 2｜高共鸣选题筛选（3 维打分 ≥ 12/15 才立项）
动笔前先按以下 3 项逐项打 1–5 分（详见 `references/hook_and_escalation.md`）：
- **集体记忆密度（1–5）**：是否命中 90/00 后或打工人一秒懂的共同痛点/童年作死记忆（如炸狗盆、摸电视后盖、黑网吧、带薪摸鱼）？
- **动作可视化与反差（1–5）**：前 5 秒有没有高识别道具或流行文化客串（如老白/迈特凯/墨菲斯）能一眼留住人？
- **高潮突变潜力（1–5）**：结局能不能切进一种**100% 过审且极其炸裂的 2D/像素/漫画视觉奇观**？

### Step 3｜四拍剧本创作与结构化 JSON 编写
按 `references/hook_and_escalation.md` 写出 90–150 秒四拍剧本，并保存为结构化 `<episode>.json`：
1. **冷开场 + 契诃夫之枪（0–15s）**：3 秒抛出核心危机/禁忌道具，15 秒内埋下一句必回收的警告台词。
2. **连载彩蛋 + 信息差起势（15–55s）**：顺嘴提一句上一集的惨痛教训（拉升老粉赞粉比），同时制造观众知道、角色不知道的喜剧误会链。
3. **密闭/极压升级（55–120s）**：让角色陷入进退两难的荒诞绝境，台词情绪逐句抬升。
4. **风格突变收口（最后 15–20s）**：从 3D PS2 瞬间炸裂切换至 2D 迷幻动画 / 8-bit 像素 / 漫画分格，字面级回收开场伏笔，干脆截断留白。

### Step 4｜运行剧本硬门禁质检（不通过不生图）
在花一分钱抽卡前，必须先运行本地脚本拦截 6 类烧钱废片坑（前 3 秒无钩子、单镜台词超字速导致口型崩坏、缺连载彩蛋、双语字幕折行遮脸、低俗暴力词未做安全视觉转译）：
```bash
python3 scripts/validate_script.py path/to/episode.json
```

### Step 5｜资产锁脸 + 一键编译多模型提示词与双语 SRT
质检退出码为 `0` 后，运行编译器一次性输出角色三视图提示词、逐镜视频提示词、剪映双语字幕与发布文案包：
```bash
python3 scripts/compile_prompts.py path/to/episode.json --target seedance --out ./build/ep01
# 支持切换目标引擎：--target seedance | kling | veo
```
生产顺序铁律：**先出角色与主场景参考图（锁定服装与脸）→ 再逐镜挂载参考图出 3:4 视频 → 风格突变高潮段单独切风格词出片**。

### Step 6｜剪映精剪与 `ffmpeg` 节奏/响度体检
将全部生成片段导入剪映：
1. 粗剪砍掉所有 AI 首尾停顿气口，常规叙事段平均镜头控制在 **2.4–3.2 秒**，高潮爆发段加速至 **0.3–0.8 秒/镜**。
2. 整轨铺入统一的复古 Funk / G-Funk 律动 BGM（对话时压低至 `-22 dB` 左右，转场与高潮推起），叠经典喜剧 SFX（急刹、耳光、尖叫、叮声）。
3. 导入脚本生成的 `03_bilingual_subtitles.srt`，核对每句口型与断句。
4. 导出成片后运行自动体检脚本，确认画幅、切镜节奏与响度全部达标：
```bash
python3 scripts/audit_video.py path/to/final_export.mp4
```

### Step 7｜发布包装与 24h/72h 数据复盘迭代
1. **封面与标题铁律**：封面选全片最具“反差表情/流行梗”的单帧，配黄红撞色 2 行大字（主冲突词 + 悬念警示句）；文案采用“**节点/人话问候 + 当前精准粉丝数报数**”（例如 `xx快乐，我的 N 位看官老爷`）+ 必挂平台活动标签（如 `#AI创作浪潮计划`）与题材标签（`#90后 #搞笑 #AI动画`）+ 勾选 AI 创作声明。
2. **发布后 24h / 72h 运行数据诊断脚本**，精准定位掉量环节并决定下一集改哪里：
```bash
python3 scripts/review_metrics.py \
  --views 120000 --likes 4500 --comments 260 --shares 880 --favorites 390 \
  --completion 0.24 --fans_before 500 --fans_after 920 --duration 110
```
