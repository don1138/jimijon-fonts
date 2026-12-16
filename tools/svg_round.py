#!/usr/bin/env python3
# ================================================================
# JIMIJON SVG CORNER ROUNDING
# Version: 1.2.2 | Modified: 2026-12-10
# ================================================================
# PURPOSE
# Prepare Stubbed and Rounded vector artwork without modifying fonts.
# Round eligible convex exterior corners with one cubic Bezier fillet
# per corner. Preserve interior corners, counters and smooth curves.
# Curved edges meeting at a sharp corner can be trimmed at the tangent
# point; the retained portion of each original Bezier is unchanged.
#
# REQUIREMENTS
# Python 3.10+; fontTools, Shapely, lxml (pip install fonttools shapely lxml).
# Run from Font Engineering using SVG artwork in source_svgs/.
# Both .svg and SVG source stored in .txt files are accepted.
#
# COMMANDS
#   python3 svg_round.py "source_svgs/Lowercase Eth.txt" --radius stubbed
#   python3 svg_round.py "source_svgs/Lowercase Eth.txt" --radius rounded
#   python3 svg_round.py "source_svgs/Lowercase Eth.txt" --radius 100 --preview --strict
# Preset or numeric radius   Fallback sequence     Output suffix
# stubbed / 25 (default)     none                  -stubbed.svg
# rounded / 50               25                    -rounded.svg
# 100 (example)              50, then 25           -r100.svg
# Other positive numeric radii use -r<RADIUS>.svg and try the smaller
# members of the fixed 50, 25 sequence in descending order.
# Outputs are saved beside the source; --output selects a different SVG.
# Strip a trailing -sanded (case-insensitive) from the source stem before
# adding the output suffix. Example: Latin Core-sanded.txt becomes
# Latin Core-rounded.svg. Explicit --output paths are used unchanged.
# --dry-run prints the decisions and validates geometry; writes nothing.
# --preview writes a separate NAME-*-corners.svg with labeled source
# nodes and the rounded result. Never import this annotated review file.
# --list lists all sharp corner IDs and positions without writing.
#
# SELECTION AND EXCEPTIONS
# Corner IDs P1.C1.N1 refer to path, contour, and anchor (1-based).
# IDs refer to the ORIGINAL artwork; re-list if the source is edited.
#   --exclude P1.C1.N3 P1.C1.N4  Leave these corners unchanged.
#   --only P1.C1.N3 P1.C1.N4     Round only these sharp corners.
#   --corner P1.C1.N3=25          Set an individual radius (repeatable).
# --only explicitly permits selected concave/counter corners as well.
# Automatic mode never rounds counter or concave corners. Overrides do
# not implicitly select such corners. Use --only for that purpose.
# Automatic fallbacks are 50 and 25, strictly below the primary radius.
# --fallback RADIUS replaces the automatic sequence with one smaller
# positive radius (legacy option). --no-fallback disables all retries.
# Both options work with presets or numeric radii; they are exclusive.
# A 75-unit terminal cannot fit two 50-unit fillets. Reduce both eligible
# ends of a conflicting segment together to a common smaller radius,
# using actual tangent trim lengths, including angled edges. Recheck
# shared edges after each retry. Explicit --corner radii are fixed.
# No unrequested intermediate radii are invented. Every reduced corner
# is reported with its original and final radius. Unresolved conflicts
# are blocked. Path-level topology failures reject the affected path
# rather than guessing which corner should be reduced.
# --strict refuses output if any selected corner fails. The primary radius
# still determines the filename suffix; fallback does not change the style.
#
# GEOMETRY AND SAFETY
# Radius is in SVG viewBox units (Jimijon cells use font-unit geometry).
# Preserve canvas, group IDs, transforms, fills, guide layers and origin.
# Ignore IDs named GUIDES and IDs ending in _REFERENCE (case-insensitive),
# including their entire subtrees. Preserve these elements in output
# without rounding, corner indexing or preview annotations. Example:
# Ogonek_REFERENCE is alignment geometry, not a glyph outline.
# Re-list corner IDs for sources containing newly excluded references.
# Supported: closed paths (line, quadratic, cubic), plain rectangles,
# polygons; circles/ellipses are left intact. Affinity matrix transforms
# and standard SVG affine transforms are resolved before measurement.
# Existing SVG arc commands in paths, clipping, masks, strokes, open
# contours and ambiguous intersecting/nested outlines are not supported.
# Exact zero-length straight segments are ignored for corner indexing.
# Changes are checked for self-intersections and changed contour nesting.
# The 90-degree fillet is a standard cubic approximation to a circle,
# not an exact circular arc: tangent handles = r * 4/3 * tan(pi/8).
# Outputs require optical review; this is not a font production command.
# Never overwrite source, existing output or preview files.
# ================================================================

