#!/usr/bin/env python3
# ================================================================
# JIMIJON KERNING BUILD
# Version: 3.2.0 | Modified: 2026-12-15
# ================================================================
#
# PURPOSE
#
# Applies approved kern pairs to an existing OTF and generates
# a new, versioned OTF.
#
# REQUIREMENTS
#
# Python 3.10+, fontTools, freetype-py.
# Keep font_optimize.py beside this script in Font Engineering.
# Activate the existing virtual environment before running.
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 kern_build.py SOURCE.otf PAIRS.csv NEW_VERSION
#
# Example:
#
#   python3 kern_build.py Distribution/JimijonStubbed-Bold-2.023.otf JimijonStubbed-Bold-2.023-kern-expanded.csv 2.024 --optimize
#
# Quote filenames containing spaces or shell-sensitive characters.
#
# Option:
#   --optimize    Save an optimized OTF to Distribution/.
#
# Output:
#   Default       Masters/         Unoptimized OTF.
#   --optimize    Distribution/    Optimized OTF.
#
# Output directories are relative to the script's location.
# Both optimized and unoptimized source fonts are accepted.
# Only one OTF is generated per build.
#
# ================================================================
# PAIR FILE
# ================================================================
#
# Accepts CSV or TXT files containing UTF-8 CSV data.
# Any filename is acceptable. Required header: pair,value
#
# Example:
#
#   pair,value
#   "F.",-200
#   "VF",-30
#   "TF",0
#
# Each pair must contain exactly two Unicode characters.
# Glyph names are not accepted.
# Values must be expressed in whole font units.
#
#   Negative    Tighten spacing.
#   Positive    Loosen spacing.
#   0           Delete existing kern pair.
#
# New pairs are added.
# Existing pairs listed in the file are updated.
# Existing pairs absent from the file remain unchanged.
#
# Duplicate pairs, even with identical values, cause an error.
# Characters not mapped in the source font cause an error.
#
# ================================================================
# VERSIONING
# ================================================================
#
# Format: major.three-digit-revision (e.g. 2.018).
# The new version must be greater than the source version.
# The source filename must end in its current version.
# No script edits are required for subsequent builds.
#
# ================================================================
# WORKFLOW
# ================================================================
#
# 1. Prepare a CSV containing approved kern pairs.
# 2. Identify the current source OTF and next version number.
# 3. Run kern_build.py, with --optimize if desired.
# 4. Confirm that all structural validation checks pass.
# 5. Install and review the new font.
#
# ================================================================
# SCOPE AND LIMITATIONS
# ================================================================
#
# Supports static Jimijon CFF OTFs with explicit horizontal
# GPOS kern pairs, including IgnoreMarks, or no GPOS.
# Preserves existing mark/mkmk features, lookup ordering and language coverage.
#
# Unsupported layout structures, including class kerning,
# contextual positioning and legacy kern tables, are rejected.
#
# Does not calculate kerning, derive inherited pairs,
# or perform optical spacing and collision reviews.
# Supply all approved values, including inherited pairs.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Never modifies the source font.
# - Never overwrites existing output files.
# - Preserves existing kerning unless explicitly revised or removed.
# - Performs CFF expansion and optimization in memory.
# - Generates no duplicate master or temporary OTF.
# - Saves output only after structural validation passes.
#
# ================================================================

import font_optimize as optimizer
import argparse
import csv
import io
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.recordingPen import RecordingPen
from fontTools.otlLib.builder import buildPairPosGlyphsSubtable, buildValue

