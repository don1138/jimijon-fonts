#!/usr/bin/env python3
# ================================================================
# JIMIJON KERNING EXPORT
# Version: 1.1.0 | Modified: 2026-12-15
# ================================================================
#
# PURPOSE
#
# Exports existing kerning pairs and values from an OTF or TTF
# to a CSV file.
#
# REQUIREMENTS
#
# Python 3.10+, fontTools.
# Activate the existing virtual environment before running.
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 kern_export.py SOURCE.otf
#
# Example:
#
#   python3 kern_export.py Distribution/JimijonStubbed-Bold-2.023.otf
#
# Output:
#   JimijonStubbed-Bold-2.023-kern.csv
#
# Default output location: beside the source font.
#
# Options:
#   -o FILENAME.csv
#       Specify an alternative output path.
#   --glyph-names
#       Export glyph names instead of Unicode character pairs.
#   --source kern
#       Export the legacy kern table instead of GPOS kerning.
#
# Quote filenames containing spaces or shell-sensitive characters.
#
# ================================================================
# CSV OUTPUT
# ================================================================
#
# Default format:
#
#   pair,value
#   "AV",-50
#   "Ta",-200
#   "F[s_t]",-50
#
# Glyph-name format (--glyph-names):
#
#   left_glyph,right_glyph,value
#   A,V,-50
#   T,a,-200
#
# Values are expressed in whole font units.
#
#   Negative    Tighten spacing.
#   Positive    Loosen spacing.
#
# Zero-value pairs are omitted.
# Unmapped glyphs are represented by bracketed glyph names.
# Unicode aliases are represented once, using the lowest codepoint.
#
# CSVs containing only two-character Unicode pairs can be used
# directly with kern_build.py. Glyph names are not accepted
# by that builder.
#
# ================================================================
# SCOPE AND LIMITATIONS
# ================================================================
#
# Supports static OTF and TTF fonts containing:
# - Horizontal GPOS kern PairPos formats 1 and 2.
# - Extension PairPos.
# - IgnoreMarks (0x0008) using GDEF glyph classes.
# - Independent mark and mkmk features (not exported).
# - Legacy horizontal kern format 0.
#
# Class kerning is expanded into individual glyph pairs.
# Multiple applicable lookups are summed.
# Within each lookup, the first matching subtable takes precedence.
# GPOS kerning takes precedence over legacy kerning by default.
#
# Unsupported positioning structures are rejected, including:
# - Contextual positioning.
# - Placement and vertical adjustments.
# - Device adjustments.
# - Differing script-specific kern lookup sets.
# - Lookup flags other than IgnoreMarks.
# - Variable fonts.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Never modifies the source font.
# - Never overwrites existing output files.
# - Retains all effective nonzero pairs, including unencoded glyphs.
# - Performs no optical calculations or kerning adjustments.
# - Rejects unsupported structures rather than producing
#   misleading kerning values.
#
# ================================================================

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

from fontTools.ttLib import TTFont


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scalar(value):
    if value is None:
        return 0
    for key, number in vars(value).items():
        if key != 'XAdvance':
            require(number is None or (isinstance(number, int) and number == 0),
                    f'Unsupported positioning field: {key}')
    return int(getattr(value, 'XAdvance', 0))


def pair_value(record):
    require(scalar(getattr(record, 'Value2', None)) == 0,
            'Second-glyph advance adjustment cannot be represented as a single kern value')
    return scalar(getattr(record, 'Value1', None))


