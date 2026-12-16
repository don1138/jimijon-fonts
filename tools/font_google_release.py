#!/usr/bin/env python3
"""Jimijon Google Fonts release finalizer 1.0.0.

Input: eight UNHINTED google-fonts-v4/fonts/ttf files. Requires fontTools
and ttfautohint 1.8.4 (or compatible). Originals are never overwritten.
Output: google-fonts-v6/fonts/ttf. --prepare-only skips hinting for QA.
"""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from fontTools.ttLib import TTFont

FAMILIES = ('JimijonOne', 'JimijonRoundedOne', 'JimijonSandedOne', 'JimijonStubbedOne')
NAMES = tuple(f'{family}-{style}.ttf' for family in FAMILIES for style in ('Regular', 'Italic'))
VERSION = '2.100'
PROTECTED = ('cmap', 'hmtx', 'GSUB', 'GPOS', 'GDEF', 'STAT', 'meta', 'OS/2', 'hhea', 'gasp')
ROUNDED = ('m', 'n', 'ntilde', 'nacute', 'uni0146', 'ncaron')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def open_font(path):
    return TTFont(path, recalcTimestamp=False, checkChecksums=2)


def shape(font, name):
    g = font['glyf'][name]
    c, e, flags = g.getCoordinates(font['glyf'])
    # Overlap flags and TrueType point encoding are not geometry.
    return tuple(map(tuple, c)), tuple(e), tuple(int(v) & 1 for v in flags)


def snapshot(font):
    return {n: shape(font, n) for n in font.getGlyphOrder()}


def protected(font):
    # hhea and OS/2 can contain calculated extent fields; compare actual bytes.
    return {t: font.getTableData(t) for t in PROTECTED}


def check_protected(font, before, context):
    require(protected(font) == before, f'{context}: protected table changed: ' + ', '.join(t for t in before if font.getTableData(t) != before[t]))


def prepare(src, dst):
    with open_font(src) as f:
        require(not any(t in f for t in ('fpgm','prep','cvt ')), f'{src.name}: expected unhinted v4 input')
        require(f['name'].getDebugName(6) == src.stem, f'{src.name}: unexpected PostScript name')
        require(len(f.getGlyphOrder()) == 368, f'{src.name}: unexpected glyph count')
        original = snapshot(f)
        tables = protected(f)
        edits = {}
        if src.name.startswith('JimijonRoundedOne-'):
            for n in ROUNDED:
                g = f['glyf'][n]
                require(not g.isComposite(), f'{n}: expected simple outline')
                # Base contour only: include adjacent control points to preserve tangency.
                pts = [(i, (x, y), (x, 0 if y == -1 else 600))
                       for i, (x,y) in enumerate(g.coordinates)
                       if i <= g.endPtsOfContours[0] and (y == -1 or (n == 'm' and y == 599))]
                require(len(pts) == 6, f'{src.name}/{n}: expected six known points, got {len(pts)}')
                for i, old, new in pts:
                    g.coordinates[i] = new
                edits[n] = pts
        if src.name in ('JimijonOne-Italic.ttf', 'JimijonSandedOne-Italic.ttf'):
            g = f['glyf']['aogonek']
            require(not g.isComposite(), 'aogonek: expected simple outline')
            matches = [i for i,c in enumerate(g.coordinates) if tuple(c) == (425,141)]
            require(len(matches)==1, 'aogonek: expected one flagged control point')
            i=matches[0]
            require(tuple(g.coordinates[i+1]) == (435,200) and tuple(g.coordinates[i+2]) == (426,145) and not(g.flags[i]&1) and (g.flags[i+1]&1) and not(g.flags[i+2]&1), 'aogonek: unexpected cusp topology')
            g.coordinates[i]=(426,141)
            edits['aogonek']=[(i,(425,141),(426,141))]
        expected = snapshot(f)
        require({n for n in original if original[n]!=expected[n]} == set(edits), f'{src.name}: unexpected changed outlines')
        for n, pts in edits.items():
            old, ends, flags = original[n]; new, newends, newflags = expected[n]
            require(ends==newends and flags==newflags and len(old)==len(new), f'{n}: topology changed')
            require([(i,a,b) for i,(a,b) in enumerate(zip(old,new)) if a!=b] == pts, f'{n}: unexpected point changes')
        f['head'].fontRevision = float(VERSION)
        for r in f['name'].names:
            value=r.toUnicode()
            if r.nameID == 3:
                replacement,count=re.subn(r'^\d+\.\d+(?=;)', VERSION, value)
            elif r.nameID == 5:
                replacement,count=re.subn(r'^Version \d+\.\d+', 'Version '+VERSION, value)
            else:
                continue
            require(count==1, f'{src.name}: unrecognized name record {r.nameID}: {value}')
            r.string=replacement.encode(r.getEncoding())
        # Recalculate glyph bounds but leave other tables unchanged.
        for n in edits:
            f['glyf'][n].recalcBounds(f['glyf'])
        f.recalcBBoxes=False
        f.save(dst)
    with open_font(dst) as f:
        require(snapshot(f)==expected, f'{src.name}: save changed geometry')
        check_protected(f,tables,src.name)
    return len(edits),sum(map(len,edits.values()))


