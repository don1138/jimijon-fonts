#!/usr/bin/env python3
# ================================================================
# JIMIJON METADATA STANDARDIZATION
# Version: 1.0.0 | Modified: 2026-12-07
# ================================================================
# Requirements: Python 3.10+, fontTools, freetype-py.
# Keep beside font_optimize.py and kern_build.py in Font Engineering.
# Usage:
#   python3 font_metadata.py Distribution/FONT.otf --dry-run
#   python3 font_metadata.py Distribution/FONT.otf
# Accepts multiple explicitly selected OTFs. Dry run validates in memory.
# Writes one versioned OTF per changed source to Distribution/.
# No source overwrites, no reoptimization, no intermediate masters.
# All sources are validated before any output is written.
# ================================================================
import argparse
import copy
import io
import math
import re
import sys
from pathlib import Path

import font_optimize as opt
from kern_build import read_pairs
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.maxContextCalc import maxCtxFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables import otTables

require = opt.require
# Existing majority defaults, consistent with CFF underline center -125.
UNDERLINE_TOP, UNDERLINE_SIZE = -100, 50
STRIKE_POSITION, STRIKE_SIZE = 300, 50
LOWEST_PPEM = 7
MUTABLE = {'head', 'name', 'CFF ', 'OS/2', 'post', 'GSUB', 'GPOS'}


def next_version(old):
    major, revision = map(int, old.split('.'))
    require(revision < 999, 'Revision limit reached; select next version manually')
    return f'{major}.{revision + 1:03d}'


def normalize_scripts(font, tag, changes):
    table = font[tag].table
    require(table.Version == 0x10000 and not getattr(table, 'FeatureVariations', None),
            f'{tag}: unsupported layout version')
    scripts = table.ScriptList
    records = {r.ScriptTag: r for r in scripts.ScriptRecord}
    require(len(records) == len(scripts.ScriptRecord) and set(records) in ({'DFLT'}, {'DFLT', 'latn'}),
            f'{tag}: unsupported script coverage')
    base = records['DFLT'].Script
    require(base.DefaultLangSys is not None and not base.LangSysRecord,
            f'{tag}: unsupported language coverage')
    default = base.DefaultLangSys
    require(default.ReqFeatureIndex == 0xffff and
            set(default.FeatureIndex) == set(range(len(table.FeatureList.FeatureRecord))),
            f'{tag}: unexpected default features')
    if 'latn' in records:
        latin = records['latn'].Script
        require(not latin.LangSysRecord and latin.DefaultLangSys is not None and
                latin.DefaultLangSys.ReqFeatureIndex == default.ReqFeatureIndex and
                latin.DefaultLangSys.FeatureIndex == default.FeatureIndex,
                f'{tag}: Latin features differ from DFLT')
        return
    record = otTables.ScriptRecord()
    record.ScriptTag = 'latn'
    record.Script = copy.deepcopy(base)
    scripts.ScriptRecord.append(record)
    scripts.ScriptCount = len(scripts.ScriptRecord)
    changes.append((f'{tag}.scripts', 'DFLT', 'DFLT, latn'))


def set_value(obj, field, value, tag, changes):
    old = getattr(obj, field)
    if old != value:
        setattr(obj, field, value)
        changes.append((f'{tag}.{field}', old, value))


