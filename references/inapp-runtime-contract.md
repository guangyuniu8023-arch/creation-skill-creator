# 端内运行与交付契约（模式 1 · 默认：端外制作 → 端内可执行）

本契约规定面向端内 AI Agent 制作 Skill 时必须对齐的**确定沙箱环境、执行模式、能力级调用边界、视频/HTML 容器规范与对客礼仪**。所有表述均采用**能力级通用契约**（不绑定内部私有工具名），既保证外部创作者可安全使用与分享，又能让端内 Agent 100% 准确映射到本地与平台工具。请与 [端内准入 7 条红线](inapp-admission-rules.md) 配合使用。

---

## 1. 端内沙箱确定环境清单

端内代码沙箱环境确定，脚本与离线渲染工程应建立在以下已知能力之上：

| 类别 | 端内确定环境 | 硬约束 |
| :--- | :--- | :--- |
| **工作区** | 沙箱独立工作目录（命令执行工作目录为工作区根 `.`） | 所有文件参数**必须使用相对工作区的路径**，禁止绝对路径与 `..`。 |
| **Python 运行时** | Python 3.10+；预装 `Pillow`（9.1+）、`NumPy` 及标准库 | 禁止主流程要求运行时 `pip install` 或联网拉取模型；若用到 `cv2`、`fontTools` 等可选库必须做 `try/except` 守卫与纯 Pillow/标准库降级。 |
| **本地音视频编码** | `ffmpeg`（导出 H.264 `yuv420p` + AAC MP4） | 若运行环境缺少本地编码器，脚本可导出零外链 HyperFrames 工程包并返回 `needs_hyperframes_render` 交由云渲染衔接。 |
| **Node / 浏览器 / 3D** | Node.js 22；Playwright（无头 Chromium 支持 WebGL）；esbuild；HyperFrames CLI | 用于离线 HTML/SVG 高清渲染截图（`code-to-image`）、3D/动效视频编排（`code-to-video`）或可选交互 HTML 验收（`dual-media-html`）。 |
| **随包静态资产** | 严格位于 `references/`、`assets/`、`scripts/` 三个标准目录 | 100% 离线零外链，禁止 Google Fonts / jsDelivr / unpkg 等 CDN。 |
| **命令执行特性** | 每次命令启动新 shell，`cd` 和环境变量不跨调用保留 | 禁止交互式等待输入；耗时命令注意控制时长；冗长日志写文件按需查看。 |

---

## 2. 三种端内执行模式与自由度边界

特效师与创作者可以按效果需要自由选用或组合以下执行方式：

### 模式 A：固定脚本单命令出片（最稳、最省步数，推荐用于复杂合成/排版/动效）
宿主 Agent 专注“看图/看需求决策 + 构造参数 + 调现成抠图/生图能力 + 视觉验收”，把像素合成、排版搜索、3D 帧渲染与视频编码全部封装进包内固定脚本，**引导宿主只跑固定命令，不临时另写脚本、不联网装包、不修改包内代码**。

推荐固定命令形态（也支持简洁的 `--input` / `-o` / `--spec` 等非交互式 CLI）：
```text
python3 '<包路径>/scripts/render.py' --out '<工作区内本次输出目录>' --config-json '<本次任务的 JSON 对象>'
```
- 传 `--config-json` 时，整个 JSON 作为单个命令行参数；Bash 外层用单引号包裹；JSON 内若含英文单引号 `'`，在 Shell 层必须写为 `'\''`（绝不能写成 `\'`）。
- 可同时保留 `--config <json路径>` 与 `--config -`（stdin）便于端外离线测试。
- 遮罩读取必须同时兼容 `L`/`1` 灰度图、RGB 三通道等值灰度图、透明 RGBA/LA PNG 与不透明灰度 RGBA，自动按 EXIF 校正方向，并校验与原图等尺寸同位置、非空、非全白、非彩色不透明错图；主体 RGB 100% 取自原图。

#### 推荐 stdout JSON 状态机
脚本向 `stdout` 输出单个合法 JSON（调试日志走 `stderr` 或写入 `work/`），便于宿主可靠续接：

| `status` | 退出码 | 必备字段 | 宿主下一步动作 |
| :--- | :--- | :--- | :--- |
| `"success"` | `0` | `artifact.relative_path`、`qa.keyframes_relative_path`（或 `review.sheet_relative_path`）、`checks`（含 `glyph_coverage: "ok"`、`external_network_urls: 0`）、`visual_review: "not_performed"` | 先私下看质检图/成品 → 通过质量门槛 → 仅发布唯一最终成品。 |
| `"needs_background"` | `2` | `background.reference_image.relative_path`（纯色标出缺区）、`background.prompt`、`background.target_size` | 属两阶段正常续接（不计为错误重试）：私下读参考图 → 调宿主现成生图编辑能力生成 1 次 → 投放沙箱并在原 JSON 增加 `background.image` → 同 `--out` 重跑。 |
| `"needs_hyperframes_render"` | `0` 或 `3` | `bundle.relative_path`（根目录含零外链 `index.html`）、`qa.keyframes_relative_path`、`render_params` | 先私下看质检图 → 通过后交由宿主视频云渲染能力渲染 MP4 → 等待终态拿真实 MP4 路径后发布。 |
| `"failed"` | `1` | `error.code`、`error.message`、`error.remedy`、`error.details` | 按错误码做全任务最多 **1 次**有明确依据的输入/抠图修正并重跑，不循环刷重试。 |

