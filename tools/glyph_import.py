#!/usr/bin/env python3
# ================================================================
# JIMIJON GLYPH IMPORT
# Version: 1.2.0 | Modified: 2026-12-10
# ================================================================
# PURPOSE
# ADD: Import missing accented glyphs from the approved chart. Optional
# stroked letters and lowercase Eth are imported in the same build;
# only the authorized Ø/ø redraws replace existing outlines. Ð aliases Đ.
# REPLACE: Replace one explicitly selected, already mapped glyph using
# approved standalone artwork, without changing its glyph ID or cmap.
# Both workflows currently accept upright Sharp CFF1 OTFs only.
#
# REQUIREMENTS
# Activate the existing virtual environment. Requires fontTools, Shapely
# and freetype-py. Keep font_optimize.py adjacent. skia-pathops is needed
# only when separate artwork shapes touch or intersect and need unioning.
# SVG files and SVG source stored in .txt files are both accepted.
#
# COMMANDS (from Font Engineering)
#   python3 glyph_import.py add SOURCE.otf CHART.txt NEW_VERSION
#       [--stroked STROKES.txt --eth ETH.txt] [--dry-run]
# The original syntax without 'add' remains supported. --stroked and
# --eth are optional but must be supplied together. Example:
#   python3 glyph_import.py add Distribution/Jimijon-Bold-2.089.otf \
#       Jimijon-Sharp-Accented-Characters-Updated.txt 2.090 \
#       --stroked "Stroked Diacritics.txt" --eth "Lowercase Eth.txt" --dry-run
#
#   python3 glyph_import.py replace SOURCE.otf ARTWORK.txt NEW_VERSION TARGET
#       [--group ID] [--metrics standard|spacing-mark|preserve] [--dry-run]
# TARGET is a single Unicode character or U+XXXX code point. Example:
#   python3 glyph_import.py replace Distribution/Jimijon-Bold-2.091.otf \
#       "Lowercase Eth(1).txt" 2.092 U+00F0 --dry-run
# A standalone cell must have viewBox="0 0 1000 1300". The root-level
# Guides/GUIDES layer is ignored. If exactly one artwork group/path/rect
# remains, it is selected; otherwise specify its exact root-level ID with
# --group. All filled paths/rectangles within that selection are imported;
# remove construction bars or other guides from the selected artwork first.
# TARGET explicitly determines the glyph mapping, not the artwork label.
# Shared cmap glyphs, missing targets and empty source glyphs are refused.
#
# METRICS (replace only)
# standard (default): translate X to LSB 0; advance = rounded width + 50.
# spacing-mark: translate X to LSB 25; advance = rounded width + 50.
# preserve: retain the existing advance, keep the SVG's transformed X
# origin as drawn, and recalculate the LSB from the new outline. Use for
# intentional overhangs and zero-advance combining marks. This does NOT
# automatically align a new mark to the old one; prepare its X placement
# in the artwork. Zero-advance targets require explicit --metrics preserve.
# All modes retain the artwork's Y placement (font Y = 1000 - SVG Y).
# No rescaling or automatic adjustment of dependent glyphs/anchors.
#
# GEOMETRY AND METRICS (add)
# 1000 UPM; chart cells 1000 x 1300, baseline at SVG Y=1000.
# Chart: retain base advance except side-mounted caron clearance.
# Standalone letters: preserve Y placement and shape; translate X to LSB 0,
# set advance to rounded outline width + 50, including Ø/ø redraws.
# Attached marks and intersecting strokes are unioned with curve preservation.
# Existing Đ/đ and other already mapped additions are skipped.
#
# VALIDATION AND OUTPUT (both commands)
# New version must exceed the source version. --dry-run performs the same
# build and regression checks in memory without writing. Remove --dry-run
# to write the validated new OTF to Distribution/ beside font_optimize.py.
# Existing outputs are never overwritten. A dry run missing a required
# curve union is incomplete (exit 2); install skia-pathops before building.
# Original GPOS/GSUB, unrelated glyphs, mappings and existing subroutines
# are preserved. No new kern pairs, no automatic re-kerning, no independent
# optical/shaping/installation approval. Changed glyphs are rendered at
# four sizes with and without hinting; unchanged glyph rasters are compared.
# ================================================================

import argparse, io, math, re, sys, unicodedata as ud
from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as ET
from fontTools import agl
from fontTools.misc.transform import Transform
from fontTools.misc.roundTools import otRound
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
import font_optimize as opt

