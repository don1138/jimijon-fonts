#!/usr/bin/env python3
"""Read-only Jimijon Unicode normalization audit (OTF and TTF).

Run from Font Engineering:
    python font_shaping_audit.py
Or:
    python font_shaping_audit.py /path/to/licensed-release/fonts

Dependencies: fonttools, uharfbuzz.
Exit status: 0 = equivalent shaping, 1 = differences/errors,
2 = missing dependencies or incomplete input set.
"""
import argparse
from collections import Counter
from pathlib import Path
import sys
import unicodedata as ud

try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen
    import uharfbuzz as hb
except ImportError as exc:
    print(f"Missing dependency: {exc}. Run: python -m pip install fonttools uharfbuzz", file=sys.stderr)
    sys.exit(2)


def label(text):
    return " ".join(f"U+{ord(c):04X}" for c in text)


def shape(font, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    # Jimijon is a Latin family. Use the same shaping context for all forms.
    buf.direction, buf.script, buf.language = "ltr", "Latn", "en"
    hb.shape(font, buf, features or {})
    # Ignore cluster indexes: they refer to different input character counts.
    return tuple((i.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
                 for i, p in zip(buf.glyph_infos, buf.glyph_positions))


def geometry(run, tt, glyphset):
    """Compare unhinted, positioned outlines if glyph IDs differ."""
    x = y = 0
    pen = DecomposingRecordingPen(glyphset)
    for gid, xa, ya, xo, yo in run:
        glyphset[tt.getGlyphName(gid)].draw(
            TransformPen(pen, (1, 0, 0, 1, x + xo, y + yo))
        )
        x += xa
        y += ya
    return (x, y, pen.value)


def compare(font, tt, glyphset, a, b):
    ra, rb = shape(font, a), shape(font, b)
    if not ra or not rb or any(g[0] == 0 for g in ra + rb):
        return "MISSING_GLYPH", ra, rb
    if ra == rb:
        return "IDENTICAL", ra, rb
    if geometry(ra, tt, glyphset) == geometry(rb, tt, glyphset):
        return "OUTLINE_EQUIVALENT", ra, rb
    return "DIFFERENT", ra, rb


def audit(path):
    tt = TTFont(path)
    try:
        cmap = tt.getBestCmap() or {}
        glyphset = tt.getGlyphSet()
        face = hb.Face(path.read_bytes())
        font = hb.Font(face)
        hb.ot_font_set_funcs(font)
        font.scale = (face.upem, face.upem)

        counts = Counter()
        missing_components = set()
        differences = []
        canonical_chars = 0
        for cp in sorted(cmap):
            original = chr(cp)
            decomposed = ud.normalize("NFD", original)
            if original == decomposed:
                continue
            canonical_chars += 1
            missing_components.update(ord(c) for c in decomposed if ord(c) not in cmap)
            # Isolated text and neighboring Latin glyphs exercise spacing and
            # kerning as well as glyph selection/placement.
            for context, a, b in (
                ("isolated", original, decomposed),
                ("A...V", "A" + original + "V", "A" + decomposed + "V"),
            ):
                if context != "isolated" and not all(ord(c) in cmap for c in "AV"):
                    continue
                status, ra, rb = compare(font, tt, glyphset, a, b)
                counts[status] += 1
                if status in ("DIFFERENT", "MISSING_GLYPH"):
                    differences.append((original, decomposed, context, status, ra, rb))

        # Standalone combining-mark support is separate from normalization:
        # HarfBuzz can compose e + acute even when acutecomb is not encoded.
        marks = [cp for cp in sorted(cmap) if ud.category(chr(cp)).startswith("M")]
        mark_probes = Counter()
        for cp in marks:
            for base in "AEIOUaeiou":
                if ord(base) not in cmap:
                    continue
                s = base + chr(cp)
                if ud.normalize("NFC", s) != s:
                    continue  # Probe sequences that cannot be precomposed.
                on = shape(font, s)
                off = shape(font, s, {"mark": False, "mkmk": False})
                mark_probes["tested"] += 1
                if not on or any(g[0] == 0 for g in on):
                    mark_probes["missing_glyph"] += 1
                elif on != off:
                    mark_probes["mark_feature_changes_shaping"] += 1

        total = sum(counts.values())
        flags = counts["DIFFERENT"] + counts["MISSING_GLYPH"]
        print(f"\n{path.parent.name}/{path.name}")
        print(f"  {canonical_chars} decomposable characters | {total} comparisons")
        print(f"  identical={counts['IDENTICAL']} outline-equivalent={counts['OUTLINE_EQUIVALENT']} "
              f"review={flags}")
        print(f"  Encoded combining marks: {len(marks)}")
        if missing_components:
            print("  NFD components absent from cmap (informational): "
                  + ", ".join(f"U+{cp:04X}" for cp in sorted(missing_components)))
        print(f"  Non-precomposable mark probes: {mark_probes['tested']}; "
              f"mark-feature effect: {mark_probes['mark_feature_changes_shaping']}; "
              f"missing glyph: {mark_probes['missing_glyph']}")
        if not canonical_chars:
            print("  REVIEW: no canonically decomposable characters found")
            flags += 1
        for original, decomposed, context, status, ra, rb in differences:
            def named(run):
                return [(tt.getGlyphName(gid), xa, ya, xo, yo)
                        for gid, xa, ya, xo, yo in run]
            print(f"  {status}: {label(original)} ({original}) -> {label(decomposed)} [{context}]")
            print(f"    Original:   {named(ra)}")
            print(f"    Decomposed: {named(rb)}")
        flags += mark_probes["missing_glyph"]
        return total, flags
    finally:
        tt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent / "licensed-release" / "fonts",
                        help="Directory containing otf/ and ttf/ (default: licensed-release/fonts)")
    args = parser.parse_args()
    otfs = sorted((args.fonts / "otf").glob("*.otf"))
    ttfs = sorted((args.fonts / "ttf").glob("*.ttf"))
    if len(otfs) != 8 or len(ttfs) != 8:
        print(f"ERROR: expected 8 OTF and 8 TTF files in {args.fonts.resolve()}; "
              f"found {len(otfs)} OTF and {len(ttfs)} TTF.")
        return 2
    print("JIMIJON UNICODE NORMALIZATION / HARFBUZZ AUDIT")
    print(f"Input: {args.fonts.resolve()}")
    print(f"HarfBuzz {hb.version_string()} | Unicode {ud.unidata_version}")
    total = flags = errors = 0
    for path in otfs + ttfs:
        try:
            n, f = audit(path)
            total += n
            flags += f
        except Exception as exc:
            errors += 1
            print(f"\nERROR {path.name}: {type(exc).__name__}: {exc}")
    print(f"\nSUMMARY: {16-errors}/16 fonts audited; {total} comparisons; "
          f"{flags} review findings; {errors} errors.")
    print("RESULT: " + ("REVIEW REQUIRED" if flags or errors else "PASS"))
    return int(bool(flags or errors))


if __name__ == "__main__":
    sys.exit(main())
