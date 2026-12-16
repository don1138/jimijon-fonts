#!/usr/bin/env python3
"""Jimijon licensing release 1.0.0. Run from Font Engineering.
Metadata-only update of the eight final CFF OTFs and eight hinted v2.100 TTFs.
No source overwrite; all outputs are staged and verified before publication.
Requires fontTools. Does not require ttfautohint.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from decimal import Decimal
from fontTools.ttLib import TTFont

COPYRIGHT = 'Copyright 2001-2026 The Jimijon Project Authors (https://github.com/don1138/jimijon-fonts), with Reserved Font Name "Jimijon".'
LICENSE = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
URL = 'https://openfontlicense.org'
OTFS = {
    'Jimijon-Bold': '2.097', 'Jimijon-BoldOblique': '2.028',
    'JimijonRounded-Bold': '2.078', 'JimijonRounded-BoldOblique': '2.028',
    'JimijonSanded-Bold': '2.037', 'JimijonSanded-BoldOblique': '2.028',
    'JimijonStubbed-Bold': '2.033', 'JimijonStubbed-BoldOblique': '2.011',
}
TTFS = [f'{family}-{style}' for family in ('JimijonOne', 'JimijonRoundedOne', 'JimijonSandedOne', 'JimijonStubbedOne') for style in ('Regular', 'Italic')]
TARGET = Path('licensed-release')
CHANGED_NAME_IDS = {0,3,5,13,14}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def open_font(path):
    return TTFont(path, lazy=True, recalcBBoxes=False, recalcTimestamp=False, checkChecksums=2)


def names(f):
    return sorted((r.nameID,r.platformID,r.platEncID,r.langID,r.toBytes()) for r in f['name'].names)


def cff_snapshot(f):
    """Capture all Type 2 programs, global/local subrs, and non-offset DICT fields."""
    t = f['CFF '].cff.topDictIndex[0]
    require(not hasattr(t,'ROS'), 'Expected non-CID CFF1 font')
    def programs(items):
        return tuple(bytes(c.bytecode) for c in items)
    top = {k:v for k,v in t.rawDict.items() if k not in {'Notice','Copyright','version','charset','Encoding','CharStrings','Private','FDArray','FDSelect'}}
    p = t.Private
    private = {k:v for k,v in p.rawDict.items() if k != 'Subrs'}
    encoding = getattr(t,'Encoding',None)
    return (tuple(t.charset), tuple((n,bytes(t.CharStrings[n].bytecode)) for n in t.charset), programs(t.GlobalSubrs), programs(getattr(p,'Subrs',[])), top, private, encoding, tuple(f['CFF '].cff.fontNames))


def head_other(data):
    # Ignore only fontRevision (bytes 4..7) and checkSumAdjustment (8..11).
    return data[:4]+data[12:]


def update(src, dst, old, new, ps_name):
    is_otf = src.suffix.lower() == '.otf'
    with open_font(src) as f:
        require(f['name'].getDebugName(6)==ps_name, f'{src.name}: wrong PostScript name')
        require(abs(f['head'].fontRevision-float(old))<0.00001, f'{src.name}: wrong input revision')
        require(f['maxp'].numGlyphs == 368, f'{src.name}: unexpected glyph count')
        require(('CFF ' in f) if is_otf else ('glyf' in f and all(t in f for t in ('cvt ','prep','fpgm')) and f['head'].flags & 8), f'{src.name}: wrong outline/hinting format')
        require('DSIG' not in f, f'{src.name}: signed font requires separate handling')
        # Raw table bytes ensure no change to layout, glyphs, metrics or hinting.
        before = {tag:f.reader[tag] for tag in f.reader.keys()}
        original_names = names(f)
        original_cff = cff_snapshot(f) if is_otf else None
        found = set()
        for r in f['name'].names:
            i = r.nameID
            if i not in CHANGED_NAME_IDS:
                continue
            found.add(i)
            val = r.toUnicode()
            if i == 0: val = COPYRIGHT
            elif i == 13: val = LICENSE
            elif i == 14: val = URL
            elif i in (3,5):
                prefix = '' if i == 3 else 'Version '
                expected = prefix + old
                require(val.startswith(expected) and (len(val)==len(expected) or val[len(expected)]==';'), f'{src.name}: unexpected name {i}: {val}')
                val = prefix + new + val[len(expected):]
            r.string = val.encode(r.getEncoding())
        require(found==CHANGED_NAME_IDS, f'{src.name}: missing name records {CHANGED_NAME_IDS-found}')
        require(f['name'].getDebugName(9)=='Don Schnitzius', f'{src.name}: designer attribution missing')
        f['head'].fontRevision = float(new)
        if is_otf:
            t = f['CFF '].cff.topDictIndex[0]
            t.Notice = COPYRIGHT
            if hasattr(t,'Copyright'):
                t.Copyright = COPYRIGHT
            t.version = new
        expected_names=names(f)
        # Preserve raw data of every unmodified table, including tables loaded
        # during validation (maxp, etc.).
        for tag in list(f.tables):
            if tag not in {'name','head','CFF '}:
                del f.tables[tag]
        dst.parent.mkdir(parents=True,exist_ok=True)
        f.save(dst, reorderTables=False)
    with open_font(dst) as f:
        after={tag:f.reader[tag] for tag in f.reader.keys()}
        require(before.keys()==after.keys(), f'{dst.name}: table inventory changed')
        allowed={'head','name'} | ({'CFF '} if is_otf else set())
        changed=[t for t in before if before[t]!=after[t] and t not in allowed]
        require(not changed, f'{dst.name}: protected tables changed: {changed}')
        require(head_other(before['head'])==head_other(after['head']), f'{dst.name}: unintended head change')
        require(abs(f['head'].fontRevision-float(new))<0.00001, f'{dst.name}: revision mismatch')
        require(names(f)==expected_names, f'{dst.name}: metadata roundtrip mismatch')
        require([n for n in names(f) if n[0] not in CHANGED_NAME_IDS]==[n for n in original_names if n[0] not in CHANGED_NAME_IDS], f'{dst.name}: protected names changed')
        if is_otf:
            t=f['CFF '].cff.topDictIndex[0]
            require(cff_snapshot(f)==original_cff, f'{dst.name}: CFF programs or protected metadata changed')
            require(t.Notice==COPYRIGHT and t.version==new, f'{dst.name}: CFF notice/version mismatch')
            require(not hasattr(t,'Copyright') or t.Copyright==COPYRIGHT, f'{dst.name}: CFF copyright mismatch')
    print(f'PASS: {src.name} -> {dst.name}; version {new}; RFN retained; protected data unchanged')


def main():
    require(not TARGET.exists(), f'{TARGET} already exists; move it aside before rerunning')
    jobs=[]
    for name,old in OTFS.items():
        new=f'{Decimal(old)+Decimal("0.001"):.3f}'
        jobs.append((Path('functional-v3')/f'{name}-{old}.otf',Path('fonts/otf')/f'{name}-{new}.otf',old,new,name))
    for name in TTFS:
        jobs.append((Path('google-fonts-v6/fonts/ttf')/f'{name}.ttf',Path('fonts/ttf')/f'{name}.ttf','2.100','2.101',name))
    for src,*_ in jobs:
        require(src.is_file(), f'Missing input: {src}')
    with TemporaryDirectory(prefix='.license-release-',dir='.') as tmp:
        stage=Path(tmp)/'output'
        for src,rel,old,new,ps in jobs:
            update(src,stage/rel,old,new,ps)
        require(not TARGET.exists(), f'{TARGET} appeared while building; refusing overwrite')
        stage.rename(TARGET)
    print(f'Wrote 16 verified fonts to {TARGET}/fonts/; originals untouched.')

if __name__=='__main__':
    try:
        main()
    except Exception as e:
        sys.exit(f'FAIL: {e}')
