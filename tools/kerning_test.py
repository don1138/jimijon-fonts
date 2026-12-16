#!/usr/bin/env python3
# ================================================================
# JIMIJON KERNING SPECIMEN
# Version: 1.1.1 | Modified: 2026-12-15
# ================================================================
#
# PURPOSE
#
# Generates SVG and CSV kerning tests for a selected character
# against 73 reference characters in both directions.
#
# REQUIREMENTS
#
# Dependencies: fontTools, Shapely 2+, NumPy.
# Keep kern_build.py and font_optimize.py beside this script.
# Activate the existing virtual environment before running.
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 kerning_test.py SOURCE.otf TARGET
#
# Example:
#
#   python3 kerning_test.py Distribution/JimijonStubbed-Bold-2.017.otf J
#   python3 kerning_test.py Distribution/JimijonStubbed-Bold-2.017.otf "ﬆ"
#
# Quote shell-sensitive characters, such as '?'.
#
# Outputs:
#   SVG — Visual kerning specimen.
#   CSV — Current and measured kerning values.
#
# Option:
#   --output-dir DIRECTORY    Specify output directory.
#
# Default output directory: current working directory.
# Output filenames remain Stubbed-specific.
#
# ================================================================
# WORKFLOW
# ================================================================
#
# 1. Run the kerning test for the selected character.
# 2. Review the SVG specimen and corresponding CSV.
# 3. Enter approved pairs and values in PAIRS.csv.
# 4. Apply approved values using kern_build.py:
#
#   python3 kern_build.py SOURCE.otf PAIRS.csv NEW_VERSION --optimize
#
# ================================================================
# MEASUREMENT AND REVIEW
# ================================================================
#
# Reference characters: 73, tested in both directions.
# Measurement: winding-aware geometry; 50-unit clearance.
#
# Current — Existing kerning value stored in the font.
# Tested  — Geometrically measured kerning value.
# Red     — Difference between current and tested values.
#
# Measured values require optical review and approval.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Does not modify the source font.
# - Supports explicit CFF GPOS kerning pairs only.
# - Never automatically applies measured kerning values.
#
# ================================================================

import xml.etree.ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
from shapely.affinity import translate
import numpy as np
import csv
import math
import string
import html
import pathlib
import argparse
from collections import Counter
parser = argparse.ArgumentParser(description="Generate a 73-reference Jimijon kerning specimen using winding-aware collision geometry.")
parser.add_argument('font', type=pathlib.Path)
parser.add_argument('target', help='One Unicode reference character')
parser.add_argument('--output-dir', type=pathlib.Path, default=pathlib.Path('.'))
args = parser.parse_args()
font = TTFont(args.font)
gs = font.getGlyphSet()
cmap = font.getBestCmap()
metrics = font['hmtx'].metrics
version = font['CFF '].cff.topDictIndex[0].version
ref = string.ascii_uppercase+string.ascii_lowercase+string.digits+',.…\'"‘’“”?¿'
assert len(ref) == 73


class Flatten(BasePen):
    def __init__(self): super().__init__(gs); self.rings = []; self.pts = []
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


self_test()


def geom(ch):
    p = Flatten()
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


assert len(args.target) == 1 and ord(args.target) in cmap, 'Target must be one mapped character'
target = args.target
g = {ch: geom(ch) for ch in dict.fromkeys(ref+target)}
expanded = {ch: exteriors(a.buffer(25, quad_segs=64)) for ch, a in g.items()}
original = {ch: exteriors(a) for ch, a in g.items()}
paths = {}
for ch in g:
    pen = SVGPathPen(gs)
    gs[cmap[ord(ch)]].draw(pen)
    paths[ch] = pen.getCommands()
from kern_build import read_pairs
current = read_pairs(font)