def lookup_pairs(lookup, glyphs, glyph_classes=None):
    flags = lookup.LookupFlag
    require(flags in (0, 0x0008),
            f'Unsupported GPOS kern lookup flags: 0x{flags:04X}')
    # IgnoreMarks skips GDEF class 3 glyphs, both as the first and
    # second member. Export effective pairs between eligible glyphs;
    # skipped intervening marks do not appear in the two-glyph CSV.
    if flags & 0x0008:
        require(glyph_classes is not None,
                'IgnoreMarks requires GDEF glyph classes for reliable export')
        glyphs = [g for g in glyphs if glyph_classes.get(g, 0) != 3]
    eligible = set(glyphs)
    require(lookup.LookupType in (2, 9), 'Unsupported non-PairPos kern lookup')
    result = {}
    # Process in reverse so an earlier matching subtable overrides a later one,
    # including zero-valued matches that suppress a later nonzero adjustment.
    for sub in reversed(lookup.SubTable):
        if lookup.LookupType == 9:
            require(sub.ExtensionLookupType == 2, 'Unsupported extension kern lookup')
            sub = sub.ExtSubTable
        require(sub.Format in (1, 2), 'Unsupported PairPos format')
        require(sub.ValueFormat1 & ~4 == 0 and sub.ValueFormat2 == 0,
                'Unsupported PairPos value format (expected first-glyph XAdvance only)')
        if sub.Format == 1:
            require(len(sub.Coverage.glyphs) == len(sub.PairSet), 'Invalid pair coverage')
            for first, pairset in zip(sub.Coverage.glyphs, sub.PairSet):
                if first not in eligible:
                    continue
                for rec in pairset.PairValueRecord:
                    if rec.SecondGlyph not in eligible:
                        continue
                    key = first, rec.SecondGlyph
                    value = pair_value(rec)
                    if value:
                        result[key] = value
                    else:
                        result.pop(key, None)
        else:
            groups = defaultdict(list)
            for glyph in glyphs:
                groups[sub.ClassDef2.classDefs.get(glyph, 0)].append(glyph)
            covered = set(sub.Coverage.glyphs) & eligible
            # A class subtable matches every second glyph for its covered first
            # glyphs, including class 0 and zero-valued cells.
            result = {k: v for k, v in result.items() if k[0] not in covered}
            rows = [[pair_value(rec) for rec in row.Class2Record]
                    for row in sub.Class1Record]
            for first in sub.Coverage.glyphs:
                if first not in eligible:
                    continue
                row = rows[sub.ClassDef1.classDefs.get(first, 0)]
                for cls, seconds in groups.items():
                    require(cls < len(row), 'Invalid GPOS class index')
                    value = row[cls]
                    if value:
                        for second in seconds:
                            result[first, second] = value
    return result


def gpos_indices(font):
    if 'GPOS' not in font:
        return None
    table = font['GPOS'].table
    if table.FeatureList is None:
        return None
    features = table.FeatureList.FeatureRecord
    kern_ids = {i for i, rec in enumerate(features) if rec.FeatureTag == 'kern'}
    if not kern_ids:
        return None
    require(not getattr(table, 'FeatureVariations', None), 'Unsupported GPOS feature variations')
    sets = set()
    for scriptrec in table.ScriptList.ScriptRecord:
        script = scriptrec.Script
        langs = ([script.DefaultLangSys] if script.DefaultLangSys is not None else [])
        langs += [rec.LangSys for rec in script.LangSysRecord]
        for lang in langs:
            ids = set(lang.FeatureIndex)
            if lang.ReqFeatureIndex != 0xFFFF:
                ids.add(lang.ReqFeatureIndex)
            indexes = tuple(sorted({j for i in ids & kern_ids
                                    for j in features[i].Feature.LookupListIndex}))
            if indexes:
                sets.add(indexes)
    require(len(sets) <= 1, 'Different script/language kern lookup sets; cannot export one universal pair list')
    require(sets, 'GPOS kern feature has no active script/language coverage')
    return next(iter(sets))


def read_gpos(font, indexes):
    result = defaultdict(int)
    gdef = font['GDEF'].table if 'GDEF' in font else None
    class_def = getattr(gdef, 'GlyphClassDef', None)
    glyph_classes = class_def.classDefs if class_def is not None else None
    for index in indexes:
        lookup = font['GPOS'].table.LookupList.Lookup[index]
        for pair, value in lookup_pairs(lookup, font.getGlyphOrder(), glyph_classes).items():
            result[pair] += value
    return {k: v for k, v in result.items() if v}


