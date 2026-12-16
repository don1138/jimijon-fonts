#!/usr/bin/env python3
# ================================================================
# JIMIJON KERNING INHERITANCE
# Version: 1.2.0 | Modified: 2026-12-11
# ================================================================
#
# PURPOSE
#
# Establish a complete kerning baseline for a newly expanded font.
# Copy actual existing pair values, not master-character classes.
# Extend only to new characters using the approved directional rules.
# No measurements, collision repairs, optical adjustments or font edits.
#
# REQUIREMENTS
#
# Python 3.10+, fontTools. Keep kern_build.py and font_optimize.py
# beside this script, with kerning_map.py. The map CSV lives in ../sources/.
# Activate the existing virtual environment.
#
# ================================================================
# COMMAND
# ================================================================
#
# python3 kern_inherit.py SOURCE.otf --baseline OLD.otf
#
# Example:
# python3 kern_inherit.py Distribution/Jimijon-Bold-2.091.otf \
#   --baseline Distribution/Jimijon-Bold-2.089.otf
#
# SOURCE is the expanded font before kerning. OLD is the approved
# font before glyph import. Their existing kerning must match exactly.
#
# Output: SOURCE-kern-baseline.csv, beside SOURCE by default.
# Option: -o FILENAME.csv to select another output location.
#
# ================================================================
# WORKFLOW AND RULES
# ================================================================
#
# 1. Copy every existing nonzero glyph pair unchanged.
# 2. Substitute the approved base for each inheriting facing side.
#    Example: Tă uses Ta; Āč uses AC; *ď inherits *d, not d*.
#    When either new facing side requires independent testing, leave
#    the pair at zero. Existing redrawn Ø/ø/$/^/§ keep their old values;
#    a new neighbor can inherit its own side from an existing pair.
# 3. Read all directional assignments and zero defaults from the shared CSV.
#    Resolve newly added sides to their nearest existing mapped ancestor.
#    Do not automatically inherit curly quotation pairs; approve explicitly.
#    Layout-only glyphs are excluded from ordinary kerning.
# 4. Represent each glyph pair once; Ð shares Đ, not D.
# 5. Export pair,value CSV; absent pairs mean zero. No explicit zero
#    entries are needed because existing kerning is not removed.
#
# The resulting CSV is a baseline, NOT optical approval. Use it for
# subsequent audit, including independent and overhang tests. Merge
# approved corrections before applying the result with kern_build.py.
#
# Reject unknown new characters, remappings, changed existing pair
# values, unencodable pair endpoints and unsupported GPOS structures.
# Never overwrite outputs or modify either font.
# ================================================================

import argparse
import csv
import io
import sys
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont
from kern_build import read_pairs, read_updates, require

from kerning_map import load_map


def zero_default(a, b):
    return load_map().zero_default(a, b)


def representatives(cmap):
    result = {}
    for cp, name in sorted(cmap.items()):
        result.setdefault(name, chr(cp))
    if ord('Đ') in cmap and cmap.get(ord('Ð')) == cmap[ord('Đ')]:
        result[cmap[ord('Đ')]] = 'Đ'
    return result