def metadata(font):
    changes = []
    os2, head, post = font['OS/2'], font['head'], font['post']
    top = opt.top(font)
    require(os2.version == 4 and head.unitsPerEm == 1000 and post.formatType == 3,
            'Expected Jimijon 1000-UPM CFF with OS/2 v4 and post v3')
    require(post.italicAngle in (0, -10) and top.ItalicAngle == post.italicAngle,
            'Unexpected italic angle')
    require(top.UnderlinePosition == UNDERLINE_TOP - UNDERLINE_SIZE / 2 and
            top.UnderlineThickness == UNDERLINE_SIZE,
            'Unexpected CFF underline geometry; manual review required')
    # Calculate coverage and average width on a copy; report each changed field.
    computed = copy.copy(os2)
    computed.recalcUnicodeRanges(font)
    # fontTools uses bit 0 (Latin 1) as a compatibility fallback if no
    # codepage meets its coverage heuristic. This is not a full CP1252 claim.
    computed.recalcCodePageRanges(font)
    computed.updateFirstAndLastCharIndex(font)
    computed.recalcAvgCharWidth(font)
    computed.usMaxContext = maxCtxFont(font)
    fields = ('ulUnicodeRange1', 'ulUnicodeRange2', 'ulUnicodeRange3', 'ulUnicodeRange4',
              'ulCodePageRange1', 'ulCodePageRange2', 'usFirstCharIndex',
              'usLastCharIndex', 'xAvgCharWidth', 'usMaxContext')
    for field in fields:
        set_value(os2, field, getattr(computed, field), 'OS/2', changes)
    shear = math.tan(math.radians(-post.italicAngle))
    for field, value in {
        'ySuperscriptXSize': 500, 'ySuperscriptYSize': 500,
        'ySuperscriptXOffset': otRound(450 * shear), 'ySuperscriptYOffset': 450,
        'ySubscriptXSize': 500, 'ySubscriptYSize': 500,
        'ySubscriptXOffset': otRound(-50 * shear), 'ySubscriptYOffset': 50,
        'yStrikeoutPosition': STRIKE_POSITION, 'yStrikeoutSize': STRIKE_SIZE,
    }.items():
        set_value(os2, field, value, 'OS/2', changes)
    set_value(post, 'underlinePosition', UNDERLINE_TOP, 'post', changes)
    set_value(post, 'underlineThickness', UNDERLINE_SIZE, 'post', changes)
    set_value(head, 'lowestRecPPEM', LOWEST_PPEM, 'head', changes)
    for tag in ('GSUB', 'GPOS'):
        normalize_scripts(font, tag, changes)
    return changes


def preserve_raw(font, original, tags):
    for tag in tags:
        raw = DefaultTable(tag)
        raw.data = original.reader[tag]
        font[tag] = raw


def cff_encoding(font):
    cff = font['CFF '].cff
    top = opt.top(font)
    return (tuple(cff.fontNames), tuple(top.charset), top.Encoding,
            tuple((g, top.CharStrings[g].bytecode) for g in font.getGlyphOrder()),
            tuple(s.bytecode for s in cff.GlobalSubrs),
            tuple(s.bytecode for s in getattr(top.Private, 'Subrs', [])))


def layout_without_scripts(font, tag):
    # Compile identical layout after replacing script coverage with a common
    # DFLT-only representation. This tests all feature/lookup data and flags.
    table = font[tag].table
    old = table.ScriptList
    try:
        scripts = copy.deepcopy(old)
        scripts.ScriptRecord = [r for r in scripts.ScriptRecord if r.ScriptTag == 'DFLT']
        scripts.ScriptCount = len(scripts.ScriptRecord)
        table.ScriptList = scripts
        return font[tag].compile(font)
    finally:
        table.ScriptList = old


