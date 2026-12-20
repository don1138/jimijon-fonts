#!/usr/bin/env python3
"""Compare v2.101 published TTFs against v2.102 dot-below candidates.

Read-only. Run in Font Engineering/:
    python font_release_parity.py

Requires fontTools and the existing font_dotbelow.py production helpers.
"""
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from font_dotbelow import NEW, ALIASES, kern_groups, undo_layout

EXPECTED = {f"Jimijon{variant}One-{style}.ttf"
            for variant in ("", "Rounded", "Sanded", "Stubbed")
            for style in ("Regular", "Italic")}


def outline(font, name):
    coords, ends, flags = font["glyf"][name].getCoordinates(font["glyf"])
    return tuple(map(tuple,coords)), tuple(ends), tuple(int(v)&1 for v in flags)


def expanded(groups):
    by_base = {v:k for k,v in ALIASES.items()}
    return {key:{(x,y):value for (a,b),value in pairs.items()
                 for x in ((a,by_base[a]) if a in by_base else (a,))
                 for y in ((b,by_base[b]) if b in by_base else (b,))}
            for key,pairs in groups.items()}


def audit(old_path,new_path):
    findings = []
    with TTFont(old_path,checkChecksums=2) as old, TTFont(new_path,checkChecksums=2) as new:
        names = old.getGlyphOrder()
        if len(names)!=368 or new.getGlyphOrder()!=names+list(NEW):
            findings.append("Unexpected glyph inventory or order")
        expected_cmap = {**old.getBestCmap(),**{cp:g for g,cp in NEW.items()}}
        if new.getBestCmap()!=expected_cmap:
            findings.append("Unicode mapping mismatch")
        geom=[]; metrics=[]
        for g in names:
            if g not in new.getGlyphOrder():
                continue
            if outline(old,g)!=outline(new,g):
                geom.append(g)
            if old["hmtx"][g]!=new["hmtx"][g]:
                metrics.append(g)
        if geom:
            findings.append("Existing outline differences: "+", ".join(geom))
        if metrics:
            findings.append("Existing horizontal metric differences: "+", ".join(metrics))
        groups=kern_groups(old)
        if kern_groups(new)!=expanded(groups):
            findings.append("Unexpected GPOS kerning difference")
        else:
            # Remove precisely the new records from an in-memory copy.
            # Existing font files are never written.
            undo_layout(new,groups)
            for tag in ("GPOS","GDEF","GSUB"):
                if old[tag].compile(old)!=new[tag].compile(new):
                    findings.append(f"Existing {tag} differs after removing additions")
        for tag in ("STAT","meta"):
            if tag not in old or tag not in new:
                findings.append(f"Missing {tag}")
            elif old[tag].compile(old)!=new[tag].compile(new):
                findings.append(f"{tag} differs")
        for tag,fields in {
            "hhea":("ascent","descent","lineGap","caretSlopeRise","caretSlopeRun","caretOffset"),
            "OS/2":("usWeightClass","sTypoAscender","sTypoDescender","sTypoLineGap",
                    "usWinAscent","usWinDescent","fsSelection","fsType","achVendID"),
            "head":("unitsPerEm","macStyle"),
        }.items():
            for field in fields:
                if getattr(old[tag],field)!=getattr(new[tag],field):
                    findings.append(f"{tag}.{field} changed")
        for i in (0,1,2,4,6,7,8,9,11,12,13,14):
            if old["name"].getDebugName(i)!=new["name"].getDebugName(i):
                findings.append(f"nameID {i} changed")
        if not old["name"].getDebugName(5).startswith("Version 2.101"):
            findings.append("Source is not v2.101")
        if not new["name"].getDebugName(5).startswith("Version 2.102"):
            findings.append("Candidate is not v2.102")
        if abs(new["head"].fontRevision-2.102)>1/65536:
            findings.append("Candidate head revision mismatch")
        if not new["head"].flags&8 or not all(t in new for t in ("fpgm","prep","cvt ")):
            findings.append("Missing TTF hinting or integer PPEM flag")
        print(f"{'REVIEW' if findings else 'PASS'}: {new_path.name}; "
              f"{len(names)-len(geom)} unchanged outlines; "
              f"{len(names)-len(metrics)} unchanged metrics.")
        for item in findings: print("  "+item)
    return len(findings)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old",type=Path,default=Path("licensed-release/fonts/ttf"))
    p.add_argument("--new",type=Path,default=Path("dotbelow-candidate/fonts/ttf"))
    a=p.parse_args()
    for folder in (a.old,a.new):
        got={x.name for x in folder.glob("*.ttf")}
        if got!=EXPECTED:
            p.exit(2,f"Wrong font inventory in {folder}: missing={sorted(EXPECTED-got)}, extra={sorted(got-EXPECTED)}\n")
    print("JIMIJON RELEASE PARITY: v2.101 -> v2.102")
    reviews=errors=0
    for name in sorted(EXPECTED):
        try:
            reviews+=audit(a.old/name,a.new/name)
        except Exception as exc:
            errors+=1
            print(f"ERROR: {name}: {exc}")
    print(f"SUMMARY: {8-errors}/8 TTFs compared; {reviews} findings; {errors} errors.")
    return int(bool(reviews or errors))


if __name__=="__main__":
    raise SystemExit(main())