NS='{http://www.w3.org/2000/svg}'
AFF='{https://www.affinity.studio/}id'
IDENT=Transform()
EPS=.02
require=opt.require

def code(e, prefix=''):
    s=e.get(AFF,e.get('id',''))
    m=re.fullmatch(prefix+r'U[+-]([0-9A-Fa-f]{4,6})(?:-existing)?',s)
    require(m is not None, f'Unexpected group identity: {s}')
    return int(m[1],16)

def matrix(e):
    s=e.get('transform')
    if not s: return IDENT
    m=re.fullmatch(r'matrix\s*\(([^)]+)\)',s)
    require(m is not None, f'Unsupported transform: {s}')
    v=[float(x) for x in re.split(r'[\s,]+',m[1].strip())]
    require(len(v)==6 and all(math.isfinite(x) for x in v),f'Bad matrix: {s}')
    require(abs(v[0]*v[3]-v[1]*v[2])>1e-12,'Singular transform')
    return Transform(*v)

def contours(rec):
    out=[]; c=[]
    for op,pts in rec:
        if op=='moveTo':
            require(not c,'Unclosed path'); c=[(op,pts)]
        elif op=='closePath':
            require(c,'Empty close'); c.append((op,pts)); out.append(c); c=[]
        else:
            require(c and op in ('lineTo','curveTo','qCurveTo'),f'Unexpected operation {op}')
            c.append((op,pts))
    require(not c,'Unclosed path'); return out

def flat(c):
    pts=[]
    def cubic(a,b,d,e,depth=0):
        def dist(p):
            dx,dy=e[0]-a[0],e[1]-a[1]; n=dx*dx+dy*dy
            t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/n)) if n else 0
            return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
        if max(dist(b),dist(d))<=EPS: pts.append(e); return
        require(depth<22,'Curve subdivision failed')
        mid=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2)
        ab,bd,de=mid(a,b),mid(b,d),mid(d,e); x,y=mid(ab,bd),mid(bd,de); z=mid(x,y)
        cubic(a,ab,x,z,depth+1); cubic(z,y,de,e,depth+1)
    for op,p in c:
        if op in ('moveTo','lineTo'): pts.append(p[0])
        elif op=='curveTo': cubic(pts[-1],*p)
        elif op=='qCurveTo':
            a=pts[-1]; b,e=p
            cubic(a,tuple(x+2*(y-x)/3 for x,y in zip(a,b)),tuple(x+2*(y-x)/3 for x,y in zip(e,b)),e)
    if pts[-1]!=pts[0]: pts.append(pts[0])
    return pts

def sign(points):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]))

def shape(rec, normalize=False):
    cs=contours(rec); rings=[flat(c) for c in cs]; polys=[Polygon(p) for p in rings]
    require(all(p.is_valid and p.area>0 for p in polys),'Self-intersecting or degenerate contour')
    if normalize:
        # Each SVG element is independently filled. Normalize nesting, preserving curves.
        # Reject intersecting contours within one element; only separate elements are unioned.
        for i,p in enumerate(polys):
            for q in polys[:i]:
                require(p.disjoint(q) or p.contains(q) or q.contains(p),'Intersecting contours inside one SVG element')
        result=RecordingPen()
        for i,(c,p) in enumerate(zip(cs,polys)):
            depth=sum(q.contains(p) for j,q in enumerate(polys) if j!=i)
            # The actual SVG uses nonzero fill. Verify opposite nested winding.
            if depth:
                parents=[j for j,q in enumerate(polys) if j!=i and q.contains(p)]
                parent=min(parents,key=lambda j:polys[j].area)
                require(sign(rings[i])*sign(rings[parent])<0,'Ambiguous nested nonzero winding')
            replayRecording(c,result if (sign(rings[i])>0)==(depth%2==0) else ReverseContourPen(result))
        rec=result.value; rings=[flat(c) for c in contours(rec)]
    # Nonzero winding, including separately filled detached marks.
    faces=polygonize(unary_union([LineString(p) for p in rings]))
    def wind(r,p):
        x,y=p.x,p.y; w=0
        for a,b in zip(r,r[1:]):
            cross=(b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1])
            w+=(a[1]<=y<b[1] and cross>0)-(b[1]<=y<a[1] and cross<0)
        return w
    geom=unary_union([p for p in faces if sum(wind(r,p.representative_point()) for r in rings)])
    require(geom.is_valid and not geom.is_empty,'Invalid filled geometry')
    return rec,geom