import argparse
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from lxml import etree as ET
from shapely.geometry import Polygon
from shapely.ops import unary_union

NS = 'http://www.w3.org/2000/svg'
SVG = '{' + NS + '}'
ID = re.compile(r'P[1-9]\d*\.C[1-9]\d*\.N[1-9]\d*\Z')
NUM = r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?'
EPS = 1e-8
FLAT = 0.015  # subdivision tolerance, in viewBox units
SMOOTH = math.radians(0.5)  # preserve near-tangent original joints


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number_list(s):
    nums = re.findall(NUM, s)
    require(not re.sub(NUM, '', s).strip(' ,\t\r\n'), f'Invalid numbers: {s}')
    result = [float(v) for v in nums]
    require(all(map(math.isfinite, result)), 'Nonfinite coordinate')
    return result


def matrix(s):
    """Compose SVG transform functions in SVG order."""
    t = Transform()
    if not s:
        return t
    pattern = re.compile(r'([A-Za-z]+)\s*\(([^()]*)\)')
    require(not pattern.sub('', s).strip(' ,\t\r\n'), f'Unsupported transform: {s}')
    for m in pattern.finditer(s):
        name, v = m[1], number_list(m[2])
        if name == 'matrix' and len(v) == 6:
            a = Transform(*v)
        elif name == 'translate' and len(v) in (1, 2):
            a = Transform().translate(v[0], v[1] if len(v) == 2 else 0)
        elif name == 'scale' and len(v) in (1, 2):
            a = Transform().scale(v[0], v[-1])
        elif name == 'rotate' and len(v) in (1, 3):
            a = Transform()
            if len(v) == 3:
                a = a.translate(v[1], v[2])
            a = a.rotate(math.radians(v[0]))
            if len(v) == 3:
                a = a.translate(-v[1], -v[2])
        elif name == 'skewX' and len(v) == 1:
            a = Transform().skew(math.radians(v[0]), 0)
        elif name == 'skewY' and len(v) == 1:
            a = Transform().skew(0, math.radians(v[0]))
        else:
            raise ValueError(f'Unsupported transform: {m[0]}')
        t = t.transform(a)
    require(abs(t.xx * t.yy - t.xy * t.yx) > 1e-12, 'Singular transform')
    return t


def point(t, z):
    return complex(*t.transformPoint((z.real, z.imag)))


def cross(a, b):
    return (a.conjugate() * b).imag


def unit(z):
    require(abs(z) > EPS, 'Undefined tangent')
    return z / abs(z)


def angle(a, b):
    return math.atan2(cross(a, b), (a.conjugate() * b).real)


def split(p, t):
    """de Casteljau subdivision; retains exact Bezier shape."""
    left, right = [p[0]], [p[-1]]
    while len(p) > 1:
        p = tuple(a + (b - a) * t for a, b in zip(p, p[1:]))
        left.append(p[0]); right.append(p[-1])
    return tuple(left), tuple(reversed(right))


def at(p, t):
    return split(p, t)[0][-1]


def tangent(p, t):
    d = tuple(b - a for a, b in zip(p, p[1:]))
    v = at(d, t)
    if abs(v) <= EPS and t in (0, 1):
        # Handle coincident endpoint control points without changing them.
        v = next((q - p[0] for q in p[1:] if abs(q-p[0]) > EPS), 0) if t == 0 else next((p[-1] - q for q in reversed(p[:-1]) if abs(p[-1]-q) > EPS), 0)
    return unit(v)