VERSION_RE = re.compile(r"[0-9]+\.[0-9]{3}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version_key(version):
    require(isinstance(version, str) and VERSION_RE.fullmatch(version),
            f"Invalid version {version!r}; use e.g. 2.012")
    return tuple(map(int, version.split(".")))


def read_updates(path, font):
    cmap = font.getBestCmap()
    require(cmap is not None, "Source has no Unicode character map")
    updates, seen = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, None)
        require(header == ["pair", "value"], "Pair file must start with pair,value")
        for row in reader:
            line = reader.line_num
            if not row or all(not field.strip() for field in row):
                continue
            require(len(row) == 2, f"Line {line}: expected two CSV fields")
            pair, raw = row
            require(len(pair) == 2, f"Line {line}: expected two Unicode characters: {pair!r}")
            require(re.fullmatch(r"[+-]?[0-9]+", raw.strip()),
                    f"Line {line}: value must be a whole integer: {raw!r}")
            value = int(raw)
            require(-32768 <= value <= 32767, f"Line {line}: value exceeds signed 16-bit range")
            require(all(ord(c) in cmap for c in pair), f"Line {line}: unmapped character in {pair!r}")
            key = tuple(cmap[ord(c)] for c in pair)
            require(key not in seen,
                    f"Line {line}: duplicate glyph pair {pair!r} (first defined on line {seen.get(key)}); remove duplicates")
            seen[key] = line
            updates[key] = value
    require(updates, "Pair file contains no updates")
    return updates


def kern_layout(font):
    """Return kern lookup indices and per-lookup pairs, without changing GPOS.

    Supports the established Jimijon explicit, disjoint XAdvance lookups.
    All language systems must use the same kern lookup sequence. Reject
    shared or contextual lookups rather than accidentally changing semantics.
    """
    require("kern" not in font, "Legacy kern table is unsupported")
    if "GPOS" not in font:
        return [], {}
    table = font["GPOS"].table
    require(table.Version == 0x10000 and not getattr(table, "FeatureVariations", None),
            "Unsupported GPOS version or feature variations")
    require(table.FeatureList is not None and table.LookupList is not None
            and table.ScriptList is not None, "Incomplete GPOS structure")
    features = table.FeatureList.FeatureRecord
    kern_ids = {i for i, r in enumerate(features) if r.FeatureTag == "kern"}
    require(kern_ids, "Existing GPOS has no kern feature; unsupported build source")
    sequences = set()
    for i in kern_ids:
        feature = features[i].Feature
        require(feature.FeatureParams is None, "Unexpected kern feature parameters")
        indexes = tuple(feature.LookupListIndex)
        require(indexes and indexes == tuple(sorted(set(indexes))), "Unexpected kern lookup sequence")
        sequences.add(indexes)
    require(len(sequences) == 1, "Different kern lookup sequences")
    indexes = list(next(iter(sequences)))
    require(all(0 <= i < len(table.LookupList.Lookup) for i in indexes), "Invalid kern lookup reference")
    for r in features:
        if r.FeatureTag != "kern":
            require(not set(indexes).intersection(r.Feature.LookupListIndex), "Shared kern lookup")
    # Contextual GPOS could reference a kern lookup indirectly. Reject it
    # (including extension forms) instead of editing its behavior implicitly.
    for lookup in table.LookupList.Lookup:
        types = [s.ExtensionLookupType for s in lookup.SubTable] if lookup.LookupType == 9 else [lookup.LookupType]
        require(not any(t in (7, 8) for t in types), "Contextual GPOS unsupported")
    for rec in table.ScriptList.ScriptRecord:
        script = rec.Script
        langs = ([script.DefaultLangSys] if script.DefaultLangSys is not None else []) + [r.LangSys for r in script.LangSysRecord]
        for lang in langs:
            ids = set(lang.FeatureIndex)
            if lang.ReqFeatureIndex != 0xFFFF:
                ids.add(lang.ReqFeatureIndex)
            require(ids & kern_ids, "Language system without kern coverage")
    result, seen, flags = {}, set(), set()
    for i in indexes:
        lookup = table.LookupList.Lookup[i]
        require(lookup.LookupType == 2 and lookup.LookupFlag in (0, 8), "Unsupported kern lookup type or flags")
        flags.add(lookup.LookupFlag)
        pairs = {}
        for sub in lookup.SubTable:
            require(sub.Format == 1 and sub.ValueFormat1 == 4 and sub.ValueFormat2 == 0,
                    "Expected explicit horizontal pair positioning (not class kerning)")
            require(len(sub.Coverage.glyphs) == len(sub.PairSet), "Invalid GPOS coverage")
            for first, pairset in zip(sub.Coverage.glyphs, sub.PairSet):
                for rec in pairset.PairValueRecord:
                    key = first, rec.SecondGlyph
                    require(key not in seen, f"Duplicate source GPOS pair: {key}")
                    seen.add(key)
                    pairs[key] = rec.Value1.XAdvance
        result[i] = pairs
    require(len(flags) == 1, "Mixed kern lookup flags; placement of new pairs ambiguous")
    return indexes, result