def read_legacy(font):
    result = {}
    for sub in font['kern'].kernTables:
        require(getattr(sub, 'format', None) == 0 and getattr(sub, 'version', None) == 0
                and not getattr(sub, 'apple', False), 'Unsupported legacy kern subtable format')
        coverage = sub.coverage
        if not coverage & 1:
            continue  # Vertical kerning is outside this horizontal export.
        require(coverage & ~9 == 0, 'Unsupported legacy kern coverage flags')
        for pair, value in sub.kernTable.items():
            result[pair] = value if coverage & 8 else result.get(pair, 0) + value
    return {k: v for k, v in result.items() if v}


def export(source, output, mode, glyph_names):
    require(source.resolve() != output.resolve(), 'Output conflicts with input font')
    require(not output.exists(), f'Output already exists: {output}')
    with TTFont(source) as font:
        require('fvar' not in font, 'Variable fonts are unsupported; export a static instance first')
        indexes = gpos_indices(font) if mode != 'kern' else None
        if indexes is not None:
            pairs = read_gpos(font, indexes)
            kind = 'GPOS kern'
            if 'kern' in font:
                print('Note: legacy kern table also present; not combined with GPOS. Use --source kern to inspect it.')
        elif mode == 'gpos':
            raise ValueError('No active GPOS kern feature')
        elif 'kern' in font:
            pairs = read_legacy(font)
            kind = 'legacy kern'
        elif mode == 'kern':
            raise ValueError('No legacy kern table')
        else:
            pairs = {}
            kind = 'no horizontal kerning table'
        cmap = font.getBestCmap() or {}
        reverse = {}
        for code, glyph in sorted(cmap.items()):
            reverse.setdefault(glyph, chr(code))
        def display(glyph):
            return reverse.get(glyph, '[' + glyph + ']')
        unmapped = sum(a not in reverse or b not in reverse for a, b in pairs)
        if glyph_names:
            header = ['left_glyph', 'right_glyph', 'value']
            rows = [(a, b, v) for (a, b), v in sorted(pairs.items())]
        else:
            header = ['pair', 'value']
            rows = sorted((display(a) + display(b), v) for (a, b), v in pairs.items())
        require(len(rows) == len(pairs), 'Internal pair count mismatch')
        if not glyph_names:
            require(len({row[0] for row in rows}) == len(rows), 'Ambiguous pair labels; use --glyph-names')
    # Exclusive creation prevents accidental overwriting even if another
    # process creates the destination after the initial check.
    with output.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, quoting=csv.QUOTE_NONNUMERIC, lineterminator='\n')
        # Exact header required by kern_build.py.
        stream.write(','.join(header) + '\n')
        writer.writerows(rows)
    print(f'Exported {len(rows)} nonzero pairs from {kind}.')
    if unmapped and not glyph_names:
        print(f'Note: {unmapped} pairs contain unencoded glyphs shown in brackets; those rows cannot be imported by the Unicode-only build script.')
    print(f'Output: {output}')


def main():
    parser = argparse.ArgumentParser(description='Export static horizontal font kerning to UTF-8 CSV.')
    parser.add_argument('font', type=Path, help='Source OTF or TTF')
    parser.add_argument('-o', '--output', type=Path, help='CSV output path (default: beside source font)')
    parser.add_argument('--glyph-names', action='store_true', help='Use left_glyph,right_glyph,value columns')
    parser.add_argument('--source', choices=('auto', 'gpos', 'kern'), default='auto', help='Kerning table to export (default: GPOS preferred)')
    args = parser.parse_args()
    output = args.output or args.font.with_name(args.font.stem + '-kern.csv')
    try:
        export(args.font, output, args.source, args.glyph_names)
    except Exception as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