def trim(p, a, b):
    require(0 <= a < b <= 1, 'Invalid segment trim')
    if a == 0 and b == 1:
        return p
    left = split(p, b)[0] if b != 1 else p
    return split(left, a / b)[1] if a else left


def flatten(p, depth=0):
    """Adaptive subdivision for topology checks, never for output geometry."""
    v = p[-1] - p[0]
    def distance(q):
        t = max(0, min(1, ((q-p[0]).conjugate()*v).real / abs(v)**2)) if abs(v)>EPS else 0
        return abs(q-p[0]-v*t)
    if len(p) == 2 or max(distance(q) for q in p[1:-1]) <= FLAT:
        return [p[0], p[-1]]
    require(depth < 24, 'Curve subdivision limit')
    a,b = split(p, .5)
    return flatten(a, depth+1)[:-1] + flatten(b, depth+1)


def polygon(contour):
    z = [v for p in contour for v in flatten(p)[:-1]]
    return Polygon([(v.real,v.imag) for v in z])


def topology(contours, rule):
    """Return polygons, enclosing contour IDs and filled geometry."""
    polys = [polygon(c) for c in contours]
    require(all(p.is_valid and p.area > 0 for p in polys), 'Self-intersecting or degenerate contour')
    parents = []
    for i,p in enumerate(polys):
        nested = []
        for j,q in enumerate(polys):
            if i == j: continue
            if q.contains(p) and q.boundary.disjoint(p.boundary):
                nested.append(j)
            elif not (p.contains(q) and p.boundary.disjoint(q.boundary)):
                require(p.disjoint(q), 'Touching or intersecting contours; union artwork first')
        parents.append(tuple(sorted(nested)))
    if rule == 'nonzero':
        for i,ps in enumerate(parents):
            if ps:
                j=min(ps,key=lambda n:polys[n].area)
                require(polys[i].exterior.is_ccw != polys[j].exterior.is_ccw, 'Nested contours have ambiguous nonzero fill')
    geom = unary_union([p.difference(unary_union([polys[j] for j,ps in enumerate(parents) if i in ps and len(ps)==len(parents[i])+1])) for i,p in enumerate(polys) if len(parents[i])%2==0])
    return polys, parents, geom


def read_contours(d,t):
    require(not re.search(r'[Aa]', d), 'SVG arcs in paths are unsupported; export as Beziers')
    pen=RecordingPen(); parse_path(d,pen)
    out=[]; c=None; start=prev=None
    for op,pts in pen.value:
        p=tuple(point(t,complex(*x)) for x in pts)
        require(all(math.isfinite(x.real) and math.isfinite(x.imag) for x in p),'Nonfinite path coordinate')
        if op=='moveTo':
            require(c is None,'Open contour'); c=[]; start=prev=p[0]
        elif op in ('lineTo','curveTo','qCurveTo'):
            require(c is not None,'Missing moveTo')
            if op != 'lineTo' or p[0] != prev:
                c.append((prev,*p))
            prev=p[-1]
        elif op=='closePath':
            require(c and prev is not None,'Empty contour')
            if abs(prev-start)>EPS: c.append((prev,start))
            require(len(c)>=2,'Degenerate contour')
            out.append(c); c=None
        else: raise ValueError('Open contour; close artwork before rounding')
    require(out and c is None,'No closed contour')
    return out


def shape_path(e):
    tag=ET.QName(e).localname
    if tag=='path': return e.get('d','')
    if tag=='rect':
        if float(e.get('rx','0')) or float(e.get('ry','0')): return None
        x,y,w,h=(float(e.get(k,'0')) for k in ('x','y','width','height'))
        require(w>0 and h>0,'Empty rectangle')
        return f'M{x},{y} L{x+w},{y} L{x+w},{y+h} L{x},{y+h} Z'
    if tag=='polygon':
        v=number_list(e.get('points','')); require(len(v)>=6 and len(v)%2==0,'Invalid polygon')
        return 'M'+' L'.join(f'{x},{y}' for x,y in zip(v[::2],v[1::2]))+' Z'
    return None


