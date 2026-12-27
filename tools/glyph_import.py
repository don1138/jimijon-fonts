#!/usr/bin/env python3
# ================================================================
# JIMIJON GLYPH IMPORT
# Version: 2.0.0 | Modified: 2026-12-26
# ================================================================
# PURPOSE
# Import approved artwork into versioned upright Jimijon CFF1 OTFs.
# Legacy add and replace commands remain compatible. The generic import
# and batch commands use explicit targets, operation and metric policies.
#
# STANDARD ARTWORK
# A standalone cell has viewBox="0 0 1000 1300", font origin (0,1000),
# and one artwork object, optionally accompanied by a Guides layer.
# For a multi-cell chart use root-level Characters and Guides groups.
# Each Characters child is a named glyph group, e.g. Sanded-U-0161.
# Each has an identically positioned Guide-Sanded-U-0161 group under
# Guides with a rect x=0 y=0 width=1000 height=1300. Cell and guide
# transforms must be translations only; paths are local to the cell.
# Outlines are filled paths/rects, one SVG unit per font unit.
# Label and guide contents are never imported. Color has no meaning.
#
# COMMANDS (activate the existing virtual environment first)
#   python3 glyph_import.py replace SOURCE.otf ART.svg VERSION U+0161 \
#     --group Sanded-U-0161 --metrics preserve --dry-run
#   python3 glyph_import.py import SOURCE.otf ART.svg VERSION U+0161 \
#     --operation replace --group Sanded-U-0161 --metrics preserve --dry-run
#   python3 glyph_import.py batch CONFIG.json --dry-run
# Remove --dry-run only after review; writes validated OTFs to Distribution/.
# No sources or previous outputs are overwritten. A batch builds and
# validates every font in memory before writing any output.
#
# JSON CONFIGURATION (paths relative to the JSON file; absolute also valid)
# {"schema_version":1,"jobs":[
#   {"source":"Distribution/Font-Bold-2.001.otf","artwork":"chart.svg",
#    "version":"2.002","glyphs":[
#       {"target":"U+0161","group":"Sanded-U-0161",
#        "operation":"replace","metrics":"preserve"}]}]}
# For additions use operation=add; a preserve add additionally requires
# explicit advance (integer font units). Standard/spacing-mark metrics
# remain supported. Legacy add syntax is retained for older accent charts.
#
# REQUIREMENTS: fontTools, Shapely, freetype-py, adjacent font_optimize.py.
# skia-pathops required only if separate artwork shapes touch/intersect.
# Validation includes exact unaffected glyphs, layout and raster comparisons.
# Optical spacing, shaping and application installation remain separate.
# ================================================================

import argparse, io, json, math, re, sys, unicodedata as ud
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


def glyph_group_id(e):
    return e.get('id','')


def load_normalized_chart(path):
    root=ET.parse(path).getroot()
    require(root.tag==NS+'svg','Not SVG')
    layers={}
    for e in root:
        if e.tag==NS+'g' and e.get('id') in ('Characters','Guides'):
            require(e.get('id') not in layers,'Duplicate chart layer')
            layers[e.get('id')]=e
    require(set(layers)=={'Characters','Guides'},'Expected Characters and Guides layers')
    def translation(t):
        require(tuple(t)[:4]==(1,0,0,1),'Cell/guide transform must be translation only')
        return t
    root_t=translation(matrix(root))
    ct=translation(root_t.transform(matrix(layers['Characters'])))
    gt=translation(root_t.transform(matrix(layers['Guides'])))
    chars={}; guides={}
    for e in layers['Characters']:
        gid=glyph_group_id(e)
        require(e.tag==NS+'g' and re.fullmatch(r'(?:[A-Za-z0-9]+-)?U[-+][0-9A-Fa-f]{4,6}',gid),
                f'Invalid glyph group: {gid}')
        require(gid not in chars,f'Duplicate glyph group: {gid}')
        chars[gid]=(e,translation(ct.transform(matrix(e))))
    for e in layers['Guides']:
        if e.tag!=NS+'g': continue
        gid=glyph_group_id(e)
        require(gid.startswith('Guide-'),f'Unexpected guide group: {gid}')
        gid=gid[6:]
        require(gid not in guides,f'Duplicate guide: {gid}')
        rects=[r for r in e if r.tag==NS+'rect']
        require(len(rects)==1,'Expected one cell rectangle')
        rect=rects[0]
        require(tuple(float(rect.get(k,'0')) for k in ('x','y','width','height'))==(0,0,1000,1300)
                and matrix(rect)==IDENT, f'{gid}: invalid cell rectangle')
        guides[gid]=translation(gt.transform(matrix(e)))
    require(chars and chars.keys()==guides.keys(),'Glyph and guide inventories disagree')
    for gid,(e,t) in chars.items():
        require(t==guides[gid],f'{gid}: glyph origin differs from cell guide')
    # artwork() applies matrix(e) itself. Invert the verified guide cell
    # translation here, leaving the cell's local coordinates unchanged.
    return {gid:(e,t.inverse().transform(ct)) for gid,(e,t) in chars.items()}


