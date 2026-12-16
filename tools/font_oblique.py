#!/usr/bin/env python3
# ================================================================
# JIMIJON OBLIQUE GENERATOR
# Version: 3.2.0 | Modified: 2026-12-15
# ================================================================
#
# PURPOSE
#
# Generates an Oblique font from an approved upright Jimijon font
# using the established baseline-anchored 10-degree shear.
#
# REQUIREMENTS
#
# Python 3.10+, fontTools, freetype-py.
# Keep font_optimize.py in the same directory.
# Activate the existing virtual environment before running.
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 font_oblique.py SOURCE.otf OBLIQUE_VERSION --optimize
#
# Example:
#
#   python3 font_oblique.py Distribution/JimijonStubbed-Bold-2.024.otf 2.007 --optimize
#
# Output:
#
#   Distribution/JimijonStubbed-BoldOblique-2.006.otf
#
# Options:
#
#   --optimize    Generate an optimized OTF in Distribution/.
#                 Recommended for production.
#
# Without --optimize, generate an unoptimized OTF in Masters/.
#
# Output directories are relative to the script's directory.
# Increment the Oblique version independently of the upright.
#
# ================================================================
# TECHNICAL SPECIFICATIONS
# ================================================================
#
# Supported sources:
#   Static, single-font, non-CID Jimijon CFF1 upright OTF.
#   Optimized and unoptimized sources are accepted.
#
# Transformation:
#   Baseline-anchored 10-degree rightward shear.
#   x' = x + y * tan(10 degrees)
#
# Preserved:
#   - All vertical coordinates.
#   - Contour topology.
#   - Horizontal advances.
#   - Unicode mappings.
#   - GSUB, horizontal advance-only GPOS kerning, lookup structure.
#   - Unrelated metadata and tables.
#
# Updated:
#   - Horizontal outline coordinates.
#   - Coordinate-only GPOS mark-to-base, mark-to-ligature and mark-to-mark
#     anchors (10-degree shear, rounded once to integer font units).
#   - Geometric sidebearings and global bounds.
#   - Family and style names.
#   - Internal version metadata.
#   - Italic angle, caret slope and style flags.
#
# CFF horizontal coordinates are rounded once to the nearest
# representable 16.16 unit.
#
# Upright hint instructions and private hint parameters are
# removed. No new hints are added.
#
# Existing CFF subroutines are expanded and verified as needed.
# Expansion and optimization are performed in memory.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Always generate from an approved upright source.
# - Never use an already slanted source.
# - Never overwrite source fonts or existing outputs.
# - Reject unsupported font structures.
# - Verify the serialized output before writing.
# - Generate exactly one output OTF.
# - Failed validation produces no output.
# - No temporary OTF or duplicate master is generated.
#
# Structural validation does not constitute optical approval.
# Review Oblique spacing and collisions independently.
# Kerning is inherited from SOURCE, not from a previous Oblique build.
#
# ================================================================

import font_optimize as optimizer
import argparse
import io
import math
import re
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.misc.roundTools import otRound
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen

ANGLE = 10
SHEAR = math.tan(math.radians(ANGLE))
VERSION = re.compile(r'[0-9]+\.[0-9]{3}')
CHANGED = {'CFF ', 'head', 'hhea', 'hmtx', 'OS/2', 'post', 'name'}
SUPPORTED = CHANGED | {'maxp', 'cmap', 'GPOS', 'GSUB', 'GDEF', 'kern'}
HINT_KEYS = ('BlueValues', 'OtherBlues', 'FamilyBlues', 'FamilyOtherBlues',
             'BlueScale', 'BlueShift', 'BlueFuzz', 'StdHW', 'StdVW',
             'StemSnapH', 'StemSnapV', 'ForceBold', 'LanguageGroup',
             'ExpansionFactor', 'initialRandomSeed')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(data):
    return TTFont(io.BytesIO(data), recalcTimestamp=False, recalcBBoxes=False,
                  checkChecksums=2)


def top(font):
    return font['CFF '].cff.topDictIndex[0]


def outline(cs):
    pen = RecordingPen()
    cs.draw(pen)
    require(all(op in ('moveTo', 'lineTo', 'curveTo', 'closePath')
                for op, _ in pen.value), 'Unsupported outline operation (e.g. seac)')
    return pen.value, cs.width


def transform(record):
    return [(op, tuple((otRound((x + y*SHEAR)*65536)/65536, y)
                       for x, y in pts)) for op, pts in record]