def artwork(e,t):
    t=t.transform(matrix(e)); tag=e.tag.removeprefix(NS)
    require(not any(k in e.attrib for k in ('clip-path','mask','filter','opacity','display','visibility')), 'Unsupported paint or clipping')
    if tag=='g':
        for x in e: yield from artwork(x,t)
        return
    require(tag in ('path','rect'),f'Unsupported artwork element {tag}')
    style=e.get('style',''); require('fill:none' not in style and 'stroke:' not in style and 'fill-rule:evenodd' not in style,'Unsupported artwork style')
    p=RecordingPen(); q=TransformPen(p,t)
    if tag=='path': parse_path(e.attrib['d'],q)
    else:
        require(not ('rx' in e.attrib or 'ry' in e.attrib),'Rounded rectangle not supported')
        x,y,w,h=[float(e.get(k,'0')) for k in ('x','y','width','height')]
        require(w>0 and h>0,'Empty rectangle')
        q.moveTo((x,y)); q.lineTo((x+w,y)); q.lineTo((x+w,y+h)); q.lineTo((x,y+h)); q.closePath()
    yield shape(p.value,True)

def bounds(rec):
    p=BoundsPen(None); replayRecording(rec,p); return p.bounds

def near(a,b,tol=.06):
    return a.boundary.hausdorff_distance(b.boundary)<=tol and a.symmetric_difference(b).area<=tol*(a.length+b.length)

def load_chart(path):
    r=ET.parse(path).getroot(); require(r.tag==NS+'svg','Not SVG')
    layers={x.get('id'):x for x in r if x.tag==NS+'g'}
    require('Characters' in layers and 'Guides' in layers,'Missing named layers')
    g=layers['Guides']; a=layers['Characters']; guides={}; groups={}
    for e in g:
        if e.tag!=NS+'g': continue
        cp=code(e,'Guide-'); require(cp not in guides,'Duplicate guide')
        t=matrix(r).transform(matrix(g)).transform(matrix(e)); rect=e.find(NS+'rect')
        require(rect is not None and tuple(float(rect.get(k,'0')) for k in ('x','y','width','height'))==(0,0,1000,1300),'Invalid cell dimensions')
        require(tuple(t)[:4]==(1,0,0,1),'Guide must be translation only')
        guides[cp]=t
    for e in a:
        require(e.tag==NS+'g','Unexpected Characters child'); cp=code(e)
        require(cp not in groups,'Duplicate glyph group'); groups[cp]=e
    require(groups.keys()==guides.keys(),'Guide and glyph inventories disagree')
    return groups,guides,matrix(r).transform(matrix(a))

def join_parts(parts,ch,dry_run):
    require(parts,f'{ch}: empty artwork')
    intended=unary_union([g for _,g in parts]); rec=[op for r,_ in parts for op in r]
    touch=any(g.distance(h)<1e-6 for i,(_,g) in enumerate(parts) for _,h in parts[:i]); deferred=False
    if touch:
        try: import pathops
        except ImportError:
            require(dry_run,'Attached outlines need skia-pathops; install it before building')
            deferred=True
        else:
            p=pathops.Path(); replayRecording(rec,p.getPen()); p=pathops.simplify(p,clockwise=False)
            q=RecordingPen(); p.draw(q); rec,merged=shape(q.value,True)
            require(near(intended,merged),f'{ch}: curve union changed visible geometry')
    return rec,intended,deferred,touch


def load_standalone(stroked,eth):
    """Read exact approved artwork, ignoring the named guide layer."""
    root=ET.parse(stroked).getroot()
    require(root.tag==NS+'svg' and root.get('viewBox')=='0 0 1000 1300','Invalid stroked SVG cell')
    layers=[e for e in root if e.get('id')=='Stroked-Diacritics']
    require(len(layers)==1,'Missing unique Stroked-Diacritics layer')
    layer=layers[0]; transform=matrix(root).transform(matrix(layer))
    groups={}
    for e in layer:
        ch=e.get('id','')
        require(len(ch)==1 and ch not in groups,f'Invalid stroked glyph ID: {ch}')
        groups[ch]=(e,transform)
    require(set(groups)==set('ĐđĦħŁłØø'),'Unexpected stroked glyph inventory')
    root=ET.parse(eth).getroot()
    require(root.tag==NS+'svg' and root.get('viewBox')=='0 0 1000 1300','Invalid Eth SVG cell')
    shapes=[e for e in root if e.get('id')!='GUIDES']
    require(len(shapes)==1 and shapes[0].get('id')=='ð','Expected one lowercase Eth outline')
    groups['ð']=(shapes[0],matrix(root))
    return groups