@dataclass
class Corner:
    id: str
    node: complex
    turn: float
    kind: str
    incoming: tuple
    outgoing: tuple
    radius: float = 0
    status: str = 'preserved'
    solution: tuple | None = None
    fixed_radius: bool = False
    fallback_from: float | None = None


@dataclass
class Artwork:
    element: object
    transform: Transform
    contours: list
    rule: str
    parents: list
    geom: object
    corners: list = field(default_factory=list)


def scan(root):
    result=[]
    def walk(e,t,style):
        if not isinstance(e.tag,str): return
        tag=ET.QName(e).localname
        element_id=e.get('id','').casefold()
        if element_id=='guides' or element_id.endswith('_reference') or tag in ('title','desc','metadata','defs'):
            return
        require(e.tag.startswith(SVG),f'Unsupported element: {e.tag}')
        style=dict(style)
        for k in ('stroke','fill','fill-rule','display','visibility','opacity','clip-path','mask','filter'):
            if k in e.attrib: style[k]=e.get(k)
        for decl in e.get('style','').split(';'):
            if ':' in decl:
                k,v=decl.split(':',1); style[k.strip()]=v.strip()
        if style.get('display')=='none' or style.get('visibility')=='hidden': return
        require(all(style.get(k,'none')=='none' for k in ('clip-path','mask','filter','stroke')),f'Unsupported stroke/clip/mask/filter on {e.get("id",tag)}')
        require(not e.get('class'), 'CSS classes are unsupported; inline artwork styles first')
        t=t.transform(matrix(e.get('transform')))
        if tag in ('svg','g'):
            require(e is root or tag=='g','Nested SVG viewports are unsupported')
            for child in e: walk(child,t,style)
            return
        require(tag in ('path','rect','polygon','circle','ellipse'),f'Unsupported artwork element: {tag}')
        require(style.get('fill','black')!='none','Unfilled artwork')
        d=shape_path(e)
        if d is None: return  # intact circles, ellipses, rounded rectangles
        rule=style.get('fill-rule','nonzero'); require(rule in ('nonzero','evenodd'),'Unsupported fill rule')
        cs=read_contours(d,t); ps,parents,geom=topology(cs,rule)
        art=Artwork(e,t,cs,rule,parents,geom)
        pi=len(result)+1
        for ci,c in enumerate(cs):
            corners=[]
            for i,p in enumerate(c):
                prev=c[i-1]
                turn=angle(tangent(prev,1),tangent(p,0))
                if abs(turn)<SMOOTH:
                    corners.append(None); continue
                exterior = len(parents[ci])%2==0
                convex = (turn>0)==ps[ci].exterior.is_ccw
                kind='exterior' if exterior and convex else ('concave' if exterior else 'counter')
                corners.append(Corner(f'P{pi}.C{ci+1}.N{i+1}',p[0],turn,kind,prev,p))
            art.corners.append(corners)
        result.append(art)
    walk(root,Transform(),{})
    return result


def offset(p,t,r,side):
    return at(p,t)+1j*side*r*tangent(p,t)


def guess_parameter(p,d,from_end):
    # Arc-length approximation is used only as a starting guess.
    n=64; samples=[at(p,i/n) for i in range(n+1)]
    if from_end: samples.reverse()
    for i,(a,b) in enumerate(zip(samples,samples[1:])):
        length=abs(b-a)
        if d<=length and length>EPS:
            t=(i+d/length)/n
            return 1-t if from_end else t
        d-=length
    return 0.001 if from_end else .999