def prepare(source):
    before = source.read_bytes()
    with opt.load(before) as original, opt.load(before) as font:
        old = opt.source_version(font, source)
        opt.check_optimizable(font)
        require(font['name'].getDebugName(1) in ('Jimijon', 'Jimijon Rounded', 'Jimijon Sanded', 'Jimijon Stubbed'),
                'Not a supported Jimijon font')
        require({'GSUB', 'GPOS', 'post', 'OS/2'} <= set(font.reader.keys()), 'Missing required tables')
        require(read_pairs(font) == read_pairs(original), 'Source kerning failed to decode')
        changes = metadata(font)
        if not changes:
            print(f'UNCHANGED: {source.name} (no revision needed)')
            return None
        new = next_version(old)
        output = opt.output_path(source.stem[:-len(old)] + new + '.otf', True)
        opt.check_destination(output, source)
        font['head'].fontRevision = float(new)
        opt.top(font).version = new
        for record in font['name'].names:
            if record.nameID in (3, 5):
                record.string = opt.revise_name(record.toUnicode(), old, new).encode(record.getEncoding())
        expected = {tag: font[tag].compile(font) for tag in ('OS/2', 'post', 'GSUB', 'GPOS', 'head')}
        # Only tables explicitly changed need reserialization, aside from version fields.
        changed_tags = {'head', 'name', 'CFF '} | {field.split('.')[0] for field, _, _ in changes}
        preserve_raw(font, original, set(original.reader.keys()) - changed_tags)
        buf = io.BytesIO()
        font.save(buf)
        after = buf.getvalue()
        with opt.load(after) as result:
            require(set(result.reader.keys()) == set(original.reader.keys()), 'Table inventory changed')
            require(result.getGlyphOrder() == original.getGlyphOrder(), 'Glyph order changed')
            require(result.getBestCmap() == original.getBestCmap(), 'Unicode mapping changed')
            require(result['hmtx'].metrics == original['hmtx'].metrics, 'Horizontal metrics changed')
            require(opt.source_version(result, output) == new, 'Version mismatch')
            require(opt.name_records(result) == opt.name_records(original, old, new), 'Unexpected name changes')
            for tag in set(original.reader.keys()) - changed_tags:
                require(original.reader[tag] == result.reader[tag], f'Unrelated table changed: {tag}')
            for tag in changed_tags & expected.keys():
                actual, wanted = result.reader[tag], expected[tag]
                if tag == 'head':
                    actual, wanted = actual[:8] + actual[12:], wanted[:8] + wanted[12:]
                require(actual == wanted, f'Unexpected serialized metadata: {tag}')
            require(cff_encoding(original) == cff_encoding(result), 'CFF encoding or subroutines changed')
            a, b = opt.top(original), opt.top(result)
            for field in (set(a.rawDict) | set(b.rawDict)) - {'version', 'charset', 'Encoding', 'CharStrings', 'Private'}:
                require(a.rawDict.get(field) == b.rawDict.get(field), f'CFF property changed: {field}')
            require(a.Private.rawDict == b.Private.rawDict, 'CFF private dictionary changed')
            for g in original.getGlyphOrder():
                require(opt.outline(original, g) == opt.outline(result, g), f'Outline or CFF width changed: {g}')
            for tag in ('GSUB', 'GPOS'):
                require(layout_without_scripts(original, tag) == layout_without_scripts(result, tag),
                        f'{tag} feature or lookup data changed')
                require([r.ScriptTag for r in result[tag].table.ScriptList.ScriptRecord] == ['DFLT', 'latn'],
                        f'{tag} script coverage mismatch')
            require(read_pairs(result) == read_pairs(original), 'Kerning values changed')
            require(not metadata(result), 'Metadata standardization not idempotent')
            count = len(result.getGlyphOrder())
        # Compare actual glyph rendering; no optimizer or outline rewrite.
        comparisons = opt.raster_check(before, after, count)
        require(source.read_bytes() == before, 'Source changed during validation')
        print(f'\n{source.name} -> {output.name}')
        for field, previous, value in changes:
            print(f'  {field}: {previous} -> {value}')
        print(f'PASS: {count} exact outlines/widths; encoded CFF/subroutines, cmap, advances,')
        print(f'      substitution rules and {len(read_pairs(original))} kerning pairs preserved.')
        print(f'PASS: version, changed metadata, unrelated tables and {comparisons} identical raster comparisons.')
        return source, before, output, after


def main():
    parser = argparse.ArgumentParser(description='Standardize Jimijon metadata and layout script coverage.')
    parser.add_argument('sources', nargs='+', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Validate in memory without writing files')
    args = parser.parse_args()
    try:
        opt.check_dependencies()
        require(len({s.resolve() for s in args.sources}) == len(args.sources), 'Duplicate input font')
        batch = [r for s in args.sources if (r := prepare(s)) is not None]
        require(len({r[2].resolve() for r in batch}) == len(batch), 'Duplicate output path')
        for source, before, output, _ in batch:
            require(source.read_bytes() == before, 'Source changed during batch')
            opt.check_destination(output, *args.sources)
        if args.dry_run:
            print(f'\nDRY RUN PASS: {len(batch)} changed font(s); no files written.')
        else:
            written = []
            try:
                for _, _, output, after in batch:
                    written.append(opt.write_output(output, after))
            except BaseException:
                for path in written:
                    path.unlink()
                raise
            print(f'\nPASS: {len(written)} revised font(s) written.')
        print('Not tested: application compatibility or optical/collision review.')
        return 0
    except Exception as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