def extract_standalone(ch,e,transform,dry_run):
    parts=list(artwork(e,Transform(1,0,0,-1,0,1000).transform(transform)))
    rec,intended,deferred,touch=join_parts(parts,ch,dry_run)
    x0,y0,x1,y1=bounds(rec)
    from shapely.affinity import translate
    pen=RecordingPen(); replayRecording(rec,TransformPen(pen,Transform(1,0,0,1,-x0,0)))
    return pen.value,translate(intended,xoff=-x0),otRound(x1-x0)+50,0,deferred,touch


def replacement_code(value):
    """Resolve an explicitly requested Unicode character or U+XXXX."""
    if len(value)==1:
        cp=ord(value)
    else:
        m=re.fullmatch(r'U\+([0-9A-Fa-f]{4,6})',value,re.IGNORECASE)
        require(m is not None,'TARGET must be one character or U+XXXX')
        cp=int(m[1],16)
    require(0<=cp<=0x10FFFF and not 0xD800<=cp<=0xDFFF,'Invalid Unicode scalar')
    return cp


def load_replacement(path,group=None):
    """Select one standalone artwork object, never a guide layer."""
    root=ET.parse(path).getroot()
    require(root.tag==NS+'svg' and root.get('viewBox')=='0 0 1000 1300',
            'Expected standalone SVG cell with viewBox 0 0 1000 1300')
    items=[e for e in root if e.get('id','').casefold()!='guides'
           and e.tag in {NS+'g',NS+'path',NS+'rect'}]
    if group is not None: items=[e for e in items if e.get('id')==group]
    require(len(items)==1,'Expected one artwork object; use --group with its exact root-level ID')
    return items[0],matrix(root)


def extract_replacement(cp,e,t,font,cmap,metrics,dry_run):
    """Convert artwork to font coordinates and apply the selected metric policy."""
    ch=chr(cp); name=cmap[cp]; oldadv,_=font['hmtx'][name]
    require(opt.outline(font,name)[1] is not None,'Cannot replace an empty source glyph')
    require(oldadv!=0 or metrics=='preserve','Zero-advance target requires --metrics preserve')
    parts=list(artwork(e,Transform(1,0,0,-1,0,1000).transform(t)))
    rec,geom,deferred,touch=join_parts(parts,ch,dry_run)
    x0,y0,x1,y1=bounds(rec)
    if metrics=='preserve':
        return rec,geom,oldadv,otRound(x0),deferred,touch
    require(metrics in ('standard','spacing-mark'),'Unknown metric policy')
    lsb=25 if metrics=='spacing-mark' else 0
    dx=lsb-x0
    from shapely.affinity import translate
    pen=RecordingPen(); replayRecording(rec,TransformPen(pen,Transform(1,0,0,1,dx,0)))
    return pen.value,translate(geom,xoff=dx),otRound(x1-x0)+50,lsb,deferred,touch


def extract(cp,e,guide,layer,font,cmap,dry_run):
    ch=chr(cp); base=ud.normalize('NFD',ch)[0]; require(ord(base) in cmap,f'No base for {ch}')
    roots=[x for x in e if x.get(AFF,x.get('id','')).endswith('-base')]
    require(len(roots)==1,f'{ch}: missing unique base group')
    b=roots[0]; global_t=layer.transform(matrix(e)); bt=global_t.transform(matrix(b)); cell=guide.inverse().transform(bt)
    require(tuple(cell)[:4]==(1,0,0,-1) and abs(cell.dy-1000)<.01 and 0<=cell.dx<=1000,f'{ch}: base origin or scale changed')
    # Use the base's font origin, not its outer bounds or the left edge of the cell.
    to_font=Transform(1,0,0,-1,-bt.dx,bt.dy)
    t=to_font.transform(global_t)
    base_parts=list(artwork(b,t)); base_geom=unary_union([g for _,g in base_parts]); base_glyph=cmap[ord(base)]
    if base=='i' and '\u0304' in ud.normalize('NFD',ch): base_glyph=cmap[0x131]
    p=RecordingPen(); font.getGlyphSet()[base_glyph].draw(p); _,ref=shape(p.value)
    require(near(base_geom,ref),f'{ch}: SVG base differs from {base_glyph} in source; review required')
    parts=list(artwork(e,to_font.transform(layer))); require(len(parts)>=2,f'{ch}: no separate mark')
    rec,intended,deferred,touch=join_parts(parts,ch,dry_run)
    x0,y0,x1,y1=bounds(rec); adv=font['hmtx'][base_glyph][0]
    if cp in {0x010F,0x013D,0x013E,0x0165}: adv=max(adv,otRound(x1)+50)
    lsb=otRound(x0)
    return rec,intended,adv,lsb,deferred,touch