def solve(c):
    """Find equal-radius offset intersection; exact line-line case."""
    p,q,r=c.incoming,c.outgoing,c.radius
    side=1 if c.turn>0 else -1
    require(abs(c.turn)<math.pi-1e-5,'Cusp cannot fit a finite tangent fillet')
    d=r*math.tan(abs(c.turn)/2)
    if len(p)==len(q)==2:
        t=1-d/abs(p[1]-p[0]); u=d/abs(q[1]-q[0])
        require(0<=t<1 and 0<u<=1,'Radius exceeds an adjoining edge')
    else:
        # Numerical solution for original Beziers; trim via de Casteljau.
        # Accept only a verified offset intersection within both segments.
        t,u=guess_parameter(p,d,True),guess_parameter(q,d,False)
        def f(t,u): return offset(p,t,r,side)-offset(q,u,r,side)
        def deriv(a,x):
            lo=max(0,x-1e-5); hi=min(1,x+1e-5)
            return (offset(a,hi,r,side)-offset(a,lo,r,side))/(hi-lo)
        for _ in range(60):
            z=f(t,u)
            if abs(z)<1e-7: break
            a,b=deriv(p,t),-deriv(q,u); det=cross(a,b)
            require(abs(det)>1e-10,'Curved junction has no stable tangent solution')
            dt,du=cross(-z,b)/det,cross(a,-z)/det
            for k in range(20):
                h=2**-k; nt,nu=t+dt*h,u+du*h
                if 0<=nt<=1 and 0<=nu<=1 and abs(f(nt,nu))<abs(z):
                    t,u=nt,nu; break
            else: raise ValueError('Radius does not fit curved junction')
        require(abs(f(t,u))<1e-6 and t<1-EPS and u>EPS,'No verified tangent solution')
    a,b=at(p,t),at(q,u); v,w=tangent(p,t),tangent(q,u)
    require(abs((a+1j*side*r*v)-(b+1j*side*r*w))<1e-5,'Fillet center mismatch')
    sweep=angle(v,w)
    require(side*sweep>SMOOTH and abs(sweep)<math.pi-1e-5,'Invalid fillet sweep')
    h=r*4/3*math.tan(abs(sweep)/4)
    return t,u,(a,a+v*h,b-w*h,b)


def build_contour(c, corners):
    out=[]
    for i,p in enumerate(c):
        a=corners[i]; b=corners[(i+1)%len(c)]
        start=a.solution[1] if a and a.solution else 0
        end=b.solution[0] if b and b.solution else 1
        if a and a.solution: out.append(a.solution[2])
        if end-start>EPS: out.append(trim(p,start,end))
        else: require(abs(at(p,start)-at(p,end))<1e-5,'Overlapping trims')
    return out


def attempt_corner(c):
    """Try the requested radius; retain the reason if no verified fit exists."""
    c.solution=None
    try:
        c.solution=solve(c)
        c.status='rounded'
        if c.fallback_from is not None:
            c.status+=f' (fallback {c.fallback_from:g} -> {c.radius:g})'
    except ValueError as e:
        c.status='blocked: '+str(e)
        if c.fallback_from is not None:
            c.status+=f' (fallback {c.fallback_from:g} -> {c.radius:g} failed)'


def shared_conflicts(corners, estimate_failed=False):
    """Find conflicting trims along the SAME original edge, in either direction.

    Before retrying, a failed line-line solve still has a known theoretical
    trim on its straight edges. Use that to detect paired reductions even
    when the other adjoining edge was too short. Never estimate curved
    trims: those require an actual verified tangent solution.
    """
    def trim_parameter(c, outgoing):
        if c.solution:
            return c.solution[1 if outgoing else 0]
        if (estimate_failed and c.status.startswith('blocked') and
                len(c.incoming)==len(c.outgoing)==2 and
                abs(c.turn)<math.pi-1e-5):
            edge=c.outgoing if outgoing else c.incoming
            fraction=c.radius*math.tan(abs(c.turn)/2)/abs(edge[-1]-edge[0])
            return fraction if outgoing else 1-fraction
        return None
    conflicts={}
    for i,a in enumerate(corners):
        b=corners[(i+1)%len(corners)]
        if not a or not b: continue
        x,y=trim_parameter(a,True),trim_parameter(b,False)
        if x is not None and y is not None and x>y+EPS:
            conflicts.setdefault(a.id,[]).append(b.id)
            conflicts.setdefault(b.id,[]).append(a.id)
    return conflicts


