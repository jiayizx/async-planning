#!/usr/bin/env python3
"""Prepare an anonymized code export for double-blind submission.

Copies the repository without .git metadata, then scrubs identifying URLs,
emails, and author metadata from tracked content.

Usage:
    python scripts/prepare_anonymous_export.py
    python scripts/prepare_anonymous_export.py --output /tmp/anonymous_export --zip
    python scripts/prepare_anonymous_export.py --dry-run
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Paths skipped entirely during export (relative to repo root).
DEFAULT_EXCLUDE_DIRS = {
    ".git",
    ".cursor",
    "__pycache__",
    "results",
    ".venv",
    "venv",
    "env",
    ".idea",
    ".vscode",
}

DEFAULT_EXCLUDE_FILES = {
    ".DS_Store",
    ".env",
}

# Export tooling is for authors only; including it can re-introduce search terms.
EXPORT_EXCLUDE_REL_PATHS = {
    "scripts/prepare_anonymous_export.py",
    "scripts/prepare_anonymous_export.sh",
}

TEXT_SUFFIXES = {
    ".py", ".md", ".sh", ".txt", ".json", ".yml", ".yaml", ".toml",
    ".cfg", ".ini", ".csv", ".bib", ".tex", ".rst", ".ipynb",
}

# (pattern, replacement) applied to text files. Order matters.
GLOBAL_REPLACEMENTS: list[tuple[str, str]] = [
    ("fangrulin/asynchow", "asynchow-benchmark"),
    ("https://huggingface.co/datasets/fangrulin/asynchow", ""),
    ("https://github.com/fangru-lin/graph-llm-asynchow-plan", "[baseline repository redacted]"),
    ("https://github.com/zsq259/Plan-over-Graph.git", "[baseline repository redacted]"),
    ("https://github.com/zsq259/Plan-over-Graph", "[baseline repository redacted]"),
    ("https://github.com/jiayizx/async_planning", "[repository redacted]"),
    ("https://github.com/jiayizx/async_planning.git", "[repository redacted]"),
    (
        "https://github.com/CassieHuang22/llm-as-pddl-formalizer",
        "prior public work on LLM-as-PDDL formalization",
    ),
    ("jiayizx0427@gmail.com", "[redacted]"),
    ("jiayizx@outlook.com", "[redacted]"),
    ("catherineyin13@gmail.com", "[redacted]"),
    ("gg387@cornell.edu", "[redacted]"),
    ("michael.achmann@informatik.uni-regensburg.de", "[redacted]"),
]

README_REPLACEMENTS: list[tuple[str, str]] = [
    (
        "Evaluate LLM asynchronous planning on the [`fangrulin/asynchow`]"
        "(https://huggingface.co/datasets/fangrulin/asynchow) dataset.",
        "Evaluate LLM asynchronous planning on the Asynchow benchmark dataset.",
    ),
    (
        "git submodule update --init --recursive",
        "# Baseline submodules omitted for anonymous review",
    ),
    (
        "│   └── graph-llm-asynchow-plan/   # PLaG submodule",
        "│   └── (third-party baseline code)/",
    ),
]

BASELINE_REPLACEMENTS: list[tuple[str, str]] = [
    ("https://github.com/portal-cornell/robotouille", "[robotouille repository redacted]"),
    ("https://portal-cornell.github.io/robotouille/", "[project website redacted]"),
    ("https://portal-cornell.github.io/demo2code/", "[project website redacted]"),
    ("https://portal-cornell.github.io/llms-for-planning/", "[project website redacted]"),
    ("https://github.com/michaelachmann/gpt-cost-estimator", "[repository redacted]"),
    ("https://go.ur.de/michael-achmann", "[redacted]"),
    ("Michael Achmann", "Anonymous"),
]

ROBOTOUILLE_SETUP_REPLACEMENTS: list[tuple[str, str]] = [
    ("author='Gonzalo Gonzalez'", "author='Anonymous'"),
    ('author="Gonzalo Gonzalez"', 'author="Anonymous"'),
    ("author_email='gg387@cornell.edu'", "author_email='anonymous@example.com'"),
    ('author_email="gg387@cornell.edu"', 'author_email="anonymous@example.com"'),
    ("author=\"Michael Achmann\"", "author=\"Anonymous\""),
    ("author_email=\"michael.achmann@informatik.uni-regensburg.de\"", "author_email=\"anonymous@example.com\""),
    ("url=\"https://github.com/michaelachmann/gpt-cost-estimator/\"", "url=\"[redacted]\""),
]

ROBOTOUILLE_README_SECTION_MARKERS = (
    "<!-- CITATION -->",
    "<!-- CONTACT -->",
    "<!-- ACKNOWLEDGMENTS -->",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export an anonymized copy of this repository for blind review.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "anonymous_export",
        help="Destination directory for the export (default: ./anonymous_export)",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Also write anonymous_export.zip next to the output directory",
    )
    parser.add_argument(
        "--exclude-data",
        action="store_true",
        help="Omit the data/ directory (smaller bundle; include if reviewers need tasks)",
    )
    parser.add_argument(
        "--exclude-baselines",
        action="store_true",
        help="Omit the baselines/ directory entirely",
    )
    parser.add_argument(
        "--keep-baseline-metadata",
        action="store_true",
        help="Do not strip third-party author/contact blocks under baselines/",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without writing files",
    )
    parser.add_argument(
        "--source-root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root to export (default: parent of scripts/)",
    )
    return parser.parse_args()


def should_skip(rel_path: Path, *, exclude_data: bool, exclude_baselines: bool) -> bool:
    rel_posix = rel_path.as_posix()
    if rel_posix in EXPORT_EXCLUDE_REL_PATHS:
        return True
    parts = rel_path.parts
    if parts and parts[0] in DEFAULT_EXCLUDE_DIRS:
        return True
    if rel_path.name in DEFAULT_EXCLUDE_FILES:
        return True
    if exclude_data and parts and parts[0] == "data":
        return True
    if exclude_baselines and parts and parts[0] == "baselines":
        return True
    if any(part == ".git" for part in parts):
        return True
    return False


def strip_robotouille_readme_sections(text: str) -> str:
    for marker in ROBOTOUILLE_README_SECTION_MARKERS:
        idx = text.find(marker)
        if idx != -1:
            text = text[:idx].rstrip() + "\n"
    # Remove Cornell contact line if it appears outside the stripped blocks.
    text = re.sub(
        r"^Gonzalo Gonzalez - .+\n",
        "",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"Please contact gg387@cornell\.edu[^\n]*\n?",
        "",
        text,
    )
    return text


def apply_replacements(text: str, replacements: list[tuple[str, str]]) -> str:
    for old, new in replacements:
        if old.startswith("(") or "\\" in old:
            text = re.sub(old, new, text)
        else:
            text = text.replace(old, new)
    return text


def scrub_text_file(
    rel: Path,
    original: str,
    *,
    strip_baseline_metadata: bool,
) -> tuple[str, bool]:
    updated = original
    rel_posix = rel.as_posix()

    if rel.name == "README.md" and not rel_posix.startswith("baselines/"):
        updated = apply_replacements(updated, README_REPLACEMENTS)

    updated = apply_replacements(updated, GLOBAL_REPLACEMENTS)

    if strip_baseline_metadata and rel_posix.startswith("baselines/robotouille/"):
        updated = apply_replacements(updated, BASELINE_REPLACEMENTS)
        if rel_posix.endswith("baselines/robotouille/setup.py") or rel_posix.endswith(
            "baselines/robotouille/agents/prompt_builder/gpt-cost-estimator/setup.py"
        ):
            updated = apply_replacements(updated, ROBOTOUILLE_SETUP_REPLACEMENTS)
        if rel_posix.endswith("baselines/robotouille/README.md"):
            updated = strip_robotouille_readme_sections(updated)

    updated = re.sub(r"\n{3,}", "\n\n", updated)
    return updated, updated != original


def iter_source_files(source_root: Path, *, exclude_data: bool, exclude_baselines: bool):
    for path in sorted(source_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(source_root)
        if should_skip(rel, exclude_data=exclude_data, exclude_baselines=exclude_baselines):
            continue
        yield rel, path


def copy_tree(
    source_root: Path,
    output_root: Path,
    *,
    exclude_data: bool,
    exclude_baselines: bool,
    strip_baseline_metadata: bool,
    dry_run: bool,
) -> tuple[int, int, list[str]]:
    copied = 0
    modified = 0
    notes: list[str] = []

    if output_root.exists() and not dry_run:
        shutil.rmtree(output_root)
    if not dry_run:
        output_root.mkdir(parents=True, exist_ok=True)

    for rel, src in iter_source_files(
        source_root,
        exclude_data=exclude_data,
        exclude_baselines=exclude_baselines,
    ):
        if rel.name == ".gitmodules":
            notes.append("Removed .gitmodules (submodule URLs identify authors).")
            continue

        dst = output_root / rel
        if dry_run:
            copied += 1
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)

        if src.suffix.lower() in TEXT_SUFFIXES:
            original = src.read_text(encoding="utf-8")
            scrubbed, changed = scrub_text_file(
                rel,
                original,
                strip_baseline_metadata=strip_baseline_metadata,
            )
            dst.write_text(scrubbed, encoding="utf-8")
            copied += 1
            if changed:
                modified += 1
                notes.append(f"Scrubbed text: {rel.as_posix()}")
        else:
            shutil.copy2(src, dst)
            copied += 1

    readme = output_root / "ANONYMOUS_EXPORT_README.txt"
    readme_text = (
        "Anonymous export for double-blind review.\n"
        "\n"
        "This bundle excludes version-control metadata and scrubs author-identifying\n"
        "URLs and emails from source files. Dataset id 'asynchow-benchmark' is a\n"
        "placeholder; use the dataset copy supplied with the submission.\n"
    )
    if dry_run:
        notes.append("Would write ANONYMOUS_EXPORT_README.txt")
    else:
        readme.write_text(readme_text, encoding="utf-8")

    return copied, modified, notes


def write_zip(source_dir: Path, zip_path: Path, *, dry_run: bool) -> None:
    if dry_run:
        print(f"[dry-run] Would create zip: {zip_path}")
        return
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(source_dir.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(source_dir).as_posix())


def main() -> int:
    args = parse_args()
    source_root = args.source_root.resolve()
    output_root = args.output.resolve()
    strip_baseline_metadata = not args.keep_baseline_metadata

    if not source_root.is_dir():
        print(f"Source root not found: {source_root}", file=sys.stderr)
        return 1

    print(f"Source:  {source_root}")
    print(f"Output:  {output_root}")
    print(f"Options: exclude_data={args.exclude_data}, exclude_baselines={args.exclude_baselines}, "
          f"strip_baseline_metadata={strip_baseline_metadata}, dry_run={args.dry_run}")
    print()

    copied, modified, notes = copy_tree(
        source_root,
        output_root,
        exclude_data=args.exclude_data,
        exclude_baselines=args.exclude_baselines,
        strip_baseline_metadata=strip_baseline_metadata,
        dry_run=args.dry_run,
    )

    if args.zip:
        zip_path = output_root.parent / f"{output_root.name}.zip"
        write_zip(output_root, zip_path, dry_run=args.dry_run)
        if not args.dry_run:
            print(f"Zip:     {zip_path}")

    print(f"Copied {copied} file(s); scrubbed {modified} text file(s).")
    if notes:
        print("\nNotable actions:")
        for note in notes[:40]:
            print(f"  - {note}")
        if len(notes) > 40:
            print(f"  ... and {len(notes) - 40} more")

    if args.dry_run:
        print("\n[dry-run] No files were written.")
    else:
        print(f"\nDone. Anonymous export ready at: {output_root}")
        print("Verify the bundle before submitting (search for emails, github.com/jiayizx, fangrulin).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
