#!/usr/bin/env python3
"""Read-only comparison of Jimijon native OTFs and their extracted UFO sources."""
import argparse
import copy
from collections import Counter
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ufoLib import UFOReader
from kern_export import gpos_indices, read_gpos


def require(ok, message):
    if not ok:
        raise ValueError(message)


def contours(glyphset, name):
    """Compare cubic segments exactly, ignoring contour start/order and empty closing lines."""
    pen = DecomposingRecordingPen(glyphset)
    glyphset[name].draw(pen)
    result = []
    segments = None
    for op, points in pen.value:
        if op == 'moveTo':
            require(segments is None, 'Unclosed contour')
            segments, start, last = [], points[0], points[0]
        elif op in ('lineTo', 'curveTo'):
            require(segments is not None, 'Missing contour start')
            if op != 'lineTo' or points[0] != last:
                segments.append((op, last, *points))
            last = points[-1]
        elif op == 'closePath':
            require(segments is not None, 'Missing contour start')
            if last != start:
                segments.append(('lineTo', last, start))
            if segments:
                result.append(min(tuple(segments[i:] + segments[:i]) for i in range(len(segments))))
            segments = None
        else:
            raise ValueError(f'Unsupported CFF outline operation: {op}')
    require(segments is None, 'Unclosed contour')
    return sorted(result)


def gsub_signature(font):
    """Normalize serialized lookup references, retaining script/language feature order."""
    raw = font['GSUB'].compile(font)
    table = newTable('GSUB')
    table.decompile(raw, font)
    t = table.table
    require(not getattr(t, 'FeatureVariations', None), 'Unsupported GSUB feature variations')
    lookups = t.LookupList.Lookup

    @lru_cache(None)
    def lookup(i):
        return freeze(lookups[i])

    def freeze(obj):
        if isinstance(obj, dict):
            return tuple(sorted((k, freeze(v)) for k, v in obj.items()))
        if isinstance(obj, (list, tuple)):
            return tuple(freeze(v) for v in obj)
        if hasattr(obj, '__dict__'):
            return (type(obj).__name__, tuple(sorted(
                (k, lookup(v) if k == 'LookupListIndex' else freeze(v))
                for k, v in vars(obj).items() if not k.startswith('_'))))
        return obj

    def feature(i):
        f = t.FeatureList.FeatureRecord[i]
        return (f.FeatureTag, freeze(f.Feature.FeatureParams), tuple(lookup(j) for j in f.Feature.LookupListIndex))

    def lang(l):
        return (None if l.ReqFeatureIndex == 0xffff else feature(l.ReqFeatureIndex),
                tuple(feature(i) for i in l.FeatureIndex))

    scripts = []
    for s in t.ScriptList.ScriptRecord:
        scripts.append((s.ScriptTag, lang(s.Script.DefaultLangSys) if s.Script.DefaultLangSys else None,
                        tuple((x.LangSysTag, lang(x.LangSys)) for x in s.Script.LangSysRecord)))
    return t.Version, tuple(scripts), Counter(lookup(i) for i in range(len(lookups)))


def validate(source, ufo):
    with TTFont(source) as f, UFOReader(ufo, validate=True) as r:
        require('CFF ' in f and 'CFF2' not in f, 'Expected static CFF OTF')
        order = f.getGlyphOrder()
        g = r.getGlyphSet()
        require(set(g.keys()) == set(order), 'Glyph inventory differs')
        require(r.readLib().get('public.glyphOrder') == order, 'Glyph order differs')
        info = SimpleNamespace()
        r.readInfo(info)
        require(info.unitsPerEm == f['head'].unitsPerEm, 'UPM differs')
        require(info.ascender == f['hhea'].ascent and info.descender == f['hhea'].descent, 'Vertical metrics differ')
        original_glyphs = f.getGlyphSet()
        cmap = {}
        for name in order:
            data = SimpleNamespace(width=0, unicodes=[])
            g.readGlyph(name, data)
            require(data.width == f['hmtx'][name][0], f'{name}: advance differs')
            for cp in data.unicodes:
                require(cp not in cmap, f'Duplicate Unicode U+{cp:04X}')
                cmap[cp] = name
            require(contours(original_glyphs, name) == contours(g, name), f'{name}: outline differs')
        require(cmap == f.getBestCmap(), 'Unicode mapping differs')
        require(not r.readGroups(), 'Unexpected UFO groups; explicit kerning comparison unsupported')
        indexes = gpos_indices(f)
        require(indexes is not None, 'Missing source GPOS kern feature')
        pairs = read_gpos(f, indexes)
        require({p: v for p, v in r.readKerning().items() if v} == pairs, 'UFO kerning data differs')
        rebuilt = copy.deepcopy(f)
        # Delete layout tables to ensure missing UFO features cannot pass by inheritance.
        for tag in ('GDEF', 'GPOS', 'GSUB'):
            require(tag in f, f'Missing source {tag}')
            del rebuilt[tag]
        addOpenTypeFeaturesFromString(rebuilt, r.readFeatures(), filename=str(ufo / 'features.fea'))
        for tag in ('GDEF', 'GPOS'):
            require(tag in rebuilt and rebuilt[tag].compile(rebuilt) == f[tag].compile(f), f'{tag} differs')
        require('GSUB' in rebuilt and gsub_signature(f) == gsub_signature(rebuilt), 'GSUB differs after lookup normalization')
        return len(order), len(cmap), len(pairs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--otf-dir', type=Path, default=Path('fonts/otf'))
    p.add_argument('--ufo-dir', type=Path, default=Path('sources'))
    p.add_argument('--expected-count', type=int, default=8)
    a = p.parse_args()
    fonts = sorted(a.otf_dir.glob('*.otf'))
    if len(fonts) != a.expected_count:
        p.exit(1, f'FAIL: expected {a.expected_count} OTFs, found {len(fonts)}\n')
    passed = 0
    for f in fonts:
        try:
            candidates = [a.ufo_dir / (f.name + '.ufo'), a.ufo_dir / (f.stem + '.ufo')]
            matches = [x for x in candidates if x.is_dir()]
            require(len(matches) == 1, f'Expected one matching UFO; found {len(matches)}')
            glyphs, mappings, pairs = validate(f, matches[0])
            print(f'PASS: {f.name}: {glyphs} glyphs, {mappings} Unicode mappings, {pairs} kerning pairs; exact outlines, advances, GDEF, GPOS; equivalent GSUB')
            passed += 1
        except Exception as e:
            print(f'FAIL: {f.name}: {e}')
    print(f'\n{passed}/{len(fonts)} passed. No input files modified.')
    return int(passed != len(fonts))


if __name__ == '__main__':
    raise SystemExit(main())
