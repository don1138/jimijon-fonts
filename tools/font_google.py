#!/usr/bin/env python3
"""Jimijon Google Fonts submission metadata preparation v1.0.2.

Requires Python 3.10+ and fontTools. Run on normalized static TrueType copies.
The source files are never overwritten. Outputs use canonical filenames.
Example (only after author approves RFN omission in this edition):
  python3 font_google.py normalized-ttf-v3/*.ttf --rfn omit --dry-run
  python3 font_google.py normalized-ttf-v3/*.ttf --rfn omit
Retaining the RFN requires separate permission for Google where applicable.
Reconstructs four caron composites without changing their visible outlines.
No hinting or anchor changes. An unused italic accent helper may be
reconciled by at most one unit if all four visible outlines agree.
"""
import argparse
import io
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates

VERSION = '1.0.2'
REPO = 'https://github.com/don1138/jimijon-fonts'
COPYRIGHT = f'Copyright 2001-2026 The Jimijon Project Authors ({REPO})'
LICENSE = ('This Font Software is licensed under the SIL Open Font License, Version 1.1. '
           'This license is available with a FAQ at: https://openfontlicense.org')
FAMILIES = ('Jimijon', 'Jimijon Rounded', 'Jimijon Sanded', 'Jimijon Stubbed')
MUTABLE = {'name', 'OS/2', 'head', 'hhea', 'gasp', 'meta', 'STAT', 'glyf', 'loca', 'maxp'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def notice(rfn):
    return COPYRIGHT + (' with Reserved Font Name "Jimijon".' if rfn == 'retain' else '')


def load(data):
    return TTFont(io.BytesIO(data), recalcBBoxes=False, recalcTimestamp=False,
                  checkChecksums=2)



CARONS = {'Lcaron': 'L', 'lcaron': 'l', 'dcaron': 'd', 'tcaron': 't'}
ALT = 'caroncomb.alt'


def outline(font, name):
    glyf = font['glyf']
    c, e, flags = glyf[name].getCoordinates(glyf)
    return tuple(map(tuple, c)), tuple(e), tuple(flags)


def bounds(glyph):
    return tuple(getattr(glyph, a, None) for a in ('xMin','yMin','xMax','yMax'))


def mentions_glyph(value, name, seen=None):
    # Walk the decompiled GSUB data, including mapping keys and coverage lists.
    if isinstance(value, str):
        return value == name
    if value is None or isinstance(value, (int, float, bytes, bool)):
        return False
    if seen is None:
        seen = set()
    if id(value) in seen:
        return False
    seen.add(id(value))
    if isinstance(value, dict):
        children = list(value.keys()) + list(value.values())
    elif isinstance(value, (list, tuple, set)):
        children = value
    elif hasattr(value, '__dict__'):
        children = vars(value).values()
    else:
        return False
    return any(mentions_glyph(v, name, seen) for v in children)


def reconstruct_carons(font, italic):
    glyf = font['glyf']
    require(set(CARONS) | set(CARONS.values()) | {ALT} <= set(font.getGlyphOrder()),
            'Missing caron construction glyphs')
    require(all(glyf[n].numberOfContours > 0 for n in set(CARONS) | set(CARONS.values()) | {ALT}),
            'Expected decomposed caron outlines')
    ac, ae, af = outline(font, ALT)
    expected = {n: outline(font, n) for n in CARONS}
    candidates = []
    for n, base in CARONS.items():
        c, e, flags = expected[n]
        bc, be, bf = outline(font, base)
        k = len(bc)
        require(len(c) == k + len(ac) and c[:k] == bc and
                e == be + tuple(i + k for i in ae) and flags == bf + af,
                f'{n}: base or accent topology differs; refusing reconstruction')
        differences = [(x-u, y-v) for (x,y),(u,v) in zip(c[k:], ac)]
        # The modal translation is normally exact. A separately rounded italic
        # accent can differ from its embedded outline by a single font unit.
        (dx,dy), _ = Counter(differences).most_common(1)[0]
        coords = tuple((x-dx, y-dy) for x,y in c[k:])
        require(all(abs(x-u) <= (1 if italic else 0) and abs(y-v) <= (1 if italic else 0)
                    for (x,y),(u,v) in zip(coords, ac)),
                f'{n}: accent differs by more than allowed rounding; refusing reconstruction')
        candidates.append((n, base, dx, dy, coords))
    require(all(c[-1] == candidates[0][-1] for c in candidates),
            'The four embedded accents do not share identical geometry; refusing reconstruction')
    desired = candidates[0][-1]
    adjusted = sum(a != b for a,b in zip(ac, desired))
    if adjusted:
        require(italic, 'Unexpected upright helper adjustment')
        require(not any(ALT in t.cmap.values() for t in font['cmap'].tables if hasattr(t,'cmap')),
                'Accent helper is encoded; refusing adjustment')
        require(not mentions_glyph(font['GSUB'].table, ALT),
                'Accent helper is referenced by GSUB; refusing adjustment')
        require(not any(glyf[n].isComposite() and ALT in glyf[n].getComponentNames(glyf)
                        for n in font.getGlyphOrder()),
                'Accent helper already used by a composite; refusing adjustment')
        helper = glyf[ALT]
        previous_bounds = bounds(helper)
        helper.coordinates = GlyphCoordinates(desired)
        helper.recalcBounds(glyf)
        require(bounds(helper) == previous_bounds, 'Accent helper bounds changed; refusing adjustment')
    for n, base, dx,dy,_ in candidates:
        old_bounds = bounds(glyf[n])
        g = Glyph(); g.numberOfContours = -1; g.components = []
        for component_name, x,y in ((base,0,0),(ALT,dx,dy)):
            component = GlyphComponent(); component.glyphName = component_name
            component.x = x; component.y = y; component.flags = 0
            g.components.append(component)
        glyf[n] = g
        g.recalcBounds(glyf)
        require(outline(font,n) == expected[n] and bounds(g) == old_bounds,
                f'{n}: reconstruction changed outline or bounds')
    font['maxp'].recalc(font)
    return adjusted


def verify_carons(original, check, adjusted):
    # Validate serialized (not just in-memory) glyphs. Point order, contour
    # endpoints and curve flags are exact for every glyph except the unused
    # helper, whose bounded one-unit reconciliation is independently checked.
    for n in original.getGlyphOrder():
        a,b = outline(original,n), outline(check,n)
        require(bounds(original['glyf'][n]) == bounds(check['glyf'][n]), f'{n}: bounds changed')
        if n == ALT and adjusted:
            require(a[1:] == b[1:] and len(a[0]) == len(b[0]) and
                    sum(x != y for x,y in zip(a[0],b[0])) == adjusted and
                    all(abs(x-u)<=1 and abs(y-v)<=1 for (x,y),(u,v) in zip(a[0],b[0])),
                    'Accent helper reconciliation did not round-trip')
        else:
            require(a == b, f'{n}: expanded outline changed')
        if n in CARONS:
            g = check['glyf'][n]
            require(g.isComposite() and g.getComponentNames(check['glyf']) == [CARONS[n],ALT],
                    f'{n}: component reference mismatch')
        elif n != ALT:
            require(original['glyf'][n].numberOfContours == check['glyf'][n].numberOfContours,
                    f'{n}: unexpected contour type change')
    # Ensure maxp describes the actual composite topology, with hinting
    # limits and every other non-geometric field unchanged.
    mp = check['maxp']; saved = dict(vars(mp)); mp.recalc(check)
    require(saved == vars(mp), 'Incorrect serialized maxp values')
    geometry_fields = {'maxPoints','maxContours','maxCompositePoints','maxCompositeContours',
                       'maxComponentElements','maxComponentDepth'}
    require(all(v == saved.get(k) for k,v in vars(original['maxp']).items() if k not in geometry_fields),
            'Unexpected maxp field change')


def prepare(source, rfn):
    original_data = source.read_bytes()
    with load(original_data) as original, load(original_data) as font:
        tags = set(original.reader.keys())
        require(font.sfntVersion == '\x00\x01\x00\x00' and 'glyf' in font and
                not tags.intersection({'CFF ', 'CFF2', 'fvar', 'DSIG'}),
                'Expected unsigned static TrueType font')
        require({'GPOS', 'GSUB', 'GDEF'} <= tags, 'Expected complete Jimijon layout')
        require(not tags.intersection({'STAT', 'meta', 'gasp'}),
                'Existing STAT/meta/gasp needs review; refusing to overwrite')
        require(not tags.intersection({'fpgm', 'prep', 'cvt '}),
                'Hinted input needs a separate hinting workflow')
        require(not any(getattr(g, 'program', None) and g.program.getBytecode()
                        for g in (font['glyf'][n] for n in font.getGlyphOrder())),
                'Glyph instructions present; expected unhinted input')
        nt = font['name']
        family = nt.getDebugName(1)
        style = nt.getDebugName(2)
        require(family in FAMILIES and style in ('Bold', 'Bold Oblique'),
                f'Unexpected family/style: {family!r}, {style!r}')
        italic = style == 'Bold Oblique'
        require(abs(font['post'].italicAngle - (-10 if italic else 0)) < 0.001,
                'Unexpected italic angle')
        require(font['OS/2'].version >= 4 and font['OS/2'].usWeightClass == 700,
                'Unexpected source OS/2 version or weight')
        version = nt.getDebugName(5)
        require(version and re.fullmatch(r'Version \d+\.\d{3}', version),
                'Unexpected version metadata')
        ver = version.removeprefix('Version ')
        require(abs(font['head'].fontRevision - float(ver)) <= 1/65536,
                'Inconsistent source version')
        old_ps = nt.getDebugName(6)
        require(source.name == f'{old_ps}-{ver}.ttf',
                'Source filename does not match internal name/version')
        require(all(n.toUnicode().replace('–','-') == 'Copyright © 2001-2026 Don Schnitzius'
                    for n in nt.names if n.nameID == 0), 'Unexpected copyright: review before relicensing')
        require(any(n.nameID == 13 and 'Reserved Font Name: Jimijon' in n.toUnicode()
                    for n in nt.names), 'Unexpected source license: review required')
        require(not any(n.nameID in (21,22,25) for n in nt.names),
                'Unexpected WWS/variation names')
        new_family = family + ' One'
        new_style = 'Italic' if italic else 'Regular'
        ps = new_family.replace(' ', '') + '-' + new_style
        full = new_family + ' ' + new_style
        unique = f'{ver};{font["OS/2"].achVendID};{ps}'
        replacements = {0: notice(rfn), 1: new_family, 2: new_style, 3: unique,
                        4: full, 6: ps,
                        13: LICENSE + (' Reserved Font Name: Jimijon.' if rfn == 'retain' else ''),
                        14: 'https://openfontlicense.org'}
        nt.names = [n for n in nt.names if n.nameID not in (16,17)]
        require(set(replacements) <= {n.nameID for n in nt.names}, 'Missing source naming record')
        for n in nt.names:
            if n.nameID in replacements:
                n.string = replacements[n.nameID].encode(n.getEncoding())
            elif n.nameID == 10:
                n.string = n.toUnicode().replace(family + ' ' + style, full).encode(n.getEncoding())
        os2 = font['OS/2']
        os2.usWeightClass = 400
        os2.fsSelection = (os2.fsSelection & ~((1<<0)|(1<<5)|(1<<6)|(1<<9))) | (1<<8) | (1 if italic else 1<<6)
        font['head'].macStyle = (font['head'].macStyle & ~3) | (2 if italic else 0)
        os2.sTypoLineGap = font['hhea'].lineGap = 0
        # Fontspector Google Fonts profile requests all four rendering flags.
        gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {65535: 0x000F}; font['gasp'] = gasp
        meta = newTable('meta'); meta.data = {'dlng':'Latn', 'slng':'Latn'}; font['meta'] = meta
        buildStatTable(font, [
            dict(tag='wght', name='Weight', ordering=0,
                 values=[dict(value=400, name='Regular', flags=2)]),
            dict(tag='ital', name='Italic', ordering=1,
                 values=[dict(value=1, name='Italic')] if italic else
                        [dict(value=0, name='Roman', flags=2, linkedValue=1)])
        ], elidedFallbackName='Regular')
        adjusted = reconstruct_carons(font, italic)
        # Preserve the exact on-disk data of every unrelated table.
        for tag in tags - MUTABLE:
            raw = DefaultTable(tag); raw.data = original.reader[tag]; font[tag] = raw
        out = io.BytesIO(); font.save(out); data = out.getvalue()
        with load(data) as check:
            require(set(check.reader.keys()) == tags | {'gasp','meta','STAT'}, 'Unexpected table inventory')
            for tag in tags - MUTABLE:
                require(check.reader[tag] == original.reader[tag], f'Unrelated table changed: {tag}')
            require(check.getGlyphOrder() == original.getGlyphOrder() and
                    check.getBestCmap() == original.getBestCmap() and
                    check['hmtx'].metrics == original['hmtx'].metrics,
                    'Glyph inventory or advances changed')
            verify_carons(original, check, adjusted)
            # Validate all binary fields in mutable metric tables apart from the approved changes.
            for tag, spans in [('head', [(8,12),(44,46),(50,52)]), ('hhea',[(8,10)]),
                               ('OS/2',[(4,6),(62,64),(72,74)])]:
                a,b = bytearray(original.reader[tag]), bytearray(check.reader[tag])
                for start,end in spans: a[start:end] = b[start:end]
                require(a == b, f'Unexpected {tag} field change')
            names = check['name']
            for n in names.names:
                if n.nameID in replacements:
                    require(n.toUnicode() == replacements[n.nameID], f'Name {n.nameID} mismatch')
            require(names.getDebugName(5) == version and
                    not any(n.nameID in (16,17) for n in names.names), 'Version/redundant names mismatch')
            require(check['gasp'].gaspRange == {65535:15} and
                    check['meta'].data == {'dlng':'Latn','slng':'Latn'}, 'Rendering/script metadata mismatch')
            require(check['OS/2'].fsSelection == os2.fsSelection and
                    check['OS/2'].usWeightClass == 400 and
                    check['OS/2'].sTypoLineGap == check['hhea'].lineGap == 0,
                    'Style/metrics mismatch')
            require([a.AxisTag for a in check['STAT'].table.DesignAxisRecord.Axis] == ['wght','ital'], 'STAT mismatch')
        require(source.read_bytes() == original_data, 'Source changed during preparation')
    print(f'PASS: {source.name} -> {ps}.ttf; four caron composites; visible outlines, metrics except line gaps, and layout bytes preserved.' + (f' Unencoded italic accent helper: {adjusted} point(s) reconciled within 1 unit.' if adjusted else ''))
    return ps + '.ttf', data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources', nargs='+', type=Path)
    p.add_argument('--rfn', choices=('omit','retain'), required=True,
                   help='Explicit copyright-holder choice for this edition only')
    p.add_argument('--output-dir', type=Path, default=Path('google-fonts'))
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()
    try:
        planned = {}
        for source in args.sources:
            name, data = prepare(source, args.rfn)
            path = args.output_dir / 'fonts' / 'ttf' / name
            require(path not in planned and not path.exists() and not path.is_symlink(), f'Output collision: {path}')
            planned[path] = data
        if args.dry_run:
            print(f'Dry run: {len(planned)} validated TTFs; no files written.')
        else:
            for path,data in planned.items():
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as stream: stream.write(data)
            print(f'Wrote {len(planned)} submission TTFs to {args.output_dir / "fonts" / "ttf"}.')
        print('Copyright for OFL.txt: ' + notice(args.rfn))
        print('Metadata and caron composite stage. Run Fontspector; subset coverage and hinting review remain separate.')
    except (ValueError, OSError, AssertionError) as exc:
        p.exit(1, f'ERROR: {exc}\n')

if __name__ == '__main__':
    main()
