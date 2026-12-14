# Creation Skill Creator（面向特效师与创作者的 Skill 制作器）

![Creation Skill Creator 总览封面](assets/readme/hero-banner.png)

> **哪怕你从没写过代码或 Skill，也能在 Claude Code / Codex / Cursor / Antigravity 里自由发挥创意——把你的特效样片、手绘风格、排版模板、滤镜算法或 3D 动效打磨成高质量、且能直接导入端内 AI Agent 正常加载消费的标准 Skill。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 目录

- [一、这是什么？能帮你解决什么问题？](#一这是什么能帮你解决什么问题)
- [二、3 分钟安装指南（按外部 AI Agent 分类）](#二3-分钟安装指南按外部-ai-agent-分类)
- [三、保姆级使用流程（特效师只需做 3 件事）](#三保姆级使用流程特效师只需做-3-件事)
- [四、5 个完整实战案例（附直接可复制的话术）](#四5-个完整实战案例附直接可复制的话术)
  - [案例 1：手绘涂鸦 / 贴纸特效师（模型 + 原像素锁定混合）](#案例-1手绘涂鸦--贴纸特效师模型--原像素锁定混合)
  - [案例 2：动态海报 / AE 动效师（纯代码 60fps 3D 短视频）](#案例-2动态海报--ae-动效师纯代码-60fps-3d-短视频)
  - [案例 3：平面 / 杂志排版设计师（纯代码零抽卡出图）](#案例-3平面--杂志排版设计师纯代码零抽卡出图)
  - [案例 4：艺术海报 / 视觉风格设计师（原生图像模型重绘）](#案例-4艺术海报--视觉风格设计师原生图像模型重绘)
  - [案例 5：互动玩法 / 数据可视化创作者（图视频主交付 + 可选交互 HTML）](#案例-5互动玩法--数据可视化创作者图视频主交付--可选交互-html)
- [五、避坑速查：端内不能加载或会拦截的 7 类问题](#五避坑速查端内不能加载或会拦截的-7-类问题)
- [六、内置 3 个零依赖脚本用法与输出示例](#六内置-3-个零依赖脚本用法与输出示例)
- [七、常见问题 FAQ](#七常见问题-faq)
- [八、仓库目录结构](#八仓库目录结构)

---

## 一、这是什么？能帮你解决什么问题？

很多特效师和创意设计师有非常棒的视觉审美与玩法灵感，但在把作品做成 AI Skill 时经常卡在三个地方：

1. **不知道 Skill 应该怎么写**：只把一堆提示词塞进文档，换一张照片就翻车（比如大头自拍被硬套全身模板、人脸被画变形、多张图疯狂撞款）。
2. **以为做 Skill 只能写生图/生视频提示词**：其实很多高质感玩法（如杂志留白手写字、数据动态图表、3D 空间文字动效、复古像素滤镜、原图人脸 100% 锁定拼贴）用**代码渲染**或**模型 + 代码混合**效果更稳、零抽卡、文字绝不错拼。
3. **端外跑得好好的，导入端内却过不了审或报错**：比如引用了外链字体 CDN、脚本要求运行时 `pip install`、把文档放错了目录、或者做了纯网页却没有独立的图片/视频交付流程。

**`creation-skill-creator` 就是专门帮外部创作者解决这三个问题的：**
- **创意完全自由**：不局限于生图/生视频模型，覆盖纯代码出图、纯代码出视频（`ffmpeg` / `Canvas` / `Three.js` / `HyperFrames`）、抠图合成、原生模型以及复合交互形态，并支持任意自由组合。
- **先打磨出真实效果再打包**：引导你的 AI Agent 先拿测试照片跑出真实成品给你亲眼看，调到你满意再固化为 Skill。
- **端外提前跑完 7 项端内准入预检**：自带零依赖 Python 预检与打包脚本，在本地就能提前发现并修掉所有会导致端内加载或审核失败的问题。

---

## 二、3 分钟安装指南（按外部 AI Agent 分类）

选择你正在使用的 AI Agent，复制下面对应的一行命令执行即可（无需安装任何 Python/Node 第三方依赖）：

### 方式 A：命令行一键安装（推荐）

| 你使用的 AI Agent | 安装命令（全局可用） | 仅当前项目可用 |
| :--- | :--- | :--- |
| **Claude Code** | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git ~/.claude/skills/creation-skill-creator` | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .claude/skills/creation-skill-creator` |
| **Codex** | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git ~/.codex/skills/creation-skill-creator` | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .agents/skills/creation-skill-creator` |
| **Cursor / Antigravity / 其他支持 `.agents/skills` 的 Agent** | — | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .agents/skills/creation-skill-creator` |

> 日后更新最新版，只需进入该目录运行 `git pull` 即可。

### 方式 B：不敲命令，直接让你的 AI Agent 帮你装

打开你的 AI Agent 对话框，直接发送：

```text
请帮我把这个仓库安装到当前项目的 Skill 目录（如 .agents/skills/creation-skill-creator 或 ~/.claude/skills/creation-skill-creator）：
https://github.com/guangyuniu8023-arch/creation-skill-creator
安装好后告诉我一声，我要用它来做一个创作类 Skill。
```

---

## 三、保姆级使用流程（特效师只需做 3 件事）

装好以后，你完全不需要懂 JSON、沙箱或工程架构，按下面 5 步自然对话就行（其中 **AI 自动包办工程、预检与打包**）：

![特效师与 AI Agent 五步协作流程](assets/readme/workflow-5steps.png)

1. **发参考与提要求（你来做）**：把你做的样片图/视频、贴纸或字体素材发给 AI，用自然语言说清“想让普通用户上传什么、得到什么效果、绝对不能变形的地方”。
2. **对齐视觉与保真底线（AI 引导）**：AI 会先帮你总结特效风格、适用/禁忌景别（如大头照怎么处理、全身照怎么处理），并自动选择最稳的技术路线（纯代码 / 代码视频 / 抠图混合 / 原生模型）。
3. **实图看样张并打磨（你来审效果）**：让 AI 先用 2～3 张不同景别的测试照片（大头自拍、全身站立、背景杂乱图）跑出实际效果给你看，像改设计稿一样提出调整意见直到满意。
4. **一键固化与 7 项准入预检（AI 自动完成）**：AI 调用 `init_skill.py` 整理标准结构（全部资源收口到 `references/`、`assets/`、`scripts/`）、内嵌开源字体与静态素材，并运行 `validate_skill.py` 完成 7 项端内准入扫描。
5. **清洁打包交付（AI 自动完成）**：预检 0 报错后，AI 运行 `package_skill.py` 自动清理缓存与调试文件，输出干净可直接导入/分享的 `.zip` 压缩包与校验摘要。

---

## 四、5 个完整实战案例（附直接可复制的话术）

下面 5 个案例覆盖了特效师最常见的 5 类真实创作场景——**不局限于生图/生视频模型**。你可以先看整体效果与技术路线对照，再直接复制对应的话术模板，替换成你自己的样片和想法发给 AI Agent：

![5 大实战案例视觉总览](assets/readme/cases-showcase.png)

---

### 案例 1：手绘涂鸦 / 贴纸特效师（模型 + 原像素锁定混合）

**适合谁**：擅长画手绘涂鸦、毛绒蜡笔、可爱贴纸、节日装饰的特效师，最痛的点是“生图模型老是把用户人脸画变形，而且用户发 4 张图全给你套同一棵圣诞树”。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我把附件里的 6 张手绘涂鸦样片做成一个端内可消费的 Skill：
1. 风格要保持样片里的毛绒蜡笔质感，留白克制，70%~85% 原照片保持干净；
2. 必须 100% 锁死原图人物的五官、肤色和衣服像素，不能让模型顺手美颜或改脸；
3. 不能一套模板通吃：大头自拍绝对不能画绕身线条或头顶星，全身照和半身照要按姿势选不同款式；
4. 用户一次发多张照片时，要自动搭配不同主元素和英文短语，不能撞款；
5. 请先拿我的 3 张测试照跑出样片给我看效果，满意后再帮我固化成端内合规 Skill 并打包。
```

**AI Agent 会自动帮你完成什么**：
- 自动选用 `hybrid-media`（模型绘制 + 确定性像素恢复）路线；
- 写出按景别与姿态分流的决策树（近景特写自动切光斑/角落词，全身站立用绕身主款，远景用外框守护），并建立“闭集元素白名单”杜绝乱画无关物体；
- 配套像素级原图恢复脚本（对齐配准 + 去色偏 + 检测人脸 100% 覆回原图像素）并隔离调试图，确保只交付 1 对 1 最终成品；
- 跑通 `validate_skill.py --target inapp` 与打包，导入端内即用。

---

### 案例 2：动态海报 / AE 动效师（纯代码 60fps 3D 短视频）

**适合谁**：做商业海报、3D 空间文字、歌词/词云卡点视频、动态片头的动效师。不想依赖生视频模型“抽卡崩文字”，希望中英文字体锐利、人物零变形、镜头丝滑可控。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「3D 空间文字动态海报短视频」Skill，目标是在端内正常加载消费：
1. 用户上传 1 张人像或商品图，不调用生视频模型，用确定性代码渲染成 1080×1920 竖屏 60fps MP4；
2. 先用宿主现成抠图把主体拆成前景层（100% 保留原图像素零变形），大标题插在主体背后形成前后夹心 3D 遮挡，卖点短句悬浮在主体前方，带轻微推拉视差和侧转立体展开；
3. 画面遵循极简留白，只放顶部主标题、1 组侧边卖点、右下中文主标语，不要塞满四角，也不要在画面里写 1080P/60FPS 这种参数词；
4. 全部中英文字体都要内置开源字体并检查缺字，不能有任何外网 CDN；
5. 每次渲染同时导出一张 6 帧关键节点质检联系表，方便先私下验图再发布最终 MP4。
```

**AI Agent 会自动帮你完成什么**：
- 自动选用 `code-to-video` 路线（支持本地 `ffmpeg` 单命令出片，缺少本地编码器时自动导出零外链 HyperFrames 工程无缝衔接云渲染）；
- 内置离线开源中英文字体（附 OFL 许可）+ 零依赖 Unicode `cmap` 缺字检查器 + `assets/js/timeline-runtime.js` 离线确定性时间轴；
- 严格遵循 `references/`、`assets/`、`scripts/` 三目录规范，并写明“私下读联系表质检 → 仅发布唯一 MP4 成片，绝不用网页卡片代替视频”。

---

### 案例 3：平面 / 杂志排版设计师（纯代码零抽卡出图）

**适合谁**：做杂志留白排版、手写日记卡片、拍立得边框、信息图/数据卡片的设计师，追求**绝对精准的文字拼写、秒级稳定出图、100% 不调生图模型**。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「杂志感留白 + 手写笔记海报」Skill，要求端内可用：
1. 完全不用生图模型，纯 Python（Pillow + NumPy）确定性渲染 3:4 高清 PNG；
2. 照片放在米白纸纹上，配轻微手绘铅笔框线、手写感英文短句（支持圆圈标记和下划线）、自动根据局部底色明暗切换深墨/浅色笔触；
3. 文字绝对不能压到人脸或主体核心区，如果文字太长留白不够，优先精简行数而不是把字缩到看不清；
4. 全部手写字体和纸纹都离线放进 assets/，附一个离线回归自检脚本，确保在不同机器上渲染效果完全一致。
```

**AI Agent 会自动帮你完成什么**：
- 自动选用 `code-to-image` 路线，并在 `SKILL.md` 明确禁用生图模型；
- 把所有字体与纸纹放入 `assets/` 并补齐开源字体许可证，写出 `scripts/render.py`（纯 Pillow + NumPy，无额外下载依赖）和 `scripts/selftest.py`；
- 先拿 3 张不同构图（横图、竖图、近景人像）测试排版可读性与 400px 缩略图效果，通过 7 项预检后一键打包。

---

### 案例 4：艺术海报 / 视觉风格设计师（原生图像模型重绘）

**适合谁**：擅长水彩、波普丝网、版画、油画、Y2K 撞色拼贴等整体风格重构的设计师，最怕 AI 做成“把原图居中贴上去再套个廉价滤镜”。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我把附件里的 5 张复古丝网波普海报参考图做成端内可用的艺术海报 Skill：
1. 必须输出 3:4 竖版海报，不能照抄原图构图，要做有意识的裁切、留白、局部虚边消隐入底和视觉层级；
2. 配色从用户每张原图里重新提取，保留能认出原主体的关键特征和标志色，不要每张都套死同一套红蓝配色；
3. 画面上配 1 个简短有力的英文主标题和最多 2 组辅助微排版，禁止出现乱码、假水印、假日期或多余相框；
4. 请帮我把风格语法、版式系统和字体规则拆分到 references/，主 SKILL.md 保持精炼清晰。
```

**AI Agent 会自动帮你完成什么**：
- 自动选用 `model-image` 路线（不强行写无用脚本，保持轻量敏捷）；
- 搭建“读图建 Source Map → 强制输出契约 → 拆分 `references/style-system.md` 与 `references/layout-system.md` → 缩略图验收 + 最多 1～2 次定向修正”的完整体系；
- 校验 `SKILL.md` 显式链接全部参考文档、无外部依赖，直接通过全部 7 项准入检查。

---

### 案例 5：互动玩法 / 数据可视化创作者（图视频主交付 + 可选交互 HTML）

**适合谁**：想做“互动抽卡、性格诊断卡、音乐节拍可视化、年度数据回顾”等交互创意的创作者。需要注意：**端内要求 Skill 必须至少具备一条独立完整的图片或视频交付流程，纯网页/纯小游戏会被拦截。**

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「年度歌单/情绪色卡生成」Skill，要在端内正常过审并消费：
1. 主流程：根据用户输入的关键词或上传的封面图，通过本地离线脚本直接渲染出一张可直接保存分享的 3:4 高清色卡海报 PNG（或 8 秒动态展示 MP4）；
2. 可选扩展：如果用户明确想要可点击切换曲风和配色的交互版，再额外交付一个 100% 离线、适配 320/390px 手机竖屏的交互 HTML 页面（包体控制在 10MB 以内）；
3. 不能有任何外网请求、外部 API 或第三方登录，先帮我跑出测试海报图验收后再打包。
```

**AI Agent 会自动帮你完成什么**：
- 自动选用 `dual-media-html` 双轨路线；
- 把高清 PNG（或 MP4）做成完全独立、不依赖网页即可跑通的主交付流程（顺利通过端内准入第 5 条），再把离线手机交互 HTML 清晰拆分为可选扩展；
- 用 `validate_skill.py --target inapp` 自动校验独立媒体交付、零外链 CDN、零外部接口与完整路径。

---

## 五、避坑速查：端内不能加载或会拦截的 7 类问题

导入端内前，平台会对 Skill 包做安装前静态准入校验。`creation-skill-creator` 已把全部 7 条红线做成自动预检，供你提前避坑：

![端内 7 项准入红线与本地自动预检](assets/readme/admission-7gates.png)

| 准入编号 | ❌ 会导致拦截或端内跑不通的做法 | ✅ 正确做法 |
| :--- | :--- | :--- |
| **R1 外部接口** | 主流程必须调外部商业 API/第三方服务，没有替代方案 | 主流程只用平台已有能力或包内本地代码；外部增强设为可跳过的可选分支 |
| **R2 额外下载** | 要求运行时 `pip install` / `npm install` / 联网下模型权重，或无条件 `import torch` | 字体、贴纸、音频、JS 运行时全部随包放进 `assets/`；Python 仅用标准库 + `Pillow` + `NumPy`（可选库用 `try/except` 降级） |
| **R3 第三方登录** | 要求用户先登录外部网站账号、配 Cookie 或做 OAuth 授权 | 全部输入仅来自用户端内直接上传的素材或文本 |
| **R4 外部网站/CDN** | HTML/CSS/SVG 引用 Google Fonts、jsDelivr、unpkg 等外链，或必须抓外部网页 | 100% 离线零外链，字体与脚本全部本地随包提供 |
| **R5 缺少图/视频主流程** | 只产出纯网页、纯小游戏、纯文本或办公工具，没有独立图片/视频交付 | 至少具备一条独立完整的图片（PNG/JPG）或视频（MP4）交付流程；用 HTML/Three.js/Python 渲染图片或视频完全合规 |
| **R6 非标准 Skill** | 只丢一个普通代码仓库/README，缺少 `SKILL.md` frontmatter 或留有未完成占位符 | 根目录具备标准 `SKILL.md`（合法 `name` + `description`）与清晰可执行流程 |
| **R7 缺失文件/目录越界** | 引用了包里不存在的文件，或把资源放进 `docs/`、`prompts/`、`templates/` 等非标准目录 | 全部附属资源严格放在 **`references/`、`assets/`、`scripts/`** 三个目录，并在 `SKILL.md` 写出完整相对路径；多子 Skill 仓库各子目录完全独立，不用 `../` 跨目录引用 |

---

## 六、内置 3 个零依赖脚本用法与输出示例

本 Skill 自带 3 个仅用 Python 3 标准库编写的本地脚本（macOS / Linux / Windows 通用，AI Agent 会自动调用，你也可以手动运行）：

### 1. 初始化标准骨架：`scripts/init_skill.py`

```bash
python3 creation-skill-creator/scripts/init_skill.py \
  --name my-effect-poster \
  --archetype code-to-video \
  --target inapp \
  --out ./my-skills
```

- `--archetype` 可选：`code-to-image` | `code-to-video` | `hybrid-media` | `model-image` | `model-video` | `dual-media-html`
- `--target` 可选：`inapp`（默认，对齐端内 7 项准入） | `general`（纯通用跨 Agent）

### 2. 离线 7 项准入预检：`scripts/validate_skill.py`

```bash
python3 creation-skill-creator/scripts/validate_skill.py ./my-skills/my-effect-poster --target inapp
```

典型通过输出：

```text
Skill Validation: my-effect-poster (target=inapp)
  Status  : PASS (errors=0, warnings=0, files=10, size=48.2 KB)
  7-Gates : R1:PASS R2:PASS R3:PASS R4:PASS R5:PASS R6:PASS R7:PASS
```

> 支持追加 `--json` 输出结构化报告，或追加 `--strict` 将警告也视为阻断。

### 3. 预检 + 清洁打包：`scripts/package_skill.py`

```bash
python3 creation-skill-creator/scripts/package_skill.py ./my-skills/my-effect-poster --target inapp --manifest
```

打包前会强制先跑一遍 7 项预检（有任何 `ERROR` 会直接阻断并列出原因）；通过后自动剔除 `.git`、`.DS_Store`、`__pycache__`、`work/`、`outputs/` 等垃圾文件，生成确定性 `.zip` 与 `.manifest.json` 校验摘要：

```text
Packaged 'my-effect-poster' (target=inapp) -> /path/to/my-effect-poster.zip
  Files   : 10 (refs=2, scripts=2, assets=1)
  Size    : 19.4 KB zip (48.2 KB uncompressed)
  SHA-256 : 8a3f...
  7-Gates : R1:PASS R2:PASS R3:PASS R4:PASS R5:PASS R6:PASS R7:PASS
  Check   : PASS (errors=0, warnings=0)
```

---

## 七、常见问题 FAQ

**Q1：我完全不会写 Python 或 HTML 代码，也能用它做出代码渲染类特效 Skill 吗？**  
可以。你只需要提供参考图、样片视频、贴纸/字体素材和审美要求，由 Claude Code / Codex / Cursor 根据本 Skill 自动帮你写代码、跑测试样张给你看、按你的反馈迭代调优，最后自动预检打包。

**Q2：我想给海报或视频加自己喜欢的特殊中文字体，怎么处理才不会在端内变丑或出方框？**  
挑选允许分发/商用的开源字体（如 SIL OFL 1.1 协议的思源黑体、思源宋体、站酷字体等），把 `.ttf` / `.otf` 文件连同许可证（`OFL.txt`）一起放进 `assets/fonts/`。脚手架自带的 `scripts/check_font_glyphs.py` 会在渲染前自动校验 Unicode 覆盖率，避免出现缺字方框，且全程零外网请求。

**Q3：我想把 5 个同系列特效放进同一个 GitHub 仓库可以吗？**  
完全可以。端内支持单仓库多子 Skill 聚合导入，但请确保**每个子 Skill 各自是一个完整独立的子目录**（各有自己的 `SKILL.md` 与 `references/`、`assets/`、`scripts/`），严禁使用 `../` 跨子目录引用文件，并对每个子目录分别跑一遍 `validate_skill.py`。

**Q4：我也想让做出来的 Skill 在 Claude Code / Codex 里能直接跑，需要做两套吗？**  
不需要。本 Skill 默认生成的端内合规 Skill 全部采用清晰的能力级描述与标准目录结构，不绑定专有内部工具名——既能在端外 Agent 里直接测试和复用，也能导入端内正常加载消费。如果你明确只面向端外通用 Agent（例如不做图/视频交付），传 `--target general` 即可。

---

## 八、仓库目录结构

```text
creation-skill-creator/
├── SKILL.md                              # 核心入口：特效师友好 5 步工作流与规则总览
├── LICENSE                               # MIT 开源许可证
├── README.md                             # 本使用指南与 5 个实战案例
├── .gitignore
├── agents/
│   └── openai.yaml                       # 跨 Agent UI 元数据与默认触发提示
├── assets/
│   └── readme/                           # README 视觉图解与案例效果总览图（PNG）
├── references/
│   ├── inapp-admission-rules.md          # 端内 7 项准入红线与合规改法
│   ├── archetypes-and-patterns.md        # 6 类创作范式蓝图（支持自由组合）
│   ├── creative-craft-rules.md           # 创意品质与 8 条防翻车铁律
│   ├── inapp-runtime-contract.md         # 模式 1：端内沙箱环境、执行与交付契约
│   ├── general-agent-contract.md         # 模式 2：纯通用跨 Agent 契约
│   └── authoring-checklist.md            # 发布前 7 项预检与真实样本压测清单
└── scripts/
    ├── init_skill.py                     # 零依赖 6 范式脚手架生成器
    ├── validate_skill.py                 # 零依赖 7 项准入离线预检器
    └── package_skill.py                  # 零依赖预检 + 清洁打包脚本
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