def names(font, old, new, old_ps, new_ps):
    name = font['name']
    family = name.getDebugName(1)
    old_full = family + ' Bold'
    new_full = old_full + ' Oblique'
    for n in name.names:
        s = n.toUnicode()
        if n.nameID in (2, 17):
            require(s == 'Bold', f'Unsupported style: {s}')
            s = 'Bold Oblique'
        elif n.nameID == 3:
            require(old_ps in s and old in s, 'Unexpected unique ID')
            s = s.replace(old_ps, new_ps).replace(old, new, 1)
        elif n.nameID == 4:
            require(s == old_full, 'Unexpected full name')
            s = new_full
        elif n.nameID == 5:
            require(s == 'Version ' + old, 'Unexpected version name')
            s = 'Version ' + new
        elif n.nameID == 6:
            require(s == old_ps, 'Unexpected PostScript name')
            s = new_ps
        elif n.nameID == 10:
            s = s.replace(old_full, new_full)
        n.string = s.encode(n.getEncoding())
    return sorted((n.nameID,n.platformID,n.platEncID,n.langID,n.toUnicode())
                  for n in name.names)


def layout_anchors(font):
    """Return anchor slots in lookup order; reject unsupported positioning.

    Only coordinate-only anchors are safe for this static CFF transform.
    Pair positioning is limited to the existing horizontal advance-only rule.
    Extension positioning is unwrapped without changing lookup structure.
    """
    anchors = []
    if 'GPOS' not in font:
        return anchors
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            typ = lookup.LookupType
            if typ == 9:
                typ, sub = sub.ExtensionLookupType, sub.ExtSubTable
            if typ == 2:
                require(sub.ValueFormat1 & ~4 == 0 and sub.ValueFormat2 & ~4 == 0,
                        'GPOS contains non-advance pair positioning; manual adaptation required')
                continue
            require(typ in (4, 5, 6) and sub.Format == 1,
                    f'Unsupported GPOS positioning type {typ}; manual adaptation required')
            if typ == 4:
                anchors.extend(r.MarkAnchor for r in sub.MarkArray.MarkRecord)
                anchors.extend(a for r in sub.BaseArray.BaseRecord for a in r.BaseAnchor)
            elif typ == 5:
                anchors.extend(r.MarkAnchor for r in sub.MarkArray.MarkRecord)
                anchors.extend(a for lig in sub.LigatureArray.LigatureAttach
                               for component in lig.ComponentRecord for a in component.LigatureAnchor)
            else:
                anchors.extend(r.MarkAnchor for r in sub.Mark1Array.MarkRecord)
                anchors.extend(a for r in sub.Mark2Array.Mark2Record for a in r.Mark2Anchor)
    for a in anchors:
        require(a is None or a.Format == 1,
                'GPOS anchor uses point or device references; manual adaptation required')
    return anchors


def anchor_coords(anchors):
    return [None if a is None else (a.XCoordinate, a.YCoordinate) for a in anchors]


def shear_anchors(anchors):
    original = anchor_coords(anchors)
    expected = [None if p is None else (otRound(p[0] + p[1]*SHEAR), p[1])
                for p in original]
    require(all(p is None or -32768 <= p[0] <= 32767 for p in expected),
            'Sheared GPOS anchor outside int16 range')
    for a, p in zip(anchors, expected):
        if a is not None:
            # Assign from the original snapshot, so shared objects are not sheared twice.
            a.XCoordinate, a.YCoordinate = p
    return original, expected


def check_layout(font):
    anchors = layout_anchors(font)
    if 'GDEF' in font:
        g = font['GDEF'].table
        require(not getattr(g,'AttachList',None), 'GDEF contains geometric attachments')
        # Format 1 ligature caret coordinates are horizontal baseline positions.
        # A baseline-anchored shear leaves them unchanged. Point/device-based
        # carets still require an explicit adaptation.
        if getattr(g,'LigCaretList',None):
            require(all(c.Format == 1 for lg in g.LigCaretList.LigGlyph for c in lg.CaretValue),
                    'Unsupported non-coordinate GDEF caret position')
    if 'kern' in font:
        require(all(getattr(t,'format',None)==0 and t.coverage==1
                    for t in font['kern'].kernTables), 'Unsupported legacy kern table')
    return anchors


