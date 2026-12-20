#!/usr/bin/env python3
"""Stage the three Jimijon dot-below glyphs. Never change release inputs.

From Font Engineering/:
  python font_dotbelow.py --dry-run
  python font_dotbelow.py

Uses the existing font_functional.py production helpers, fontTools and
uharfbuzz. Uses accent_kern.py geometry only if a potential collision is found.
Outputs revised OTFs in dotbelow-candidate/fonts/otf; TTF generation is separate.
"""
import argparse
import copy
import io
import math
import re
from pathlib import Path

import uharfbuzz as hb
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildAnchor, buildMarkRecord
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen

from font_functional import (
    require, load, top, draw, bounds, contours, near, add_cff, kern_groups,
)

MARK = "dotbelowcomb"
ALIASES = {"Ebelowdot": "E", "ebelowdot": "e"}
NEW = {MARK: 0x0323, "Ebelowdot": 0x1EB8, "ebelowdot": 0x1EB9}
DONORS = {"Ebelowdot": "Ecircumflexbelowdot", "ebelowdot": "ecircumflexbelowdot"}
MUTABLE = {"CFF ", "head", "hhea", "hmtx", "maxp", "OS/2", "name", "cmap", "GPOS", "GDEF"}


def translate_recording(rec, dx, dy=0):
    pen = RecordingPen()
    replayRecording(rec, TransformPen(pen, (1, 0, 0, 1, dx, dy)))
    return pen.value


def dot(f, glyph):
    parts = [p for p in contours(draw(f, glyph)) if bounds(p)[3] < 0]
    require(len(parts) == 1, f"Expected one isolated dot in {glyph}")
    require(abs(bounds(parts[0])[1] + 130) < .01 and
            abs(bounds(parts[0])[3] + 30) < .01, f"Unexpected dot bounds in {glyph}")
    return parts[0]


def expand_pairs(f, original_pairs):
    names = {v: k for k, v in ALIASES.items()}
    gm = f.getReverseGlyphMap()
    expected = {}
    for (i, j), pairs in original_pairs.items():
        sub = f["GPOS"].table.LookupList.Lookup[i].SubTable[j]
        sets = dict(zip(sub.Coverage.glyphs, sub.PairSet))
        for a, new in names.items():
            if a in sets:
                sets[new] = copy.deepcopy(sets[a])
        for ps in sets.values():
            for r in list(ps.PairValueRecord):
                if r.SecondGlyph in names:
                    new = copy.deepcopy(r)
                    new.SecondGlyph = names[r.SecondGlyph]
                    ps.PairValueRecord.append(new)
            ps.PairValueRecord.sort(key=lambda r: gm[r.SecondGlyph])
            ps.PairValueCount = len(ps.PairValueRecord)
        sub.Coverage.glyphs = sorted(sets, key=gm.get)
        sub.PairSet = [sets[g] for g in sub.Coverage.glyphs]
        sub.PairSetCount = len(sub.PairSet)
        expected[i,j] = {(aa, bb): v for (a,b),v in pairs.items()
                         for aa in ((a,names[a]) if a in names else (a,))
                         for bb in ((b,names[b]) if b in names else (b,))}
    require(kern_groups(f) == expected, "Kerning expansion mismatch")
    return expected


def mark_subtable(f, feature, typ):
    t = f["GPOS"].table
    ids = {i for r in t.FeatureList.FeatureRecord if r.FeatureTag == feature
           for i in r.Feature.LookupListIndex}
    require(len(ids) == 1, f"Unexpected {feature} lookup count")
    l = t.LookupList.Lookup[next(iter(ids))]
    require(l.LookupType == typ and len(l.SubTable) == 1, f"Unexpected {feature} lookup")
    s = l.SubTable[0]
    require(s.Format == 1 and s.ClassCount == 4, f"Unexpected {feature} classes")
    return s