DESIGNS={'Jimijon-Bold':'Sharp','JimijonRounded-Bold':'Rounded',
         'JimijonSanded-Bold':'Sanded','JimijonStubbed-Bold':'Stubbed'}


def select_artwork(path,group,cp,font):
    root=ET.parse(path).getroot()
    if any(e.get('id')=='Characters' and e.tag==NS+'g' for e in root):
        require(isinstance(group,str) and group,'Chart import requires explicit group')
        groups=load_normalized_chart(path)
        require(group in groups,f'Artwork group not found: {group}')
        m=re.fullmatch(r'(?:(?P<variant>[A-Za-z0-9]+)-)?U[-+](?P<cp>[0-9A-Fa-f]{4,6})',group)
        require(m and int(m['cp'],16)==cp,'Artwork group Unicode differs from target')
        require(not m['variant'] or m['variant']==DESIGNS[font['name'].getDebugName(6)],
                'Artwork group variant differs from source font')
        return groups[group]
    return load_replacement(path,group)


def extract_import(cp,e,t,font,cmap,metrics,dry_run,*,replace=True,advance=None):
    ch=chr(cp)
    if replace:
        name=cmap[cp]; oldadv,_=font['hmtx'][name]
        require(opt.outline(font,name)[1] is not None,'Cannot replace an empty source glyph')
        require(oldadv!=0 or metrics=='preserve','Zero-advance target requires --metrics preserve')
        require(advance is None,'Replacement may not specify advance')
    else:
        require(advance is None or metrics=='preserve','Explicit advance requires preserve metrics')
        require(metrics!='preserve' or (type(advance) is int and 0<=advance<=65535),
                'Add with preserve metrics requires explicit integer advance')
        oldadv=advance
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


def extract_replacement(cp,e,t,font,cmap,metrics,dry_run):
    return extract_import(cp,e,t,font,cmap,metrics,dry_run)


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

def run(source,svg,new,dry_run=False,stroked=None,eth=None,*,target=None,group=None,metrics="standard",entries=None,collect=False):
    """Build and validate one font; optionally return validated bytes without writing."""
    require((target is None and entries is None) or (stroked is None and eth is None),"Explicit imports cannot use legacy addition options")
    require(entries is None or target is None,"Use entries or target, not both")
    require((stroked is None)==(eth is None),'Supply --stroked and --eth together')
    inputs=[svg]+([stroked,eth] if stroked is not None else [])
    before=source.read_bytes(); input_bytes={p:p.read_bytes() for p in inputs}
    font=opt.load(before); original=opt.load(before); old=opt.source_version(font,source)
    require(opt.version_key(new)>opt.version_key(old),'New version must exceed old version')
    require(font['head'].unitsPerEm==1000 and font['post'].formatType==3 and font['post'].italicAngle==0 and font['name'].getDebugName(6) in DESIGNS,'Expected upright Jimijon 1000-UPM OTF')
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
        # Quantize absolute coordinates to the CFF 16.16 grid before
        # delta encoding; independently rounded deltas can accumulate
        # microscopic gaps at otherwise exactly closed contours.
        quantized=[(op,tuple((otRound(x*65536)/65536,otRound(y*65536)/65536)
                             for x,y in pts)) for op,pts in rec]
        replayRecording(quantized,pen); char=pen.getCharString(top.Private,font['CFF '].cff.GlobalSubrs)
        if replace:
            cs.charStringsIndex[cs.charStrings[name]]=char
            replaced.add(name)
        else:
            cs.charStrings[name]=len(cs.charStringsIndex); cs.charStringsIndex.append(char); top.charset.append(name); order.append(name)
        font['hmtx'][name]=(adv,lsb); pending[cp]=(name,geom,adv,lsb)
        if wait: deferred.append(chr(cp))
        if touch: joined.append(chr(cp))
        print(f'U+{cp:04X} {chr(cp)} {name}: advance {adv}, LSB {lsb}' + (' [replace]' if replace else ''),flush=True)
    if entries is not None:
        require(isinstance(entries,list) and entries,'Empty glyph entries')
        for entry in entries:
            require(isinstance(entry,dict) and set(entry)<={'target','group','operation','metrics','advance'},'Invalid glyph entry keys')
            require({'target','operation','metrics'}<=set(entry),'Entry needs target, operation and metrics')
            cp=replacement_code(entry['target']); require(cp not in pending,'Duplicate target')
            operation=entry['operation']; policy=entry['metrics']
            require(operation in ('add','replace') and policy in ('standard','spacing-mark','preserve'),'Invalid operation or metrics')
            replace=operation=='replace'
            require((cp in cmap)==replace,
                    f'U+{cp:04X}: '+('not mapped; use add' if replace else 'already mapped; use replace'))
            if replace:
                require(sum(n==cmap[cp] for n in cmap.values())==1,'Shared source glyph would change another character')
            e,t=select_artwork(svg,entry.get('group'),cp,font)
            install(cp,extract_import(cp,e,t,font,cmap,policy,dry_run,
                                      replace=replace,advance=entry.get('advance')),replace)
    elif target is None:
        groups,guides,layer=load_chart(svg)
        for cp,e in groups.items():
            if cp in cmap: skipped.append(cp); continue
            install(cp,extract(cp,e,guides[cp],layer,font,cmap,dry_run))
    else:
        cp=replacement_code(target)
        require(cp in cmap,f'U+{cp:04X} is not mapped in the source; use add for additions')
        require(sum(n==cmap[cp] for n in cmap.values())==1,
                'Shared source glyph would change another character')
        e,t=select_artwork(svg,group,cp,font)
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
    additions=len(order)!=len(old_order) or bool(aliases)
    if additions:
        os2=font['OS/2']; oldbits=os2.getUnicodeRanges(); os2.recalcUnicodeRanges(font); os2.setUnicodeRanges(oldbits|os2.getUnicodeRanges()); os2.updateFirstAndLastCharIndex(font)
    font['head'].fontRevision=float(new); top.version=new
    for n in font['name'].names:
        if n.nameID in (3,5): n.string=opt.revise_name(n.toUnicode(),old,new).encode(n.getEncoding())
    changed={'head','hhea','name','CFF ','hmtx'}
    if additions: changed.update({'maxp','OS/2','cmap'})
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
    if dry_run: print('Dry run only — no font written.')
    if collect: return output,result
    if not dry_run: opt.write_output(output,result)

