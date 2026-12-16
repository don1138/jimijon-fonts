#!/usr/bin/env python3
# ================================================================
# JIMIJON COMPACT KERNING SPECIMEN
# Version: 1.9.0 | Modified: 2026-12-15
# ================================================================
#
# PURPOSE
#
# Generates SVG and CSV kerning tests for a selected character
# using 82 directional test positions arranged in 41 rows.
# Expands tested or approved kerning pairs through directional inheritance.
# Merges revised pairs into a master kerning CSV.
# Audits newly added and redrawn glyphs using a separate baseline CSV.
# Exports optical-review specimens and explicitly approved corrections.
#
# REQUIREMENTS
#
# Dependencies: fontTools, Shapely 2+, NumPy.
# Keep kern_build.py and font_optimize.py beside this script for audit.
# Activate the existing virtual environment before running.
# The target must be one mapped Unicode character with a
# nonempty outline. All reference glyphs must also be present.
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 kerning_test_compact.py test SOURCE.otf TARGET
#   python3 kerning_test_compact.py expand SOURCE.csv
#   python3 kerning_test_compact.py merge MASTER.csv REVISIONS.csv
#   python3 kerning_test_compact.py audit SOURCE.otf --baseline PREVIOUS.otf
#       --baseline-csv BASELINE.csv [--replaced 'Øø$^§'] [--exceptions-only]
#   python3 kerning_test_compact.py approve REVIEW.csv
#
# Examples:
#
#   python3 kerning_test_compact.py test Distribution/JimijonStubbed-Bold-2.023.otf J
#   python3 kerning_test_compact.py test Distribution/JimijonStubbed-Bold-2.023.otf "’"
#
# Quote shell-sensitive characters, such as '?'.
# Option: --extended adds mapped independent accent references.
# Without this option, the original 41-row specimen is unchanged.
#
# Outputs:
#   SVG — Visual kerning specimen with current and tested values.
#   CSV — UTF-8 list of unique pairs in specimen order, with
#         columns: pair,current,tested.
#   Filenames: SOURCE-STEM-Compact-U+XXXX.svg and .csv
#   U+XXXX is the target character's Unicode code point.
#
# Expand input: UTF-8 CSV in either of these formats:
#   pair,current,tested — expands tested values; ignores current.
#   pair,value          — expands supplied values.
# Expand output: SOURCE-STEM-expanded.csv (pair,value).
# Option: --font SOURCE.otf discovers mapped accented letters and
# limits expansion to characters present in that font. Without it,
# expansion retains the original v1.5.0 inventory and behavior.
# Example:
#   python3 kerning_test_compact.py expand PAIRS.csv
#   python3 kerning_test_compact.py expand JimijonStubbed-Bold-2.023-Compact-U+0026.csv
#
# Merge inputs: MASTER.csv and REVISIONS.csv (pair,value).
# Merge output: MASTER-STEM-merged.csv (pair,value).
# Revisions replace matching master pairs; new pairs are appended.
# Unrelated master pairs and explicit zero values are retained.
# Duplicate pairs within either input are rejected.
# Example:
#   python3 kerning_test_compact.py merge MASTER.csv PAIRS-expanded.csv
#
# Option (all commands):
#   --output-dir DIRECTORY    Specify output directory.
#
# Default output directory: current working directory.
#
# ================================================================
# WORKFLOW
# ================================================================
#
# 1. Run the kerning test for the selected character.
# 2. Open and review the SVG specimen and corresponding CSV.
# 3. Use the measurement CSV directly or record selected values
#    separately in pair,value format.
# 4. Run expand on either CSV. Review the expanded CSV.
# 5. Merge approved revisions into the master CSV as needed.
# 6. Apply approved values with kern_build.py as needed:
#    python3 kern_build.py SOURCE.otf MASTER-merged.csv NEW_VERSION --optimize
#
# ================================================================
# NEW ACCENT WORKFLOW
# ================================================================
#
# 1. Establish inheritance separately, using the approved old font:
#
#   python3 kern_inherit.py Distribution/Jimijon-Bold-2.091.otf \
#       --baseline Distribution/Jimijon-Bold-2.089.otf
#
# 2. Audit the expanded font using that baseline CSV:
#
#   python3 kerning_test_compact.py audit Distribution/Jimijon-Bold-2.091.otf \
#       --baseline Distribution/Jimijon-Bold-2.089.otf \
#       --baseline-csv Distribution/Jimijon-Bold-2.091-kern-baseline.csv \
#       --replaced 'Øø$^§' --output-dir Audit-1.8.0
#
# --baseline identifies the old font for preservation checks only.
# --baseline-csv supplies ALL current pair values. Absent pairs are zero.
# The audit never generates inheritance or changes the baseline CSV.
#
# Outputs (prefixed with the source font filename stem):
#   -Accent-Review.csv      Baseline vs. measured values and gaps.
#   -Accent-Review-001.svg  Baseline (left), tested (right), 75 rows/page.
#   Left label: current kerning and contour clearance.
#   Right label: tested kerning and signed change from current, if any.
#   Both clearance measurements remain in the review CSV.
#
# The first pass includes every newly inherited nonzero pair, independent
# tests, overhang tests and all affected baseline collisions. The rest of
# the affected nonempty pairs are checked for contact/overlap as well.
# --exceptions-only omits rows whose measured value matches baseline and
# whose baseline contours do not collide. All checks still take place.
# Zero-default directions are tested for contact/overlap only; existing
# approved values remain protected unless a correction is approved.
#
# 3. Enter approved whole-unit values in the review CSV approved column.
#    Leave undecided entries blank. Zero explicitly removes kerning.
# 4. Export only approved rows:
#
#   python3 kerning_test_compact.py approve Audit-1.8.0/Jimijon-Bold-2.091-Accent-Review.csv
#
# 5. Merge the approved rows into the ORIGINAL complete baseline CSV:
#
#   python3 kerning_test_compact.py merge Distribution/Jimijon-Bold-2.091-kern-baseline.csv \
#       Jimijon-Bold-2.091-Accent-Review-approved.csv
#
# 6. After optical approval, apply the merged CSV with kern_build.py:
#
#   python3 kern_build.py Distribution/Jimijon-Bold-2.091.otf \
#       Jimijon-Bold-2.091-kern-baseline-merged.csv 2.092 --optimize
#
# Do NOT expand the baseline or audit CSV through master classes.
# The baseline must preserve every existing font pair. Only authorized
# replacement outlines/metrics may change. Ð uses the existing Đ glyph.
# Old pairs are preserved unless explicitly approved for revision.
# Only mapped, nonempty spacing glyphs receive SVG specimens; no shaping test.
#
# ================================================================
# MEASUREMENT AND REVIEW
# ================================================================
#
# Reference sequence: 82 directional test positions in 41 rows.
#   Rows  1–6  — Bilateral class representatives.
#   Rows  7–18 — Bilateral unique sides.
#   Rows 19–26 — Accented I/i exceptions.
#   Rows 27–39 — Remaining representatives and unique sides.
#   Rows 40–41 — Punctuation and ligature exceptions.
# Repeated pairs occupy their prescribed specimen positions but
# are measured and exported to CSV only once.
# Digit 0 inherits both directions from O, including 00 from OO.
#
# Measurement: winding-aware geometry; 50-unit clearance.
# Each outline is expanded by 25 units for measurement only.
# Kerning adjustments are rounded to the nearest whole font unit.
# Verify the actual contour gap; round outward if needed to reach 50.
# All overhang and independent tests use this standard measurement,
# including those whose inherited value collides. Other nonzero-default
# collisions also receive a standard 50-unit proposal.
# Zero-default punctuation collisions use contact-only repair instead,
# subject to approval; noncolliding inherited values remain candidates.
# Original glyph outlines are rendered at the tested spacing.
#
# Current — Existing kerning in ordinary tests; CSV baseline in audit.
# Tested  — Geometric proposal, subject to zero-default restrictions.
# Where a default limits the proposal, the SVG also displays the raw
# geometric measurement. Existing approved nonzero values are preserved.
# Red     — Difference between current and tested values.
#
# Measured values require optical review and approval.
#
# ================================================================
# INHERITANCE
# ================================================================
#
# First glyph inherits by its right side; second by its left.
# Expand both positions, including combinations of descendants.
# Class representatives pass values to members; members pass
# values to their own accents and ligatures where applicable.
# Preserve legacy independent accented I/i and outgoing st rules.
# New İ Ī Į ī į inherit in both directions. Side-mounted carons
# ď Ľ ľ ť inherit on the left only (as the second glyph in a pair).
# Ħ ħ Ł ł Ø ø þ require independent tests on both sides.
# ð, Þ, ẞ inherit on the left from d, P, ß respectively;
# test their right sides independently. ȷ inherits j in both directions.
# ¶ and spacing diacritics follow zero-default punctuation rules.
# Combining marks and Core internal glyphs are excluded from normal
# kerning; all affected spacing glyphs remain in collision checks.
# Overhang F T t P V v Y 7 pairs with additions and replacements
# are reviewed in both directions, even when inheritance is available.
# Audit reads current values from kern_inherit.py's baseline CSV.
# It does not calculate inheritance or re-expand historical classes.
# Contact/overlap is flagged for review. Noncolliding inherited
# values are not automatically changed to achieve 50 units of clearance.
# Independent accents are reviewed against priority characters, all
# mapped independent accents, and any additional relevant pairs.
# Trailing period passes values to trailing comma and ellipsis only.
# Opening double curly quote passes to opening single curly quote;
# closing double curly quote passes to closing single curly quote.
# Zero-default pairs receive no new inherited nonzero values.
# Actual contact/overlap may justify an explicitly approved repair.
# Explicit pairs override inherited values. More specific approved
# sources override their ancestors; unresolved conflicts are errors.
# Identical duplicates collapse; explicit zeros remain in output.
# Expansion does not measure geometry or validate collisions.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Does not modify source fonts or CSV files.
# - Reads explicit XAdvance GPOS kerning pairs only.
# - Never automatically applies measured kerning values.
# - Refuses to overwrite existing output files.
#
# ================================================================

