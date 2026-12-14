# 端内固定脚本与交付契约（模式 1 · 默认：端外写代码 → 端内只执行）

本契约规定面向端内 AI Agent **当前版本**制作 Skill 时必须对齐的**确定沙箱环境、唯一固定脚本规范、能力级调用边界、stdout 状态机与媒体交付纪律**。所有表述采用能力级通用契约（零内部私有工具名泄露），既便于外部特效师分享复用，又能让端内 Agent 100% 准确映射执行。请与 [端内准入 7 条红线](inapp-admission-rules.md) 配合使用。

---

## 1. 当前版本核心硬边界（务必先记牢）

1. **端内不能现场写代码、改脚本或写临时文件**：所有代码逻辑必须在端外开发阶段全部写死并验证通过，放进 Skill 包的 `scripts/`；`SKILL.md` 必须明确禁止端内 Agent 临时写 Python/HTML/JS/临时 `.json` 文件、探测依赖、联网装包、读取脚本源码或修改包内文件。
2. **端内当前版本不支持交互 HTML 交付**：最终只交付 **图片（PNG/JPG）或视频（MP4）**，禁止设计依赖网页容器打开的交互 HTML 页面或小游戏交付物。
3. **随包资源严格收口在 3 个标准目录**：全部附属文档、字体、素材、脚本只放在 `references/`、`assets/`、`scripts/`，且路径在 `SKILL.md` 中显式写全。

---

## 2. 端内沙箱确定环境清单

固定脚本只能建立在以下确定能力之上：

| 类别 | 端内确定环境 | 硬约束 |
| :--- | :--- | :--- |
| **工作区** | 沙箱独立工作目录（命令工作目录固定为 `.`） | 所有文件参数**必须使用相对工作区的路径**，禁止绝对路径与 `..`。 |
| **Python 运行时** | Python 3.10+；预装 `Pillow`（9.1+）、`NumPy` 及标准库 | 禁止主流程要求运行时 `pip install` 或联网拉取模型；若使用 `cv2`、`fontTools` 等可选库必须用 `try/except` 守卫并提供纯 Pillow/标准库降级。 |
| **本地音视频编码** | `ffmpeg`（导出 H.264 `yuv420p` + AAC MP4） | 优先通过 `scripts/render.py` 内调用 `ffmpeg`（`shell=False` argv 数组）单命令直出 MP4；若沙箱缺少本地编码器，可按需返回 `needs_hyperframes_render` 与零外链离线渲染包衔接云渲染。 |
| **随包静态资产** | 严格位于 `references/`、`assets/`、`scripts/` | 全部字体（附 OFL/Apache 许可）、纸纹、贴纸、音频、词表随包内置，100% 离线零外链。 |
| **单次命令特性** | 每次命令启动新 shell，`cd` 和环境变量不跨调用保留 | 命令必须非交互式；长日志写进 `work/`，只向 `stdout` 输出结构化单 JSON。 |

---

## 3. 唯一固定脚本单命令契约（代码类与混合类 Skill 必守）

把全部像素合成、排版搜索、滤镜算法、逐帧绘制与视频封装提前写死在 `scripts/render.py`，端内只需运行**唯一一条固定命令**：

```text
python3 '<包路径>/scripts/render.py' --out '<工作区内本次输出目录>' --config-json '<本次任务的 JSON 对象>'
```

### 强制约定
1. **单参数直传 JSON（不另写临时文件）**：整个 JSON 对象作为 `--config-json` 的单个参数传入，避免在端内多开一条写临时 JSON 的命令（脚本可同时支持 `--config <path>` 与 `--config -` 供端外本地测试；若轻量滤镜参数极少，也可用简洁的非交互 CLI 如 `--input` / `-o`）。
2. **Shell 单引号转义**：Bash 外层用单引号包裹路径和 JSON；JSON 字符串统一双引号；若 JSON 内含英文撇号 `'`，在 Shell 层必须写成 `'\''`（绝不能写成 `\'`）。
3. **EXIF 方向校正与通用遮罩兼容**：
   - 脚本自动调用 `ImageOps.exif_transpose` 校正原图与遮罩方向；
   - 遮罩读取必须同时兼容 `L`/`1` 灰度图、RGB 三通道等值灰度图、透明 RGBA/LA PNG 与不透明灰度 RGBA，并校验与原图等尺寸同位置、非空、非全白、非彩色不透明错图；
   - **前景主体 RGB 像素 100% 直取原图**，绝不采用抠图文件里可能被重压过的 RGB。