def batch(config,dry_run):
    def pairs(items):
        result={}
        for k,v in items:
            require(k not in result,f'Duplicate JSON key: {k}')
            result[k]=v
        return result
    before=config.read_bytes()
    data=json.loads(before,object_pairs_hook=pairs)
    require(isinstance(data,dict) and set(data)=={'schema_version','jobs'} and type(data['schema_version']) is int and data['schema_version']==1,'Invalid configuration schema')
    require(isinstance(data['jobs'],list) and data['jobs'],'No jobs')
    inputs={config.resolve()}; plans=[]; sources=set(); outputs=set()
    for job in data['jobs']:
        require(isinstance(job,dict) and set(job)=={'source','artwork','version','glyphs'},'Each job requires source, artwork, version, glyphs')
        source=(config.parent/job['source']).resolve(); svg=(config.parent/job['artwork']).resolve()
        require(source not in sources,'Only one job per source font')
        sources.add(source); inputs.update((source,svg))
        plans.append((source,svg,job['version'],job['glyphs']))
    snapshots={p:p.read_bytes() for p in inputs}
    results=[]
    for source,svg,version,glyphs in plans:
        print(f'\n=== {source.name} ===',flush=True)
        output,result=run(source,svg,version,dry_run,entries=glyphs,collect=True)
        resolved=output.resolve()
        require(resolved not in outputs and resolved not in inputs,'Duplicate or conflicting output')
        outputs.add(resolved); results.append((output,result))
    require(all(p.read_bytes()==b for p,b in snapshots.items()),'Batch input changed during build')
    print(f'PASS: all {len(results)} batch jobs validated.')
    if dry_run: return
    for output,_ in results: opt.check_destination(output,*inputs)
    written=[]
    try:
        for output,result in results:
            opt.write_output(output,result); written.append(output)
    except BaseException:
        for output in written: output.unlink()
        raise


