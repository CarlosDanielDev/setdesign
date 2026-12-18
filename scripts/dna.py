#!/usr/bin/env python3
"""Phase 1 of setdesign: take a visual reference apart into real measures (`design/dna.json`).

    python3 scripts/dna.py measure REF [--out design/dna.json]   # REF: a CSS/HTML file or an http(s) URL
    python3 scripts/dna.py write --reference NAME --measures m.json [--out design/dna.json]
    python3 scripts/dna.py approve --by "Owner Name" [--dna design/dna.json]

`measure` reads the CSS declared in the reference (a `.css` file, or the inline `<style>` blocks of an
HTML file or page). For a rendered page or an image, take the measures with the extract-taste skill or
by eye, put them in a JSON file and use `write`; the file gets the same validation. A fresh file is
never approved: only the owner runs `approve`. Stdlib only; the network is used only for a URL.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

REQUIRED = ("font", "type_scale", "spacing", "radius", "contrast", "transition_ms")
DEFAULT_OUT = Path("design") / "dna.json"
GENERIC_FAMILIES = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif"}


class DnaError(ValueError):
    """A measure could not be taken or is missing."""


def _lum(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    chans = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(fg, bg):
    """WCAG 2 contrast ratio between two hex colours."""
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def _num(x):
    return int(x) if float(x).is_integer() else round(float(x), 2)


def _px(value):
    out = []
    for m in re.finditer(r"(-?\d*\.?\d+)(px|rem)\b", value):
        n = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
        if n > 0:
            out.append(_num(n))
    return out


def _ms(value):
    out = []
    for m in re.finditer(r"(?<![\w.])(\d*\.?\d+)(ms|s)\b", value):
        n = float(m.group(1)) * (1000 if m.group(2) == "s" else 1)
        if n > 0:
            out.append(_num(n))
    return out


def measure_css(css):
    """Return the measures found in CSS text; raise DnaError listing any that are missing."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    families, sizes, spacing, radius, trans, pairs = [], set(), set(), set(), set(), []
    for _sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        decl = {}
        for part in body.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                decl[k.strip().lower()] = v.strip()
        for k, v in decl.items():
            if k == "font-family":
                first = v.split(",")[0].strip().strip("'\"")
                if first and first.lower() not in GENERIC_FAMILIES and first not in families:
                    families.append(first)
            elif k == "font-size":
                sizes.update(_px(v))
            elif k.startswith(("margin", "padding")) or k in ("gap", "row-gap", "column-gap"):
                spacing.update(_px(v))
            elif k.startswith("border") and k.endswith("radius"):
                radius.update(_px(v))
            elif k in ("transition", "transition-duration"):
                trans.update(_ms(v))
        fg = re.fullmatch(r"#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}", decl.get("color", ""))
        bg_raw = decl.get("background-color", decl.get("background", ""))
        bg = re.fullmatch(r"#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}", bg_raw)
        if fg and bg:
            pairs.append({"fg": fg.group(0), "bg": bg.group(0),
                          "ratio": round(contrast_ratio(fg.group(0), bg.group(0)), 2)})
    found = {
        "font": {"families": families},
        "type_scale": sorted(sizes),
        "spacing": sorted(spacing),
        "radius": sorted(radius),
        "contrast": {"pairs": pairs, "min_ratio": min((p["ratio"] for p in pairs), default=0)},
        "transition_ms": sorted(trans),
    }
    missing = [k for k in REQUIRED if k not in found or not _filled(found[k])]
    if missing:
        raise DnaError("could not measure: " + ", ".join(missing))
    return found


def _filled(v):
    if isinstance(v, dict):
        return any(_filled(x) for x in v.values())
    if isinstance(v, (list, str)):
        return bool(v) if not isinstance(v, str) else bool(v.strip())
    return v is not None


def build(reference, measures):
    """A new dna dict. `approved_by` starts empty: approval belongs to the owner."""
    d = {"reference": reference}
    d.update(measures)
    d["approved_by"] = ""
    return d


def write(dna, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dna, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _read_reference(ref):
    if re.match(r"https?://", ref):
        req = urllib.request.Request(ref, headers={"User-Agent": "setdesign-dna/1"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if ctype.startswith("image/"):
                raise DnaError("an image has no CSS: measure it by eye or with extract-taste, then use `write`")
            text = resp.read().decode("utf-8", errors="replace")
    else:
        p = Path(ref)
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
            raise DnaError("an image has no CSS: measure it by eye or with extract-taste, then use `write`")
        text = p.read_text(encoding="utf-8")
    styles = re.findall(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I)
    return "\n".join(styles) if styles else text


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("ref")
    m.add_argument("--out", default=str(DEFAULT_OUT))
    w = sub.add_parser("write")
    w.add_argument("--reference", required=True)
    w.add_argument("--measures", required=True)
    w.add_argument("--out", default=str(DEFAULT_OUT))
    a = sub.add_parser("approve")
    a.add_argument("--by", required=True)
    a.add_argument("--dna", default=str(DEFAULT_OUT))
    args = p.parse_args(argv)
    try:
        if args.cmd == "measure":
            write(build(args.ref, measure_css(_read_reference(args.ref))), args.out)
            print(f"wrote {args.out} (not approved yet)")
        elif args.cmd == "write":
            measures = json.loads(Path(args.measures).read_text(encoding="utf-8"))
            missing = [k for k in REQUIRED if not _filled(measures.get(k))]
            if missing:
                raise DnaError("measures file lacks: " + ", ".join(missing))
            write(build(args.reference, {k: measures[k] for k in REQUIRED}), args.out)
            print(f"wrote {args.out} (not approved yet)")
        else:
            if not args.by.strip():
                raise DnaError("--by must name the approver")
            path = Path(args.dna)
            d = json.loads(path.read_text(encoding="utf-8"))
            d["approved_by"] = args.by.strip()
            write(d, path)
            print(f"approved by {d['approved_by']}")
    except (DnaError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