### 标准 stdout JSON 状态机
`scripts/render.py` 向 `stdout` 输出单个可解析 JSON（调试日志走 `stderr` 或写入 `work/`）：

| `status` | 退出码 | 必备返回字段 | 宿主下一步动作 |
| :--- | :--- | :--- | :--- |
| `"success"` | `0` | `artifact.relative_path`、`qa.keyframes_relative_path`（视频必填质检联系表）、`checks`（`glyph_coverage: "ok"`, `external_network_urls: 0`）、`visual_review: "not_performed"` | 私下查看成品图或关键帧联系表 → 通过质量门槛 → 仅发布唯一最终 PNG 或 MP4。 |
| `"needs_background"` | `2` | `background.reference_image.relative_path`（纯色标出缺区）、`background.prompt`、`background.target_size` | 属正常两阶段续接（不计为错误重试）：私下读参考图 → 调宿主现成生图编辑能力生成 1 次 → 投放沙箱并在原 JSON 增加 `background.image` → 同 `--out` 重跑。 |
| `"needs_hyperframes_render"` | `0` 或 `3` | `bundle.relative_path`（零外链离线渲染包，根目录含 `index.html`）、`qa.keyframes_relative_path`、`render_params` | 仅当沙箱缺少本地编码器时触发：先私下看质检图 → 通过后交由宿主视频渲染能力产出 MP4 → 拿真实 MP4 路径后发布。 |
| `"failed"` | `1` | `error.code`、`error.message`、`error.remedy`、`error.details` | 按错误码做全任务最多 **1 次**有明确依据的 JSON 或抠图修正并重跑同一命令，不循环刷重试。 |

---

## 4. 能力级宿主协作与媒体交付隔离

编写 `SKILL.md` 时使用**能力级描述**（不硬编码内部私有工具名，不把宿主工具当成 Python 库 `import`），并守住以下 4 条交付铁律：

1. **真实沙箱路径**：先将用户原图、抠图遮罩与完整 Skill 包（含 `scripts/` 与 `assets/`）投放到沙箱工作区，一律使用投放返回的真实相对路径，严禁把素材代号、URL 或外部绝对路径直接传给脚本。
2. **私下质检与正式发布严格分离**：
   - 质检阶段**仅读取**成片或关键帧联系表做内部视觉验收，**切勿在质检阶段发布给用户**；
   - 验收通过后，只将**唯一最终图片或视频成品**加入正式发布列表（若宿主工具将读取列表与发布列表分开，将最终成品路径同时原样填入两者）并等待发布终态确认。
3. **禁止混发中间产物**：遮罩、拆层图、`qa_keyframes.png`、`review-sheet.jpg`、`bundle/index.html`、`report.json` 等 `work/` 内部文件绝不混入最终发布列表。
4. **严格使用媒体发布通道**：图片与视频成片必须走对应媒体文件发布通道，**严禁用网页/Markdown 卡片发布、补发或代替图片或视频成片**。

---

## 5. 多子 Skill 聚合与沟通卫生

- **单项目多子 Skill 仓库**：允许把多个相关特效放进同一个仓库供端内聚合索引，但**每个子 Skill 目录必须完全独立自包含**（自有 `SKILL.md` 及 `references/`/`assets/`/`scripts/`，严禁使用 `../` 跨子 Skill 引用），确保任一子 Skill 单独通过静态准入校验。
- **沟通与停止准则**（写入生成的 `SKILL.md` 末尾）：
  - 全程默认简体中文；执行工具或固定命令前给用户简短自然的一句话进度说明（不含省略号）；
  - 绝不向最终用户暴露内部素材代号、沙箱路径、内部工具名、错误码或脚本文件名；
  - 确认最终图片或视频正式发布成功后再简短收尾并结束本轮；
  - 修正超限、视觉质检不合格或发布受阻时立即停止，**绝不发布缺陷作品**，用自然简洁的中文如实说明状态。