def append_mark(f, s, coverage, array):
    names = dict(zip(coverage.glyphs, array.MarkRecord))
    require(MARK not in names and names["commaaccentcomb"].Class == 1, "Unexpected mark inventory")
    names[MARK] = buildMarkRecord(4, buildAnchor(0, 0))
    coverage.glyphs = sorted(names, key=f.getGlyphID)
    array.MarkRecord = [names[g] for g in coverage.glyphs]
    array.MarkCount = len(names)
    s.ClassCount = 5


def extend_marks(f, shear):
    s = mark_subtable(f, "mark", 4)
    rows = dict(zip(s.BaseCoverage.glyphs, s.BaseArray.BaseRecord))
    for new, source in ALIASES.items():
        row = copy.deepcopy(rows[source])
        # Above anchor from the unaccented base; below anchors from the
        # corresponding approved circumflex+dot glyph.
        row.BaseAnchor[1:] = copy.deepcopy(rows[DONORS[new]].BaseAnchor[1:])
        rows[new] = row
    for g, row in rows.items():
        a = copy.deepcopy(row.BaseAnchor[1])
        # Preserve the optical 40-unit uppercase dot offset, without touching
        # the existing commaaccentcomb/cedillacomb/ogonekcomb anchor classes.
        if a is not None and g in {"E", "Ecircumflex", "Ecircumflexbelowdot", "Ebelowdot"}:
            a.XCoordinate += 40
        row.BaseAnchor.append(a)
    s.BaseCoverage.glyphs = sorted(rows, key=f.getGlyphID)
    s.BaseArray.BaseRecord = [rows[g] for g in s.BaseCoverage.glyphs]
    s.BaseArray.BaseCount = len(rows)
    append_mark(f, s, s.MarkCoverage, s.MarkArray)

    s = mark_subtable(f, "mkmk", 6)
    rows = dict(zip(s.Mark2Coverage.glyphs, s.Mark2Array.Mark2Record))
    for row in rows.values():
        row.Mark2Anchor.append(copy.deepcopy(row.Mark2Anchor[1]))
    rec = copy.deepcopy(rows["cedillacomb"])
    def slanted(x,y):
        return buildAnchor(otRound(x + y * shear), y)
    rec.Mark2Anchor = [None, slanted(0,-130), slanted(0,-150),
                       slanted(50,-180), slanted(0,-130)]
    rows[MARK] = rec
    s.Mark2Coverage.glyphs = sorted(rows, key=f.getGlyphID)
    s.Mark2Array.Mark2Record = [rows[g] for g in s.Mark2Coverage.glyphs]
    s.Mark2Array.Mark2Count = len(rows)
    append_mark(f, s, s.Mark1Coverage, s.Mark1Array)