def run(source,svg,new,dry_run=False,stroked=None,eth=None,*,target=None,group=None,metrics="standard"):
    """Build and validate either an addition or a single authorized replacement."""
    require(target is None or (stroked is None and eth is None),"Replacement cannot use addition options")
    require((stroked is None)==(eth is None),'Supply --stroked and --eth together')
    inputs=[svg]+([stroked,eth] if stroked is not None else [])
    before=source.read_bytes(); input_bytes={p:p.read_bytes() for p in inputs}
    font=opt.load(before); original=opt.load(before); old=opt.source_version(font,source)
    require(opt.version_key(new)>opt.version_key(old),'New version must exceed old version')
    require(font['head'].unitsPerEm==1000 and font['post'].formatType==3 and font['post'].italicAngle==0 and font['name'].getDebugName(6)=='Jimijon-Bold','Expected upright Sharp 1000-UPM OTF')
    opt.check_optimizable(font); opt.check_dependencies()
    require(set(font.reader.keys())<={'head','hhea','maxp','OS/2','name','cmap','post','CFF ','GPOS','GSUB','hmtx','GDEF','kern'},'Unexpected font tables')
    output=opt.output_path(source.stem[:-len(old)]+new+'.otf',True)
    if not dry_run: opt.check_destination(output,source,*inputs)
    cmap=font.getBestCmap(); old_order=font.getGlyphOrder()[:]; order=old_order[:]
    require(all(t.isUnicode() and t.format in (4,12) and t.cmap==cmap for t in font['cmap'].tables),'Unsupported or differing cmap subtables')
    top=opt.top(font); cs=top.CharStrings; require(cs.charStringsAreIndexed,'Expected indexed CFF')
    pending={}; deferred=[]; joined=[]; skipped=[]; replaced=set(); aliases={}
    def install(cp, extracted, replace=False):
        rec,geom,adv,lsb,wait,touch=extracted
        name=cmap[cp] if replace else agl.UV2AGL.get(cp,f'uni{cp:04X}')
        require(replace or name not in order,f'Unmapped glyph name already exists: {name}')
        require(0<=adv<=65535 and -32768<=lsb<=32767,'Invalid metric')
        pen=T2CharStringPen(None if adv==top.Private.defaultWidthX else adv-top.Private.nominalWidthX,None,roundTolerance=0)
        replayRecording(rec,pen); char=pen.getCharString(top.Private,font['CFF '].cff.GlobalSubrs)
        if replace:
            cs.charStringsIndex[cs.charStrings[name]]=char
            replaced.add(name)
        else:
            cs.charStrings[name]=len(cs.charStringsIndex); cs.charStringsIndex.append(char); top.charset.append(name); order.append(name)
        font['hmtx'][name]=(adv,lsb); pending[cp]=(name,geom,adv,lsb)
        if wait: deferred.append(chr(cp))
        if touch: joined.append(chr(cp))
        print(f'U+{cp:04X} {chr(cp)} {name}: advance {adv}, LSB {lsb}' + (' [replace]' if replace else ''),flush=True)
    if target is None:
        groups,guides,layer=load_chart(svg)
        for cp,e in groups.items():
            if cp in cmap: skipped.append(cp); continue
            install(cp,extract(cp,e,guides[cp],layer,font,cmap,dry_run))
    else:
        cp=replacement_code(target)
        require(cp in cmap,f'U+{cp:04X} is not mapped in the source; use add for additions')
        require(sum(n==cmap[cp] for n in cmap.values())==1,
                'Shared source glyph would change another character')
        e,t=load_replacement(svg,group)
        install(cp,extract_replacement(cp,e,t,font,cmap,metrics,dry_run),True)
    if stroked is not None:
        standalone=load_standalone(stroked,eth)
        require(all(ord(ch) in cmap for ch in 'ĐđØø'),'Expected existing Đ đ Ø ø in source')
        require(0x00D0 not in cmap or cmap[0x00D0]==cmap[0x0110],'Existing Ð maps to a different glyph')
        for ch,(e,t) in standalone.items():
            cp=ord(ch); replace=ch in 'Øø'
            if cp in cmap and not replace: skipped.append(cp); continue
            if replace:
                require(sum(n==cmap[cp] for n in cmap.values())==1,f'{ch}: shared source glyph would change another character')
            install(cp,extract_standalone(ch,e,t,dry_run),replace)
        if 0x00D0 not in cmap: aliases[0x00D0]=cmap[0x0110]
    require(pending or aliases,'No changes; no version created')
    font.setGlyphOrder(order); top.numGlyphs=len(order); font['maxp'].numGlyphs=len(order)
    for table in font['cmap'].tables: table.cmap.update({**{cp:x[0] for cp,x in pending.items()},**aliases})
    top.recalcFontBBox(); font['head'].xMin,font['head'].yMin,font['head'].xMax,font['head'].yMax=top.FontBBox
    require(font['head'].yMax<=font['OS/2'].usWinAscent and -font['head'].yMin<=font['OS/2'].usWinDescent,'New glyph exceeds existing clipping metrics')
    font['hhea'].recalc(font)
    if target is None:
        os2=font['OS/2']; oldbits=os2.getUnicodeRanges(); os2.recalcUnicodeRanges(font); os2.setUnicodeRanges(oldbits|os2.getUnicodeRanges()); os2.updateFirstAndLastCharIndex(font)
    font['head'].fontRevision=float(new); top.version=new
    for n in font['name'].names:
        if n.nameID in (3,5): n.string=opt.revise_name(n.toUnicode(),old,new).encode(n.getEncoding())
    changed={'head','hhea','name','CFF ','hmtx'}
    if target is None: changed.update({'maxp','OS/2','cmap'})
    for tag in font.reader.keys():
        if tag not in changed:
            raw=DefaultTable(tag); raw.data=font.reader[tag]; font[tag]=raw
    buf=io.BytesIO(); font.save(buf); result=buf.getvalue()
    v=opt.load(result); vt=opt.top(v)
    require(v.getGlyphOrder()==order,'Glyph order changed')
    expected=dict(original.getBestCmap()); expected.update({**{cp:x[0] for cp,x in pending.items()},**aliases})
    require(all(t.cmap==expected for t in v['cmap'].tables),'Incorrect Unicode mappings')
    require(set(v.reader.keys())==set(original.reader.keys()),'Table set changed')
    for tag in original.reader.keys():
        if tag not in changed: require(v.reader[tag]==original.reader[tag],f'{tag} changed')
    require(opt.name_records(v)==opt.name_records(original,old,new) and vt.version==new and abs(v['head'].fontRevision-float(new))<=1/65536,'Version or metadata mismatch')
    require(opt.subroutine_counts(v)==opt.subroutine_counts(original),'Existing CFF subroutines changed')
    require(vt.Private.rawDict==opt.top(original).Private.rawDict,'Private dict changed')
    for a,b in zip(original['CFF '].cff.GlobalSubrs,v['CFF '].cff.GlobalSubrs): require(a.bytecode==b.bytecode,'Global subroutine changed')
    old_top=opt.top(original)
    for a,b in zip(getattr(old_top.Private,'Subrs',[]),getattr(vt.Private,'Subrs',[])):
        require(a.bytecode==b.bytecode,'Local subroutine changed')
    for name in old_order:
        if name in replaced: continue
        require(vt.CharStrings[name].bytecode==old_top.CharStrings[name].bytecode,f'Original charstring bytes changed: {name}')
        require(v['hmtx'][name]==original['hmtx'][name] and opt.outline(v,name)==opt.outline(original,name),f'Existing glyph changed: {name}')
    for cp,(name,geom,adv,lsb) in pending.items():
        rec,_,width=opt.outline(v,name); _,actual=shape(rec)
        require(near(geom,actual),f'{name}: serialized geometry changed')
        require(width==adv and v['hmtx'][name]==(adv,lsb),f'{name}: incorrect width or LSB')
    # Check all old glyph rasters and exercise all new glyphs at display sizes.
    import freetype
    a,b=freetype.Face.from_bytes(before),freetype.Face.from_bytes(result)
    require(a.num_glyphs==len(old_order) and b.num_glyphs==len(order),'FreeType glyph count mismatch')
    def bitmap(face,i,flags):
        face.load_glyph(i,flags); g=face.glyph; m=g.metrics; p=g.bitmap
        return (g.bitmap_left,g.bitmap_top,p.width,p.rows,p.pitch,p.pixel_mode,p.num_grays,g.advance.x,g.advance.y, m.width,m.height,m.horiBearingX,m.horiBearingY,m.horiAdvance,m.vertBearingX,m.vertBearingY,m.vertAdvance,bytes(p.buffer))
    for extra in (0,freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_NO_AUTOHINT):
        for size in (12,24,48,96):
            a.set_pixel_sizes(0,size); b.set_pixel_sizes(0,size); flags=freetype.FT_LOAD_RENDER|extra
            for i,name in enumerate(old_order):
                if name in replaced: bitmap(b,i,flags); continue
                require(bitmap(a,i,flags)==bitmap(b,i,flags),f'Existing raster differs: {name} at {size}px')
            for i in range(len(old_order),len(order)): bitmap(b,i,flags)
    require(source.read_bytes()==before and all(p.read_bytes()==data for p,data in input_bytes.items()),'Input changed during build')
    preserved=len(old_order)-len(replaced)
    print(f'PASS: {len(skipped)} existing artwork entries skipped; {len(order)-len(old_order)} glyphs added; {len(replaced)} replaced; {len(aliases)} Unicode aliases added.')
    print(f'PASS: {len(order)} glyphs; {len(expected)} encoded characters; {preserved} original glyphs and {preserved*8} original raster comparisons preserved.')
    print('PASS: original Unicode mappings, GPOS/GSUB, unrelated tables and CFF subroutines preserved; new outlines and metrics verified.')
    print('Attached mark joins:', ' '.join(joined) or 'none')
    print('Not tested: optical spacing, full collision audit, application installation and text shaping. No new kern pairs.')
    if deferred:
        print('INCOMPLETE DRY RUN: curve unions not performed (skia-pathops unavailable): '+' '.join(deferred))
        sys.exit(2)
    if dry_run: print('Dry run only — no font written.'); return
    opt.write_output(output,result)

