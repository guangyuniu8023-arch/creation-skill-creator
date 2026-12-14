# Creation Skill Creator（面向特效师与创作者的 Skill 制作器）

![Creation Skill Creator 总览封面](assets/readme/hero-banner.png)

> **哪怕你从没写过代码或 Skill，也能在 Claude Code / Codex / Cursor / Antigravity 里自由发挥创意——先在端外把样片效果和脚本彻底打磨好，再一键固化成端内可直接执行、无需现场写代码的标准图片/视频创作 Skill。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 目录

- [一、这是什么？能帮你解决什么问题？](#一这是什么能帮你解决什么问题)
- [二、3 分钟安装指南（按外部 AI Agent 分类）](#二3-分钟安装指南按外部-ai-agent-分类)
- [三、保姆级使用流程（特效师只需做 3 件事）](#三保姆级使用流程特效师只需做-3-件事)
- [四、5 个完整实战案例（附直接可复制的话术）](#四5-个完整实战案例附直接可复制的话术)
  - [案例 1：手绘涂鸦 / 贴纸特效师（模型 + 原像素锁定混合）](#案例-1手绘涂鸦--贴纸特效师模型--原像素锁定混合)
  - [案例 2：动态海报 / AE 动效师（固定脚本 60fps 3D 短视频）](#案例-2动态海报--ae-动效师固定脚本-60fps-3d-短视频)
  - [案例 3：平面 / 杂志排版设计师（固定脚本纯代码零抽卡出图）](#案例-3平面--杂志排版设计师固定脚本纯代码零抽卡出图)
  - [案例 4：艺术海报 / 视觉风格设计师（原生图像模型重绘）](#案例-4艺术海报--视觉风格设计师原生图像模型重绘)
  - [案例 5：音画卡点 / 拼贴短视频创作者（固定脚本 + 内置 BGM 与词云动画）](#案例-5音画卡点--拼贴短视频创作者固定脚本--内置-bgm-与词云动画)
- [五、避坑速查：端内不能加载或会拦截的 7 类问题](#五避坑速查端内不能加载或会拦截的-7-类问题)
- [六、内置 3 个零依赖脚本用法与输出示例](#六内置-3-个零依赖脚本用法与输出示例)
- [七、常见问题 FAQ](#七常见问题-faq)
- [八、仓库目录结构](#八仓库目录结构)

---

## 一、这是什么？能帮你解决什么问题？

很多特效师和创意设计师有极佳的视觉审美与玩法创意，但在把作品做成端内 AI Skill 时经常踩三个坑：

1. **只写一堆提示词，换张图就翻车**：大头自拍被硬套全身模板、人脸被画变形、多张图疯狂撞款、画面太满或贴边就直接报错让用户换图。
2. **以为做 Skill 只能调生图/生视频模型**：其实大量高人气玩法（杂志留白手写字、60fps 3D 空间文字动效、双层拼贴祝福词云视频、复古像素滤镜、原图人脸 100% 锁定）靠**端外写死的固定 Python 脚本**就能在端内单命令稳定出片，零抽卡、文字绝不错拼。
3. **不了解端内当前版本的硬边界导致过不了审或跑不通**：
   - 端内当前版本**不支持交互 HTML 渲染与交付**（只交付图片 PNG/JPG 或视频 MP4）；
   - 端内 Agent **不能现场写代码、改脚本或写临时文件，只能执行 Skill 包里预先写好的固定脚本**（或调用原生图/视频能力）；
   - 存在外链 CDN、运行时 `pip install`、文件未放在 `references/` / `assets/` / `scripts/` 等问题会在安装前被直接拦截。

**`creation-skill-creator` 就是专门帮外部特效师解决这三个问题的：**
- **端外自由写代码打磨效果，端内单命令稳定消费**：覆盖 5 大实战创作范式（固定脚本出图、固定脚本出视频、模型+固定脚本混合、原生图像模型、原生视频模型），不局限于生图/生视频模型。
- **先跑真实样张满意再固化**：引导你的外部 AI Agent 先拿测试照片做出真实图片/视频给你验收，满意后再固化成包。
- **端外提前过完 7 项端内准入预检**：自带零依赖 Python 预检与打包脚本，在本地提前拦截交互 HTML、端内现场写代码、外链 CDN、缺失文件等所有隐患。

---

## 二、3 分钟安装指南（按外部 AI Agent 分类）

选择你正在使用的 AI Agent，复制下面对应的一行命令执行即可（无需安装任何 Python/Node 第三方依赖）：

### 方式 A：命令行一键安装（推荐）

| 你使用的 AI Agent | 安装命令（全局可用） | 仅当前项目可用 |
| :--- | :--- | :--- |
| **Claude Code** | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git ~/.claude/skills/creation-skill-creator` | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .claude/skills/creation-skill-creator` |
| **Codex** | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git ~/.codex/skills/creation-skill-creator` | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .agents/skills/creation-skill-creator` |
| **Cursor / Antigravity / 其他支持 `.agents/skills` 的 Agent** | — | `git clone https://github.com/guangyuniu8023-arch/creation-skill-creator.git .agents/skills/creation-skill-creator` |

> 日后更新最新版，进入该目录运行 `git pull` 即可。

### 方式 B：不敲命令，直接让你的 AI Agent 帮你装

打开你的 AI Agent 对话框，直接发送：

```text
请帮我把这个仓库安装到当前项目的 Skill 目录（如 .agents/skills/creation-skill-creator 或 ~/.claude/skills/creation-skill-creator）：
https://github.com/guangyuniu8023-arch/creation-skill-creator
安装好后告诉我一声，我要用它来做一个端内可消费的创作类 Skill。
```

---

## 三、保姆级使用流程（特效师只需做 3 件事）

装好以后，你完全不需要懂代码、JSON 或端内沙箱规范，按下面 5 步自然对话即可（**所有脚本开发、离线资产整理、7 项预检与打包都由外部 AI Agent 自动完成**）：

![特效师与 AI Agent 五步协作流程](assets/readme/workflow-5steps.png)

1. **发参考与提要求（你来做）**：把样片图/视频、贴纸、字体或 BGM 素材发给 AI，用大白话说清“想让用户上传什么、出什么图片或视频效果、绝对不能变形的地方”。
2. **对齐视觉基因与技术路线（AI 引导）**：AI 自动拆解风格、景别禁忌与保真底线，决定是做成**端外写死的固定脚本**（零抽卡出 PNG/MP4）还是**原生图/视频模型驱动**。
3. **端外先跑样张并打磨（你来审效果）**：让 AI 在本地先用 2～3 张不同景别的测试照片（大头自拍、全身站立、贴边/杂乱背景）跑出真实成片给你验收，像改设计稿一样迭代到满意。
4. **固化固定脚本 + 跑 7 项端内准入预检（AI 自动完成）**：AI 把全部逻辑固化进 `scripts/render.py`、把字体/纸纹/BGM 离线收口进 `assets/`、把规则拆分进 `references/`，再运行 `validate_skill.py` 完成 7 项准入扫描（确保零交互 HTML、零端内现场写代码、零外链 CDN）。
5. **清洁打包交付（AI 自动完成）**：预检 0 报错后，AI 运行 `package_skill.py` 自动剔除缓存与调试文件，输出可直接导入端内稳定消费的 `.zip` 压缩包与校验摘要。

---

## 四、5 个完整实战案例（附直接可复制的话术）

下面 5 个案例覆盖了当前端内版本**真实可稳定跑通**的 5 类高人气创作场景——**不局限于生图/生视频模型，且全部做到端内零现场写代码、只交付高清 PNG 或 MP4**。先看整体视觉对照，再直接复制对应话术模板替换成你的样片发给 AI Agent：

![5 大实战案例视觉总览](assets/readme/cases-showcase.png)

---

### 案例 1：手绘涂鸦 / 贴纸特效师（模型 + 原像素锁定混合）

**适合谁**：擅长画手绘涂鸦、毛绒蜡笔、可爱贴纸、节日装饰的特效师，解决“生图模型顺手改人脸、多张图疯狂撞款”的痛点。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我把附件里的 6 张手绘涂鸦样片做成一个端内可消费的 Skill：
1. 保持样片里的毛绒蜡笔质感，留白克制，70%~85% 原照片保持干净；
2. 必须 100% 锁死原图人物五官、肤色和衣服像素，不能让模型顺手美颜或改脸；
3. 不能一套模板通吃：大头自拍禁止画绕身线条或头顶星，全身和半身按姿势选不同款式；
4. 用户一次发多张照片时，自动分配不同主元素和短语，不能撞款；
5. 请先在本地拿 3 张测试照跑出样片给我看效果，满意后再把像素恢复脚本固化进 scripts/ 并跑完 7 项预检打包。
```

**AI Agent 会自动帮你完成什么**：
- 选用 `hybrid-media` 路线，在端外提前写好固定像素恢复脚本（对齐配准 + 去色偏 + 人脸强制 100% 覆回原图像素）放进 `scripts/`；
- 写出景别决策树、闭集元素白名单与多图统筹防撞款规则，端内只需执行单次编辑 + 包内固定脚本，严格 1 对 1 交付高清 PNG。

---

### 案例 2：动态海报 / AE 动效师（固定脚本 60fps 3D 短视频）

**适合谁**：做商业海报、3D 空间文字、产品悬浮动效、逐笔手绘生长视频的动效师。不想靠生视频模型抽卡崩文字，希望字形锐利、人物零变形、镜头丝滑。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「60fps 3D 空间文字动态海报」Skill，要求端内单命令稳定跑通：
1. 不调用生视频模型，在端外把 Python（Pillow + NumPy）逐帧 3D 透视渲染与 ffmpeg 编码脚本全部写死进 scripts/render.py，端内禁止现场写代码；
2. 用户上传 1 张人像或商品图，先用现成抠图拆前景（100% 锁原像素零变形），大标题插在主体背后形成前后夹心 3D 遮挡，卖点悬浮在前景，带推拉视差与 3D 侧转展开；
3. 画面遵循三区极简留白（顶部主标题 + 1 组侧边卖点 + 右下主标语），严禁把 1080P/60FPS 写进画面文案；
4. 全部开源中英文字体内置进 assets/fonts/ 并做缺字校验，零外网 CDN；
5. 单条固定命令同时产出 1080×1920 MP4 和一张 6 帧关键节点质检联系表，方便端内先私下验图再发布最终 MP4。
```

**AI Agent 会自动帮你完成什么**：
- 选用 `code-to-video` 固定脚本路线，在端外彻底写完拆层、背景多尺度修复、3D 透视运镜、`ffmpeg` 合流与 6 帧质检联系表导出；
- 端内 Agent 仅需看图填 `--config-json`、跑唯一固定命令、私下看联系表验收并发布唯一 MP4。

---

### 案例 3：平面 / 杂志排版设计师（固定脚本纯代码零抽卡出图）

**适合谁**：做杂志留白排版、手写日记卡片、拍立得边框、信息图/数据卡片、复古像素滤镜的设计师，追求**绝对精准的文字拼写、秒级出图、100% 不调生图模型**。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「杂志感留白 + 手写笔记海报」Skill，要求端内单命令出图：
1. 完全不用生图模型，在端外写死纯 Python（Pillow + NumPy）确定性渲染脚本放进 scripts/render.py，端内直接传 JSON 跑脚本出 3:4 高清 PNG；
2. 照片放在米白纸纹上，配手绘铅笔框线、手写感英文短句（支持圆圈标记和下划线）、自动按局部底色明暗切换深浅墨色；
3. 自动避让人脸与主体核心区，留白不够时精简文案行数而不是把字缩到看不清；
4. 全部手写字体和纸纹离线内置在 assets/，附端外回归自检脚本确保跨机器效果完全一致。
```

**AI Agent 会自动帮你完成什么**：
- 选用 `code-to-image` 固定脚本路线，严禁调用生图模型与端内现场改代码；
- 内置开源手写字体（附 `OFL.txt`）、Unicode 缺字校验与 `scripts/selftest.py`，先实跑多张边界照片验收后再打包。

---

### 案例 4：艺术海报 / 视觉风格设计师（原生图像模型重绘）

**适合谁**：擅长水彩、波普丝网、版画、油画、Y2K 撞色拼贴等整体风格重构的设计师，最怕 AI 做成“把原图居中贴上去再套个廉价滤镜”。

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我把附件里的 5 张复古丝网波普海报参考图做成端内可用的艺术海报 Skill：
1. 必须输出 3:4 竖版海报，不能照抄原图构图，要做有意识的裁切、留白、局部虚边消隐入底和视觉层级；
2. 配色从用户每张原图里重新提取，保留能认出原主体的关键特征和标志色，不要每张都套死同一套红蓝配色；
3. 画面上配 1 个简短有力的英文主标题和最多 2 组辅助微排版，禁止出现乱码、假水印、假日期或多余相框；
4. 把风格语法、版式系统和字体规则拆分到 references/，主 SKILL.md 保持精炼清晰。
```

**AI Agent 会自动帮你完成什么**：
- 选用 `model-image` 路线（纯文档 + 精选样片，无需写无用脚本）；
- 搭建“读图建 Source Map → 强制输出契约 → 拆分 `references/` → 缩略图验收 + 最多 1～2 次定向修正”的稳定体系。

---

### 案例 5：音画卡点 / 拼贴短视频创作者（固定脚本 + 内置 BGM 与词云动画）

**适合谁**：想做“双层拼贴祝福词云视频、年度关键词卡点 MV、歌词/金句弹出短视频”的创作者。**完全不依赖生视频模型**，把 BGM、词表、纸纹、中文字体和动画算法全部打进包内，用户任意上传一张照片就能 1 条固定命令直出音画同步短视频！

**直接复制给 AI Agent 的话术**：

```text
请使用 creation-skill-creator 帮我做一个「双层拼贴 × 祝福词云卡点短视频」Skill，端内单命令直接出 MP4：
1. 不调用生视频模型，在端外写死 Python + ffmpeg 固定脚本放进 scripts/render.py，端内只传 JSON 运行这一条命令；
2. 固定 3:4 竖屏 MP4（1080×1440，24fps），上方保留原照片环境 + 暖奶油白人物剪影，剪影内部居中显示主标题，随后内置祝福词按音乐节奏逐个径向弹出、严格裁切在剪影内不外溢，结尾在剪影后方背景天空点缀克制的香槟金细丝烟花；
3. 下方铺暖米白纤维纸纹，保留 100% 原照片真实人物，配一条纤细复古红单环虚线连接上下层次且与人物零碰撞；
4. 内置固定原声 BGM（assets/audio/bgm.m4a）、默认词表、纸纹和思源黑体，并实现“永不拒图”自适应排版（贴边自拍、满屏照、远景小人都能自动适配出片），同时导出首/中/尾三联审图供私下质检。
```

**AI Agent 会自动帮你完成什么**：
- 选用 `code-to-video` 固定脚本路线，把 `bgm.m4a`、词表 JSON、纤维纸纹、离线中文字体与全部动画/自适应排版模块封装进包内；
- 自动生成首/中/尾三联审图（`work/review-sheet.jpg`），端内无需现场写任何代码或截图脚本，单命令直出音画同步 MP4 并私下看三联图后发布唯一视频。

---

## 五、避坑速查：端内不能加载或会拦截的 7 类问题

导入端内前，平台会对 Skill 包做安装前静态准入校验，且需严格对齐**端内当前版本“不能交付交互 HTML、不能现场写代码”**的运行边界。`creation-skill-creator` 已把全部规则做成自动预检：

![端内 7 项准入红线与本地自动预检](assets/readme/admission-7gates.png)

| 准入编号 | ❌ 会导致拦截或端内跑不通的做法 | ✅ 正确做法 |
| :--- | :--- | :--- |
| **R1 外部接口** | 主流程必须调第三方收费 API / 外部云服务，没有替代路径 | 主流程只用平台已有能力或包内本地算法；外部增强仅作可跳过的可选分支 |
| **R2 额外下载** | 要求运行时 `pip install` / `npm install` / 联网下权重，或无条件 `import torch` | 字体、纸纹、BGM、词表全部随包放 `assets/`；Python 仅用标准库 + `Pillow` + `NumPy`（音视频用 `ffmpeg`，可选库用 `try/except` 降级） |
| **R3 第三方登录** | 要求用户先登录外部网站账号、配 Cookie 或做 OAuth 授权 | 全部输入仅来自用户端内直接上传的素材或文本 |
| **R4 外部网站/CDN** | 引用 Google Fonts、jsDelivr、unpkg 等外链，或必须抓外部网页 | 100% 离线零外链，字体与静态资产全部随包内置 |
| **R5 仅图/视频交付 & 零现场写代码** | 交付交互 HTML / 网页 / H5 小游戏 / 纯文本工具，或要求端内 Agent 现场写代码、改脚本、写临时文件 | 最终只交付独立 PNG/JPG 图片或 MP4 视频；所有代码在端外提前写死放进 `scripts/`，端内仅执行包内固定脚本单命令 |
| **R6 非标准 Skill** | 只丢一个普通代码仓库/README，缺少 `SKILL.md` frontmatter 或留有未完成占位符 | 根目录具备标准 `SKILL.md`（合法 `name` + `description`）与清晰可执行流程，无占位符 |
| **R7 缺失文件/目录越界** | 引用包里不存在的文件，或把资源放进 `docs/`、`prompts/`、`templates/`、`examples/` | 全部附属资源严格放在 **`references/`、`assets/`、`scripts/`** 三个目录，并在 `SKILL.md` 写出完整相对路径；多子 Skill 仓库各子目录完全独立，禁止 `../` 跨目录引用 |

---

## 六、内置 3 个零依赖脚本用法与输出示例

本 Skill 自带 3 个仅用 Python 3 标准库编写的本地脚本（macOS / Linux / Windows 通用，外部 AI Agent 会自动调用，你也可以手动运行）：

### 1. 初始化标准骨架：`scripts/init_skill.py`

```bash
python3 creation-skill-creator/scripts/init_skill.py \
  --name my-effect-poster \
  --archetype code-to-video \
  --target inapp \
  --out ./my-skills
```

- `--archetype` 可选：`code-to-image` | `code-to-video` | `hybrid-media` | `model-image` | `model-video`
- `--target` 可选：`inapp`（默认，对齐端内 7 项准入与固定脚本规范） | `general`（纯通用跨 Agent）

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

> 若包内误写了交互 HTML 交付或引导端内现场写代码，预检会自动在 `R5` 报 `INAPP_NO_INTERACTIVE_HTML` / `INAPP_NO_LIVE_CODING` 并阻断打包。支持 `--json` 与 `--strict`。

### 3. 预检 + 清洁打包：`scripts/package_skill.py`

```bash
python3 creation-skill-creator/scripts/package_skill.py ./my-skills/my-effect-poster --target inapp --manifest
```

打包前强制先跑 7 项预检（有任何 `ERROR` 直接阻断）；通过后自动剔除 `.git`、`.DS_Store`、`__pycache__`、`work/`、`outputs/` 等垃圾文件，生成确定性 `.zip` 与 `.manifest.json` 校验摘要：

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

**Q1：端内不能打代码，那特效师还能做代码类特效 Skill 吗？**  
完全可以！区别在于“**在哪写代码**”：你在端外（Claude Code / Codex / Cursor）让外部 AI 把特效渲染脚本写死、调试完、打包进 `scripts/render.py`；导入端内之后，端内 Agent 不需要写或改一行代码，只需看图构造 `--config-json` 参数并执行这一条固定命令就能出片。

**Q2：为什么端内当前版本不能做交互 HTML 小工具或小游戏？**  
因为端内当前版本不支持渲染交互 HTML 页面，且安装准入会拦截没有独立图片/视频交付的 Skill。如果你有创意测试、色卡、数据统计或抽奖类灵感，完全可以改成**固定脚本直出高清分享海报 PNG 或动态演示 MP4**，既好玩又能顺利过审消费。

**Q3：我想给海报或视频加自定义中文字体或固定 BGM，怎么打包？**  
选用可合法分发的开源字体（如 SIL OFL 1.1 的思源黑体/宋体、站酷字体）和授权音频，连同许可文件放进 `assets/fonts/` 与 `assets/audio/`。脚手架自带 `scripts/check_font_glyphs.py` 会在渲染前做缺字检查，全程零外网请求。

**Q4：一个 GitHub 仓库里可以放多个同系列特效子 Skill 吗？**  
可以。请确保每个子 Skill 各自是一个完全独立的子目录（各有自己的 `SKILL.md` 与 `references/`、`assets/`、`scripts/`），严禁使用 `../` 跨子目录引用文件，并对每个子目录分别跑一遍 `validate_skill.py`。

---

## 八、仓库目录结构

```text
creation-skill-creator/
├── SKILL.md                              # 核心入口：特效师友好 5 步工作流与端内规则总览
├── LICENSE                               # MIT 开源许可证
├── README.md                             # 本使用指南与 5 个实战案例
├── .gitignore
├── agents/
│   └── openai.yaml                       # 跨 Agent UI 元数据与默认触发提示
├── assets/
│   └── readme/                           # README 视觉图解与案例效果总览图（PNG）
├── references/
│   ├── inapp-admission-rules.md          # 端内 7 项准入红线与当前版本运行限制
│   ├── archetypes-and-patterns.md        # 5 类端内可落地创作范式蓝图
│   ├── creative-craft-rules.md           # 创意品质与 8 条防翻车铁律
│   ├── inapp-runtime-contract.md         # 模式 1：端内固定脚本与交付契约
│   ├── general-agent-contract.md         # 模式 2：纯通用跨 Agent 契约
│   └── authoring-checklist.md            # 发布前 7 项预检与真实样本压测清单
└── scripts/
    ├── init_skill.py                     # 零依赖 5 范式脚手架生成器
    ├── validate_skill.py                 # 零依赖 7 项准入离线预检器（含禁 HTML/禁现场写代码拦截）
    └── package_skill.py                  # 零依赖预检 + 清洁打包脚本
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