def process(art, fallbacks=()):
    """Try a finite descending radius sequence; keep explicit overrides fixed."""
    for corners in art.corners:
        selected=[c for c in corners if c and c.status=='selected']
        for c in selected:
            attempt_corner(c)
        adjustable={c.id:c for c in selected if not c.fixed_radius}
        while fallbacks:
            conflicts=shared_conflicts(corners,estimate_failed=True)
            # Plan each retry simultaneously, not by processing one end of
            # a terminal before the other. Conflict components share a
            # radius whenever possible, even after earlier reductions.
            next_radius={key:next((r for r in fallbacks if r<c.radius),None)
                         for key,c in adjustable.items()}
            retry={key:r for key,r in next_radius.items() if r is not None and
                   (adjustable[key].status.startswith('blocked') or key in conflicts)}
            if not retry: break
            visited=set()
            for key in conflicts:
                if key not in adjustable or key in visited: continue
                component=set(); stack=[key]
                while stack:
                    node=stack.pop()
                    if node in component or node not in adjustable: continue
                    component.add(node); stack.extend(conflicts.get(node,()))
                visited.update(component)
                if not component.intersection(retry): continue
                # A member already at the lowest radius can keep it while
                # the other ends catch up. Fixed overrides are not members.
                target=min(retry.get(k,adjustable[k].radius) for k in component)
                for k in component:
                    if target<adjustable[k].radius: retry[k]=target
            for key,r in retry.items():
                c=adjustable[key]
                if c.fallback_from is None: c.fallback_from=c.radius
                c.radius=r
                attempt_corner(c)
        # Any remaining conflicting trims are blocked together; manual
        # radius overrides are never altered to force a fit.
        conflicts=shared_conflicts(corners)
        for c in selected:
            if c.id in conflicts:
                c.solution=None
                c.status='blocked: insufficient shared edge with '+', '.join(conflicts[c.id])
                if c.fallback_from is not None:
                    c.status+=f' (fallback {c.fallback_from:g} -> {c.radius:g} failed)'
    cs=[build_contour(c,k) for c,k in zip(art.contours,art.corners)]
    # Check each path as a whole. An invalid candidate is rejected, never
    # silently emitted or repaired. This also catches counter breaches.
    try:
        _,parents,geom=topology(cs,art.rule)
        require(parents==art.parents,'Contour nesting changed')
        selected=[c for k in art.corners for c in k if c and c.solution]
        if selected and all(c.kind=='exterior' for c in selected):
            require(geom.difference(art.geom.buffer(2*FLAT)).area<1e-5,'Exterior rounding adds material outside source')
    except ValueError as e:
        for k in art.corners:
            for c in k:
                if c and c.solution:
                    c.solution=None; c.status='blocked: path validation: '+str(e)
                    if c.fallback_from is not None:
                        c.status+=f' (fallback {c.fallback_from:g} -> {c.radius:g} rejected)'
        return art.contours
    return cs


def fmt(x):
    # Avoid rounding to integer font units; enough precision for Affinity.
    return format(0.0 if x==0 else x,'.16g')


def path_data(contours,t):
    inv=t.inverse()
    def xy(z):
        z=point(inv,z); return f'{fmt(z.real)},{fmt(z.imag)}'
    out=[]
    for c in contours:
        out.append('M'+xy(c[0][0]))
        for p in c:
            out.append({2:'L',3:'Q',4:'C'}[len(p)]+' '.join(xy(x) for x in p[1:]))
        out.append('Z')
    return ' '.join(out)


def replace_path(art, cs):
    e=art.element
    d=path_data(cs,art.transform)
    # Reparse serialized curves before saving. Confirm nesting and that
    # all serialized controls are unchanged within floating-point error.
    reread=read_contours(d,art.transform)
    require(len(cs)==len(reread),'Serialized contour count changed')
    for a,b in zip(cs,reread):
        require(len(a)==len(b),'Serialized segment count changed')
        for p,q in zip(a,b):
            require(len(p)==len(q) and all(abs(x-y)<1e-6 for x,y in zip(p,q)),'Serialized control point changed')
    _,parents,_=topology(reread,art.rule); require(parents==art.parents,'Serialized nesting changed')
    if ET.QName(e).localname!='path':
        e.tag=SVG+'path'
        for k in ('x','y','width','height','rx','ry','points'): e.attrib.pop(k,None)
    e.set('d',d)


