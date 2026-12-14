#!/usr/bin/env python3
"""Zero-dependency offline preflight & 7-gate in-app admission validator for AI Agent skills.

Validates:
  - Gate 1 (AUDIT_RULE_1): No mandatory external API / third-party service without fallback
  - Gate 2 (AUDIT_RULE_2): No mandatory runtime downloads/installs; Python AST dependency allowlist
  - Gate 3 (AUDIT_RULE_3): No mandatory third-party platform login / OAuth authorization
  - Gate 4 (AUDIT_RULE_4): No mandatory external website scraping or external CDN/font URLs
  - Gate 5 (AUDIT_RULE_5): Explicit independent image or video creation deliverable (inapp mode)
  - Gate 6 (AUDIT_RULE_6): Valid installable Skill (SKILL.md frontmatter + actionable instructions)
  - Gate 7 (AUDIT_RULE_7): Required bundled files exist, zero broken links, strict resource dirs
  - Plus: Security (secrets, local paths, shell=True), completeness stubs, licenses, dual-mode purity
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import pkgutil
import re
import sys
from typing import Any

SKIP_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "node_modules",
    "work",
    "outputs",
}

JUNK_NAMES = {".DS_Store", "Thumbs.db"}
JUNK_DIRS = {"__pycache__", "work", "outputs", ".pytest_cache"}
FONT_EXTS = {".ttf", ".otf", ".woff", ".woff2"}
CODE_ASSET_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".html", ".htm", ".css", ".svg", ".sh", ".swift"}
ALLOWED_INAPP_RESOURCE_DIRS = {"references", "assets", "scripts"}

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}[a-z0-9]?$")
MD_LINK_RE = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)]+)\)")
BACKTICK_BUNDLED_RE = re.compile(r"`((?:references|assets|scripts)/[A-Za-z0-9_./-]+)`")
FENCE_RE = re.compile(r"^```")

NEGATION_RE = re.compile(
    r"禁|严禁|不要|不得|不联网|无需|不依赖|不用|避免|不可|禁止|非必须|可选|备选|端外|never|do not|don't|without|optional|fallback|not required|forbid",
    re.I,
)

FORBIDDEN_CDN_HOSTS = (
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "cdnjs.cloudflare.com",
    "esm.sh",
    "skypack.dev",
    "ajax.googleapis.com",
)

EXTERNAL_API_PATTERNS = [
    re.compile(r"\b(?:api\.openai\.com|api\.anthropic\.com|api\.replicate\.com|fal\.run|api\.elevenlabs\.io|api\.stability\.ai)\b", re.I),
    re.compile(r"\b(?:OPENAI_API_KEY|ANTHROPIC_API_KEY|REPLICATE_API_TOKEN|FAL_KEY|ELEVENLABS_API_KEY|STABILITY_API_KEY)\b"),
]

RUNTIME_DOWNLOAD_PATTERNS = [
    re.compile(r"\b(?:pip3?\s+install|npm\s+(?:install|i)\b|yarn\s+add|pnpm\s+add|brew\s+install|apt-get\s+install|playwright\s+install)\b", re.I),
    re.compile(r"\b(?:curl\s+[^|\n]*https?://|wget\s+https?://|hf_hub_download|snapshot_download)\b", re.I),
]

THIRD_PARTY_LOGIN_PATTERNS = [
    re.compile(r"(?:必须|先|需要|请)\s*(?:登录|登入|登陆).{0,18}(?:账号|平台|网站|OAuth|Cookie)", re.I),
    re.compile(r"\b(?:must\s+log\s*in\s+to|sign\s+in\s+to\s+your|oauth\s+login\s+required)\b", re.I),
]

EXTERNAL_SCRAPE_PATTERNS = [
    re.compile(r"(?:必须|先|需要)\s*(?:爬取|抓取|访问外部网站|联网搜索网页)", re.I),
    re.compile(r"\b(?:must\s+scrape|scrape\s+the\s+website|browse\s+external\s+site)\b", re.I),
]

HEAVY_NON_SANDBOX_PY = {
    "torch",
    "torchvision",
    "torchaudio",
    "diffusers",
    "transformers",
    "huggingface_hub",
    "rembg",
    "ultralytics",
    "tensorflow",
    "jax",
    "openai",
    "anthropic",
    "replicate",
    "fal_client",
}

MEDIA_DELIVERABLE_RE = re.compile(
    r"(?:\b(?:PNG|JPG|JPEG|WebP|GIF|MP4|MOV|RGBA|HyperFrames|image|photo|photograph|poster|collage|doodle|sticker|illustration|artwork|video|animation|infographic|chart|frame)\b"
    r"|图片|图像|照片|海报|拼贴|涂鸦|写真|封面|贴纸|插画|信息图|图表|卡片|视频|短视频|动效|动画|成片|影集|漫画|分镜|画作)",
    re.I,
)

HTML_ONLY_RISK_RE = re.compile(r"(?:\b(?:HTML|webpage|web\s+app|game|interactive\s+page)\b|网页|小游戏|交互页面|H5)", re.I)

INTERACTIVE_HTML_DELIVER_PATTERNS = [
    re.compile(r"(?:交付|发布|生成|制作|输出|提供).{0,18}(?:交互\s*HTML|交互式\s*HTML|可交互.{0,8}HTML|HTML\s*(?:页面|卡片|小工具|小游戏|体验页)|H5\s*(?:页面|小游戏|互动)|可点击.{0,8}网页)", re.I),
    re.compile(r"(?:deliver|publish|output|build)\s+(?:an?\s+)?interactive\s+HTML", re.I),
]

LIVE_CODING_PATTERNS = [
    re.compile(r"(?:现场|临时|自主|动态)(?:编写|撰写|写|修改).{0,14}(?:Python|HTML|JS|代码|脚本|index\.html)", re.I),
    re.compile(r"(?:在沙箱|在工作区)(?:编写|创建|写一个|生成).{0,14}(?:index\.html|Python\s*脚本|临时脚本|网页代码)", re.I),
    re.compile(r"\b(?:write\s+(?:a\s+)?(?:new|custom|temporary)\s+(?:python\s+)?script|edit\s+the\s+bundled\s+script)\b", re.I),
]

SECRET_PATTERNS = [
    ("OPENAI_STYLE_KEY", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b")),
    ("AWS_ACCESS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GITHUB_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]

PERSONAL_PATH_RE = re.compile(
    r"(?:(?:/Users|/home)/([A-Za-z0-9._-]+)/(?!\.\.\.)|[A-Za-z]:\\Users\\([A-Za-z0-9._-]+)\\)"
)
PLACEHOLDER_USERS = {"user", "username", "yourname", "you", "name", "alice", "bob"}

UNFINISHED_STUB_PATTERNS = [
    re.compile(r"\bNotImplementedError\b"),
    re.compile(r"\bTODO_FILL\b"),
    re.compile(r"\bREPLACE_ME\b"),
]

HOST_BOUND_TOKEN_RE = re.compile(r"\b(?:sandbox_[a-z_]+|publish_file_paths|hostpath)\b")

INAPP_PREINSTALLED_PY = {"PIL", "numpy"}


def _build_stdlib_names() -> set[str]:
    names: set[str] = set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)
    names.add("__future__")
    stdlib_dir = os.path.dirname(os.__file__)
    if os.path.isdir(stdlib_dir):
        for mod in pkgutil.iter_modules([stdlib_dir]):
            names.add(mod.name)
        lib_dynload = os.path.join(stdlib_dir, "lib-dynload")
        if os.path.isdir(lib_dynload):
            for mod in pkgutil.iter_modules([lib_dynload]):
                names.add(mod.name)
    names.update({
        "os", "sys", "re", "json", "math", "pathlib", "argparse", "subprocess", "shutil",
        "tempfile", "struct", "hashlib", "zipfile", "urllib", "http", "io", "time",
        "datetime", "dataclasses", "functools", "itertools", "collections", "typing",
        "logging", "base64", "random", "statistics", "copy", "glob", "ast", "inspect",
        "concurrent", "multiprocessing", "threading", "traceback", "warnings",
        "unicodedata", "colorsys", "html", "xml", "csv", "sqlite3", "ssl", "socket",
        "email", "mimetypes", "textwrap", "string", "decimal", "fractions", "uuid",
        "enum", "abc", "contextlib", "signal", "platform", "stat", "tarfile", "gzip",
        "zlib", "bz2", "lzma", "binascii", "codecs", "locale", "operator", "heapq",
        "bisect", "array", "queue", "pprint", "difflib", "fnmatch", "shlex", "ctypes",
        "pkgutil", "importlib",
    })
    return names


STDLIB_NAMES: set[str] = _build_stdlib_names()


@dataclass
class Finding:
    severity: str  # ERROR | WARNING | INFO
    category: str
    code: str
    message: str
    file: str | None = None
    line: int | None = None
    gate: str | None = None  # rule_1 .. rule_7 or None


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, ["SKILL.md must begin with YAML frontmatter delimited by '---'."]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text, ["SKILL.md frontmatter is missing closing '---'."]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, Any] = {}
    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw[0].isspace():
            i += 1
            continue
        if ":" not in raw:
            errors.append(f"Malformed frontmatter line {i + 2}: {raw}")
            i += 1
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">", ">-", "|", "|-"):
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (not fm_lines[i].strip() or fm_lines[i][0].isspace()):
                block.append(fm_lines[i].strip())
                i += 1
            sep = " " if val.startswith(">") else "\n"
            data[key] = sep.join(line for line in block if line).strip()
            continue
        if val == "":
            nested: dict[str, str] = {}
            i += 1
            while i < len(fm_lines) and (not fm_lines[i].strip() or fm_lines[i][0].isspace()):
                sub = fm_lines[i].strip()
                if sub and not sub.startswith("#") and ":" in sub:
                    sk, sv = sub.split(":", 1)
                    nested[sk.strip()] = sv.strip().strip('"').strip("'")
                i += 1
            data[key] = nested
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
        i += 1

    return data, body, errors


def strip_code_fences(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return "\n".join(out)


INAPP_CAPABILITY_SIGNALS = (
    "端内",
    "沙箱工作区",
    "needs_background",
    "needs_hyperframes_render",
    "读取列表与发布列表分开",
    "读取列表和发布列表分开",
    "--config-json",
)


def infer_target(skill_dir: Path, skill_text: str) -> str:
    combined = skill_text
    for cand in ("references/input.md", "references/media-render-spec.md"):
        ref_f = skill_dir / cand
        if ref_f.is_file():
            combined += "\n" + ref_f.read_text(encoding="utf-8", errors="replace")
    host_hits = len(set(HOST_BOUND_TOKEN_RE.findall(combined)))
    cap_hits = sum(1 for tok in INAPP_CAPABILITY_SIGNALS if tok in combined)
    return "inapp" if (host_hits >= 2 or cap_hits >= 2) else "general"


def collect_python_imports(tree: ast.AST) -> tuple[set[str], set[str], list[tuple[int, str]]]:
    unconditional: set[str] = set()
    optional: set[str] = set()
    dangerous: list[tuple[int, str]] = []

    def walk(node: ast.AST, in_try_import: bool = False) -> None:
        if isinstance(node, ast.Try):
            handles_import = any(
                h.type is None
                or (isinstance(h.type, ast.Name) and h.type.id in {"ImportError", "ModuleNotFoundError", "Exception"})
                or (
                    isinstance(h.type, ast.Tuple)
                    and any(isinstance(e, ast.Name) and e.id in {"ImportError", "ModuleNotFoundError", "Exception"} for e in h.type.elts)
                )
                for h in node.handlers
            )
            for child in node.body:
                walk(child, in_try_import or handles_import)
            for child in node.handlers + node.orelse + node.finalbody:
                walk(child, in_try_import)
            return

        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                (optional if in_try_import else unconditional).add(root)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                root = node.module.split(".")[0]
                (optional if in_try_import else unconditional).add(root)
        elif isinstance(node, ast.Call):
            fn = node.func
            fn_name = ""
            if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
                fn_name = f"{fn.value.id}.{fn.attr}"
            elif isinstance(fn, ast.Name):
                fn_name = fn.id
            if fn_name == "os.system":
                dangerous.append((getattr(node, "lineno", 1), "os.system()"))
            elif fn_name.startswith("subprocess."):
                for kw in node.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        dangerous.append((getattr(node, "lineno", 1), f"{fn_name}(shell=True)"))

        for child in ast.iter_child_nodes(node):
            walk(child, in_try_import)

    walk(tree)
    return unconditional, optional, dangerous


def validate_skill(
    skill_dir: Path,
    target: str = "auto",
    strict: bool = False,
) -> dict[str, Any]:
    skill_dir = skill_dir.resolve()
    findings: list[Finding] = []

    def add(
        severity: str,
        category: str,
        code: str,
        message: str,
        file: str | None = None,
        line: int | None = None,
        gate: str | None = None,
    ) -> None:
        findings.append(Finding(severity, category, code, message, file, line, gate))

    if not skill_dir.is_dir():
        add("ERROR", "STRUCTURE", "DIR_NOT_FOUND", f"Skill directory does not exist: {skill_dir}", gate="rule_6")
        return _finalize(skill_dir, target, None, findings, strict, {})

    skill_md_path = skill_dir / "SKILL.md"
    if not skill_md_path.is_file():
        add("ERROR", "AUDIT_RULE_6", "MISSING_SKILL_MD", "Required entrypoint SKILL.md is missing.", "SKILL.md", gate="rule_6")
        return _finalize(skill_dir, target, None, findings, strict, {})

    skill_text = skill_md_path.read_text(encoding="utf-8", errors="replace")
    fm, body, fm_errors = parse_frontmatter(skill_text)
    for err in fm_errors:
        add("ERROR", "AUDIT_RULE_6", "INVALID_FRONTMATTER", err, "SKILL.md", gate="rule_6")

    skill_name: str | None = None
    desc = ""
    if fm is not None:
        skill_name = str(fm.get("name", "")).strip() or None
        desc = str(fm.get("description", "")).strip()
        if not skill_name:
            add("ERROR", "AUDIT_RULE_6", "MISSING_NAME", "Frontmatter is missing required 'name'.", "SKILL.md", gate="rule_6")
        else:
            if not NAME_RE.match(skill_name):
                add(
                    "ERROR",
                    "AUDIT_RULE_6",
                    "INVALID_NAME",
                    f"Skill name '{skill_name}' must be lowercase kebab-case (a-z, 0-9, '-').",
                    "SKILL.md",
                    gate="rule_6",
                )
            folder = skill_dir.name
            version_strip = re.sub(r"-v\d+(?:\.\d+)?$", "", folder)
            if folder != skill_name and version_strip != skill_name:
                add(
                    "WARNING",
                    "FRONTMATTER",
                    "NAME_FOLDER_MISMATCH",
                    f"Frontmatter name '{skill_name}' differs from directory name '{folder}'.",
                    "SKILL.md",
                )
        if not desc:
            add("ERROR", "AUDIT_RULE_6", "MISSING_DESCRIPTION", "Frontmatter is missing required 'description'.", "SKILL.md", gate="rule_6")
        elif len(desc) < 20:
            add(
                "WARNING",
                "FRONTMATTER",
                "SHORT_DESCRIPTION",
                f"Description is very short ({len(desc)} chars); include deliverable type, triggers, and exclusions.",
                "SKILL.md",
            )
        elif len(desc) > 1200:
            add(
                "WARNING",
                "FRONTMATTER",
                "LONG_DESCRIPTION",
                f"Description is long ({len(desc)} chars); keep discovery metadata concise.",
                "SKILL.md",
            )

    if len(body.strip()) < 80:
        add(
            "ERROR",
            "AUDIT_RULE_6",
            "EMPTY_SKILL_WORKFLOW",
            "SKILL.md body is too short to define an executable skill workflow.",
            "SKILL.md",
            gate="rule_6",
        )

    line_count = len(skill_text.splitlines())
    if line_count > 220:
        add(
            "WARNING",
            "STRUCTURE",
            "LONG_SKILL_MD",
            f"SKILL.md has {line_count} lines; move detailed specs into references/ for progressive disclosure.",
            "SKILL.md",
        )

    has_root_license = any((skill_dir / cand).is_file() for cand in ("LICENSE", "LICENSE.txt", "LICENSE.md"))
    if not has_root_license:
        add("WARNING", "LICENSE", "MISSING_LICENSE", "No root LICENSE file found (MIT recommended for clean sharing).")

    resolved_target = infer_target(skill_dir, skill_text) if target == "auto" else target
    is_meta_creator = skill_name in {"creation-skill-creator", "visual-skill-creator"}

    # Gate 5: Independent image or video creation deliverable check (inapp mode)
    if resolved_target == "inapp" and not is_meta_creator:
        media_hits = MEDIA_DELIVERABLE_RE.findall(desc + "\n" + body)
        if not media_hits:
            add(
                "ERROR",
                "AUDIT_RULE_5",
                "AUDIT_RULE_5_NO_MEDIA_DELIVERABLE",
                "In-app skill must explicitly define at least one independent image or video creation deliverable & workflow (not webpage/game/text-only).",
                "SKILL.md",
                gate="rule_5",
            )
        elif HTML_ONLY_RISK_RE.search(desc + "\n" + body):
            # Ensure explicit image/video output format or delivery workflow is present alongside HTML
            strong_media_output = re.search(
                r"(?:\b(?:PNG|JPG|JPEG|WebP|MP4|MOV|HyperFrames)\b|图片成品|视频成片|导出(?:图片|海报|视频)|渲染(?:图片|海报|视频|为\s*MP4|为\s*PNG)|交付.*(?:图片|海报|视频|PNG|MP4))",
                desc + "\n" + body,
                re.I,
            )
            if not strong_media_output:
                add(
                    "ERROR",
                    "AUDIT_RULE_5",
                    "AUDIT_RULE_5_HTML_WITHOUT_MEDIA",
                    "Skill involves HTML/webpage/game but lacks an explicit independent image/video deliverable (PNG/JPG/MP4). Add a standalone image/video workflow.",
                    "SKILL.md",
                    gate="rule_5",
                )

    # Gate 7: Relative markdown links, backticked bundled paths, allowed resource dirs & reachability
    referenced_relpaths: set[str] = set()
    root_direct_relpaths: set[str] = set()
    visited_docs: set[Path] = set()
    queue: list[tuple[Path, str, bool]] = [(skill_md_path, body, True)]
    all_reachable_text = skill_text

    while queue:
        doc_path, doc_body, is_root = queue.pop(0)
        if doc_path in visited_docs:
            continue
        visited_docs.add(doc_path)
        doc_rel = doc_path.relative_to(skill_dir).as_posix()
        doc_no_code = strip_code_fences(doc_body)

        for match in MD_LINK_RE.finditer(doc_no_code):
            raw_target = match.group(1).strip().strip("<>")
            if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:", "file://")):
                continue
            rel_target = raw_target.split("#", 1)[0].strip()
            if not rel_target:
                continue
            resolved = (doc_path.parent / rel_target).resolve()
            try:
                rel_inside = resolved.relative_to(skill_dir).as_posix()
            except ValueError:
                add(
                    "ERROR",
                    "AUDIT_RULE_7",
                    "PATH_ESCAPE",
                    f"Markdown link escapes skill root: '{raw_target}' (sub-skills must be self-contained).",
                    doc_rel,
                    gate="rule_7",
                )
                continue
            if not resolved.exists():
                sev = "ERROR" if is_root else "WARNING"
                add(
                    sev,
                    "AUDIT_RULE_7",
                    "BROKEN_LINK" if is_root else "BROKEN_REF_LINK",
                    f"Referenced bundled path does not exist: '{raw_target}'",
                    doc_rel,
                    gate="rule_7",
                )
            else:
                referenced_relpaths.add(rel_inside)
                if is_root:
                    root_direct_relpaths.add(rel_inside)
                    top_dir = rel_inside.split("/", 1)[0]
                    if (
                        resolved_target == "inapp"
                        and "/" in rel_inside
                        and top_dir not in ALLOWED_INAPP_RESOURCE_DIRS
                        and not is_meta_creator
                    ):
                        add(
                            "ERROR",
                            "AUDIT_RULE_7",
                            "DISALLOWED_RESOURCE_DIR",
                            f"In-app resource '{rel_inside}' is outside allowed directories (references/, assets/, scripts/).",
                            doc_rel,
                            gate="rule_7",
                        )
                if resolved.is_file() and resolved.suffix.lower() == ".md" and resolved not in visited_docs:
                    sub_text = resolved.read_text(encoding="utf-8", errors="replace")
                    all_reachable_text += "\n" + sub_text
                    queue.append((resolved, sub_text, False))

        # Check explicit backticked bundled file paths in SKILL.md (references/..., assets/..., scripts/...)
        if is_root and not is_meta_creator:
            for m in BACKTICK_BUNDLED_RE.finditer(doc_no_code):
                cand = m.group(1).rstrip("/")
                if any(ch in cand for ch in ("<", ">", "*", "{", "}")):
                    continue
                resolved = (skill_dir / cand).resolve()
                try:
                    rel_inside = resolved.relative_to(skill_dir).as_posix()
                except ValueError:
                    continue
                if not resolved.exists():
                    # Ignore generic illustrative examples that look like foo/bar placeholders
                    if Path(cand).name in {"...", "foo.py", "bar.md"}:
                        continue
                    add(
                        "ERROR",
                        "AUDIT_RULE_7",
                        "MISSING_BUNDLED_FILE",
                        f"SKILL.md references bundled path '{cand}', which does not exist in package.",
                        "SKILL.md",
                        gate="rule_7",
                    )
                else:
                    referenced_relpaths.add(rel_inside)
                    root_direct_relpaths.add(rel_inside)

    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        for ref_file in sorted(refs_dir.rglob("*.md")):
            rel = ref_file.relative_to(skill_dir).as_posix()
            if rel not in referenced_relpaths and ref_file.name not in all_reachable_text:
                add(
                    "WARNING",
                    "AUDIT_RULE_7",
                    "ORPHAN_REFERENCE",
                    f"Reference doc '{rel}' is not reachable from SKILL.md (may never be loaded).",
                    rel,
                    gate="rule_7",
                )

    # Gate 1-5 text scans on SKILL.md (inapp mode): external API, downloads, login, web, interactive HTML, live coding
    if resolved_target == "inapp" and not is_meta_creator:
        for lineno, line in enumerate(skill_text.splitlines(), 1):
            if NEGATION_RE.search(line):
                continue
            for pat in EXTERNAL_API_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_1",
                        "AUDIT_RULE_1_EXTERNAL_API",
                        f"SKILL.md appears to require external third-party API/key: '{pat.search(line).group(0)}'.",
                        "SKILL.md",
                        lineno,
                        gate="rule_1",
                    )
                    break
            for pat in RUNTIME_DOWNLOAD_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_2",
                        "AUDIT_RULE_2_EXTRA_DOWNLOAD",
                        "In-app skill must not instruct runtime package installation or remote downloads in SKILL.md.",
                        "SKILL.md",
                        lineno,
                        gate="rule_2",
                    )
                    break
            for pat in THIRD_PARTY_LOGIN_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_3",
                        "AUDIT_RULE_3_THIRD_PARTY_LOGIN",
                        "In-app skill must not require third-party account login or external OAuth.",
                        "SKILL.md",
                        lineno,
                        gate="rule_3",
                    )
                    break
            for pat in EXTERNAL_SCRAPE_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_4",
                        "AUDIT_RULE_4_EXTERNAL_WEB",
                        "In-app skill must not require scraping or browsing external websites.",
                        "SKILL.md",
                        lineno,
                        gate="rule_4",
                    )
                    break
            for pat in INTERACTIVE_HTML_DELIVER_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_5",
                        "INAPP_NO_INTERACTIVE_HTML",
                        "Current in-app version does not render/deliver interactive HTML pages. Deliver PNG/JPG images or MP4 videos only.",
                        "SKILL.md",
                        lineno,
                        gate="rule_5",
                    )
                    break
            for pat in LIVE_CODING_PATTERNS:
                if pat.search(line):
                    add(
                        "ERROR",
                        "AUDIT_RULE_5",
                        "INAPP_NO_LIVE_CODING",
                        "Current in-app agent cannot write or edit code live; pre-build fixed scripts inside scripts/ and invoke them by command.",
                        "SKILL.md",
                        lineno,
                        gate="rule_5",
                    )
                    break

    # Walk directory for hygiene, assets, CDN, secrets, and Python checks
    total_bytes = 0
    file_count = 0
    font_files: list[str] = []
    font_license_present = False
    py_files: list[Path] = []
    junk_found: list[str] = []
    third_party_imports: set[str] = set()
    optional_imports: set[str] = set()

    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dp = Path(dirpath)
        rel_dir = dp.relative_to(skill_dir)
        for d in list(dirnames):
            if d in JUNK_DIRS:
                junk_found.append((rel_dir / d).as_posix())
            if d in SKIP_DIRS:
                dirnames.remove(d)
        for fname in filenames:
            fpath = dp / fname
            rel = fpath.relative_to(skill_dir).as_posix()
            if fname in JUNK_NAMES or fname.endswith((".pyc", ".pyo")):
                junk_found.append(rel)
                continue
            file_count += 1
            try:
                total_bytes += fpath.stat().st_size
            except OSError:
                pass

            ext = fpath.suffix.lower()
            upper_name = fname.upper()
            if ext in FONT_EXTS:
                font_files.append(rel)
            if "OFL" in upper_name or ("LICENSE" in upper_name and rel != "LICENSE") or "font-and-license" in fname.lower():
                font_license_present = True
            if ext == ".py" and rel.startswith("scripts/"):
                py_files.append(fpath)

            if ext in CODE_ASSET_EXTS or ext in {".md", ".json", ".yaml", ".yml", ".txt"}:
                if fpath.stat().st_size > 2_000_000:
                    continue
                content = fpath.read_text(encoding="utf-8", errors="replace")
                is_doc_meta = fname.upper().startswith(("README", "LICENSE", "OFL"))
                is_script_or_asset = rel.startswith(("scripts/", "assets/"))

                for sec_name, pat in SECRET_PATTERNS:
                    if pat.search(content):
                        add("ERROR", "SECURITY", "HARDCODED_SECRET", f"Potential hardcoded secret ({sec_name}) detected.", rel)

                if not is_doc_meta and not is_meta_creator:
                    for lineno, line in enumerate(content.splitlines(), 1):
                        m = PERSONAL_PATH_RE.search(line)
                        if m:
                            user_tok = (m.group(1) or m.group(2) or "").lower()
                            if user_tok not in PLACEHOLDER_USERS:
                                add(
                                    "ERROR",
                                    "SECURITY",
                                    "PERSONAL_ABS_PATH",
                                    f"Hardcoded local absolute path found: '{m.group(0)}'",
                                    rel,
                                    lineno,
                                )
                                break

                if (rel == "SKILL.md" or rel.startswith("scripts/")) and not is_meta_creator:
                    for pat in UNFINISHED_STUB_PATTERNS:
                        for lineno, line in enumerate(content.splitlines(), 1):
                            if pat.search(line):
                                add(
                                    "ERROR",
                                    "AUDIT_RULE_6",
                                    "UNFINISHED_PLACEHOLDER",
                                    f"Unfinished scaffold placeholder '{pat.pattern}' left in deliverable.",
                                    rel,
                                    lineno,
                                    gate="rule_6",
                                )
                                break

                if is_script_or_asset and ext in CODE_ASSET_EXTS and not is_meta_creator:
                    for lineno, line in enumerate(content.splitlines(), 1):
                        stripped = line.strip()
                        if stripped.startswith(("#", "//", "/*", "*")):
                            continue
                        for host in FORBIDDEN_CDN_HOSTS:
                            if host in line:
                                add(
                                    "ERROR",
                                    "AUDIT_RULE_4",
                                    "AUDIT_RULE_4_EXTERNAL_CDN",
                                    f"External CDN/font URL '{host}' found; bundle assets locally instead.",
                                    rel,
                                    lineno,
                                    gate="rule_4",
                                )

    if junk_found:
        sample = ", ".join(sorted(set(junk_found))[:6])
        add(
            "WARNING",
            "HYGIENE",
            "JUNK_ARTIFACT",
            f"Found local junk/runtime artifacts ({len(junk_found)}): {sample}. Clean or use package_skill.py.",
        )

    if font_files and not font_license_present:
        refs_text = ""
        if refs_dir.is_dir():
            for rf in refs_dir.glob("*.md"):
                if "font" in rf.name.lower() or "license" in rf.name.lower():
                    refs_text += rf.read_text(encoding="utf-8", errors="replace")
        if "OFL" not in refs_text and "Apache" not in refs_text and "License" not in refs_text:
            add(
                "WARNING",
                "ASSETS",
                "MISSING_FONT_LICENSE",
                f"Bundled {len(font_files)} font file(s) without an accompanying OFL/font license file.",
            )

    if total_bytes > 80 * 1024 * 1024:
        mb = total_bytes / (1024 * 1024)
        add("WARNING", "ASSETS", "LARGE_SKILL_PACKAGE", f"Total skill size is {mb:.1f} MB (>80 MB); verify assets are trimmed.")

    # Python AST syntax & dependency check
    local_script_mods = {p.stem for p in py_files}
    any_non_stdlib_imports: set[str] = set()
    for py_path in py_files:
        rel = py_path.relative_to(skill_dir).as_posix()
        src = py_path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src, filename=rel)
        except SyntaxError as exc:
            add("ERROR", "PYTHON", "PYTHON_SYNTAX_ERROR", f"SyntaxError: {exc.msg}", rel, exc.lineno, gate="rule_6")
            continue

        uncond, opt, dangerous = collect_python_imports(tree)
        for lineno, call_desc in dangerous:
            sev = "ERROR" if resolved_target == "inapp" else "WARNING"
            add(
                sev,
                "SECURITY",
                "DANGEROUS_SHELL_CALL",
                f"Avoid {call_desc}; pass argv lists with shell=False.",
                rel,
                lineno,
            )

        for mod in sorted(uncond):
            if mod in STDLIB_NAMES or mod in local_script_mods:
                continue
            any_non_stdlib_imports.add(mod)
            if mod in INAPP_PREINSTALLED_PY:
                continue
            third_party_imports.add(mod)
            if resolved_target == "inapp":
                if mod in HEAVY_NON_SANDBOX_PY:
                    add(
                        "ERROR",
                        "AUDIT_RULE_2",
                        "AUDIT_RULE_2_HEAVY_DEPENDENCY",
                        f"Unconditional import '{mod}' requires extra external installation/service not guaranteed in sandbox.",
                        rel,
                        gate="rule_2",
                    )
                else:
                    add(
                        "WARNING",
                        "AUDIT_RULE_2",
                        "NON_ALLOWLIST_IMPORT",
                        f"Unconditional import '{mod}' is outside base in-app allowlist (stdlib, PIL, numpy); verify sandbox availability or guard with try/except fallback.",
                        rel,
                        gate="rule_2",
                    )
        for mod in sorted(opt):
            if mod in STDLIB_NAMES or mod in local_script_mods:
                continue
            any_non_stdlib_imports.add(mod)
            if mod not in INAPP_PREINSTALLED_PY:
                optional_imports.add(mod)

    if resolved_target == "general" and any_non_stdlib_imports and not (skill_dir / "requirements.txt").is_file():
        add(
            "WARNING",
            "PYTHON",
            "MISSING_REQUIREMENTS_TXT",
            f"Scripts import non-stdlib package(s) ({', '.join(sorted(any_non_stdlib_imports))}) but requirements.txt is missing.",
        )

    # Dual-mode contract checks
    if not is_meta_creator:
        if resolved_target == "inapp":
            render_py = skill_dir / "scripts" / "render.py"
            if render_py.is_file():
                r_text = render_py.read_text(encoding="utf-8", errors="replace")
                if "--config-json" in skill_text and "--config-json" not in r_text:
                    add(
                        "ERROR",
                        "INAPP_CONTRACT",
                        "RENDER_CLI_MISMATCH",
                        "SKILL.md invokes scripts/render.py with '--config-json', but scripts/render.py does not declare '--config-json'.",
                        "scripts/render.py",
                    )
            is_video_skill = bool(re.search(r"\bMP4\b|\.mp4|短视频|动态海报", skill_text))
            if is_video_skill and (skill_dir / "scripts").is_dir():
                has_publish_rule = any(
                    tok in skill_text
                    for tok in ("publish_file_paths", "artifact.relative_path", "读取列表与发布列表", "读取列表和发布列表", "仅发布唯一最终")
                )
                if not has_publish_rule:
                    add(
                        "WARNING",
                        "INAPP_CONTRACT",
                        "MISSING_VIDEO_PUBLISH_RULE",
                        "Video skill should explicitly document inspecting preview frames privately and publishing only the final MP4 (never via webpage cards).",
                        "SKILL.md",
                    )
        else:
            leaked_in_skill = sorted(set(HOST_BOUND_TOKEN_RE.findall(skill_text)))
            if leaked_in_skill:
                add(
                    "ERROR",
                    "GENERAL_CONTRACT",
                    "INAPP_TOOL_LEAK_IN_GENERAL",
                    f"Pure general skill references host-bound sandbox identifier(s): {', '.join(leaked_in_skill)}. Use tool-agnostic wording or switch --target inapp.",
                    "SKILL.md",
                )
            if refs_dir.is_dir():
                for rf in sorted(refs_dir.rglob("*.md")):
                    rtxt = rf.read_text(encoding="utf-8", errors="replace")
                    leaked_ref = sorted(set(HOST_BOUND_TOKEN_RE.findall(rtxt)))
                    if leaked_ref:
                        add(
                            "ERROR",
                            "GENERAL_CONTRACT",
                            "INAPP_TOOL_LEAK_IN_GENERAL",
                            f"Reference doc mentions host-bound sandbox identifier(s): {', '.join(leaked_ref)}.",
                            rf.relative_to(skill_dir).as_posix(),
                        )

    stats = {
        "file_count": file_count,
        "total_bytes": total_bytes,
        "skill_md_lines": line_count,
        "python_scripts": len(py_files),
        "bundled_fonts": len(font_files),
        "third_party_imports": sorted(third_party_imports),
        "optional_imports": sorted(optional_imports),
    }
    return _finalize(skill_dir, resolved_target, skill_name, findings, strict, stats)


def _compute_admission_gates(findings: list[Finding]) -> dict[str, str]:
    gate_keys = (
        ("rule_1", "rule_1_no_mandatory_external_api"),
        ("rule_2", "rule_2_no_mandatory_extra_download"),
        ("rule_3", "rule_3_no_mandatory_3p_login"),
        ("rule_4", "rule_4_no_mandatory_external_web"),
        ("rule_5", "rule_5_independent_media_deliverable"),
        ("rule_6", "rule_6_valid_installable_skill"),
        ("rule_7", "rule_7_required_files_and_paths"),
    )
    out: dict[str, str] = {}
    for short_key, full_key in gate_keys:
        matched = [f for f in findings if f.gate == short_key]
        if any(f.severity == "ERROR" for f in matched):
            out[full_key] = "block"
        elif any(f.severity == "WARNING" for f in matched):
            out[full_key] = "warn"
        else:
            out[full_key] = "pass"
    return out


def _finalize(
    skill_dir: Path,
    target: str,
    skill_name: str | None,
    findings: list[Finding],
    strict: bool,
    stats: dict[str, Any],
) -> dict[str, Any]:
    errors = [f for f in findings if f.severity == "ERROR"]
    warnings = [f for f in findings if f.severity == "WARNING"]
    passed = len(errors) == 0 and (not strict or len(warnings) == 0)
    return {
        "status": "pass" if passed else "fail",
        "skill_name": skill_name or skill_dir.name,
        "skill_dir": str(skill_dir),
        "target": target,
        "admission_gates": _compute_admission_gates(findings),
        "summary": {
            "errors": len(errors),
            "warnings": len(warnings),
            **stats,
        },
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="7-gate preflight validator for creation skills.")
    parser.add_argument("skill_dir", help="Path to the skill directory containing SKILL.md")
    parser.add_argument(
        "--target",
        default="auto",
        choices=("auto", "inapp", "general"),
        help="Target runtime mode to validate against (default: auto)",
    )
    parser.add_argument("--strict", action="store_true", help="Fail if any warnings are present")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    args = parser.parse_args()

    report = validate_skill(Path(args.skill_dir), target=args.target, strict=args.strict)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        s = report["summary"]
        print(f"Skill Validation: {report['skill_name']} (target={report['target']})")
        print(
            f"  Status  : {report['status'].upper()} "
            f"(errors={s['errors']}, warnings={s['warnings']}, "
            f"files={s.get('file_count', 0)}, size={s.get('total_bytes', 0) / 1024:.1f} KB)"
        )
        gates = report["admission_gates"]
        gate_str = " ".join(f"R{idx}:{val.upper()}" for idx, val in enumerate(gates.values(), 1))
        print(f"  7-Gates : {gate_str}")
        for item in report["findings"]:
            loc = ""
            if item["file"]:
                loc = f" [{item['file']}" + (f":{item['line']}]" if item["line"] else "]")
            print(f"  [{item['severity']:7s}] {item['code']}{loc}: {item['message']}")

    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