def measure(a, b):
    adv = metrics[cmap[ord(a)]][0]
    cur = current.get((cmap[ord(a)], cmap[ord(b)]), 0)
    raw = contact(expanded[a], expanded[b])-adv
    k = round(raw) if math.isfinite(raw) else 0
    bare = contact(original[a], original[b])-adv
    ga = g[a]
    gb = translate(g[b], xoff=adv+cur)
    tb = translate(g[b], xoff=adv+k)
    return [a+b, cur, k, round(raw, 4) if math.isfinite(raw) else "", round(ga.distance(gb), 4), round(ga.intersection(gb).area, 4), round(ga.distance(tb), 4), round(bare, 4) if math.isfinite(bare) else "", 'yes' if a in ',.…\'"‘’“”' or b in ',.…\'"‘’“”' else 'no']


rows = [measure(a, b) for r in ref for a, b in [(target, r), (r, target)]]
slug = target if target in string.ascii_uppercase+string.digits else ('lowercase-'+target if target in string.ascii_lowercase else f'U+{ord(target):04X}')
args.output_dir.mkdir(parents=True, exist_ok=True)
base = args.output_dir / f'Stubbed-{version}-Kern-{slug}'
assert not pathlib.Path(str(base)+'.csv').exists() and not pathlib.Path(str(base)+'.svg').exists(), 'Output already exists'
with pathlib.Path(str(base)+'.csv').open('w', encoding='utf8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Pair', 'Current', 'Tested', 'UnroundedTested', 'CurrentClearance', 'CurrentOverlapArea', 'TestedClearance', 'UnexpandedContactKern', 'PunctuationReviewRequired'])
    w.writerows(rows)
height = 64+150*len(ref)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="{height}" viewBox="0 0 1540 {height}">', '<rect width="100%" height="100%" fill="white"/>']
for i in range(1, len(ref), 2):
    svg.append(f'<rect x="0" y="{64+150*i}" width="1540" height="150" fill="#EFEFED"/>')
svg += [f'<text x="24" y="32" font-family="Arial, sans-serif" font-size="24" font-weight="bold" fill="#101010">{html.escape(font["name"].getDebugName(4) or args.font.stem)} {version} — {html.escape(target)} kerning test</text>', f'<text x="24" y="52" font-family="Arial, sans-serif" font-size="14" fill="#101010">73 references · 50-unit geometric clearance · Tested values shown · Left: {html.escape(target)} + reference / Right: reference + {html.escape(target)}</text>']
for j, m in enumerate(rows):
    i, col = divmod(j, 2)
    pair, cur, k = m[:3]
    a, b = pair
    x = 770*col
    y = 64+150*i
    colr = '#800000' if cur != k else '#101010'
    weight = 'bold' if cur != k else 'normal'
    adv = metrics[cmap[ord(a)]][0]
    svg.extend([f'<g id="row-{i+1}-{col+1}"><text x="{x+24}" y="{y+22}" font-family="Arial, sans-serif" font-size="16" font-weight="{weight}" fill="{colr}">{html.escape(pair)} current {cur:+d} tested {k:+d}</text>', f'<g fill="{colr}" fill-rule="nonzero" transform="translate({x+310} {y+133}) scale(.12 -.12)"><path d="{paths[a]}"/><path transform="translate({adv+k} 0)" d="{paths[b]}"/></g></g>'])
svg.append('</svg>')
pathlib.Path(str(base)+'.svg').write_text('\n'.join(svg), encoding='utf8')
uniq = {m[0]: m for m in rows}
print('rows/unique', len(rows), len(uniq))
print('nonzero / abs>=10 / current overlaps', sum(m[2] != 0 for m in uniq.values()), sum(abs(m[2]) >= 10 for m in uniq.values()), sum(m[5] > 0 for m in uniq.values()))
assert len(ET.parse(pathlib.Path(str(base)+'.svg')).findall('.//{http://www.w3.org/2000/svg}path')) == 292
print('verified', pathlib.Path(str(base)+'.svg').stat().st_size, pathlib.Path(str(base)+'.csv').stat().st_size)