import argparse
import csv
import html
import math
import re
import unicodedata
from functools import lru_cache
from itertools import product
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
from shapely.affinity import translate

# The asterisk denotes the requested target, not a literal glyph.
SPECIMEN_ROWS = (
    ('*A', 'A*'), ('*H', 'H*'), ('*O', 'O*'),
    ('*a', 'a*'), ('*i', 'i*'), ('*u', 'u*'),
    ('*S', 'S*'), ('*T', 'T*'), ('*V', 'V*'), ('*Y', 'Y*'),
    ('*Z', 'Z*'), ('*s', 's*'), ('*v', 'v*'), ('*z', 'z*'),
    ('*2', '2*'), ('*3', '3*'), ('*5', '5*'), ('*8', '8*'),
    ('*Ì', 'Ì*'), ('*Í', 'Í*'), ('*Î', 'Î*'), ('*Ï', 'Ï*'),
    ('*ì', 'ì*'), ('*í', 'í*'), ('*î', 'î*'), ('*ï', 'ï*'),
    ('*U', 'K*'), ('*f', 'b*'), ('k*', '*J'),
    ('B*', 'C*'), ('E*', 'F*'), ('G*', 'L*'), ('P*', 'R*'),
    ('c*', 'e*'), ('f*', 'r*'), ('t*', '*X'),
    ('*x', '1*'), ('*4', '6*'), ('*7', '*9'),
    ('*.', '.*'), ('*?', 'ﬆ*'),
)

class Flatten(BasePen):
    def __init__(self, gs): super().__init__(gs); self.rings = []; self.pts = []
    def _moveTo(self, p): self.pts = [np.array(p, dtype=float)]
    def _lineTo(self, p): self.pts.append(np.array(p, dtype=float))

    def _curveToOne(self, b, c, d):
        def rec(a, b, c, d):
            # Maximum deviation from chord segment, including possible overshoot.
            chord = d-a
            n = chord@chord

            def dist(p):
                t = np.clip(((p-a)@chord)/n, 0, 1) if n else 0
                return np.linalg.norm(p-a-t*chord)
            if max(dist(b), dist(c)) <= .02:
                self.pts.append(d)
                return
            ab = (a+b)/2
            bc = (b+c)/2
            cd = (c+d)/2
            abc = (ab+bc)/2
            bcd = (bc+cd)/2
            mid = (abc+bcd)/2
            rec(a, ab, abc, mid)
            rec(mid, bcd, cd, d)
        rec(self.pts[-1], np.array(b), np.array(c), np.array(d))

    def _qCurveToOne(self, b, c):
        a = self.pts[-1]
        b = np.array(b)
        c = np.array(c)
        self._curveToOne(a+2*(b-a)/3, c+2*(b-c)/3, c)

    def _closePath(self):
        if len(self.pts) > 2:
            self.rings.append(np.array(self.pts))
        self.pts = []

    def _endPath(self): self._closePath()


