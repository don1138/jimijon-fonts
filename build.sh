#!/usr/bin/env bash
# Build Jimijon One TrueType fonts from the approved native OTF masters.
# In the repository: bash sources/build.sh
# In Font Engineering: bash build.sh (with its existing environment active)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if [[ -d "$here/../fonts/otf" && -f "$here/../tools/otf2ttf.py" ]]; then
    root=$(cd "$here/.." && pwd)
    tools="$root/tools"
    masters="$root/fonts/otf"
else
    root="$here"
    tools="$root"
    masters="$root/licensed-release/fonts/otf"
fi
python3 - "$masters" "$tools" "$root/build" "$@" <<'PY'
import sys
import shutil
import subprocess
import tempfile
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.otlLib.builder import buildStatTable

masters, tools, output = map(Path, sys.argv[1:4])
if sys.argv[4:]:
    raise SystemExit('Usage: bash build.sh')
sys.path.insert(0, str(tools))
from otf2ttf import otf_to_ttf
from font_google import reconstruct_carons

VERSION = '2.101'
FAMILIES = ('Jimijon', 'Jimijon Rounded', 'Jimijon Sanded', 'Jimijon Stubbed')
STYLES = ('Bold', 'Bold Oblique')
LAYOUT = ('GDEF', 'GPOS', 'GSUB')

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def prepare(source, work):
    with TTFont(source, recalcTimestamp=False) as f:
        family, style = (f['name'].getDebugName(i) for i in (1, 2))
        require(family in FAMILIES and style in STYLES, f'Unexpected source: {source.name}')
        italic = style == 'Bold Oblique'
        full_family = family + ' One'
        new_style = 'Italic' if italic else 'Regular'
        ps = full_family.replace(' ', '') + '-' + new_style
        name = ps + '.ttf'
        cmap = f.getBestCmap()
        order = f.getGlyphOrder()
        widths = {n: w for n, (w, _) in f['hmtx'].metrics.items()}
        layout = {tag: f.reader[tag] for tag in LAYOUT}
        otf_to_ttf(f)
        raw = work / name
        f.save(raw)
    normalized = work / 'normalized'
    subprocess.run([sys.executable, str(tools / 'normalize-contours.py'), str(raw),
                    '--fix', '--output-dir', str(normalized),
                    '--report', str(work / (ps + '.json'))], check=True)
    clean = normalized / name
    with TTFont(clean if clean.exists() else raw, recalcTimestamp=False) as f:
        reconstruct_carons(f, italic)
        # Preserve the approved source license, designer attribution and other names.
        nt = f['name']
        replacements = {1: full_family, 2: new_style,
                        3: f'{VERSION};{f["OS/2"].achVendID};{ps}',
                        4: full_family + ' ' + new_style, 5: 'Version ' + VERSION, 6: ps}
        nt.names = [r for r in nt.names if r.nameID not in (16, 17)]
        for r in nt.names:
            if r.nameID in replacements:
                r.string = replacements[r.nameID].encode(r.getEncoding())
            elif r.nameID == 10:
                r.string = r.toUnicode().replace(family + ' ' + style,
                    full_family + ' ' + new_style).encode(r.getEncoding())
        os2 = f['OS/2']
        os2.usWeightClass = 400
        os2.fsSelection = (os2.fsSelection & ~0x261) | 0x100 | (1 if italic else 0x40)
        os2.sTypoLineGap = f['hhea'].lineGap = 0
        f['head'].macStyle = (f['head'].macStyle & ~3) | (2 if italic else 0)
        f['head'].fontRevision = float(VERSION)
        gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {65535: 15}; f['gasp'] = gasp
        meta = newTable('meta'); meta.data = {'dlng': 'Latn', 'slng': 'Latn'}; f['meta'] = meta
        buildStatTable(f, [
            dict(tag='wght', name='Weight', ordering=0,
                 values=[dict(value=400, name='Regular', flags=2)]),
            dict(tag='ital', name='Italic', ordering=1,
                 values=[dict(value=1, name='Italic')] if italic else
                        [dict(value=0, name='Roman', flags=2, linkedValue=1)])
        ], elidedFallbackName='Regular')
        # The final OTFs already include the native Rounded alignment repairs.
        # Do not blindly replay the old, intermediate-specific TTF point edits.
        unhinted = work / (ps + '.unhinted.ttf')
        f.save(unhinted)
    return name, unhinted, (order, cmap, widths, layout)

def hint(unhinted, destination, expected, exe):
    order, cmap, widths, layout = expected
    hinted = unhinted.with_suffix('.hinted.ttf')
    subprocess.run([exe, str(unhinted), str(hinted)], check=True)
    def geometry(font):
        result = {}
        for name in font.getGlyphOrder():
            coords, ends, flags = font['glyf'][name].getCoordinates(font['glyf'])
            result[name] = (tuple(map(tuple, coords)), tuple(ends), tuple(int(v) & 1 for v in flags))
        return result
    with TTFont(unhinted, recalcTimestamp=False) as original, TTFont(hinted, recalcTimestamp=False) as f:
        require(geometry(f) == geometry(original), 'Hinting changed outline geometry')
        f['gasp'] = original['gasp']
        f['head'].flags |= 8
        f.recalcBBoxes = False
        f.save(destination)
    with TTFont(destination) as f:
        require(f.getGlyphOrder() == order and f.getBestCmap() == cmap, 'Glyph order or cmap changed')
        require({n: w for n, (w, _) in f['hmtx'].metrics.items()} == widths, 'Advance widths changed')
        require(all(f.reader[tag] == data for tag, data in layout.items()), 'Layout tables changed')
        require(all(t in f for t in ('fpgm', 'prep', 'cvt ')), 'Missing TrueType hinting')

if __name__ == '__main__':
    require(not output.exists(), f'{output} already exists; remove the previous test build before rerunning')
    exe = shutil.which('ttfautohint')
    require(exe, 'ttfautohint must be on PATH')
    sources = sorted(masters.glob('*.otf'))
    require(len(sources) == 8, f'Expected eight OTF masters in {masters}; found {len(sources)}')
    with tempfile.TemporaryDirectory(prefix='jimijon-build-', dir=output.parent) as td:
        temp = Path(td)
        stage = temp / 'output'; target = stage / 'fonts' / 'ttf'; target.mkdir(parents=True)
        names = set()
        for src in sources:
            work = temp / src.stem; work.mkdir()
            name, unhinted, expected = prepare(src, work)
            require(name not in names, f'Duplicate output: {name}')
            names.add(name)
            hint(unhinted, target / name, expected, exe)
            print(f'PASS: {src.name} -> {name}', flush=True)
        require(names == {family.replace(' ', '') + 'One-' + style + '.ttf'
                          for family in FAMILIES for style in ('Regular', 'Italic')}, 'Incomplete family set')
        stage.rename(output)
    print(f'Built eight hinted TTFs in {output}/fonts/ttf. Published fonts unchanged.')
PY