def main(argv=None):
    """Parse explicit subcommands while retaining the original add syntax."""
    args=list(sys.argv[1:] if argv is None else argv)
    if args and args[0] not in ('add','replace','-h','--help'):
        args.insert(0,'add')
    p=argparse.ArgumentParser(description='Import or replace approved Jimijon Sharp glyph artwork.',
        epilog='Original add syntax without the add subcommand is also supported. See add --help and replace --help.')
    subs=p.add_subparsers(dest='command',required=True)
    a=subs.add_parser('add',help='Add missing accented characters and optional stroked letters/Eth')
    r=subs.add_parser('replace',help='Replace one existing mapped glyph without changing its glyph ID or mappings')
    for sub in (a,r):
        sub.add_argument('source',type=Path,help='Versioned upright Sharp CFF OTF')
        sub.add_argument('svg',type=Path,help='Approved SVG or SVG source in a TXT file')
        sub.add_argument('version',help='New independent version, e.g. 2.092')
        sub.add_argument('--dry-run',action='store_true',help='Build and validate in memory; do not write an OTF')
    a.add_argument('--stroked',type=Path,help='Stroked letters artwork; requires --eth')
    a.add_argument('--eth',type=Path,help='Lowercase Eth artwork; requires --stroked')
    r.add_argument('target',help='Existing Unicode character or U+XXXX code point')
    r.add_argument('--group',help='Exact root-level artwork object ID, required if multiple objects remain')
    r.add_argument('--metrics',choices=('standard','spacing-mark','preserve'),default='standard',
                   help='standard: 0/50; spacing-mark: 25/25; preserve: keep advance and artwork X origin (required for zero-advance marks)')
    a=p.parse_args(args)
    try:
        run(a.source,a.svg,a.version,a.dry_run,getattr(a,'stroked',None),getattr(a,'eth',None),
            target=getattr(a,'target',None),group=getattr(a,'group',None),metrics=getattr(a,'metrics','standard'))
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr); sys.exit(1)


if __name__=='__main__':
    main()