def winding(r, p):
    x, y = p.x, p.y
    a = r
    b = np.roll(r, -1, axis=0)
    cross = (b[:, 0]-a[:, 0])*(y-a[:, 1])-(x-a[:, 0])*(b[:, 1]-a[:, 1])
    return int(np.count_nonzero((a[:, 1] <= y) & (b[:, 1] > y) & (cross > 0))-np.count_nonzero((a[:, 1] > y) & (b[:, 1] <= y) & (cross < 0)))


def fill_rings(rings):
    # Node all contour edges, then classify each face by the nonzero winding rule.
    # An isolated clockwise contour is filled, not a hole. Nested opposite-wound
    # contours cancel. Self-crossing contours are resolved locally by winding.
    if not rings:
        return Polygon()
    faces = polygonize(unary_union([LineString(np.vstack([r, r[0]])) for r in rings]))
    return unary_union([p for p in faces if sum(winding(r, p.representative_point()) for r in rings) != 0])


def self_test():
    outer = np.array([(0, 0), (100, 0), (100, 100), (0, 100)])
    hole = np.array([(25, 25), (25, 75), (75, 75), (75, 25)])
    detached = np.array([(150, 0), (150, 20), (170, 20), (170, 0)])
    assert abs(fill_rings([outer, hole, detached]).area-7900) < 1e-8
    assert abs(fill_rings([outer[::-1], hole[::-1], detached[::-1]]).area-7900) < 1e-8
    assert fill_rings([detached]).area == 400




def geom(ch, gs, cmap):
    p = Flatten(gs)
    gs[cmap[ord(ch)]].draw(p)
    a = fill_rings(p.rings)
    assert a.is_valid and not a.is_empty, ch
    # A detached contour must remain in the filled geometry regardless of winding.
    for r in p.rings:
        isolated = fill_rings([r])
        if not isolated.is_empty and all(not isolated.intersects(fill_rings([q])) for q in p.rings if q is not r):
            assert isolated.difference(a).area < 1e-7, f"Missing detached contour: {ch}"
    return a


def exteriors(g):
    return [np.array(p.exterior.coords) for p in ([g] if g.geom_type == 'Polygon' else g.geoms) if p.geom_type == 'Polygon']


def extent(rings, ys, ismax):
    out = np.full(len(ys), -np.inf if ismax else np.inf)
    update = np.maximum if ismax else np.minimum
    for r in rings:
        for a, b in zip(r[:-1], r[1:]):
            if a[1] > b[1]:
                a, b = b, a
            i = np.searchsorted(ys, a[1], side='left')
            j = np.searchsorted(ys, b[1], side='right')
            if j <= i:
                continue
            if a[1] == b[1]:
                val = max(a[0], b[0]) if ismax else min(a[0], b[0])
            else:
                val = a[0]+(ys[i:j]-a[1])*(b[0]-a[0])/(b[1]-a[1])
            out[i:j] = update(out[i:j], val)
    return out


def contact(aa, bb):
    ys = np.unique(np.concatenate([r[:, 1] for r in aa+bb]))
    d = extent(aa, ys, True)-extent(bb, ys, False)
    return np.max(d)


def current_pairs(font):
    from kern_build import read_pairs
    return read_pairs(font)