def preview(root,corners):
    """Add visible labels in viewBox coordinates, separate from artwork."""
    layer=ET.SubElement(root,SVG+'g',id='ROUNDING-PREVIEW')
    root_t=matrix(root.get('transform'))
    if root_t!=Transform(): layer.set('transform','matrix('+','.join(fmt(x) for x in root_t.inverse())+')')
    for i,c in enumerate(corners):
        x,y=c.node.real,c.node.imag
        color='#138342' if c.solution else ('#c0392b' if c.status.startswith('blocked') else '#777777')
        ET.SubElement(layer,SVG+'circle',cx=fmt(x),cy=fmt(y),r='5',fill=color,stroke='#ffffff',**{'stroke-width':'1'})
        text=ET.SubElement(layer,SVG+'text',x=fmt(x+9),y=fmt(y-8-12*(i%3)),fill=color,**{'font-family':'sans-serif','font-size':'12','stroke':'#ffffff','stroke-width':'2','paint-order':'stroke'})
        text.text=c.id+(f' r{c.radius:g}' if c.solution else '')


def run(args):
    require(args.fallback is None or args.fallback<args.radius,'--fallback must be smaller than --radius')
    fallbacks=() if args.no_fallback else ((args.fallback,) if args.fallback is not None else tuple(r for r in (50,25) if r<args.radius))
    print(f'Primary radius {args.radius:g}; fallback sequence: '+(' -> '.join(f'{r:g}' for r in fallbacks) or 'none'))
    source=args.source; before=source.read_bytes()
    parser=ET.XMLParser(resolve_entities=False,no_network=True,load_dtd=False,remove_blank_text=False)
    tree=ET.parse(str(source),parser); root=tree.getroot()
    require(root.tag==SVG+'svg','Expected SVG document')
    vb=number_list(root.get('viewBox','')); require(len(vb)==4 and vb[2]>0 and vb[3]>0,'Explicit positive viewBox required')
    arts=scan(root)
    corners=[c for a in arts for k in a.corners for c in k if c]
    known={c.id:c for c in corners}; overrides={}
    for spec in args.corner:
        key,sep,val=spec.partition('='); require(sep and key not in overrides,f'Invalid or duplicate override: {spec}')
        overrides[key]=positive_radius(val)
    only=set(args.only or []); exclude=set(args.exclude or [])
    require(not only&exclude,'A corner cannot be both selected and excluded')
    require(set(overrides).isdisjoint(exclude),'Cannot override an excluded corner')
    require(not only or set(overrides)<=only,'Overrides must refer to selected corners')
    for key in only|exclude|set(overrides): require(key in known,f'Unknown sharp corner ID: {key}; use --list')
    for c in corners:
        if c.id not in exclude and (c.id in only if only else c.kind=='exterior'):
            c.radius=overrides.get(c.id,args.radius); c.status='selected'
            c.fixed_radius=c.id in overrides
        else: c.status='preserved: '+('excluded' if c.id in exclude else c.kind)
    require(all(known[key].status=='selected' for key in overrides),'Override targets a preserved corner; use --only explicitly')
    if not args.list:
        for a in arts:
            cs=process(a,fallbacks)
            if any(c and c.solution for k in a.corners for c in k): replace_path(a,cs)
    for c in corners:
        print(f'{c.id:14} X={c.node.real:10.3f} Y={c.node.imag:10.3f} {c.kind:9} turn={math.degrees(c.turn):7.2f}°'+(f' r={c.radius:g}' if c.radius else '')+f'  {c.status}')
    if args.list: return
    rounded=sum(c.solution is not None for c in corners); blocked=sum(c.status.startswith('blocked') for c in corners)
    print(f'Validated {len(arts)} artwork path(s): {rounded} rounded; {blocked} blocked; {len(corners)-rounded-blocked} sharp corners preserved. Smooth joints untouched.')
    if fallbacks:
        attempted=sum(c.fallback_from is not None for c in corners)
        accepted=sum(c.fallback_from is not None and c.solution is not None for c in corners)
        print(f'Fallbacks: {accepted} rounded; {attempted-accepted} blocked after fallback.')
        for r in fallbacks:
            count=sum(c.fallback_from is not None and c.solution is not None and c.radius==r for c in corners)
            print(f'  Final fallback radius {r:g}: {count} rounded.')
    if blocked: print('REVIEW REQUIRED: blocked corners remain original. Use --list and explicit --corner overrides, or --exclude. No further radius reductions.')
    require(not (args.strict and blocked),'Strict mode: blocked corner(s); no files written')
    require(source.read_bytes()==before,'Source changed during processing')
    if args.dry_run: print('Dry run only — no files written.'); return
    suffix={25:'stubbed',50:'rounded'}.get(args.radius,'r'+fmt(args.radius))
    stem=re.sub(r'-sanded$', '', source.stem, flags=re.IGNORECASE)
    out=args.output or source.with_name(stem+'-'+suffix+'.svg')
    require(out.suffix.lower()=='.svg','Output must have .svg extension')
    prev=out.with_name(out.stem+'-corners.svg') if args.preview else None
    outputs=[out]+([prev] if prev else [])
    for p in outputs:
        require(p.resolve()!=source.resolve() and not p.exists(),f'Refusing to overwrite {p}')
        require(p.parent.is_dir(),f'Output directory does not exist: {p.parent}')
    # Serialize all outputs before creating files; exclusive writes prevent
    # accidental overwrites even if a file appears during processing.
    data=[ET.tostring(tree,encoding='UTF-8',xml_declaration=True)]
    if prev:
        preview(root,corners); data.append(ET.tostring(tree,encoding='UTF-8',xml_declaration=True))
    written=[]
    try:
        for p,b in zip(outputs,data):
            with p.open('xb') as f:
                written.append(p); f.write(b)
    except Exception:
        for p in written: p.unlink()
        raise
    for p in outputs: print(p)
    print('Source artwork and fonts untouched. Optical/Affinity review not performed.')