def read_pairs(font):
    _, groups = kern_layout(font)
    return {key: value for group in groups.values() for key, value in group.items() if value}


def planned_groups(font, pairs):
    indexes, groups = kern_layout(font)
    assigned = {key: i for i, group in groups.items() for key in group}
    expected = {i: {} for i in indexes}
    for key, value in pairs.items():
        expected[assigned.get(key, indexes[0])][key] = value
    return expected


def replace_pairs(font, pairs):
    if "GPOS" not in font:
        if not pairs:
            return
        def glyph_name(name):
            require(re.fullmatch(r"[A-Za-z0-9_.]+", name), f"Unsupported glyph name: {name!r}")
            return "\\" + name
        rules = "\n".join(f"    pos {glyph_name(a)} {glyph_name(b)} {v};" for (a,b),v in sorted(pairs.items()))
        languages = "".join(f"languagesystem {tag} dflt;\n" for tag in script_tags(font))
        addOpenTypeFeaturesFromString(font, languages + "feature kern {\n" + rules + "\n} kern;\n", tables=["GPOS"])
        return
    groups = planned_groups(font, pairs)
    table = font["GPOS"].table
    for i, group in groups.items():
        lookup = table.LookupList.Lookup[i]
        # Keep the index and flags even if the lookup becomes empty. An
        # empty format-1 coverage is a valid no-op, avoiding reindexing.
        values = {k: (buildValue({"XAdvance": v}), None) for k,v in group.items()}
        lookup.SubTable = [buildPairPosGlyphsSubtable(values, font.getReverseGlyphMap(), 4, 0)]
        lookup.SubTableCount = 1


def verify_layout(original, result, pairs):
    require(read_pairs(result) == pairs, "GPOS does not exactly match merged pairs")
    if "GPOS" not in original:
        return
    a, b = original["GPOS"].table, result["GPOS"].table
    indexes, _ = kern_layout(original)
    require(a.Version == b.Version and a.ScriptList == b.ScriptList and a.FeatureList == b.FeatureList,
            "GPOS script/language/feature structure changed")
    require(len(a.LookupList.Lookup) == len(b.LookupList.Lookup), "GPOS lookup count changed")
    for i, (x,y) in enumerate(zip(a.LookupList.Lookup,b.LookupList.Lookup)):
        if i not in indexes:
            require(x == y, f"Non-kern GPOS lookup changed: {i}")
        else:
            require(x.LookupType == y.LookupType and x.LookupFlag == y.LookupFlag,
                    f"Kern lookup type or flags changed: {i}")
    _, actual = kern_layout(result)
    require(actual == planned_groups(original, pairs), "Kern lookup membership changed unexpectedly")


def script_tags(font):
    if "GPOS" not in font:
        return ("DFLT", "latn")
    return tuple(sorted(r.ScriptTag for r in font["GPOS"].table.ScriptList.ScriptRecord))