def undo_layout(f, old_pairs):
    """Remove only our additions, for byte-for-byte old layout verification."""
    for i,j in old_pairs:
        s = f["GPOS"].table.LookupList.Lookup[i].SubTable[j]
        rows = []
        for a,ps in zip(s.Coverage.glyphs,s.PairSet):
            if a in ALIASES:
                continue
            ps.PairValueRecord = [r for r in ps.PairValueRecord if r.SecondGlyph not in ALIASES]
            ps.PairValueCount = len(ps.PairValueRecord)
            rows.append((a,ps))
        s.Coverage.glyphs = [a for a,_ in rows]
        s.PairSet = [p for _,p in rows]
        s.PairSetCount = len(rows)
    for lookup in f["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType not in (4,6):
            continue
        for s in lookup.SubTable:
            if lookup.LookupType == 4:
                cov, arr, records, attr = s.BaseCoverage,s.BaseArray,"BaseRecord","BaseAnchor"
                mc,ma = s.MarkCoverage,s.MarkArray
                count = "BaseCount"
            else:
                cov, arr, records, attr = s.Mark2Coverage,s.Mark2Array,"Mark2Record","Mark2Anchor"
                mc,ma = s.Mark1Coverage,s.Mark1Array
                count = "Mark2Count"
            if MARK not in mc.glyphs:
                continue
            keep = [(g,r) for g,r in zip(cov.glyphs,getattr(arr,records)) if g not in NEW]
            cov.glyphs = [g for g,_ in keep]
            setattr(arr,records,[r for _,r in keep])
            setattr(arr,count,len(keep))
            for _,r in keep:
                getattr(r,attr).pop()
            entries = [(g,r) for g,r in zip(mc.glyphs,ma.MarkRecord) if g != MARK]
            mc.glyphs = [g for g,_ in entries]
            ma.MarkRecord = [r for _,r in entries]
            ma.MarkCount = len(entries)
            s.ClassCount = 4
    for g in NEW:
        del f["GDEF"].table.GlyphClassDef.classDefs[g]


def verify_shaping(old_data, new_data):
    def font(data):
        face = hb.Face(data)
        f = hb.Font(face)
        hb.ot_font_set_funcs(f)
        f.scale = (face.upem, face.upem)
        return f
    old, new = font(old_data), font(new_data)
    def shape(f,text):
        b = hb.Buffer()
        b.add_str(text)
        b.direction,b.script,b.language = "ltr","Latn","en"
        hb.shape(f,b)
        return tuple((i.codepoint,p.x_advance,p.y_advance,p.x_offset,p.y_offset)
                     for i,p in zip(b.glyph_infos,b.glyph_positions))
    import unicodedata as ud
    for c in "ẸẹỆệ":
        nfd = ud.normalize("NFD",c)
        for a,b in [(c,nfd),("A"+c+"V","A"+nfd+"V")]:
            x,y = shape(new,a),shape(new,b)
            require(x == y and all(r[0] != 0 for r in x), f"Normalization failed: {a!r}: {x} != {y}")
            if c in "Ệệ":
                require(x == shape(old,a), f"Existing composed shaping changed: {a!r}")
    # Direct mark attachment smoke test on a base with no new precomposed dot:
    a = shape(new,"F\u0323")
    require(len(a)==2 and a[-1][0]!=0 and a[-1][1]==0, "Independent dot mark failed")
    return 8


def check_dot_collisions(f, dots, pairs):
    """Test only NEW dot-versus-neighbor intersections, leaving all old
    kerning untouched. Include implicit zero pairs; use bounding boxes to
    avoid expensive geometry unless needed."""
    from functools import lru_cache
    from fontTools.pens.boundsPen import BoundsPen
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    names = set(cmap.values())
    classes = f["GDEF"].table.GlyphClassDef.classDefs
    names = sorted(g for g in names if classes.get(g)!=3 and f["hmtx"][g][0]>0)
    @lru_cache(None)
    def bb(g):
        p = BoundsPen(gs)
        gs[g].draw(p)
        return p.bounds
    def overlap(a,b,x):
        return a and b and a[0]<=b[2]+x and a[2]>=b[0]+x and a[1]<=b[3] and a[3]>=b[1]
    @lru_cache(None)
    def polygon(g, only_dot=False):
        from accent_kern import Flatten, fill_rings
        pen = Flatten(gs)
        if only_dot:
            replayRecording(dots[g],pen)
        else:
            gs[g].draw(pen)
        return fill_rings(pen.rings)
    checked = set()
    collisions = set()
    for n in ALIASES:
        for neighbor in names:
            for a,b in ((n,neighbor),(neighbor,n)):
                if (a,b) in checked:
                    continue
                checked.add((a,b))
                dx = f["hmtx"][a][0] + pairs.get((a,b),0)
                for left_dot,right_dot in ((True,False),(False,True)):
                    if left_dot and a not in dots or right_dot and b not in dots:
                        continue
                    x = bounds(dots[a]) if left_dot else bb(a)
                    y = bounds(dots[b]) if right_dot else bb(b)
                    if overlap(x,y,dx):
                        from shapely.affinity import translate
                        if polygon(a,left_dot).intersects(translate(polygon(b,right_dot),xoff=dx)):
                            collisions.add((a,b))
    require(not collisions, f"New dot collision(s): {sorted(collisions)}")
    return len(checked)


def prepare(path):
    data = path.read_bytes()
    original, f = load(data), load(data)
    order = original.getGlyphOrder()[:]
    cmap = original.getBestCmap().copy()
    t = top(f)
    require(len(order)==368 and f.sfntVersion=="OTTO" and f["head"].unitsPerEm==1000,
            "Expected 368-glyph licensed CFF1 master")
    require(t.charset==order and not hasattr(t,"ROS") and not set(NEW).intersection(order)
            and not set(NEW.values()).intersection(cmap), "Unexpected glyph inventory")
    old = t.version
    ps = f["name"].getDebugName(6)
    require(re.fullmatch(r"\d+\.\d{3}",old) and path.name==f"{ps}-{old}.otf" and
            abs(f["head"].fontRevision-float(old))<=1/65536, "Version/filename mismatch")
    major,rev = old.split(".")
    require(int(rev)<999,"Revision overflow")
    new = f"{major}.{int(rev)+1:03d}"
    angle = f["post"].italicAngle
    require(angle in (0,-10),"Unexpected slant")
    shear = math.tan(math.radians(-angle))
    dots = {g:dot(original,donor) for g,donor in DONORS.items()}
    lower = translate_recording(dots["ebelowdot"],-300)
    require(near(translate_recording(lower,290),dots["Ebelowdot"]),
            "Upper/lower dot shapes are not translation-equivalent")
    planned = {MARK:(lower,0)}
    for g,base in ALIASES.items():
        planned[g] = (draw(original,base)+dots[g],original["hmtx"][base][0])
    for g,(rec,width) in planned.items():
        add_cff(f,g,rec,width)
    f.setGlyphOrder(t.charset[:])
    t.numGlyphs = f["maxp"].numGlyphs = len(t.charset)
    for sub in f["cmap"].tables:
        require(sub.isUnicode() and sub.format in (4,12),"Unsupported cmap table")
        sub.cmap.update({cp:g for g,cp in NEW.items()})
    g = f["GDEF"].table.GlyphClassDef.classDefs
    g.update({MARK:3,"Ebelowdot":1,"ebelowdot":1})
    old_pairs = kern_groups(original)
    expected = expand_pairs(f,old_pairs)
    extend_marks(f,shear)

    os2 = f["OS/2"]
    oldbits = os2.getUnicodeRanges()
    os2.recalcUnicodeRanges(f)
    os2.setUnicodeRanges(oldbits | os2.getUnicodeRanges())
    os2.updateFirstAndLastCharIndex(f)
    t.recalcFontBBox()
    f["head"].xMin,f["head"].yMin,f["head"].xMax,f["head"].yMax = map(otRound,t.FontBBox)
    require(f["head"].yMax<=os2.usWinAscent and -f["head"].yMin<=os2.usWinDescent,
            "New outlines exceed clipping metrics")
    f["hhea"].recalc(f)
    t.version = new
    f["head"].fontRevision = float(new)
    for n in f["name"].names:
        if n.nameID in (3,5):
            s=n.toUnicode()
            require(old in s,"Missing original version in name")
            n.string=s.replace(old,new,1).encode(n.getEncoding())
    for tag in set(original.reader.keys())-MUTABLE:
        raw=DefaultTable(tag)
        raw.data=original.reader[tag]
        f[tag]=raw
    # GSUB stored as unchanged bytes; GPOS/GDEF are verified after reopening.
    expected_metrics = f["hmtx"].metrics.copy()
    buf=io.BytesIO()
    f.save(buf)
    result=buf.getvalue()
    v=load(result)
    require(v.getGlyphOrder()==order+list(NEW),"Glyph order changed")
    require(v.getBestCmap()=={**cmap,**{cp:g for g,cp in NEW.items()}},"cmap mismatch")
    require(v["hmtx"].metrics==expected_metrics and all(v["hmtx"][g]==original["hmtx"][g] for g in order),
            "Existing metrics changed")
    require(top(v).version==new and abs(v["head"].fontRevision-float(new))<=1/65536,
            "Version mismatch")
    require(set(v.reader.keys())==set(original.reader.keys()),"Table inventory changed")
    for tag in set(original.reader.keys())-MUTABLE:
        require(v.reader[tag]==original.reader[tag],f"Unrelated table changed: {tag}")
    require(kern_groups(v)==expected,"Reopened kerning mismatch")
    clone=load(result)
    undo_layout(clone,old_pairs)
    for tag in ("GPOS","GDEF"):
        require(clone[tag].compile(clone)==original[tag].compile(original),f"Existing {tag} changed")
    oa,va=load(data),load(result)
    ot,vt=top(oa),top(va)
    require(all(ot.CharStrings[n].bytecode==vt.CharStrings[n].bytecode for n in order),
            "Existing CFF charstring changed")
    for aa,bb in [(oa["CFF "].cff.GlobalSubrs,va["CFF "].cff.GlobalSubrs),
                  (getattr(ot.Private,"Subrs",[]),getattr(vt.Private,"Subrs",[]))]:
        require(len(aa)==len(bb) and all(a.bytecode==b.bytecode for a,b in zip(aa,bb)),
                "Existing CFF subroutine changed")
    for n in order:
        require(draw(original,n)==draw(v,n),f"Existing outline changed: {n}")
    for n,(r,w) in planned.items():
        require(near(draw(v,n),r) and top(v).CharStrings[n].width==w,f"New outline/width changed: {n}")
    for tag,keys in {"hhea":("ascent","descent","lineGap","caretSlopeRise","caretSlopeRun","caretOffset"),
                     "OS/2":("sTypoAscender","sTypoDescender","sTypoLineGap","usWinAscent","usWinDescent")}.items():
        require(all(getattr(original[tag],k)==getattr(v[tag],k) for k in keys),f"{tag} vertical metrics changed")
    require(path.read_bytes()==data,"Source modified")
    shape_count = verify_shaping(data,result)
    pairs={k:value for group in expected.values() for k,value in group.items()}
    collision_count=check_dot_collisions(v,dots,pairs)
    added_pairs=sum(map(len,expected.values()))-sum(map(len,old_pairs.values()))
    print(f"PASS: {path.name} -> {ps}-{new}.otf; 368 unchanged glyphs; "
          f"3 additions; {added_pairs} inherited pairs; {shape_count} normalization tests; "
          f"{collision_count} pair collision checks.")
    return f"{ps}-{new}.otf",result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir",type=Path,default=Path("licensed-release/fonts/otf"))
    p.add_argument("--output-dir",type=Path,default=Path("dotbelow-candidate/fonts/otf"))
    p.add_argument("--dry-run",action="store_true")
    a=p.parse_args()
    try:
        sources=sorted(a.source_dir.glob("*.otf"))
        require(len(sources)==8,"Expected exactly eight licensed source OTFs")
        outputs=[]
        for source in sources:
            name,data=prepare(source)
            dest=a.output_dir/name
            require(not dest.exists() and not dest.is_symlink(),f"Output already exists: {dest}")
            require(dest.resolve()!=source.resolve(),"Output resolves to input")
            outputs.append((dest,data))
        if not a.dry_run:
            a.output_dir.mkdir(parents=True,exist_ok=True)
            for dest,data in outputs:
                with dest.open("xb") as fp:
                    fp.write(data)
        print(f"{'Dry run validated' if a.dry_run else 'Wrote'} {len(outputs)} OTFs; "
              + ("no files written." if a.dry_run else f"output: {a.output_dir}"))
    except Exception as e:
        p.exit(1,f"ERROR: {type(e).__name__}: {e}\n")


if __name__=="__main__":
    main()
