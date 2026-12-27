#!/usr/bin/env python3
"""Read-only Jimijon 2.103 -> 2.104 repair release audit."""
import argparse
import re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen

from kern_build import read_pairs, verify_layout
from kerning_test_compact import expand_pairs

PERIOD = {"f.":-120, "F.":-200, "t.":-200, ".T":-200, "T.":-200,
          ".v":-120, "v.":-120, ".V":-130, "V.":-130}
VERSIONS = {
    "Jimijon-Bold": "2.101", "Jimijon-BoldOblique": "2.032",
    "JimijonRounded-Bold": "2.082", "JimijonRounded-BoldOblique": "2.032",
    "JimijonSanded-Bold": "2.041", "JimijonSanded-BoldOblique": "2.032",
    "JimijonStubbed-Bold": "2.037", "JimijonStubbed-BoldOblique": "2.015",
}
for family in ("Jimijon", "JimijonRounded", "JimijonSanded", "JimijonStubbed"):
    for style in ("Regular", "Italic"):
        VERSIONS[family+"One-"+style] = "2.104"

def inventory(folder, suffix):
    result = {}
    for path in sorted(folder.glob("*."+suffix)):
        with TTFont(path) as font:
            name = font["name"].getDebugName(6)
        if not name or name in result:
            raise ValueError(f"Missing or duplicate PostScript name: {path}")
        result[name] = path
    return result

def version(font):
    s = font["name"].getDebugName(5) or ""
    m = re.match(r"^Version (\d+\.\d{3})(?:$|;)", s)
    if not m:
        raise ValueError(f"Unexpected version name {s!r}")
    return m[1]

def names(font, v):
    records = []
    for n in font["name"].names:
        value = n.toUnicode()
        if n.nameID in (3, 5):
            value = value.replace(v, "<version>")
        records.append((n.nameID,n.platformID,n.platEncID,n.langID,value))
    return sorted(records)

def outline(font, glyphset, g):
    if "glyf" in font:
        coords, ends, flags = font["glyf"][g].getCoordinates(font["glyf"])
        return tuple(map(tuple, coords)), tuple(ends), tuple(int(x)&1 for x in flags)
    pen = RecordingPen()
    glyphset[g].draw(pen)
    return tuple(pen.value)

def right_bearing(font, glyphset, g):
    adv, lsb = font["hmtx"][g]
    if "glyf" in font:
        glyph = font["glyf"][g]
        width = getattr(glyph,"xMax",0)-getattr(glyph,"xMin",0)
    else:
        pen = BoundsPen(glyphset)
        glyphset[g].draw(pen)
        width = 0 if pen.bounds is None else pen.bounds[2]-pen.bounds[0]
    return adv-lsb-width

