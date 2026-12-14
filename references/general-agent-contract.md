# 通用跨 Agent 运行契约（模式 2：纯通用跨 Agent）

当创建的 Skill 面向 **Claude Code、Codex、Cursor、Windsurf、Antigravity、OpenCode 等任意端外通用 AI Agent** 分发或开源使用时，采用本契约。目标是**零平台绑定、开箱可复现、工具表述通用、本地工作区整洁**。

---

## 1. 零平台绑定原则（反厂商锁死）

在纯通用跨 Agent Skill 中，**严禁绑定特定平台的私有工具名、私有发布协议或平台特有话术**：
- **全部使用能力级通用表述**：
  - 看图 → “使用当前 Agent 的文件查看/看图工具打开输入照片”
  - 图像/视频生成或编辑 → “使用当前 Agent 的图像/视频生成与编辑工具”
  - 本地脚本运行 → “在终端执行 `python3 <skill>/scripts/...`”
  - 交付 → “将最终产物保存到用户指定路径或工作区，并向用户返回可点击文件路径与简短说明”
- **避免硬编码平台安装路径**：不要写死特定宿主目录；统一用 `<skill>/scripts/...` 占位符，脚本内部通过 `Path(__file__).resolve().parents[1]` 自动定位自身根目录与随包资产。

---

## 2. 标准目录与多 Agent 元数据兼容

```text
<skill-name>/
├── SKILL.md                 # 标准 YAML frontmatter + Markdown 正文（所有主流 Agent 通用）
├── LICENSE                  # 标准 SPDX 开源许可（推荐 MIT）
├── README.md                # 人类可读安装指引、效果预览与 CLI 用法
├── requirements.txt         # 脚本依赖（仅脚本型 Skill 需要，注明必需与可选依赖）
├── agents/
│   └── openai.yaml          # 可选：Codex / UI 展示名、简介与默认触发提示
├── references/              # 按需读取的风格/版式/字体/Prompt 规范
├── assets/                  # 离线开源字体（附 OFL/LICENSES）、样片图、基准自检图
└── scripts/                 # 可选：主渲染/后处理脚本 + selftest.py
```

---

## 3. 跨机器可复现性与工作区卫生

其他用户在不同操作系统（macOS / Linux / Windows）与不同 Python / Pillow 版本上运行脚本时，最易出现字体回退、版式漂移或缺包报错：

1. **随包内置字体与关键资产**：绝不回退到不可控的系统字体；所有字体放 `assets/fonts/` 并附对应开源许可文件。
2. **区分必需依赖与可选降级依赖**：在 `requirements.txt` 与 `SKILL.md` 中标清必需包（如 `pillow`、`numpy`）与可选包（如 `opencv-python-headless`、`fonttools`），缺失可选包时优雅降级并打印清晰提示。
3. **提供 `scripts/selftest.py` 回归自检**（强烈推荐用于 `code-to-image` / `hybrid-media`）：
   - 核查依赖版本与包内字体/资产完整性；
   - 使用样例图实跑一次渲染，并与 `assets/selftest_reference.png` 做逐像素差异比对（如平均绝对差 `< 1.5/255` 且强差异像素 `< 1.0%`）；
   - 打印清晰 `PASS` / `FAIL` 并返回退出码 `0` / `1`。
4. **临时与调试文件隔离**：生图原稿、遮罩、`check.jpg` 等中间文件默认写入系统临时目录（`tempfile.gettempdir()`），用户指定的 `-o` 路径只产出唯一最终成品，防止 Agent 误将调试图一并展示。
5. **不隐式切换外部服务**：若当前 Agent 缺少生图/生视频能力，如实说明限制（或提示是否切换纯代码兜底模式），未经同意不调用外部收费 API，也不将用户原照片上传第三方服务。