def hint(src,dst,exe):
    with open_font(src) as f:
        geometry=snapshot(f); tables=protected(f); names=f.getGlyphOrder()
        original_gasp=f['gasp']
    intermediate=dst.with_suffix('.hinted.tmp.ttf')
    subprocess.run([exe, str(src), str(intermediate)], check=True)
    with open_font(intermediate) as f:
        require(f.getGlyphOrder()==names and snapshot(f)==geometry, f'{src.name}: hinting changed outline or order')
        # Keep the pre-hint gasp settings (ttfautohint may write its own).
        f['gasp']=original_gasp
        f['head'].flags |= 1 << 3
        require(all(t in f for t in ('fpgm','prep','cvt ')), f'{src.name}: missing hinting tables')
        f.recalcBBoxes=False
        f.save(dst)
    intermediate.unlink()
    with open_font(dst) as f:
        require(snapshot(f)==geometry, f'{src.name}: final geometry mismatch')
        check_protected(f,tables,src.name)
        require(f['head'].flags & 8, f'{src.name}: missing integer PPEM flag')
        require(abs(f['head'].fontRevision-float(VERSION))<0.00002, f'{src.name}: revision mismatch')
        require(f['name'].getDebugName(5).startswith('Version '+VERSION), f'{src.name}: name version mismatch')
        require(any(getattr(f['glyf'][n], 'program', None) and f['glyf'][n].program.getBytecode() for n in names), f'{src.name}: no glyph instructions')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, default=Path('google-fonts-v4/fonts/ttf'))
    parser.add_argument('--output-dir', type=Path, default=Path('google-fonts-v6'))
    parser.add_argument('--prepare-only', action='store_true', help='QA only: output unhinted fonts, not for release')
    args=parser.parse_args()
    src=args.input_dir; out=args.output_dir
    require(not out.exists(), f'Output already exists: {out}; choose a new directory')
    require(all((src/n).is_file() for n in NAMES), 'Expected all eight canonical v4 TTF files')
    exe=shutil.which('ttfautohint')
    require(args.prepare_only or exe, 'ttfautohint is not on PATH')
    with tempfile.TemporaryDirectory(prefix='jimijon-release-') as tmp:
        tmp=Path(tmp); prepared=tmp/'prepared'; prepared.mkdir(); final=tmp/'final'; final.mkdir()
        for n in NAMES:
            count,points=prepare(src/n,prepared/n)
            if args.prepare_only:
                shutil.copy2(prepared/n,final/n)
            else:
                hint(prepared/n,final/n,exe)
            print(f'PASS: {n}; {count} glyphs, {points} points corrected; version {VERSION}; '+('unhinted QA only' if args.prepare_only else 'hinted, PPEM flag set'),flush=True)
        target=out/'fonts'/'ttf'; target.mkdir(parents=True)
        for n in NAMES: shutil.copy2(final/n,target/n)
    print(f'Wrote eight '+('UNHINTED QA' if args.prepare_only else 'hinted release')+f' TTFs to {target}')

if __name__=='__main__':
    main()