def make_baseline(font, old):
    for f in (font, old):
        require(f.sfntVersion == 'OTTO' and 'CFF ' in f and 'CFF2' not in f
                and 'fvar' not in f and f['head'].unitsPerEm == 1000,
                'Expected static 1000-UPM CFF OTFs')
    require(font['name'].getDebugName(6) == old['name'].getDebugName(6),
            'Source and baseline must have the same PostScript name')
    rules = load_map()
    cmap, oldmap = rules.validate_font(font), rules.validate_font(old)
    require(cmap is not None and oldmap is not None, 'Missing Unicode cmap')
    require(all(cmap.get(cp) == g for cp, g in oldmap.items()), 'Old Unicode mappings changed')
    order = old.getGlyphOrder()
    require(font.getGlyphOrder()[:len(order)] == order, 'Old glyph order changed')
    oldnames = set(order)
    original = read_pairs(old)
    require(read_pairs(font) == original, 'Existing GPOS pairs differ; use the pre-kerning expanded font')
    reps = representatives(oldmap)
    newnames = {}
    aliases = []
    excluded = set()
    for cp in sorted(cmap.keys()-oldmap.keys()):
        ch, name = chr(cp), cmap[cp]
        if name in oldnames:
            require(ch == 'Ð' and oldmap.get(ord('Đ')) == name,
                    f'Unexpected new alias: {ch}')
            aliases.append(ch)
            continue
        if rules.excluded(ch):
            require(font['hmtx'][name][0] == 0, f'Combining mark must have zero advance: U+{cp:04X}')
            require(name not in excluded and name not in newnames, f'Unexpected shared new glyph: {ch}')
            excluded.add(name)
            continue
        require(name not in newnames and name not in excluded, f'Unexpected shared new glyph: {ch}')
        for side in ('left', 'right'):
            if rules.parent(ch, side) is not None:
                require(any(ord(base) in oldmap for base in rules.ancestors(ch, side)),
                        f'Missing existing {side} inheritance base for {ch}')
        newnames[name] = ch
    new_internal = set(font.getGlyphOrder()) - oldnames - set(newnames) - excluded
    require(all(rules.excluded(g) for g in new_internal) and not new_internal.intersection(cmap.values()),
            f'Unexpected new internal glyphs: {sorted(new_internal)}')
    if 'caroncomb.alt' in new_internal:
        require(font['hmtx']['caroncomb.alt'][0] == 0, 'Alternate caron must have zero advance')
    require(newnames or aliases or excluded or new_internal, 'No new characters detected')
    reps.update(newnames)
    result = {k:v for k,v in original.items() if v}
    require(all(g in reps for k in result for g in k), 'Existing pair has an unmapped glyph; cannot export for kern_build.py')
    # Index descendants by actual base glyph, independently for each side.
    first, second = {}, {}
    for name, ch in newnames.items():
        for side, index in (('right', first), ('left', second)):
            base = next((b for b in rules.ancestors(ch, side) if ord(b) in oldmap), None)
            if base is not None:
                index.setdefault(oldmap[ord(base)], []).append(name)
    blocked = 0
    for (a,b), value in original.items():
        if not value:
            continue
        for x in [a, *first.get(a, [])]:
            for y in [b, *second.get(b, [])]:
                if (x,y) == (a,b):
                    continue
                if zero_default(reps[x], reps[y]):
                    blocked += 1
                    continue
                require((x,y) not in result or result[x,y] == value, f'Conflicting inheritance: {reps[x]}{reps[y]}')
                result[x,y] = value
    require({k:v for k,v in result.items() if all(g in oldnames for g in k)} ==
            {k:v for k,v in original.items() if v}, 'Old pair preservation failed')
    return result, reps, len(newnames), aliases, blocked, len(excluded), len(new_internal)


def run(source, baseline, output):
    require(source.resolve() != baseline.resolve(), 'Select two different fonts')
    require(output.suffix.lower() == '.csv', 'Output must be a CSV')
    require(not output.exists() and not output.is_symlink(), f'Output already exists: {output}')
    with TTFont(source) as font, TTFont(baseline) as old:
        result, reps, count, aliases, blocked, marks, internal = make_baseline(font, old)
        old_count = sum(bool(v) for v in read_pairs(old).values())
        require(result, 'No nonzero pairs to export')
        buf = io.StringIO(newline='')
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(['pair','value'])
        writer.writerows(sorted((reps[a]+reps[b], v) for (a,b),v in result.items()))
        # Round-trip through the actual production CSV reader before delivery.
        with tempfile.TemporaryDirectory() as td:
            check = Path(td)/'baseline.csv'
            check.write_text(buf.getvalue(), encoding='utf-8')
            require(read_updates(check,font) == result, 'Production CSV validation failed')
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8',newline='') as stream:
        stream.write(buf.getvalue())
    print(f'PASS: {old_count} existing nonzero pairs preserved; {len(result)-old_count} inherited pairs added.')
    print(f'{count} new spacing glyphs; {len(aliases)} aliases; {blocked} zero-default inheritance candidates omitted.')
    print(f'Excluded from ordinary kerning: {marks} combining marks; {internal} internal glyphs.')
    print(f'{len(result)} baseline pairs; validated with kern_build.py CSV reader.')
    print('No geometry measured. No font modified.')
    print(output)


def main():
    parser = argparse.ArgumentParser(description='Export a Jimijon kerning baseline using approved directional inheritance.')
    parser.add_argument('source',type=Path,help='Expanded font before kerning')
    parser.add_argument('--baseline',required=True,type=Path,help='Approved font before glyph import')
    parser.add_argument('-o','--output',type=Path,help='Output CSV path')
    args = parser.parse_args()
    output = args.output or args.source.with_name(args.source.stem+'-kern-baseline.csv')
    try:
        run(args.source,args.baseline,output)
    except (ValueError,OSError,AssertionError,csv.Error) as exc:
        parser.exit(1,f'ERROR: {exc}\n')


if __name__ == '__main__':
    main()