def audit(a, b, ps):
    issues = []
    with TTFont(a, checkChecksums=2) as old, TTFont(b, checkChecksums=2) as new:
        ov, nv = version(old), version(new)
        expected = VERSIONS[ps]
        if nv != expected or abs(new["head"].fontRevision-float(expected)) > 1/65536:
            issues.append(f"wrong version: {nv} (expected {expected})")
        if "CFF " in new and new["CFF "].cff.topDictIndex[0].version != expected:
            issues.append("CFF version mismatch")
        if names(old, ov) != names(new, nv):
            issues.append("name metadata changed beyond version")
        if old.getBestCmap() != new.getBestCmap():
            issues.append("Unicode mappings changed")
        if old.getGlyphOrder() != new.getGlyphOrder():
            issues.append("glyph inventory/order changed")
        if set(old.reader.keys()) != set(new.reader.keys()):
            issues.append("font table inventory changed")
        for tag in ("GSUB","GDEF","cmap","kern","STAT","meta"):
            if (tag in old) != (tag in new) or (tag in old and old.reader[tag] != new.reader[tag]):
                issues.append(f"{tag} bytes differ")
        policies = {
            "head": ("unitsPerEm","macStyle","flags"),
            "hhea": ("ascent","descent","lineGap","caretSlopeRise","caretSlopeRun","caretOffset"),
            "OS/2": ("usWeightClass","usWidthClass","fsType","fsSelection","achVendID",
                     "sTypoAscender","sTypoDescender","sTypoLineGap","usWinAscent","usWinDescent"),
            "post": ("italicAngle","underlinePosition","underlineThickness","isFixedPitch","formatType"),
        }
        for tag,fields in policies.items():
            for field in fields:
                if getattr(old[tag],field) != getattr(new[tag],field):
                    issues.append(f"{tag}.{field} changed")
        v = next((x for x in ("Rounded","Sanded","Stubbed") if ps.startswith("Jimijon"+x)), "Sharp")
        cmap = old.getBestCmap()
        allowed = {".notdef"} if v == "Stubbed" else set()
        expected_pairs = read_pairs(old)
        for pair, value in expand_pairs(PERIOD, cmap).items():
            expected_pairs[tuple(cmap[ord(c)] for c in pair)] = value
        verify_layout(old, new, expected_pairs)
        if len(cmap) != 367 or len(new.getGlyphOrder()) != 371:
            issues.append("Unexpected repertoire")
        if allowed:
            if old["hmtx"][".notdef"][0] != 550 or new["hmtx"][".notdef"][0] != 450:
                issues.append("Incorrect fallback width")
            print(ps, old["hmtx"][".notdef"], new["hmtx"][".notdef"])
        oldgs, newgs = old.getGlyphSet(), new.getGlyphSet()
        changed, unchanged, metrics, rsbs = [], [], [], []
        for g in old.getGlyphOrder():
            if g not in newgs:
                continue
            if outline(old,oldgs,g) != outline(new,newgs,g):
                changed.append(g)
            else:
                unchanged.append(g)
            if old["hmtx"][g] != new["hmtx"][g]:
                metrics.append(g)
            ra,rb = right_bearing(old,oldgs,g),right_bearing(new,newgs,g)
            if abs(ra-rb) > 0.0001:
                rsbs.append(f"{g} ({ra:.4f} -> {rb:.4f})")
        unexpected = sorted(set(changed)-allowed)
        missing = sorted(allowed-set(changed))
        if unexpected: issues.append("unexpected outline differences: "+", ".join(unexpected))
        if missing: issues.append("expected repair not detected: "+", ".join(missing))
        if set(metrics) != allowed: issues.append("advance/LSB differences: "+", ".join(metrics))
        if any(not r.startswith(".notdef ") or not allowed for r in rsbs): issues.append("RSB differences: "+", ".join(rsbs))
        print(f"{'REVIEW' if issues else 'PASS'}: {ps} {ov} -> {nv}; "
              f"{len(changed)} changed / {len(unchanged)} identical outlines; "
              f"{len(metrics)} advance/LSB differences; {len(rsbs)} RSB differences")
        for item in issues: print("  "+item)
    return len(issues)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old",type=Path,default=Path("licensed-release/fonts"))
    p.add_argument("--new",type=Path,default=Path("build/fonts"))
    a=p.parse_args()
    failures=0; compared=0
    for ext in ("otf","ttf"):
        old,new=inventory(a.old/ext,ext),inventory(a.new/ext,ext)
        expected={n for n in VERSIONS if ("One-" in n)==(ext=="ttf")}
        if set(old)!=expected or set(new)!=expected:
            print(f"ERROR {ext}: wrong inventory: old missing {sorted(expected-set(old))}, new missing {sorted(expected-set(new))}, old extra {sorted(set(old)-expected)}, new extra {sorted(set(new)-expected)}")
            failures+=1; continue
        for ps in sorted(expected):
            try:
                failures+=audit(old[ps],new[ps],ps); compared+=1
            except Exception as exc:
                print(f"ERROR: {ps}: {exc}"); failures+=1
    print(f"SUMMARY: {compared}/16 compared; {failures} findings. {'PASS' if compared==16 and not failures else 'REVIEW REQUIRED'}")
    return int(compared!=16 or bool(failures))

if __name__=="__main__":
    raise SystemExit(main())