def source_version(font, source):
    require(font.sfntVersion == "OTTO" and "CFF " in font and "CFF2" not in font
            and "fvar" not in font and "DSIG" not in font,
            "Expected an unsigned static CFF OTF")
    cff = font["CFF "].cff
    require(len(cff.fontNames) == 1, "Expected one CFF font")
    version = cff.topDictIndex[0].version
    version_key(version)
    require(source.suffix.lower() == ".otf" and source.stem.endswith("-" + version),
            f"Source filename must end in -{version}.otf")
    require(abs(font["head"].fontRevision - float(version)) <= 1 / 65536,
            "Source head and CFF versions disagree")
    for name_id in (3, 5):
        records = [n for n in font["name"].names if n.nameID == name_id]
        require(records and all(re.search(r"(?<![0-9])" + re.escape(version) + r"(?![0-9])", n.toUnicode())
                                for n in records), f"Source name ID {name_id} version mismatch")
    return version


def revise_name(text, old, new):
    return re.sub(r"(?<![0-9])" + re.escape(old) + r"(?![0-9])", new, text)


def outline(glyph):
    pen = RecordingPen()
    glyph.draw(pen)
    return pen.value


def name_records(font, old=None, new=None):
    return sorted((n.nameID, n.platformID, n.platEncID, n.langID,
                   revise_name(n.toUnicode(), old, new) if old and n.nameID in (3, 5) else n.toUnicode())
                  for n in font["name"].names)


def verify(data, original, pairs, old, new):
    with TTFont(io.BytesIO(data), checkChecksums=2, recalcTimestamp=False) as result:
        expected_tags = set(original.reader.keys()) - {"GPOS"}
        if pairs or "GPOS" in original:
            expected_tags.add("GPOS")
        require(set(result.reader.keys()) == expected_tags, "Unexpected table set")
        for tag in expected_tags - {"head", "name", "CFF ", "GPOS"}:
            require(result.reader[tag] == original.reader[tag], f"Unrelated table changed: {tag}")
        require(result.getGlyphOrder() == original.getGlyphOrder(), "Glyph order changed")
        require(result.getBestCmap() == original.getBestCmap(), "Character map changed")
        require(result["hmtx"].metrics == original["hmtx"].metrics, "Metrics changed")
        require(abs(result["head"].fontRevision - float(new)) <= 1 / 65536, "Head version mismatch")
        for k, v in vars(original["head"]).items():
            if k not in {"fontRevision", "checkSumAdjustment"}:
                require(getattr(result["head"], k) == v, f"Unexpected head change: {k}")
        require(name_records(result) == name_records(original, old, new), "Name metadata mismatch")
        old_cff, new_cff = original["CFF "].cff, result["CFF "].cff
        require(old_cff.fontNames == new_cff.fontNames, "CFF name changed")
        a, b = old_cff.topDictIndex[0], new_cff.topDictIndex[0]
        require(b.version == new, "CFF version mismatch")
        # Compare every non-offset CFF top-dict property other than version.
        offsets = {"version", "charset", "Encoding", "CharStrings", "Private", "FDArray", "FDSelect"}
        for prop in (set(a.rawDict) | set(b.rawDict)) - offsets:
            require(a.rawDict.get(prop) == b.rawDict.get(prop), f"CFF property changed: {prop}")
        old_gs, new_gs = original.getGlyphSet(), result.getGlyphSet()
        for glyph in original.getGlyphOrder():
            oc, nc = a.CharStrings[glyph], b.CharStrings[glyph]
            # Compare original encoded Type 2 instructions before drawing them.
            require(oc.bytecode == nc.bytecode, f"CFF charstring bytes changed: {glyph}")
            require(outline(old_gs[glyph]) == outline(new_gs[glyph]), f"Outline changed: {glyph}")
            require(oc.width == nc.width, f"CFF width changed: {glyph}")
        verify_layout(original, result, pairs)
        if pairs:
            require(script_tags(result) == script_tags(original), "GPOS script coverage changed")
    print("PASS: non-kern positioning, lookup flags and existing language coverage preserved.")
    print(f"PASS: {len(pairs)} exact nonzero GPOS pairs" + (f"; {', '.join(script_tags(original))} coverage." if pairs else "; no kerning table required."))
    print(f"PASS: all {len(original.getGlyphOrder())} glyph charstrings, outlines, widths, metrics, cmap, GSUB and unrelated tables preserved.")
    print(f"PASS: version metadata updated to {new}.")