def build(source, version, optimize=False):
    require(VERSION.fullmatch(version), 'Use a version such as 2.001')
    data = source.read_bytes()
    f = load(data)
    require(f.sfntVersion == 'OTTO' and set(f.reader.keys()) <= SUPPORTED and 'CFF ' in f,
            'Unsupported tables or font format; expected static CFF1 OTF')
    cff = f['CFF '].cff
    require(len(cff.fontNames)==1, 'Expected one CFF font')
    t = top(f)
    require(not hasattr(t,'ROS') and not hasattr(t,'FDArray'), 'CID CFF not supported')
    require(t.ItalicAngle==0 and f['post'].italicAngle==0 and not f['head'].macStyle & 2
            and not f['OS/2'].fsSelection & (1|512), 'Source is already oblique/italic')
    require(f['name'].getDebugName(2)=='Bold' and f['name'].getDebugName(17)=='Bold',
            'Expected upright Bold naming')
    require(all(f['name'].getDebugName(i) is None for i in (18,21,22,25)),
            'Unsupported additional style naming')
    old = t.version
    old_ps = cff.fontNames[0]
    require(VERSION.fullmatch(old) and old_ps.endswith('-Bold')
            and source.name==f'{old_ps}-{old}.otf', 'Source filename/version/name mismatch')
    require(abs(f['head'].fontRevision-float(old)) <= 1/65536, 'Source version mismatch')
    new_ps = old_ps + 'Oblique'
    output = optimizer.output_path(f'{new_ps}-{version}.otf', optimize)
    optimizer.check_destination(output, source)
    if optimize:
        optimizer.check_dependencies()
    anchors = check_layout(f)
    original_tables = {tag:f.reader[tag] for tag in f.reader.keys() if tag not in CHANGED}
    # Compile the original GPOS canonically for a reversible semantic check.
    # Only anchor coordinates may differ; all other GPOS content must match.
    original_gpos = f['GPOS'].compile(f) if anchors else None
    original_anchors, expected_anchors = shear_anchors(anchors)
    if anchors:
        expected_gpos = f['GPOS'].compile(f)
        original_tables.pop('GPOS')
    else:
        expected_gpos = None
        # Preserve exact original encoding for an unchanged layout table.
        f.tables.pop('GPOS', None)
    f.tables.pop('GDEF', None)
    f.tables.pop('kern', None)
    original_order = f.getGlyphOrder()[:]
    advances = {g:f['hmtx'][g][0] for g in original_order}
    # Capture the decoded source geometry BEFORE modifying any subroutine.
    # Type 2 subroutines can share drawing, width and hint instructions;
    # fontTools expands both local and global calls, including nested calls.
    source_outlines = {g: outline(t.CharStrings[g]) for g in original_order}
    global_count = len(cff.GlobalSubrs)
    local_count = len(getattr(t.Private, 'Subrs', []))
    if global_count or local_count:
        cff.desubroutinize()
        require(not len(cff.GlobalSubrs) and not hasattr(t.Private, 'Subrs'),
                'Subroutine expansion left residual subroutines')
        for g in original_order:
            require(outline(t.CharStrings[g]) == source_outlines[g],
                    f'{g}: subroutine expansion changed source geometry or width')
        print(f'PASS: expanded {global_count} global and {local_count} local subroutines; decoded source geometry and widths unchanged.')
    expected = {}
    hinted = 0
    for g in original_order:
        cs = t.CharStrings[g]
        rec, width = source_outlines[g]
        require(width==advances[g], f'{g}: source CFF/hmtx width mismatch')
        cs.decompile()
        hinted += any(isinstance(op,str) and op in {'hstem','vstem','hstemhm','vstemhm','hintmask','cntrmask'} for op in cs.program)
        expected[g] = transform(rec)
        private = t.Private
        delta = None if width==private.defaultWidthX else width-private.nominalWidthX
        pen = T2CharStringPen(delta, None, roundTolerance=0)
        for op, pts in expected[g]:
            getattr(pen, op)(*pts)
        t.CharStrings[g] = pen.getCharString(private=private,globalSubrs=cff.GlobalSubrs,optimize=False)
    for key in HINT_KEYS:
        t.Private.rawDict.pop(key,None)
        if key in t.Private.__dict__:
            delattr(t.Private,key)
    for g in original_order:
        cs = t.CharStrings[g]
        b = cs.calcBounds(t.CharStrings)
        f['hmtx'][g] = (advances[g], otRound(b[0]) if b else f['hmtx'][g][1])
    t.recalcFontBBox()
    f['head'].xMin,f['head'].yMin,f['head'].xMax,f['head'].yMax = t.FontBBox
    f['hhea'].recalc(f)
    f['hhea'].caretSlopeRise = 1000
    f['hhea'].caretSlopeRun = otRound(1000*SHEAR)
    f['hhea'].caretOffset = 0
    f['head'].macStyle |= 2
    f['OS/2'].fsSelection = (f['OS/2'].fsSelection | 1) & ~(64|512)
    f['OS/2'].usWinAscent = max(f['OS/2'].usWinAscent, f['head'].yMax)
    f['OS/2'].usWinDescent = max(f['OS/2'].usWinDescent, -f['head'].yMin)
    # Synchronize the OS/2 character-range endpoints with the unchanged cmap.
    f['OS/2'].updateFirstAndLastCharIndex(f)
    f['post'].italicAngle = -ANGLE
    t.ItalicAngle = -ANGLE
    t.FullName = f['name'].getDebugName(1)+' Bold Oblique'
    cff.fontNames[0] = new_ps
    t.version = version
    f['head'].fontRevision = float(version)
    expected_names = names(f,old,version,old_ps,new_ps)
    expected_metrics = f['hmtx'].metrics.copy()
    # Compare all fields in the intentionally modified non-CFF tables, ignoring
    # only the automatically generated checksum adjustment in head.
    expected_fields = {tag:{k:v for k,v in f[tag].__dict__.items() if k not in ('tableTag','checkSumAdjustment','names','metrics','extraNames','glyphOrder','mapping')} for tag in ('head','hhea','OS/2','post')}
    buf=io.BytesIO(); f.save(buf); result=buf.getvalue()
    v=load(result); vt=top(v)
    require(not len(v['CFF '].cff.GlobalSubrs) and not len(getattr(vt.Private, 'Subrs', [])),
            'Output unexpectedly contains subroutines')
    require(v.getGlyphOrder()==original_order, 'Glyph order changed')
    require(set(v.reader.keys())==set(f.reader.keys()), 'Table set changed')
    for tag,raw in original_tables.items():
        require(v.reader[tag]==raw, f'Unrelated table changed: {tag}')
    if anchors:
        require(v.reader['GPOS'] == expected_gpos, 'Serialized GPOS differs from expected')
        actual_anchors = layout_anchors(v)
        require(anchor_coords(actual_anchors) == expected_anchors,
                'Serialized GPOS anchor shear differs')
        # Undo only the anchor edits in this independent verification object.
        # Compare canonical original bytes, proving coverage, features, pair
        # positioning, classes and every other GPOS field remain unchanged.
        for a, p in zip(actual_anchors, original_anchors):
            if a is not None:
                a.XCoordinate, a.YCoordinate = p
        require(v['GPOS'].compile(v) == original_gpos,
                'GPOS changed beyond the expected anchor coordinates')
    for g in original_order:
        rec,width=outline(vt.CharStrings[g])
        require(rec==expected[g], f'{g}: serialized shear geometry differs')
        require(width==advances[g], f'{g}: CFF width changed')
    require(v['hmtx'].metrics==expected_metrics,'Metrics changed unexpectedly')
    for tag,fields in expected_fields.items():
        for k,value in fields.items():
            got=getattr(v[tag],k,None)
            if tag=='head' and k=='fontRevision':
                require(abs(got-value)<=1/65536,'Head version mismatch')
            elif k=='panose':
                require(vars(got)==vars(value),'PANOSE changed unexpectedly')
            else:
                require(got==value,f'{tag}.{k}: expected {value!r}, got {got!r}')
    actual_names=sorted((n.nameID,n.platformID,n.platEncID,n.langID,n.toUnicode()) for n in v['name'].names)
    require(actual_names==expected_names,'Names changed unexpectedly')
    require(v['CFF '].cff.fontNames==[new_ps] and vt.FullName==t.FullName and vt.FamilyName==t.FamilyName
            and vt.Weight==t.Weight and vt.version==version and vt.ItalicAngle==-ANGLE
            and vt.FontBBox==t.FontBBox,'CFF metadata mismatch')
    print(f'PASS: {len(original_order)} outlines match the baseline-anchored 10-degree shear; contour topology and y coordinates preserved.')
    print('PASS: all horizontal advances and CFF widths preserved; left sidebearings and bounds recalculated.')
    if anchors:
        print(f'PASS: {sum(p is not None for p in expected_anchors)} GPOS anchor records sheared; y coordinates, kerning and all other GPOS data preserved.')
        print('PASS: cmap, GSUB, GDEF and all unrelated tables byte-identical (where present).')
    else:
        print('PASS: cmap, GPOS, GSUB and all unrelated tables byte-identical (where present).')
    print(f'PASS: style names, version {version}, italic angle -10, caret slope 1000:176 and style flags verified.')
    print(f'Hinted source glyphs rebuilt without hints: {hinted}.')
    if optimize:
        result=optimizer.optimize_bytes(result,output.name)
    require(source.read_bytes()==data,'Source changed during build')
    print('Note: optical spacing and collision validation remain separate.')
    return optimizer.write_output(output,result)


def main():
    parser=argparse.ArgumentParser(description='Build a 10-degree Jimijon Bold Oblique OTF.')
    parser.add_argument('source',type=Path)
    parser.add_argument('version')
    parser.add_argument('--optimize',action='store_true',help='Save only an optimized OTF in Distribution/ instead of Masters/')
    args=parser.parse_args()
    try:
        build(args.source,args.version,args.optimize)
    except Exception as exc:
        print(f'ERROR: {exc}',file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