def render(font, target, title, extended=False):
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    metrics = font['hmtx'].metrics
    if ord(target) not in cmap or unicodedata.category(target).startswith('M') or metrics[cmap[ord(target)]][0] == 0:
        raise ValueError('Target must be a mapped spacing glyph, not a combining mark')
    rows = SPECIMEN_ROWS
    if extended:
        extra = sorted(ch for ch in independent_accents(cmap)
                       if ch not in 'ÌÍÎÏìíîï' and metrics[cmap[ord(ch)]][0] > 0)
        rows += tuple(('*'+ch, ch+'*') for ch in extra)
    pairs = [tuple(pattern.replace('*', target))
             for row in rows for pattern in row]
    chars = dict.fromkeys(ch for pair in pairs for ch in pair)
    missing = [ch for ch in chars if ord(ch) not in cmap]
    if missing:
        raise ValueError('Unmapped character(s): ' + ', '.join(f'U+{ord(ch):04X}' for ch in missing))
    self_test()
    paths = {}
    for ch in chars:
        pen = SVGPathPen(gs)
        gs[cmap[ord(ch)]].draw(pen)
        paths[ch] = pen.getCommands()
    current = current_pairs(font)

    # Use the same verified geometric measurement as the audit.
    measured = {}
    raw_values = {}
    audit_geometry = AuditGeometry(font)
    for a, b in dict.fromkeys(pairs):
        cur = current.get((cmap[ord(a)], cmap[ord(b)]), 0)
        k = audit_geometry.tested(a,b)
        raw_values[a,b] = k
        if punctuation_default(a,b):
            k = audit_geometry.repair_contact(a,b,cur) if audit_geometry.gap(a,b,cur) <= 0 else cur
        measured[a, b] = (cur, k)

    height = 64+150*len(rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="{height}" viewBox="0 0 1540 {height}">', '<rect width="100%" height="100%" fill="white"/>']
    for i in range(1, len(rows), 2):
        svg.append(f'<rect x="0" y="{64+150*i}" width="1540" height="150" fill="#EFEFED"/>')
    svg += [f'<text x="24" y="32" font-family="Arial, sans-serif" font-size="24" font-weight="bold" fill="#101010">{html.escape(title)} — {html.escape(target)} kerning test</text>',
            f'<text x="24" y="52" font-family="Arial, sans-serif" font-size="14" fill="#101010">{len(pairs)} directional tests · 50-unit geometric clearance · Tested values shown</text>']
    for j, (a, b) in enumerate(pairs):
        i, col = divmod(j, 2)
        pair = a+b
        cur, k = measured[a, b]
        x = 770*col
        y = 64+150*i
        colr = '#800000' if cur != k else '#101010'
        weight = 'bold' if cur != k else 'normal'
        adv = metrics[cmap[ord(a)]][0]
        raw_note = f" · raw {raw_values[a,b]:+d}" if raw_values[a,b] != k else ""
        svg.extend([f'<g id="row-{i+1}-{col+1}"><text x="{x+24}" y="{y+22}" font-family="Arial, sans-serif" font-size="16" font-weight="{weight}" fill="{colr}">{html.escape(pair)} current {cur:+d} tested {k:+d}{raw_note}</text>', f'<g fill="{colr}" fill-rule="nonzero" transform="translate({x+310} {y+133}) scale(.12 -.12)"><path d="{paths[a]}"/><path transform="translate({adv+k} 0)" d="{paths[b]}"/></g></g>'])
    # Approved section boundaries; row height and baseline are unchanged.
    for boundary in (6, 18, 26, 39):
        y = 64+150*boundary
        svg.append(f'<line x1="0" y1="{y}" x2="1540" y2="{y}" stroke="#101010" stroke-width="1"/>')
    svg.append('</svg>')
    result = '\n'.join(svg)
    root = ET.fromstring(result)
    assert len(root.findall('.//{http://www.w3.org/2000/svg}path')) == 2*len(pairs)
    return result, measured


# Approved complete-side classes. A member inherits only in the
# specified direction. Independent sides are deliberately absent.
LEFT_CLASSES = {
    'A': 'AF', 'H': 'BDHIKLMNPRbhklt1', 'O': 'CEGOQ06',
    'U': 'UW', 'a': 'acdegoq', 'i': 'ij', 'u': 'mnpuwy', 'f': 'fr',
}
RIGHT_CLASSES = {
    'A': 'AMN7', 'O': 'DOQ09', 'H': 'HIJUWdl4', 'K': 'KX',
    'a': 'aghmnq', 'b': 'bop', 'i': 'ij', 'k': 'kx', 'u': 'uwy',
}
# Accented I/i are independent in both directions.
ACCENTS = {
    'A': 'ÀÁÂÃÄÅ', 'C': 'Ç', 'E': 'ÈÉÊËỆ', 'N': 'Ñ',
    'O': 'ÒÓÔÕÖ', 'S': 'Š', 'U': 'ÙÚÛÜŮ', 'Y': 'ÝŸ', 'Z': 'Ž',
    'a': 'àáâãäå', 'c': 'ç', 'e': 'èéêëệ', 'n': 'ñ',
    'o': 'òóôõö', 's': 'š', 'u': 'ùúûüů', 'y': 'ýÿ', 'z': 'ž',
}
LEFT_LIGATURES = {
    'A': 'Æ', 'a': 'æ', 'O': 'Œ', 'o': 'œ',
    'f': 'ﬀﬁﬂﬃﬄ', 's': 'ﬆ',
}
RIGHT_LIGATURES = {
    'E': 'ÆŒ', 'e': 'æœ', 'f': 'ﬀ', 'i': 'ﬁﬃ', 'l': 'ﬂﬄ',
}


SIDE_CARONS = frozenset('ďĽľť')
INDEPENDENT_BOTH = frozenset('ĦħŁłØøþ')
INDEPENDENT_RIGHT = SIDE_CARONS | frozenset('ðÞẞ')
CORE_SPACING_SYMBOLS = frozenset('¶¨¯´¸ˆˇ˘˙˚˛˜˝')
CORE_SPACING = CORE_SPACING_SYMBOLS | {'ȷ'}
CORE_COMBINING = frozenset(chr(cp) for cp in (
    0x0300, 0x0301, 0x0302, 0x0303, 0x0304, 0x0306, 0x0307,
    0x0308, 0x030A, 0x030B, 0x030C, 0x0326, 0x0327, 0x0328))
CORE_INTERNAL = frozenset(('caroncomb.alt', 'idotaccent',
                           'periodcentered.loclCAT', 'periodcentered.loclCAT.case'))
LEGACY_I = frozenset('ÌÍÎÏìíîï')
OVERHANG = frozenset('FTtPVvY7')
NEW_I = frozenset('İĪĮīį')
PRIORITY = frozenset('FfJLSsTtVv245679?.“”')


def accent_base(ch):
    """Canonical precomposed Latin letter plus combining mark(s)."""
    parts = unicodedata.normalize('NFD', ch)
    if (len(parts) > 1 and parts[0] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
            and all(unicodedata.category(c).startswith('M') for c in parts[1:])):
        return parts[0]
    return None


def independent_side(ch, side):
    """The facing side of the glyph, not its position in the pair."""
    return (ch in INDEPENDENT_BOTH or ch in LEGACY_I or
            (ch in INDEPENDENT_RIGHT and side == 'right') or
            (accent_base(ch) in ('I','i') and ch not in NEW_I))


def independent_accents(cmap):
    return {chr(cp) for cp in cmap if any(independent_side(chr(cp), side)
            for side in ('left','right'))}


def mapped_accents(cmap, side):
    """Discover mapped accents independently for each facing side."""
    groups = {}
    for cp in sorted(cmap):
        ch = chr(cp)
        base = accent_base(ch)
        if base and ord(base) in cmap and not independent_side(ch, side):
            groups.setdefault(base, []).append(ch)
    return groups


def inheritance_parents(classes, ligatures, accents=ACCENTS, cmap=None, punctuation=None):
    """Map each inheriting character to its immediate directional source."""
    parents = {}
    for groups in (classes, accents, ligatures, punctuation or {}):
        for source, members in groups.items():
            for member in members:
                if cmap is not None and (ord(member) not in cmap or ord(source) not in cmap):
                    continue
                if member == source:
                    continue
                if member in parents:
                    raise ValueError(f'Duplicate inheritance source for {member!r}')
                parents[member] = source
    return parents


def descendants(parents):
    """Map a source to all descendants and their distance from that source."""
    result = {}
    for member in parents:
        ancestor = member
        distance = 0
        seen = {member}
        while ancestor in parents:
            ancestor = parents[ancestor]
            if ancestor in seen:
                raise ValueError(f'Cyclic inheritance for {member!r}')
            seen.add(ancestor)
            distance += 1
            result.setdefault(ancestor, {})[member] = distance
    return result


def read_approved(path, *, merge_input=False):
    """Read tested or supplied whole-unit values by CSV header."""
    pairs = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, None)
        if header == ['pair', 'value']:
            value_index = 1
        elif not merge_input and header == ['pair', 'current', 'tested']:
            value_index = 2
        else:
            raise ValueError('Expected pair,value CSV header' if merge_input else
                             'Expected pair,value or pair,current,tested CSV header')
        for row in reader:
            line = reader.line_num
            if not row or all(not field.strip() for field in row):
                continue
            if len(row) != len(header) or len(row[0]) != 2:
                raise ValueError(f'Line {line}: expected a two-character pair and {len(header)} columns')
            pair, raw = row[0], row[value_index]
            if not re.fullmatch(r'[+-]?[0-9]+', raw.strip()):
                raise ValueError(f'Line {line}: expected an integer value')
            value = int(raw)
            if not -32768 <= value <= 32767:
                raise ValueError(f'Line {line}: value exceeds signed 16-bit range')
            if merge_input and pair in pairs:
                raise ValueError(f'{path}: line {line}: duplicate pair {pair!r}')
            if pair in pairs and pairs[pair] != value:
                raise ValueError(f'Line {line}: conflicting explicit values for {pair!r}')
            pairs[pair] = value
    if not pairs and not merge_input:
        raise ValueError('No pairs in CSV')
    return pairs