def replace_stubbed_notdef(source, destination, dry_run=False):
    """Apply G01 only to a kerned Stubbed master, preserving its revision."""
    import io
    import math
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.ttLib import TTFont
    source, destination = Path(source), Path(destination)
    font = TTFont(source, recalcTimestamp=False)
    ps = font['name'].getDebugName(6)
    if ps not in ('JimijonStubbed-Bold', 'JimijonStubbed-BoldOblique') or font['hmtx']['.notdef'][0] != 550:
        raise ValueError('Expected original Stubbed fallback')
    top = font['CFF '].cff.topDictIndex[0]
    shear = math.tan(math.radians(10)) if ps.endswith('Oblique') else 0
    raw = T2CharStringPen(450-top.Private.nominalWidthX, None, roundTolerance=0)
    pen = TransformPen(raw, (1, 0, shear, 1, 0, 0))
    k = 25 * 4 * (math.sqrt(2)-1)/3
    pen.moveTo((25,0))
    pen.lineTo((375,0))
    pen.curveTo((375+k,0),(400,25-k),(400,25))
    pen.lineTo((400,508))
    pen.curveTo((400,508+k),(375+k,533),(375,533))
    pen.lineTo((25,533))
    pen.curveTo((25-k,533),(0,508+k),(0,508))
    pen.lineTo((0,25))
    pen.curveTo((0,25-k),(25-k,0),(25,0))
    pen.closePath()
    pen.moveTo((50,50))
    pen.lineTo((50,483))
    pen.lineTo((350,483))
    pen.lineTo((350,50))
    pen.closePath()
    top.CharStrings['.notdef'] = raw.getCharString(top.Private, font['CFF '].cff.GlobalSubrs)
    bounds = BoundsPen(None)
    font.getGlyphSet()['.notdef'].draw(bounds)
    font['hmtx']['.notdef'] = (450, round(bounds.bounds[0]))
    data = io.BytesIO()
    font.save(data)
    result = TTFont(io.BytesIO(data.getvalue()), checkChecksums=2)
    original = TTFont(source)
    assert result.getGlyphOrder() == original.getGlyphOrder()
    assert result.getBestCmap() == original.getBestCmap()
    for tag in original.reader.keys():
        if tag not in ('CFF ', 'head', 'hmtx', 'hhea'):
            assert original.reader[tag] == result.reader[tag], tag
    before, after = original.getGlyphSet(), result.getGlyphSet()
    for name in original.getGlyphOrder():
        a, b = RecordingPen(), RecordingPen()
        before[name].draw(a)
        after[name].draw(b)
        if name == '.notdef':
            assert after[name].width == 450 and result['hmtx'][name][0] == 450
            assert result['CFF '].cff.topDictIndex[0].CharStrings[name].width == 450
            assert sum(op == 'curveTo' for op, pts in b.value) == 4
        else:
            assert a.value == b.value and original['hmtx'][name] == result['hmtx'][name], name
    print(ps, bounds.bounds, result['hmtx']['.notdef'], 'dry' if dry_run else 'saved')
    if not dry_run:
        with destination.open('xb') as out:
            out.write(data.getvalue())


def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args and args[0] not in ('add','replace','import','batch','-h','--help'):
        args.insert(0,'add')
    p=argparse.ArgumentParser(description='Import approved artwork into upright Jimijon CFF OTFs.')
    subs=p.add_subparsers(dest='command',required=True)
    a=subs.add_parser('add',help='Legacy accent-chart addition')
    r=subs.add_parser('replace',help='Replace an existing mapped glyph')
    i=subs.add_parser('import',help='Import one explicitly selected glyph (add or replace)')
    b=subs.add_parser('batch',help='Run a JSON batch configuration')
    for sub in (a,r,i):
        sub.add_argument('source',type=Path,help='Versioned upright Jimijon CFF OTF')
        sub.add_argument('svg',type=Path,help='Approved SVG or SVG source TXT')
        sub.add_argument('version',help='New version, e.g. 2.100')
        sub.add_argument('--dry-run',action='store_true',help='Validate in memory; write nothing')
    a.add_argument('--stroked',type=Path)
    a.add_argument('--eth',type=Path)
    for sub in (r,i):
        sub.add_argument('target',help='Unicode character or U+XXXX')
        sub.add_argument('--group',help='Exact artwork group ID; required for chart')
        sub.add_argument('--metrics',choices=('standard','spacing-mark','preserve'),default='standard')
    i.add_argument('--operation',choices=('add','replace'),required=True)
    i.add_argument('--advance',type=int,help='Explicit advance for add with preserve metrics')
    b.add_argument('config',type=Path)
    b.add_argument('--dry-run',action='store_true',help='Validate entire batch in memory; write nothing')
    a=p.parse_args(args)
    try:
        if a.command=='batch':
            batch(a.config,a.dry_run)
        elif a.command=='import':
            entry={'target':a.target,'operation':a.operation,'metrics':a.metrics}
            if a.group is not None: entry['group']=a.group
            if a.advance is not None: entry['advance']=a.advance
            run(a.source,a.svg,a.version,a.dry_run,entries=[entry])
        else:
            run(a.source,a.svg,a.version,a.dry_run,getattr(a,'stroked',None),getattr(a,'eth',None),
                target=getattr(a,'target',None),group=getattr(a,'group',None),metrics=getattr(a,'metrics','standard'))
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr); sys.exit(1)


if __name__=='__main__':
    main()