def build(source, pair_file, new, optimize=False):
    version_key(new)
    original_data = source.read_bytes()
    with TTFont(io.BytesIO(original_data), checkChecksums=2, recalcTimestamp=False, recalcBBoxes=False) as font, \
            TTFont(io.BytesIO(original_data), checkChecksums=2, recalcTimestamp=False) as original:
        old = source_version(font, source)
        require(version_key(new) > version_key(old), "New version must be greater than source version")
        filename = source.stem[:-len(old)] + new + '.otf'
        output = optimizer.output_path(filename, optimize)
        optimizer.check_destination(output, source, pair_file)
        optimizer.check_optimizable(font)
        if optimize or any(optimizer.subroutine_counts(font)):
            optimizer.check_dependencies()
        existing = read_pairs(font)
        updates = read_updates(pair_file, font)
        pairs = dict(existing)
        for key, value in updates.items():
            if value:
                pairs[key] = value
            else:
                pairs.pop(key, None)
        pairs = {k: v for k, v in pairs.items() if v}
        # The contextual dotless iogonek is an unencoded base glyph. Keep
        # its pairs synchronized with the encoded iogonek in both directions.
        # A zero/delete on the parent must also remove the inherited pair.
        alternate = 'iogonek.dotless'
        if alternate in font.getGlyphOrder():
            require('iogonek' in font.getGlyphOrder(), 'Missing iogonek source')
            pairs = {k: v for k, v in pairs.items() if alternate not in k}
            for (a, b), value in list(pairs.items()):
                for x in (a, alternate) if a == 'iogonek' else (a,):
                    for y in (b, alternate) if b == 'iogonek' else (b,):
                        pairs[x, y] = value
        added = sum(k not in existing or not existing[k] for k in pairs)
        removed = sum(bool(v) and k not in pairs for k, v in existing.items())
        changed = sum(bool(existing.get(k)) and existing[k] != v for k, v in pairs.items())
        unchanged = len(pairs) - added - changed
        replace_pairs(font, pairs)
        font["head"].fontRevision = float(new)
        for n in font["name"].names:
            if n.nameID in (3, 5):
                n.string = revise_name(n.toUnicode(), old, new).encode(n.getEncoding())
        font["CFF "].cff.topDictIndex[0].version = new
        # feaLib/fontTools may load OS/2 and its compiler recalculates cmap
        # endpoints. A kerning-only build must retain the original OS/2 bytes.
        if "OS/2" in original:
            raw_os2 = DefaultTable("OS/2")
            raw_os2.data = original.reader["OS/2"]
            font["OS/2"] = raw_os2
        buffer = io.BytesIO()
        font.save(buffer)
        data = buffer.getvalue()
        verify(data, original, pairs, old, new)
    # Validate the kerning-only change before changing CFF encoding.
    data = (optimizer.optimize_bytes(data, output.name) if optimize else
            optimizer.unoptimize_bytes(data, output.name))
    require(source.read_bytes() == original_data, "Source changed during build")
    print(f"Kerning: {sum(bool(v) for v in existing.values())} existing; {len(updates)} submitted; "
          f"{added} added, {changed} revised, {removed} removed, {unchanged} unchanged; {len(pairs)} final.")
    print("Note: structural verification only; optical spacing and collision review are separate.")
    return optimizer.write_output(output, data)


def main():
    parser = argparse.ArgumentParser(description="Merge approved kerning pairs into a new Jimijon CFF OTF revision.")
    parser.add_argument("source", type=Path, help="Source versioned OTF")
    parser.add_argument("pairs", type=Path, help="UTF-8 CSV/TXT with pair,value header")
    parser.add_argument("version", help="New version, e.g. 2.012")
    parser.add_argument("--optimize", action="store_true", help="Save only an optimized OTF in Distribution/ instead of Masters/")
    args = parser.parse_args()
    try:
        build(args.source, args.pairs, args.version, args.optimize)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
