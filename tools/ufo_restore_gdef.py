#!/usr/bin/env python3
"""Restore GDEF classes and ligature carets lost during OTF-to-UFO extraction.

Usage: python3 ufo_restore_gdef.py SOURCE.otf [EXTRACTED.ufo]
Default UFO path: SOURCE.otf.ufo, as created by extractufo.
Requires fontTools. Validates the reconstructed GDEF before writing features.fea.
Does not modify the source OTF or other UFO files.
"""
import argparse
import copy
import re
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader


def restore(source, ufo):
    with TTFont(source) as font:
        if 'GDEF' not in font:
            raise ValueError('Source has no GDEF table')
        table = font['GDEF'].table
        if table.Version != 0x10000 or table.AttachList or table.MarkAttachClassDef:
            raise ValueError('Unsupported GDEF structure; refusing to discard data')
        with UFOReader(ufo) as reader:
            if set(reader.getGlyphSet().keys()) != set(font.getGlyphOrder()):
                raise ValueError('Source and UFO glyph inventories differ')
            if reader.readLib().get('public.glyphOrder') != font.getGlyphOrder():
                raise ValueError('Source and UFO glyph orders differ')
            original = reader.readFeatures()
        classes = table.GlyphClassDef.classDefs
        if not set(classes.values()) <= {1, 2, 3, 4}:
            raise ValueError('Unsupported glyph class')
        groups = ['[' + ' '.join(g for g in font.getGlyphOrder() if classes.get(g) == i) + ']' for i in (1, 2, 3, 4)]
        lines = ['table GDEF {', '    GlyphClassDef ' + ', '.join(groups) + ';']
        carets = table.LigCaretList
        ncarets = 0
        if carets:
            for glyph, lig in zip(carets.Coverage.glyphs, carets.LigGlyph, strict=True):
                if any(v.Format != 1 for v in lig.CaretValue):
                    raise ValueError(f'Unsupported caret format for {glyph}')
                values = ' '.join(str(v.Coordinate) for v in lig.CaretValue)
                lines.append(f'    LigatureCaretByPos {glyph} {values};')
                ncarets += len(lig.CaretValue)
        lines.append('} GDEF;')
        pattern = r'table\s+GDEF\s*\{[^{}]*\}\s*GDEF\s*;'
        matches = list(re.finditer(pattern, original))
        if len(matches) != 1:
            raise ValueError('Expected exactly one existing GDEF feature block')
        match = matches[0]
        revised = original[:match.start()] + '\n'.join(lines) + original[match.end():]
        check = copy.deepcopy(font)
        addOpenTypeFeaturesFromString(check, revised)
        if check['GDEF'].compile(check) != font['GDEF'].compile(font):
            raise ValueError('Recompiled GDEF differs from source; no files changed')
        if 'GPOS' in font and ('GPOS' not in check or check['GPOS'].compile(check) != font['GPOS'].compile(font)):
            raise ValueError('Recompiled GPOS differs from source; no files changed')
        path = ufo / 'features.fea'
        if revised != original:
            temp = path.with_name('features.fea.gdef-tmp')
            with temp.open('x', encoding='utf-8') as stream:
                stream.write(revised)
            temp.replace(path)
        print(f'PASS: {ufo.name}: {len(classes)} GDEF classifications; {ncarets} caret positions; exact GDEF and GPOS match')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('ufo', type=Path, nargs='?')
    args = parser.parse_args()
    restore(args.source, args.ufo or Path(str(args.source) + '.ufo'))