def positive_radius(s):
    try: v=float(s)
    except ValueError: raise argparse.ArgumentTypeError('Radius must be a positive number')
    if not math.isfinite(v) or v<=0: raise argparse.ArgumentTypeError('Radius must be finite and positive')
    return v


def primary_radius(s):
    """Resolve named production presets or a positive numeric radius."""
    presets={'stubbed':25.0,'rounded':50.0}
    if s.casefold() in presets: return presets[s.casefold()]
    return positive_radius(s)


def main():
    p=argparse.ArgumentParser(description='Round eligible Jimijon SVG corners; preserve source artwork.',epilog='GUIDES and IDs ending in _REFERENCE are preserved without rounding (including descendants; case-insensitive). Use --list to identify original artwork anchor IDs. No font is modified.')
    p.add_argument('source',type=Path,help='SVG or SVG-source TXT file')
    p.add_argument('--radius',type=primary_radius,default=25.0,metavar='PRESET|RADIUS',help='stubbed (25, default), rounded (50), or positive number in viewBox units; automatically try smaller radii from 50, 25')
    fallback=p.add_mutually_exclusive_group()
    fallback.add_argument('--fallback',type=positive_radius,metavar='RADIUS',help='Replace the automatic sequence with one smaller radius; never reduce explicit corner overrides')
    fallback.add_argument('--no-fallback',action='store_true',help='Disable automatic radius reductions')
    p.add_argument('--only',nargs='+',metavar='ID',help='Round only listed sharp nodes, including explicit interior selections')
    p.add_argument('--exclude',nargs='+',metavar='ID',help='Preserve listed sharp nodes')
    p.add_argument('--corner',action='append',default=[],metavar='ID=RADIUS',help='Override radius for a selected node; repeat as needed')
    p.add_argument('--list',action='store_true',help='List original sharp corners, no output')
    p.add_argument('--dry-run',action='store_true',help='Calculate and validate, no output')
    p.add_argument('--preview',action='store_true',help='Also write separately labeled review SVG')
    p.add_argument('--strict',action='store_true',help='Fail if any selected corner is blocked')
    p.add_argument('--output',type=Path,help='Explicit new .svg path; default beside source with trailing -sanded replaced by the radius suffix')
    p.add_argument('--version',action='version',version='svg_round.py 1.2.2')
    args=p.parse_args()
    try: run(args)
    except (Exception,) as e:
        print('ERROR: '+str(e),file=sys.stderr); return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
