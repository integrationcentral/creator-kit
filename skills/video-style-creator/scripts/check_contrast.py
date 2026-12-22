#!/usr/bin/env python3
"""Check WCAG contrast for caption and text colors.

Two modes:

  One pair:
    python3 check_contrast.py "#FFFFFF" "#1F3A2E" --minimum 4.5

  Every pair declared in a style sheet:
    python3 check_contrast.py --preview path/to/approved-video-style.html

Preview mode reads CSS custom properties (--name: #RRGGBB) from the file and the
JSON list in <script id="caption-contrast-pairs">. Each entry is
{"name", "foreground", "background", "minimum"}, where foreground and background are
token names without the leading "--". Exits 1 if any pair fails or is unreadable.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")
TOKEN_RE = re.compile(r"--([a-zA-Z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})\b")
PAIRS_RE = re.compile(
    r'<script[^>]*id=["\']caption-contrast-pairs["\'][^>]*>(.*?)</script>',
    re.DOTALL | re.IGNORECASE,
)


def parse_hex(value: str) -> tuple[int, int, int]:
    match = HEX_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Invalid color {value!r}. Use six-digit hex such as #1A2B3C.")
    raw = match.group(1)
    return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(foreground: str, background: str) -> float:
    a = luminance(parse_hex(foreground))
    b = luminance(parse_hex(background))
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def check_pair(name: str, fg: str, bg: str, minimum: float) -> bool:
    value = ratio(fg, bg)
    ok = value + 1e-9 >= minimum
    status = "PASS" if ok else "FAIL"
    print(f"{status}  {value:5.2f}:1 (needs {minimum}:1)  {name}  {fg} on {bg}")
    return ok


def check_preview(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    tokens = {name: color for name, color in TOKEN_RE.findall(text)}
    block = PAIRS_RE.search(text)
    if not block:
        print("FAIL  No <script id=\"caption-contrast-pairs\"> block found.")
        return False
    try:
        pairs = json.loads(block.group(1))
    except json.JSONDecodeError as exc:
        print(f"FAIL  Contrast pairs are not valid JSON: {exc}")
        return False
    if not isinstance(pairs, list) or not pairs:
        print("FAIL  Contrast pairs must be a non-empty list.")
        return False

    all_ok = True
    for entry in pairs:
        name = entry.get("name", "(unnamed)")
        fg_token, bg_token = entry.get("foreground"), entry.get("background")
        minimum = float(entry.get("minimum", 4.5))
        missing = [t for t in (fg_token, bg_token) if t not in tokens]
        if missing:
            print(f"FAIL  {name}: missing CSS token(s) {', '.join('--' + str(m) for m in missing)}")
            all_ok = False
            continue
        all_ok &= check_pair(name, tokens[fg_token], tokens[bg_token], minimum)
    return all_ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("foreground", nargs="?")
    parser.add_argument("background", nargs="?")
    parser.add_argument("--minimum", type=float, default=4.5)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()

    try:
        if args.preview:
            return 0 if check_preview(args.preview) else 1
        if not (args.foreground and args.background):
            parser.error("Give two colors, or --preview with a style sheet.")
        return 0 if check_pair("pair", args.foreground, args.background, args.minimum) else 1
    except (ValueError, OSError) as exc:
        print(f"FAIL  {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
