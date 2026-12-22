#!/usr/bin/env python3
"""Validate a personal video-style skill folder and package it as one ZIP.

    python3 package_skill.py /path/to/<skill-name> /path/to/<skill-name>.zip \
        --forbidden-source-name "Reference Creator"

Checks:
  - The folder name matches the frontmatter name (lowercase, hyphenated)
  - The frontmatter has a description
  - Every local Markdown link resolves inside the folder
  - No unfinished placeholders or fictional example values remain
  - No forbidden source names (reference creators) appear
  - No video, audio, image-asset, font, or archive files are inside
  - No hidden system files, symbolic links, or paths that escape the folder
  - references/approved-video-style.html exists and is marked approved with an owner
  - The finished ZIP has one root folder and extracts cleanly
Exits 1 on the first failure and prints why.
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
import zipfile
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
FM_NAME_RE = re.compile(r"^name:\s*(\S+)\s*$", re.MULTILINE)
FM_DESC_RE = re.compile(r"^description:\s*\S", re.MULTILINE)
LOCAL_LINK_RE = re.compile(r"\[[^\]]+\]\((?!https?://|mailto:|#)([^)\s]+)\)")

BLOCKED_SUFFIXES = {
    # video
    ".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mxf",
    # audio
    ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".aiff", ".aif",
    # fonts
    ".ttf", ".otf", ".woff", ".woff2", ".ttc",
    # logo and image assets (stills belong in the brand folder, not the package)
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".psd", ".ai", ".eps", ".heic",
    # archives
    ".zip", ".skill", ".tar", ".gz", ".7z", ".rar",
}
HIDDEN_NAMES = {".DS_Store", "Thumbs.db", "__pycache__", ".pytest_cache"}
TEXT_SUFFIXES = {".md", ".html", ".htm", ".txt", ".json", ".yaml", ".yml", ".css", ".py"}

PLACEHOLDERS = {
    "TODO marker": re.compile(r"\bTODO\b"),
    "TBD marker": re.compile(r"\bTBD\b"),
    "bracketed placeholder": re.compile(
        r"\[(?:Person or business|date|path|values?|hex|font|Caption font|skill name)\]",
        re.IGNORECASE,
    ),
    "fictional example business": re.compile(r"\bMaple Studio\b"),
    "fictional example font": re.compile(r"\bFictional Sans\b"),
    "draft status label": re.compile(r"Draft for approval"),
}


def fail(message: str) -> None:
    print(f"FAIL  {message}")
    sys.exit(1)


def collect(skill_dir: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(skill_dir.rglob("*")):
        rel = path.relative_to(skill_dir)
        if any(part in HIDDEN_NAMES for part in rel.parts):
            fail(f"Remove system file or folder: {rel}")
        if path.is_symlink():
            fail(f"Symbolic links are not allowed: {rel}")
        if path.is_dir():
            continue
        if path.suffix.lower() in BLOCKED_SUFFIXES:
            fail(f"Media, font, image, or archive file must stay in the brand folder: {rel}")
        if path.suffix.lower() not in TEXT_SUFFIXES:
            fail(f"Unexpected file type: {rel}")
        files.append(path)
    return files


def check_frontmatter(skill_dir: Path, text: str) -> None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        fail("SKILL.md must start with --- frontmatter ---")
    body = match.group(1)
    name = FM_NAME_RE.search(body)
    if not name:
        fail("Frontmatter is missing name")
    if not NAME_RE.fullmatch(name.group(1)):
        fail(f"Name must be lowercase and hyphenated: {name.group(1)!r}")
    if name.group(1) != skill_dir.name:
        fail(f"Folder name {skill_dir.name!r} does not match frontmatter name {name.group(1)!r}")
    if not FM_DESC_RE.search(body):
        fail("Frontmatter is missing description")


def check_links(skill_dir: Path, path: Path, text: str) -> None:
    for target in LOCAL_LINK_RE.findall(text):
        resolved = (path.parent / target.split("#")[0]).resolve()
        if skill_dir.resolve() not in resolved.parents and resolved != skill_dir.resolve():
            fail(f"Link escapes the skill folder in {path.name}: {target}")
        if not resolved.exists():
            fail(f"Broken local link in {path.name}: {target}")


def check_text(skill_dir: Path, files: list[Path], forbidden: list[str]) -> None:
    for path in files:
        rel = path.relative_to(skill_dir)
        text = path.read_text(encoding="utf-8")
        for label, pattern in PLACEHOLDERS.items():
            if pattern.search(text):
                fail(f"{label} found in {rel}")
        for source in forbidden:
            if source and source.lower() in text.lower():
                fail(f"Forbidden source name {source!r} found in {rel}")
        if path.suffix == ".md":
            check_links(skill_dir, path, text)


def check_style_sheet(skill_dir: Path) -> None:
    sheet = skill_dir / "references" / "approved-video-style.html"
    if not sheet.exists():
        fail("Missing references/approved-video-style.html")
    text = sheet.read_text(encoding="utf-8")
    if not re.search(r'name=["\']video-style-status["\']\s+content=["\']approved["\']', text):
        fail("Style sheet video-style-status must be 'approved'")
    owner = re.search(r'name=["\']video-style-owner["\']\s+content=["\']([^"\']*)["\']', text)
    if not owner or not owner.group(1).strip():
        fail("Style sheet video-style-owner must name the person or business")
    if re.search(r"data:(?:video|audio|font)/", text, re.IGNORECASE):
        fail("Style sheet embeds video, audio, or font data")


def write_zip(skill_dir: Path, output: Path, files: list[Path]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path(skill_dir.name) / path.relative_to(skill_dir))


def round_trip(output: Path, root: str) -> None:
    with zipfile.ZipFile(output) as archive:
        bad = archive.testzip()
        if bad:
            fail(f"Corrupt entry in ZIP: {bad}")
        names = archive.namelist()
        for name in names:
            if name.startswith("/") or ".." in Path(name).parts:
                fail(f"Unsafe path in ZIP: {name}")
            if Path(name).parts[0] != root:
                fail(f"ZIP must have one root folder named {root}: {name}")
        with tempfile.TemporaryDirectory() as tmp:
            archive.extractall(tmp)
            extracted = Path(tmp) / root
            if not (extracted / "SKILL.md").exists():
                fail("Extracted ZIP has no SKILL.md")
            if not (extracted / "references" / "approved-video-style.html").exists():
                fail("Extracted ZIP has no approved style sheet")
    print(f"OK    {output} ({len(names)} files)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("output_zip", type=Path)
    parser.add_argument("--forbidden-source-name", action="append", default=[])
    args = parser.parse_args()

    skill_dir = args.skill_dir.resolve()
    if not skill_dir.is_dir():
        fail(f"Not a folder: {skill_dir}")
    if args.output_zip.suffix.lower() != ".zip":
        fail("Output must end in .zip")
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        fail("Missing SKILL.md")

    files = collect(skill_dir)
    check_frontmatter(skill_dir, skill_md.read_text(encoding="utf-8"))
    check_text(skill_dir, files, args.forbidden_source_name)
    check_style_sheet(skill_dir)
    write_zip(skill_dir, args.output_zip.resolve(), files)
    round_trip(args.output_zip.resolve(), skill_dir.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
