#!/usr/bin/env python3
"""Zero-dependency packager for creation skills.

Runs validate_skill.py (7-gate admission & contract preflight) first, blocks packaging on any ERROR,
filters runtime junk (.git, .DS_Store, __pycache__, work/, outputs/), creates a deterministic .zip
archive, and prints a structured verification summary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate_skill as vs  # noqa: E402

EXCLUDE_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "node_modules",
    "work",
    "outputs",
    "dist",
}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}
EXCLUDE_SUFFIXES = (".pyc", ".pyo", ".tmp", ".bak")


def iter_clean_files(skill_dir: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fname in sorted(filenames):
            if fname in EXCLUDE_FILES or fname.endswith(EXCLUDE_SUFFIXES):
                continue
            files.append(Path(dirpath) / fname)
    return files


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_zip(skill_dir: Path, archive_root: str, out_zip: Path) -> tuple[int, int, dict[str, int]]:
    clean_files = iter_clean_files(skill_dir)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    uncompressed = 0
    buckets = {"references": 0, "scripts": 0, "assets": 0, "agents": 0, "other": 0}

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fpath in clean_files:
            rel = fpath.relative_to(skill_dir).as_posix()
            top = rel.split("/", 1)[0]
            buckets[top if top in buckets else "other"] += 1
            data = fpath.read_bytes()
            uncompressed += len(data)

            zi = zipfile.ZipInfo(f"{archive_root}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if (rel.startswith("scripts/") and rel.endswith((".py", ".sh"))) else 0o644
            zi.external_attr = (0o100000 | mode) << 16
            zf.writestr(zi, data)

    return len(clean_files), uncompressed, buckets


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate (7-gate) and package a skill into a clean zip archive.")
    parser.add_argument("skill_dir", help="Path to the skill directory containing SKILL.md")
    parser.add_argument(
        "--target",
        default="auto",
        choices=("auto", "inapp", "general"),
        help="Target runtime mode to validate against (default: auto)",
    )
    parser.add_argument("--out", help="Output .zip file path or output directory (default: <parent>/<name>.zip)")
    parser.add_argument("--strict", action="store_true", help="Fail packaging if validation has warnings")
    parser.add_argument("--manifest", action="store_true", help="Also write <zip>.manifest.json next to the archive")
    parser.add_argument("--json", action="store_true", help="Print structured JSON summary")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).resolve()
    report = vs.validate_skill(skill_dir, target=args.target, strict=args.strict)
    if report["status"] != "pass":
        if args.json:
            print(json.dumps({"status": "blocked", "validation": report}, ensure_ascii=False, indent=2))
        else:
            print(
                f"BLOCKED: validation failed for '{report['skill_name']}' "
                f"(errors={report['summary']['errors']}, warnings={report['summary']['warnings']})."
            )
            for item in report["findings"]:
                if item["severity"] == "ERROR" or args.strict:
                    loc = f" [{item['file']}]" if item["file"] else ""
                    print(f"  [{item['severity']}] {item['code']}{loc}: {item['message']}")
        return 1

    skill_name = report["skill_name"]
    if args.out:
        out_p = Path(args.out).resolve()
        out_zip = (out_p / f"{skill_name}.zip") if (out_p.is_dir() or not out_p.suffix) else out_p
    else:
        out_zip = skill_dir.parent / f"{skill_name}.zip"

    file_count, uncompressed, buckets = build_zip(skill_dir, skill_name, out_zip)
    zip_bytes = out_zip.stat().st_size
    digest = sha256_file(out_zip)

    summary = {
        "status": "packaged",
        "skill_name": skill_name,
        "target": report["target"],
        "zip_path": str(out_zip),
        "sha256": digest,
        "file_count": file_count,
        "uncompressed_bytes": uncompressed,
        "zip_bytes": zip_bytes,
        "sub_resources": buckets,
        "admission_gates": report["admission_gates"],
        "validation": {
            "status": report["status"],
            "errors": report["summary"]["errors"],
            "warnings": report["summary"]["warnings"],
        },
    }

    if args.manifest:
        manifest_path = out_zip.with_suffix(out_zip.suffix + ".manifest.json")
        manifest_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary["manifest_path"] = str(manifest_path)

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"Packaged '{skill_name}' (target={report['target']}) -> {out_zip}")
        print(f"  Files   : {file_count} (refs={buckets['references']}, scripts={buckets['scripts']}, assets={buckets['assets']})")
        print(f"  Size    : {zip_bytes / 1024:.1f} KB zip ({uncompressed / 1024:.1f} KB uncompressed)")
        print(f"  SHA-256 : {digest}")
        gates = " ".join(f"R{idx}:{val.upper()}" for idx, val in enumerate(report["admission_gates"].values(), 1))
        print(f"  7-Gates : {gates}")
        print(f"  Check   : PASS (errors={report['summary']['errors']}, warnings={report['summary']['warnings']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