def expand_pairs(approved, cmap=None):
    right_accents = ACCENTS if cmap is None else mapped_accents(cmap, 'right')
    left_accents = ACCENTS if cmap is None else mapped_accents(cmap, 'left')
    if cmap is not None and any(ord(c) not in cmap for p in approved for c in p):
        raise ValueError('Explicit pair contains a character not mapped by the source font')
    # A shared outline needs only one GPOS pair. Prefer Đ to its alias Ð.
    if cmap is not None and cmap.get(ord('Ð')) == cmap.get(ord('Đ')) and ord('Đ') in cmap:
        canonical = {}
        for pair,value in approved.items():
            pair = pair.replace('Ð','Đ')
            if pair in canonical and canonical[pair] != value:
                raise ValueError(f'Conflicting alias values for {pair!r}')
            canonical[pair] = value
        approved = canonical
    right = descendants(inheritance_parents(RIGHT_CLASSES, RIGHT_LIGATURES, right_accents, cmap, {'“':'‘'}))
    left = descendants(inheritance_parents(LEFT_CLASSES, LEFT_LIGATURES, left_accents, cmap, {'.':',…','”':'’'}))
    candidates = {}
    for source, value in approved.items():
        a, b = source
        for first, da in {a: 0, **right.get(a, {})}.items():
            for second, db in {b: 0, **left.get(b, {})}.items():
                pair = first + second
                if pair not in approved and (not value or not punctuation_default(first,second)):
                    candidates.setdefault(pair, []).append((da, db, source, value))
    result = dict(approved)
    for pair, options in candidates.items():
        # More specific sources win only if at least as close in BOTH
        # directions. Crossing overrides with different values conflict.
        best = [p for p in options if not any(
            q[0] <= p[0] and q[1] <= p[1] and q[:2] != p[:2]
            for q in options)]
        if len({p[3] for p in best}) != 1:
            detail = ', '.join(f'{p[2]!r}={p[3]}' for p in best)
            raise ValueError(f'Conflicting inherited values for {pair!r}: {detail}')
        result[pair] = best[0][3]
    return result


def expand_file(source, output_dir, font_path=None):
    output = output_dir / f'{source.stem}-expanded.csv'
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    approved = read_approved(source)
    if font_path is None:
        result = expand_pairs(approved)
    else:
        with TTFont(font_path) as font:
            result = expand_pairs(approved, font.getBestCmap())
    output_dir.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['pair', 'value'])
        writer.writerows(result.items())
    print(output)
    print(f'{len(approved)} explicit pairs; {len(result)-len(approved)} inherited; {len(result)} total.')


def merge_file(master, revisions, output_dir):
    output = output_dir / f'{master.stem}-merged.csv'
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    original = read_approved(master, merge_input=True)
    changes = read_approved(revisions, merge_input=True)
    result = dict(original)
    result.update(changes)
    output_dir.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['pair', 'value'])
        writer.writerows(result.items())
    print(output)
    replaced = len(original.keys() & changes.keys())
    print(f'{replaced} existing pairs updated; {len(changes)-replaced} added; {len(result)} total.')


# New-glyph audit. Old zero values are protected by comparing Unicode maps,
# rather than assuming that every absent GPOS record is unapproved.
LEGACY_REVIEW_HEADER = ['pair', 'current', 'inherited', 'tested', 'current_gap',
                        'inherited_gap', 'reason', 'approved']
REVIEW_HEADER = ['pair', 'current', 'tested', 'current_gap', 'tested_gap',
                 'reason', 'approved']


def punctuation_default(a, b):
    # Spacing accents include modifier letters, not just Unicode P/S.
    if a in CORE_SPACING_SYMBOLS or b in CORE_SPACING_SYMBOLS:
        return True
    # Directional exceptions take priority over the general symbol defaults.
    if a in '”’.,…' or b in '“‘':
        return True
    allowed = '“‘' if a in '“‘' else ''
    trailing = '”’.,…' if b in '”’.,…' else ''
    for ch, exemptions in ((a, allowed), (b, trailing)):
        if (unicodedata.category(ch)[0] in 'PS' and ch not in exemptions
                and ch not in '?¿'):
            return True
    return False


def check_destination(paths):
    for p in paths:
        if p.exists() or p.is_symlink():
            raise FileExistsError(f'Output already exists: {p}')