### 模式 B：Code-to-Video（HTML / CSS / Canvas / Three.js + HyperFrames 渲染 MP4）
适合高自由度的科普动画、动态图表、3D 运镜、粒子/着色器特效与编排式短视频：
- **项目入口**：独立项目目录根目录包含 `index.html`，主 composition 节点声明唯一 `data-composition-id`、`data-width`、`data-height`、`data-duration`；默认竖屏 `1080×1920`、`30 fps`、MP4 输出。
- **可重放确定性**：所有动画由时间轴驱动（如暂停态时间轴注册到 `window.__timelines`，或使用包内离线确定性 runtime），**禁止依赖墙钟时间或未固定种子的随机数**；Three.js 场景由时间轴驱动相机、物体与材质，确保直接跳转任意帧与顺序播放画面完全一致。
- **验收与渲染**：先做时间轴静态检查与关键帧截图预览（首/中/尾与关键转场，确认手机竖屏可读且避开遮挡区），通过后提交渲染为真实 MP4 并走视频发布通道，绝不用 HTML 项目、截图或联系表代替视频。

### 模式 C：原生图/视频模型驱动 & 可选离线交互 HTML（`model-image`、`model-video`、`dual-media-html`）
- **原生模型类**：直接编排宿主现成的图像生成/编辑或视频生成/参考拍同款能力，明确素材职责绑定、景别决策树与视觉验收标准，不为凑脚本而强写代码。
- **可选交互 HTML 扩展（仅作为 `dual-media-html` 中独立图/视频主流程之外的扩展）**：
  - 独立目录以 `index.html` 为入口，全部资源使用相对路径并兼容 `file://` 直接打开，**零外链 CDN、零未授权外网请求**；
  - 适配手机竖屏（320 / 390 CSS px 实测无横向溢出、可点控件触控区 ≥44×44 CSS px、正文 ≥16 CSS px、固定控件避开安全区）；
  - 控制端内容器包体上限（建议压缩 ≤10 MB、解压 ≤20 MB）；
  - 经无头浏览器在手机视口跑通核心交互并截图验收无报错后，再通过宿主页面卡片通道交付。

---

## 3. 能力级宿主协作与严格交付通道隔离

编写 `SKILL.md` 时使用**能力级描述**（不硬编码内部私有工具名，不把宿主工具当成 Python 库 `import`），并守住以下 4 条交付铁律：

1. **真实沙箱路径**：先将用户原图、抠图遮罩与完整 Skill 包（含 `scripts/`、`assets/`）投放到沙箱工作区，一律使用投放返回的真实相对路径，严禁把素材代号、URL 或外部绝对路径直接传给脚本。
2. **私下质检与正式发布严格分离**：
   - 质检阶段**仅读取**成片或关键帧联系表做内部视觉验收，**切勿在质检阶段发布给用户**；
   - 验收通过后，只将**唯一最终成品文件**加入正式发布列表（若宿主工具将读取列表与发布列表分开，把最终成品路径同时原样填入两者）并等待异步发布终态确认。
3. **禁止混发中间产物**：遮罩、拆层图、`qa_keyframes.png`、`review-sheet.jpg`、`bundle/index.html`、`report.json` 等 `work/` 内部文件绝不混入最终发布列表。
4. **交付通道不可混用**：最终图片与视频成片必须走对应媒体文件发布通道，**严禁用网页/Markdown 卡片发布、补发或代替图片或视频成片**；仅 `dual-media-html` 中验收通过的可选交互 HTML 页面才走页面卡片交付。

---

## 4. 多子 Skill 聚合与对客沟通卫生

- **单项目多子 Skill 仓库**：允许把多个相关特效放进同一个仓库供端内聚合索引与按需调用，但**每个子 Skill 目录必须完全独立自包含**（自有 `SKILL.md` 及 `references/`/`assets/`/`scripts/`，严禁使用 `../` 跨子 Skill 引用），确保任一子 Skill 单独都能通过静态准入校验。
- **对客沟通规范**（写入生成的 `SKILL.md` 末尾「沟通与停止准则」）：
  - 全程默认简体中文；执行工具或渲染步骤前给用户简短自然的一句话进度说明（克制简洁，不堆技术细节，不出现省略号）；
  - 绝不向最终用户暴露内部素材代号、沙箱路径、内部工具名、错误码或脚本文件名；
  - 确认最终成品正式发布成功后再简短收尾交付并结束本轮；
  - 修正超限、视觉质检不合格或发布受阻时立即停止，**绝不发布缺陷作品**，用自然简洁的中文如实说明状态。
