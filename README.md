# douyin-ai-skit-factory

抖音 AI 搞笑短剧「3 条起号」全流程 Skill：定位、选题、剧本、分镜、提示词编译、剪映双语字幕、成片体检、发布后数据复盘。

来源：对一个「3 条作品、1.9 万粉、19.3 万赞」的抖音 AI 账号逐帧拆解后沉淀的方法（PS2 低多边形画风 + 美式英语原声 + 双语热梗字幕 + 3:4 竖屏 + 尾段切 2D/像素画风过审）。

## 怎么用

### 方式一：当 Skill 用（Antigravity / Codex / Cursor 等）
把整个文件夹复制到你的 skills 目录，例如 `~/.agents/skills/douyin-ai-skit-factory/`，然后对话里说：
> 用 douyin-ai-skit-factory 帮我做一集《xxx》的抖音 AI 短剧

### 方式二：直接跑脚本（只需 Python 3，无第三方依赖）
```bash
# 1. 剧本门禁：拦截缺钩子、英文词速过快、低俗词、字幕折行等问题
python3 scripts/validate_script.py examples/case1_famicom.json

# 2. 编译：角色定妆词 + 逐镜视频提示词（seedance / kling / veo）+ 剪映双语 .srt + 发布包
python3 scripts/compile_prompts.py examples/case1_famicom.json --target seedance --out ./build/ep01

# 3. 成片体检（需要 ffmpeg）：画幅、镜头节奏、尾段切镜密度、响度
python3 scripts/audit_video.py 成片.mp4

# 4. 发布后 24h / 72h 数据复盘
python3 scripts/review_metrics.py --views 120000 --likes 4500 --comments 260 --shares 880 \
  --favorites 390 --completion 0.24 --fans_before 500 --fans_after 920 --duration 110
```

## 目录
- `SKILL.md`：7 步标准流程
- `references/`：画风规范、钩子与升级结构、工具链
- `scripts/`：4 个脚本
- `examples/`：3 个原创案例剧本 JSON（《偷玩红白机》《黑网吧包夜》《带薪摸鱼大师》）
- `build/`：上述案例编译出的提示词与双语字幕样例

## 说明
指标基准（赞粉比约 10%）来自对该账号公开主页数据的计算；模型选择（即梦 Seedance / Veo / 可灵 / Muse Video 等）请按自己的账号与地区决定。

MIT License