def write_csv(path, header, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


class AuditGeometry:
    def __init__(self, font):
        self.font = font
        self.cmap = font.getBestCmap()
        self.gs = font.getGlyphSet()
        self.metrics = font['hmtx'].metrics
        self_test()

    @lru_cache(maxsize=None)
    def path(self, ch):
        p = SVGPathPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(p)
        return p.getCommands()

    @lru_cache(maxsize=None)
    def shape(self, ch):
        return geom(ch, self.gs, self.cmap)

    @lru_cache(maxsize=None)
    def expanded(self, ch):
        return exteriors(self.shape(ch).buffer(25, quad_segs=64))

    def advance(self, ch):
        return self.metrics[self.cmap[ord(ch)]][0]

    @lru_cache(maxsize=2048)
    def placed(self, ch, x):
        return translate(self.shape(ch), xoff=x)

    @lru_cache(maxsize=None)
    def bounds(self, ch):
        return self.shape(ch).bounds

    def gap(self, a, b, value, exact=True):
        x = self.advance(a)+value
        if not exact:
            # Bounding rectangles give a conservative lower bound. For
            # clearly separated pairs, skip costly polygon operations.
            ax0, ay0, ax1, ay1 = self.bounds(a)
            bx0, by0, bx1, by1 = self.bounds(b)
            dx = max(0, bx0+x-ax1, ax0-bx1-x)
            dy = max(0, by0-ay1, ay0-by1)
            lower = math.hypot(dx,dy)
            if lower >= 10:
                return lower
        g = self.shape(a)
        h = self.placed(b, x)
        # Negative values denote overlap (not a signed penetration depth).
        if g.intersects(h):
            return -1.0 if g.intersection(h).area > 1e-7 else 0.0
        return g.distance(h)

    def repair_contact(self, a, b, value):
        """Resolve zero-default punctuation contact only, pending approval."""
        if not punctuation_default(a,b):
            raise ValueError(f'Contact-only repair is reserved for zero-default pairs: {a+b!r}')
        if self.gap(a,b,value) > 0:
            return value
        # Move right by the smallest whole-unit amount that clears contact
        # in the immediate neighborhood, then fall back to outer envelopes.
        for k in range(value+1, min(value+33,32768)):
            if self.gap(a,b,k) > 0:
                return k
        raw = contact(exteriors(self.shape(a)),exteriors(self.shape(b)))-self.advance(a)
        k = max(value+1, math.floor(raw)+1) if math.isfinite(raw) else value+1
        if not -32768 <= k <= 32767 or self.gap(a,b,k) <= 0:
            raise ValueError(f'Unable to resolve contact for {a+b!r}')
        return k

    def tested(self, a, b):
        """Measure 50-unit clearance and verify the actual unexpanded gap."""
        raw = contact(self.expanded(a), self.expanded(b))-self.advance(a)
        k = round(raw) if math.isfinite(raw) else 0
        gap = self.gap(a,b,k)
        if gap < 50:
            # The rounded value or polygonal buffer approximation can
            # leave a gap just below 50. Move outward, then verify again.
            if math.isfinite(raw):
                k = max(k, math.ceil(raw))
            # The rightmost/leftmost bounds provide a guaranteed safe
            # horizontal separation even if expanded contours do not meet.
            limit = math.ceil(self.bounds(a)[2]-self.bounds(b)[0]-self.advance(a)+50)
            while k <= min(limit+1,32767) and self.gap(a,b,k) < 50:
                k += 1
            gap = self.gap(a,b,k)
        if not -32768 <= k <= 32767 or gap < 50:
            raise ValueError(f'50-unit clearance failed for {a+b!r}: {k:+d}, gap {gap:.4f}')
        return k


def gap_label(gap):
    return 'overlap' if gap < 0 else 'contact' if gap <= 1e-6 else f'{gap:.2f}'


def review_svg(geometry, rows, title, page, pages):
    # Baseline kerning and clearance on left; tested kerning and signed
    # change on right. Keep the original layout and 120px/em glyph scale.
    height = 64+200*len(rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="{height}" viewBox="0 0 1540 {height}">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="24" y="30" font-family="Arial, sans-serif" font-size="24" font-weight="bold">{html.escape(title)} — accent review {page}/{pages}</text>',
           '<text x="24" y="52" font-family="Arial, sans-serif" font-size="14">Baseline (left) · Tested (right) · Differences in red · Optical approval required</text>']
    for i, row in enumerate(rows):
        pair, cur, tested, cg, tg, reason, _ = row
        a, b = pair
        y = 64+i*200
        if i%2:
            svg.append(f'<rect x="0" y="{y}" width="1540" height="200" fill="#EFEFED"/>')
        for col, value in enumerate((cur, tested)):
            x = col*770
            if col == 0:
                label = f'{pair} current {cur:+d} · {cg}'
            else:
                delta = tested - cur
                label = f'{pair} tested {tested:+d}'
                if delta:
                    label += f' ({delta:+d})'.replace('-', '−')
            color = '#800000' if cur != tested else '#101010'
            weight = 'bold' if cur != tested else 'normal'
            svg.append(f'<text x="{x+24}" y="{y+20}" font-family="Arial, sans-serif" font-size="16" font-weight="{weight}" fill="{color}">{html.escape(label)}</text>')
            if col == 0:
                svg.append(f'<text x="{x+24}" y="{y+37}" font-family="Arial, sans-serif" font-size="13">{html.escape(reason)}</text>')
            svg.append(f'<g fill="{color}" fill-rule="nonzero" transform="translate({x+310} {y+155}) scale(.12 -.12)"><path d="{geometry.path(a)}"/><path transform="translate({geometry.advance(a)+value} 0)" d="{geometry.path(b)}"/></g>')
    svg.append('</svg>')
    result = '\n'.join(svg)
    assert len(ET.fromstring(result).findall('.//{http://www.w3.org/2000/svg}path')) == 4*len(rows)
    return result


def audit_file(source, baseline, output_dir, replaced="", *, baseline_csv, exceptions_only=False):
    if source.resolve() == baseline.resolve():
        raise ValueError('Select the font before glyph import as --baseline')
    stem = source.stem+'-Accent-'
    review_file = output_dir / (stem+'Review.csv')
    check_destination([review_file])
    with TTFont(source) as font, TTFont(baseline) as old:
        for f in (font, old):
            if f.sfntVersion != 'OTTO' or 'CFF ' not in f or f['head'].unitsPerEm != 1000:
                raise ValueError('Expected static 1000-UPM CFF OTFs')
        if font['name'].getDebugName(6) != old['name'].getDebugName(6):
            raise ValueError('Source and baseline must be the same family/style')
        cmap, oldmap = font.getBestCmap(), old.getBestCmap()
        if any(cmap.get(cp) != g for cp, g in oldmap.items()):
            raise ValueError('Old Unicode mappings were changed')
        if len(set(replaced)) != len(replaced) or any(ord(ch) not in oldmap for ch in replaced):
            raise ValueError('--replaced must contain distinct existing mapped characters')
        replacement_names = {oldmap[ord(ch)] for ch in replaced}
        if any(cp not in map(ord,replaced) for cp,g in oldmap.items() if g in replacement_names):
            raise ValueError('A replacement shares another old mapping; authorize every affected character')
        old_order = old.getGlyphOrder()
        if font.getGlyphOrder()[:len(old_order)] != old_order:
            raise ValueError('Existing glyph order was changed')
        from font_optimize import outline
        changed = []
        for g in old_order:
            if font['hmtx'][g] != old['hmtx'][g] or outline(font,g) != outline(old,g):
                if g not in replacement_names:
                    raise ValueError(f'Unauthorized old outline or metric change: {g}')
                changed.append(g)
        print('Authorized replacements: ' + (replaced or 'none') +
              f'; {len(changed)} outlines/metrics changed.', flush=True)
        from kern_build import read_pairs, read_updates
        stored, previous = read_pairs(font), read_pairs(old)
        oldnames = set(old_order)
        if stored != previous:
            raise ValueError('Source kerning differs from old font; use the pre-kerning expanded font')
        baseline_pairs = read_updates(baseline_csv, font)
        if ({k:v for k,v in baseline_pairs.items() if v and all(g in oldnames for g in k)} !=
                {k:v for k,v in previous.items() if v}):
            raise ValueError('Baseline CSV changes or omits existing kerning')
        print(f'Loaded {len(baseline_pairs)} baseline CSV pairs; existing kerning preserved.', flush=True)
        new = {chr(cp) for cp in cmap.keys()-oldmap.keys()}
        aliases = set()
        excluded_marks = set()
        for ch in new:
            if cmap[ord(ch)] in oldnames:
                if ch != 'Ð' or cmap[ord(ch)] != oldmap.get(ord('Đ')):
                    raise ValueError(f'Unexpected alias: {ch}')
                aliases.add(ch)
            elif ch in CORE_COMBINING:
                if font['hmtx'][cmap[ord(ch)]][0] != 0:
                    raise ValueError(f'Combining mark must have zero advance: U+{ord(ch):04X}')
                excluded_marks.add(ch)
            elif (ch not in INDEPENDENT_BOTH | INDEPENDENT_RIGHT | CORE_SPACING
                  and (not accent_base(ch) or ord(accent_base(ch)) not in oldmap)):
                raise ValueError(f'No approved inheritance or test rule for {ch}')
        new_internal = set(font.getGlyphOrder()) - oldnames - set(cmap.values())
        if not new_internal <= CORE_INTERNAL:
            raise ValueError(f'Unexpected new internal glyphs: {sorted(new_internal)}')
        if 'caroncomb.alt' in new_internal and font['hmtx']['caroncomb.alt'][0] != 0:
            raise ValueError('Alternate caron must have zero advance')
        new -= aliases | excluded_marks
        if not new and not replaced and not aliases:
            raise ValueError('No new mappings or authorized replacements')
        geometry = AuditGeometry(font)
        # Existing Unicode mappings take precedence over new aliases so
        # Đ remains the representative of the shared Ð/Đ outline.
        seen = set()
        chars = []
        for cp in sorted(cmap, key=lambda cp:(cp not in oldmap,cp)):
            name = cmap[cp]
            if name in seen:
                continue
            seen.add(name)
            ch = chr(cp)
            if (unicodedata.category(ch).startswith('M') or
                    font['hmtx'][name][0] == 0 or name in CORE_INTERNAL):
                continue
            if geometry.path(ch):
                chars.append(ch)
        chars.sort()
        if not new <= set(chars):
            raise ValueError('New character missing a unique nonempty outline')
        alias_names = {cmap[ord(ch)] for ch in aliases}
        alias_reps = {ch for ch in chars if cmap[ord(ch)] in alias_names}
        replacement_reps = {ch for ch in chars if cmap[ord(ch)] in replacement_names}
        affected = new | replacement_reps | alias_reps
        independent_refs = PRIORITY | independent_accents(cmap) | replacement_reps
        review = []
        checked = 0
        inherited_count = 0
        collision_count = 0
        tested_count = 0
        def key(a,b):
            return cmap[ord(a)], cmap[ord(b)]
        newnames = {cmap[ord(ch)] for ch in new}
        drawn_names = {cmap[ord(ch)] for ch in chars}
        layout_names = {cmap[ord(ch)] for ch in excluded_marks} | new_internal
        if any(v and any(g in layout_names for g in k) for k,v in baseline_pairs.items()):
            raise ValueError('Baseline includes ordinary kerning for a new layout-only glyph')
        expected_inherited = {k for k,v in baseline_pairs.items() if v and
                              any(g in newnames for g in k)}
        if any(not set(k) <= drawn_names for k in expected_inherited):
            raise ValueError('Inherited CSV includes a pair with an empty outline; cannot render its specimen')
        seen_inherited = set()
        print(f'Excluded from ordinary kerning: {len(excluded_marks)} new combining marks; {len(new_internal)} new internal glyphs.', flush=True)
        print(f'Auditing {len(new)} new spacing glyphs, {len(replacement_reps)} replacements and {len(aliases)} aliases against {len(chars)} mapped nonempty glyphs...', flush=True)
        for a, b in product(chars, repeat=2):
            if a not in affected and b not in affected:
                continue
            checked += 1
            pair = a+b
            k = key(a,b)
            cur = baseline_pairs.get(k,0)
            inherited = k in expected_inherited
            if inherited:
                seen_inherited.add(k)
                inherited_count += 1
            ia = independent_side(a,'right') or a in replacement_reps
            ib = independent_side(b,'left') or b in replacement_reps
            overhang = (a in OVERHANG and b in affected) or (b in OVERHANG and a in affected)
            independent_test = ((ia and a in affected and b in independent_refs) or
                                (ib and b in affected and a in independent_refs) or
                                (a in new and ib and b in independent_refs) or
                                (b in new and ia and a in independent_refs))
            # Check all affected pairs at the CSV baseline, not the OTF value.
            gap = geometry.gap(a,b,cur,exact=False)
            collision = gap <= 0
            collision_count += int(collision)
            zero_default = punctuation_default(a,b)
            reason = []
            if inherited:
                reason.append('inherited baseline')
            if cur and (a in replacement_reps or b in replacement_reps):
                reason.append('redrawn glyph; existing baseline pair')
            if overhang:
                reason.append('overhang test')
            if independent_test:
                reason.append('independent side test')
            if collision:
                reason.append('baseline contact/overlap')
            if not reason:
                continue
            # Zero-default directions retain the baseline unless it collides.
            # No new nonzero optical proposal is permitted in these directions.
            if zero_default:
                if collision:
                    tested = geometry.repair_contact(a,b,cur)
                    reason.append('zero-default contact; approval required')
                else:
                    tested = cur
                    reason.append('zero-default; preserve baseline')
            else:
                tested = geometry.tested(a,b)
                tested_count += 1
            if exceptions_only and tested == cur and not collision:
                continue
            if all(g in oldnames for g in k):
                reason.append('existing pair; preserve unless approved')
            cg = geometry.gap(a,b,cur)
            tg = cg if cur == tested else geometry.gap(a,b,tested)
            review.append((pair,cur,tested,gap_label(cg),gap_label(tg),'; '.join(reason),''))
        assert seen_inherited == expected_inherited
        assert checked == len(chars)**2-(len(chars)-len(affected))**2
        pages = math.ceil(len(review)/75)
        svg_files = [output_dir/(stem+f'Review-{i+1:03d}.svg') for i in range(pages)]
        check_destination([review_file, *svg_files])
        output_dir.mkdir(parents=True, exist_ok=True)
        write_csv(review_file, REVIEW_HEADER, review)
        for i,path in enumerate(svg_files):
            with path.open('x',encoding='utf-8') as stream:
                stream.write(review_svg(geometry, review[i*75:(i+1)*75], source.stem,i+1,pages))
        print(f'{checked} ordered pairs checked; {inherited_count} inherited baseline pairs; {collision_count} baseline contacts/overlaps; {tested_count} standard measurements.')
        print(f'{len(review)} review pairs; {pages} SVG pages.')
        print(review_file)
        print('Baseline CSV unchanged. No font written. Review measured values before approval. Optical and shaping review not performed.')


def approve_file(source, output_dir):
    output = output_dir/(source.stem+'-approved.csv')
    check_destination([output])
    result = {}
    seen = set()
    with source.open(encoding='utf-8-sig',newline='') as stream:
        reader = csv.reader(stream,strict=True)
        header = next(reader,None)
        if header not in (REVIEW_HEADER, LEGACY_REVIEW_HEADER):
            raise ValueError('Expected Accent-Review.csv header')
        for row in reader:
            if len(row) != len(header) or len(row[0]) != 2 or row[0] in seen:
                raise ValueError(f'Invalid or duplicate review pair on line {reader.line_num}')
            pair, raw = row[0], row[-1].strip()
            seen.add(pair)
            if not raw:
                continue
            if not re.fullmatch(r'[+-]?[0-9]+',raw) or not -32768 <= int(raw) <= 32767:
                raise ValueError(f'Invalid approved value on line {reader.line_num}')
            result[pair] = int(raw)
    if not result:
        raise ValueError('No approved review values; nothing to export')
    output_dir.mkdir(parents=True,exist_ok=True)
    write_csv(output,['pair','value'],result.items())
    print(f'{len(result)} explicitly approved pairs: {output}')


def main():
    parser = argparse.ArgumentParser(description='Generate compact kerning specimens, expand/merge CSVs, and audit new accented glyphs.')
    commands = parser.add_subparsers(dest='operation', required=True)
    test = commands.add_parser('test', help='Generate an SVG and CSV for one target character')
    test.add_argument('font', type=Path)
    test.add_argument('target', help='One mapped Unicode character')
    test.add_argument('--extended', action='store_true', help='Append mapped independent accent references')
    test.add_argument('--output-dir', type=Path, default=Path('.'))
    expand = commands.add_parser('expand', help='Expand tested or supplied CSV values through directional inheritance')
    expand.add_argument('source', type=Path, help='pair,value or pair,current,tested CSV')
    expand.add_argument('--font', type=Path, help='Discover mapped accents from this source font')
    expand.add_argument('--output-dir', type=Path, default=Path('.'))
    merge = commands.add_parser('merge', help='Merge revisions into a master pair,value CSV')
    merge.add_argument('master', type=Path, help='Master pair,value CSV')
    merge.add_argument('revisions', type=Path, help='Revised pair,value CSV')
    merge.add_argument('--output-dir', type=Path, default=Path('.'))
    audit = commands.add_parser('audit', help='Review new and replacement glyphs against a separate baseline CSV')
    audit.add_argument('font', type=Path)
    audit.add_argument('--baseline', type=Path, required=True, help='Font before accented glyph import')
    audit.add_argument('--baseline-csv', type=Path, required=True, help='Complete pair,value CSV from kern_inherit.py')
    audit.add_argument('--exceptions-only', action='store_true', help='Omit unchanged noncolliding review rows')
    audit.add_argument('--replaced', default='', help='Explicitly authorized existing characters with changed outlines or metrics, e.g. Øø$^§')
    audit.add_argument('--output-dir', type=Path, default=Path('.'))
    approve = commands.add_parser('approve', help='Export explicitly approved audit rows as pair,value')
    approve.add_argument('source', type=Path)
    approve.add_argument('--output-dir', type=Path, default=Path('.'))
    args = parser.parse_args()
    if args.operation in ('audit', 'approve'):
        try:
            if args.operation == 'audit':
                audit_file(args.font, args.baseline, args.output_dir, args.replaced,
                           baseline_csv=args.baseline_csv, exceptions_only=args.exceptions_only)
            else:
                approve_file(args.source, args.output_dir)
        except (ValueError, OSError, AssertionError, csv.Error, ImportError) as exc:
            parser.exit(1, f'ERROR: {exc}\n')
        return
    if args.operation == 'merge':
        try:
            merge_file(args.master, args.revisions, args.output_dir)
        except (ValueError, OSError, csv.Error) as exc:
            parser.exit(1, f'ERROR: {exc}\n')
        return
    if args.operation == 'expand':
        try:
            expand_file(args.source, args.output_dir, args.font)
        except (ValueError, OSError, csv.Error) as exc:
            parser.exit(1, f'ERROR: {exc}\n')
        return
    if len(args.target) != 1:
        parser.error('Target must be one Unicode character')
    output = args.output_dir / f'{args.font.stem}-Compact-U+{ord(args.target):04X}.svg'
    csv_output = output.with_suffix('.csv')
    try:
        for path in (output, csv_output):
            if path.exists() or path.is_symlink():
                raise FileExistsError(f'Output already exists: {path}')
        with TTFont(args.font) as font:
            result, measured = render(font, args.target, args.font.stem, args.extended)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        with output.open('x', encoding='utf-8') as f:
            f.write(result)
        with csv_output.open('x', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['pair', 'current', 'tested'])
            writer.writerows((a+b, cur, k) for (a, b), (cur, k) in measured.items())
    except (ValueError, OSError, AssertionError) as exc:
        parser.exit(1, f'ERROR: {exc}\n')
    print(output)
    print(csv_output)


if __name__ == '__main__':
    main()
