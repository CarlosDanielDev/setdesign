#!/usr/bin/env python3
"""Gate `slop-check`: fail with `file:line` for every banned AI-look pattern found in the source.

    python3 scripts/slop_check.py [--root PROJECT]    # exit 0 clean, 1 with one line per finding

The nine patterns are listed in rules/banlist.md. This is option A of the ADR: plain regex over the
source, fast, with possible false positives. Silence one finding on purpose with a comment on the same
or the previous line: `slop-ok: <id>`. Checks that need a rendered page belong to phase 4. Stdlib only.
"""
import argparse
import colorsys
import re
import sys
from pathlib import Path

SUFFIXES = {".jsx", ".tsx", ".css", ".html", ".vue", ".svelte"}
SKIP_DIRS = {".git", "node_modules", "tests", "docs", "rules", "design", "dist", "build"}

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]")
EMOJI_LIMIT = 4
LUCIDE_LIMIT = 6
WALL_CHARS = 600
NAMES = ("Sarah Chen", "Marcus Chen", "Emily Chen", "John Doe", "Jane Doe", "Alex Johnson")
HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
SUPPRESS = re.compile(r"slop-ok:\s*([a-z0-9-]+)")


def _lineno(text, pos):
    return text.count("\n", 0, pos) + 1


def _purple_hex(token):
    h = token.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
    return 255 <= hue * 360 <= 310 and sat > 0.25 and val > 0.2


def purple_gradient(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        if "gradient" not in line and not re.search(r"\b(?:from|via|to)-(?:purple|violet|fuchsia)", line):
            continue
        keyword = re.search(r"purple|violet|fuchsia", line, re.I)
        hexed = any(_purple_hex(m.group(0)) for m in HEX.finditer(line))
        if keyword or hexed:
            out.append((n, "purple-gradient", "purple gradient"))
    return out


def three_feature_cards(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        if re.search(r"grid-cols-3|repeat\(\s*3\s*,|columns-3", line):
            window = lines[n:n + 30]
            if sum(1 for w in window if re.search(r"card|feature", w, re.I)) >= 3:
                out.append((n, "three-feature-cards", "a row of 3 feature cards"))
    return out


def tiny_uppercase_eyebrow(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        if "uppercase" in line:
            m = re.search(r"text-\[(\d+)px\]", line)
            if re.search(r"\btext-xs\b", line) or (m and int(m.group(1)) <= 12):
                out.append((n, "tiny-uppercase-eyebrow", "tiny uppercase text"))
    for m in re.finditer(r"\{([^{}]*)\}", text):
        body = m.group(1)
        up = re.search(r"text-transform:\s*uppercase", body)
        size = re.search(r"font-size:\s*([\d.]+)(px|rem)", body)
        if up and size:
            px = float(size.group(1)) * (16 if size.group(2) == "rem" else 1)
            if px <= 12:
                out.append((_lineno(text, m.start(1) + up.start()), "tiny-uppercase-eyebrow", "tiny uppercase text"))
    return out


def pulsing_icon(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        if "animate-pulse" in line and re.search(r"icon|svg|lucide", line, re.I):
            out.append((n, "pulsing-icon", "pulsing icon"))
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", text):
        if re.search(r"icon", m.group(1), re.I) and re.search(r"animation[^;]*pulse", m.group(2), re.I):
            out.append((_lineno(text, m.start(2)), "pulsing-icon", "pulsing icon"))
    return out


def glowing_text(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        m = re.search(r"text-shadow:\s*0(?:px)?[\s_]+0(?:px)?[\s_]+(\d+)px", line)
        if m and int(m.group(1)) >= 6:
            out.append((n, "glowing-text", "glowing text"))
    return out


def emoji_lucide_spam(text, name, lines):
    out = []
    if not name.endswith(".css"):
        hits = [n for n, line in enumerate(lines, 1) for _ in EMOJI.findall(line)]
        if len(hits) >= EMOJI_LIMIT:
            out.append((hits[0], "emoji-lucide-spam", f"{len(hits)} emoji in one file"))
    for m in re.finditer(r"import\s*\{([^}]*)\}\s*from\s*['\"]lucide-react['\"]", text):
        icons = [i for i in m.group(1).replace("\n", " ").split(",") if i.strip()]
        if len(icons) >= LUCIDE_LIMIT:
            out.append((_lineno(text, m.start()), "emoji-lucide-spam", f"{len(icons)} Lucide icons in one file"))
    return out


def fake_dashboard_hero(text, name, lines):
    out, seen = [], set()
    if name.endswith(".css"):
        return out
    for n, line in enumerate(lines, 1):
        if re.search(r"hero", line, re.I):
            for k, w in enumerate(lines[n:n + 25], n + 1):
                if k not in seen and re.search(r"dashboard", w, re.I) and re.search(r"img|image|<dashboard|src=|alt=", w, re.I):
                    seen.add(k)
                    out.append((k, "fake-dashboard-hero", "dashboard picture inside a hero"))
    return out


def wall_of_text(text, name, lines):
    out = []
    if name.endswith(".css"):
        return out
    for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", text, re.S):
        plain = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if len(plain) > WALL_CHARS:
            out.append((_lineno(text, m.start()), "wall-of-text", f"paragraph of {len(plain)} characters"))
    return out


def fictional_names(text, name, lines):
    out = []
    for n, line in enumerate(lines, 1):
        for who in NAMES:
            if who in line:
                out.append((n, "fictional-names", f"worn-out fictional name '{who}'"))
    return out


DETECTORS = {
    "purple-gradient": purple_gradient,
    "three-feature-cards": three_feature_cards,
    "tiny-uppercase-eyebrow": tiny_uppercase_eyebrow,
    "pulsing-icon": pulsing_icon,
    "glowing-text": glowing_text,
    "emoji-lucide-spam": emoji_lucide_spam,
    "fake-dashboard-hero": fake_dashboard_hero,
    "wall-of-text": wall_of_text,
    "fictional-names": fictional_names,
}


def scan_text(text, name="x.tsx"):
    """Return sorted (line, id, message) findings for one file's text."""
    lines = text.splitlines()
    found = set()
    for detect in DETECTORS.values():
        for line_no, ident, msg in detect(text, name, lines):
            near = " ".join(lines[max(0, line_no - 2):line_no])
            if ident in SUPPRESS.findall(near):
                continue
            found.add((line_no, ident, msg))
    return sorted(found)


def scan_root(root):
    root = Path(root).resolve()
    out = []
    for p in sorted(root.rglob("*")):
        if p.suffix.lower() not in SUFFIXES or not p.is_file():
            continue
        if set(p.relative_to(root).parts[:-1]) & SKIP_DIRS:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for line_no, ident, msg in scan_text(text, p.name):
            out.append((p.relative_to(root).as_posix(), line_no, ident, msg))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    args = ap.parse_args(argv)
    found = scan_root(args.root)
    for rel, line_no, ident, msg in found:
        print(f"{rel}:{line_no}: {ident}: {msg}", file=sys.stderr)
    if found:
        print(f"slop-check: {len(found)} banned pattern(s) found", file=sys.stderr)
        return 1
    print("slop-check: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
