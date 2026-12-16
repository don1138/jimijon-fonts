#!/usr/bin/env python3
# ================================================================
# JIMIJON ACCENT KERNING UTILITY
# Version: 1.1.0 | Modified: 2026-11-29
# ================================================================
#
# PURPOSE
#
# Generates SVG and CSV kerning tests for accented characters.
# Generates a CSV of inherited kern pairs from approved values.
#
# REQUIREMENTS
#
# Python 3.10+, fonttools, shapely>=2, numpy.
# Keep kern_build.py beside this script in Font Engineering.
# Activate the virtual environment before running commands.
#
# ================================================================
# COMMANDS
# ================================================================
#
# TEST — Ordinary accented characters
#
#   python3 accent_kern.py test SOURCE.otf
#
# Outputs:
#   Accent-Test.svg
#   Accent-Test.csv
#   Accent-Inheritance.csv
#
# Option:
#   --output-dir DIRECTORY    Specify output directory.
#
# EXCEPTIONS — Accented I/i characters
#
#   python3 accent_kern.py exceptions SOURCE.otf
#
# Outputs:
#   Accent-Exceptions.svg
#   Accent-Exceptions.csv
#
# Option:
#   --output-dir DIRECTORY    Specify output directory.
#
# EXPAND — Generate inherited kern pairs
#
#   python3 accent_kern.py expand Accent-Test.csv Accent-Inheritance.csv
#
# Output:
#   Accent-Pairs.csv          Approved and inherited kern pairs.
#
# Options:
#   --exceptions Accent-Exceptions.csv
#       Include approved exception pairs.
#   --base-pairs PAIRS.csv
#       Include additional pending approved pairs.
#   --font SOURCE.otf
#       Validate source identity and check for collisions.
#       Alternatively, supply the OTF before the two CSV arguments.
#   --inherit-base
#       Generate additional pairs from existing base-letter kerning.
#       Requires an OTF. Review the resulting pairs before applying.
#   -o FILENAME.csv
#       Specify an alternative output filename.
#
# ================================================================
# WORKFLOW
# ================================================================
#
# 1. Run test and exceptions.
# 2. Review the SVG specimens.
# 3. Enter approved values in the corresponding CSVs.
# 4. Generate the combined kern pair CSV:
#
#   python3 accent_kern.py expand Accent-Test.csv Accent-Inheritance.csv \
#       --exceptions Accent-Exceptions.csv
#
# 5. Apply Accent-Pairs.csv directly to the font:
#
#   python3 kern_build.py SOURCE.otf Accent-Pairs.csv NEW_VERSION --optimize
#
# ================================================================
# CSV APPROVAL RULES
# ================================================================
#
# Edit only the approved column in measurement CSVs.
#   Blank     No change
#   0         Remove existing kerning
#   Negative  Tighten spacing
#   Positive  Loosen spacing
#
# Accent-Pairs.csv uses the standard pair,value format
# required by kern_build.py.
#
# ================================================================
# MEASUREMENT AND INHERITANCE
# ================================================================
#
# - Measurement: 25-unit buffer per glyph; 0.02-unit flattening.
# - Ordinary accent targets: F* T* f* t* *7.
# - r* inherits f* only where equivalent.
# - Representatives are grouped by accent type, directional contour
#   class and rounded measurement value.
# - Ordinary uppercase accents and cedillas receive no dedicated tests.
# - Exceptions (Ì Í Î Ï ì í î ï) are tested against 18 priority
#   characters in both directions, plus one another.
# - Optional base-letter inheritance excludes I/i exceptions and quotes.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Never modifies source fonts or overwrites existing outputs.
# - Never automatically approves measured kerning values.
# - Preserves explicit approvals and zero-kerning decisions.
# - Preserves existing nonzero pairs during optional base inheritance.
# - CSV-only expansion does not read or validate an OTF.
# - Collision flags do not constitute optical approval.
#
# ================================================================

import argparse, csv, html, math, hashlib, re, sys, unicodedata
from pathlib import Path
from itertools import product
from collections import defaultdict
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
from shapely.affinity import translate
import numpy as np

EXCEPTIONS = 'ÌÍÎÏìíîï'
PRIORITY = 'FfJLSsTtVv245679?.'
ACCENTS = {'A':'ÀÁÂÃÄÅ','C':'Ç','E':'ÈÉÊËỆ','I':'ÌÍÎÏ','N':'Ñ','O':'ÒÓÔÕÖ','S':'Š','U':'ÙÚÛÜŮ','Y':'ÝŸ','Z':'Ž','a':'àáâãäå','c':'ç','e':'èéêëệ','i':'ìíîï','n':'ñ','o':'òóôõö','s':'š','u':'ùúûüů','y':'ýÿ','z':'ž'}
LEFT_ROUND = 'acdefgoqrs'
LEFT_SQUARE = 'mnpuwxyz'
RIGHT_ROUND = 'abegmnopq'
RIGHT_SQUARE = 'cuwxyz'
# Other shapes are their own classes, not forced into a mismatched group.


def require(condition, message):
    if not condition:
        raise ValueError(message)

class Flatten(BasePen):
 def __init__(self, glyph_set): super().__init__(glyph_set); self.rings=[]; self.pts=[]
 def _moveTo(self,p): self.pts=[np.array(p,dtype=float)]
 def _lineTo(self,p): self.pts.append(np.array(p,dtype=float))
 def _curveToOne(self,b,c,d):
  def rec(a,b,c,d):
   # Maximum deviation from chord segment, including possible overshoot.
   chord=d-a; n=chord@chord
   def dist(p):
    t=np.clip(((p-a)@chord)/n,0,1) if n else 0
    return np.linalg.norm(p-a-t*chord)
   if max(dist(b),dist(c))<=.02: self.pts.append(d); return
   ab=(a+b)/2; bc=(b+c)/2; cd=(c+d)/2; abc=(ab+bc)/2; bcd=(bc+cd)/2; mid=(abc+bcd)/2
   rec(a,ab,abc,mid); rec(mid,bcd,cd,d)
  rec(self.pts[-1],np.array(b),np.array(c),np.array(d))
 def _qCurveToOne(self,b,c):
  a=self.pts[-1]; b=np.array(b); c=np.array(c); self._curveToOne(a+2*(b-a)/3,c+2*(b-c)/3,c)
 def _closePath(self):
  if len(self.pts)>2: self.rings.append(np.array(self.pts))
  self.pts=[]
 def _endPath(self): self._closePath()

def winding(r,p):
 x,y=p.x,p.y; a=r; b=np.roll(r,-1,axis=0)
 cross=(b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1])
 return int(np.count_nonzero((a[:,1]<=y)&(b[:,1]>y)&(cross>0))-np.count_nonzero((a[:,1]>y)&(b[:,1]<=y)&(cross<0)))

def fill_rings(rings):
 # Node all contour edges, then classify each face by the nonzero winding rule.
 # An isolated clockwise contour is filled, not a hole. Nested opposite-wound
 # contours cancel. Self-crossing contours are resolved locally by winding.
 if not rings: return Polygon()
 faces=polygonize(unary_union([LineString(np.vstack([r,r[0]])) for r in rings]))
 return unary_union([p for p in faces if sum(winding(r,p.representative_point()) for r in rings)!=0])

def self_test():
 outer=np.array([(0,0),(100,0),(100,100),(0,100)])
 hole=np.array([(25,25),(25,75),(75,75),(75,25)])
 detached=np.array([(150,0),(150,20),(170,20),(170,0)])
 assert abs(fill_rings([outer,hole,detached]).area-7900)<1e-8
 assert abs(fill_rings([outer[::-1],hole[::-1],detached[::-1]]).area-7900)<1e-8
 assert fill_rings([detached]).area==400

def geom(ch, gs, cmap):
 p=Flatten(gs); gs[cmap[ord(ch)]].draw(p)
 a=fill_rings(p.rings)
 assert a.is_valid and not a.is_empty,ch
 # A detached contour must remain in the filled geometry regardless of winding.
 for r in p.rings:
  isolated=fill_rings([r])
  if not isolated.is_empty and all(not isolated.intersects(fill_rings([q])) for q in p.rings if q is not r):
   assert isolated.difference(a).area < 1e-7, f"Missing detached contour: {ch}"
 return a

def exteriors(g):
 return [np.array(p.exterior.coords) for p in ([g] if g.geom_type=='Polygon' else g.geoms) if p.geom_type=='Polygon']

def extent(rings,ys,ismax):
 out=np.full(len(ys),-np.inf if ismax else np.inf); update=np.maximum if ismax else np.minimum
 for r in rings:
  for a,b in zip(r[:-1],r[1:]):
   if a[1]>b[1]: a,b=b,a
   i=np.searchsorted(ys,a[1],side='left'); j=np.searchsorted(ys,b[1],side='right')
   if j<=i: continue
   if a[1]==b[1]: val=max(a[0],b[0]) if ismax else min(a[0],b[0])
   else: val=a[0]+(ys[i:j]-a[1])*(b[0]-a[0])/(b[1]-a[1])
   out[i:j]=update(out[i:j],val)
 return out

def contact(aa,bb):
 ys=np.unique(np.concatenate([r[:,1] for r in aa+bb])); d=extent(aa,ys,True)-extent(bb,ys,False); return np.max(d)


class Font:
    def __init__(self, path):
        self.path = path
        self.sha = hashlib.sha256(path.read_bytes()).hexdigest()
        self.font = TTFont(path, checkChecksums=2)
        require(self.font.sfntVersion == 'OTTO' and 'CFF ' in self.font and self.font['head'].unitsPerEm == 1000, 'Expected static 1000-UPM CFF OTF')
        require(not self.font['post'].italicAngle, 'Accent representatives are for upright fonts only')
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.metrics = self.font['hmtx'].metrics
        self.name = self.font['name'].getDebugName(4)
        self.version = self.font['CFF '].cff.topDictIndex[0].version
        # Mirror kern_build.py's supported explicit GPOS structure. Import the
        # existing helper if installed, without executing its command line.
        try:
            from kern_build import read_pairs
        except ImportError as exc:
            raise ValueError('Install current kern_build.py and font_optimize.py beside this script') from exc
        self.current = read_pairs(self.font)
        required = ''.join(ACCENTS) + ''.join(ACCENTS.values()) + PRIORITY
        require(all(ord(ch) in self.cmap for ch in required), 'Source is missing required Jimijon characters')
        self_test()

    @lru_cache(maxsize=None)
    def geometry(self, ch):
        return geom(ch, self.gs, self.cmap)

    @lru_cache(maxsize=None)
    def expanded(self, ch):
        return exteriors(self.geometry(ch).buffer(25, quad_segs=64))

    @lru_cache(maxsize=None)
    def pathdata(self, ch):
        p = SVGPathPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(p)
        return p.getCommands()

    def glyphkey(self, pair):
        require(len(pair)==2 and all(ord(c) in self.cmap for c in pair), f'Invalid mapped pair: {pair!r}')
        return tuple(self.cmap[ord(c)] for c in pair)

    def advance(self, ch):
        return self.metrics[self.cmap[ord(ch)]][0]

    def stored(self, pair):
        return self.current.get(self.glyphkey(pair), 0)

    @lru_cache(maxsize=None)
    def measured(self, pair):
        a,b = pair
        raw = contact(self.expanded(a), self.expanded(b)) - self.advance(a)
        return round(raw) if math.isfinite(raw) else 0

    def overlap(self, pair, value):
        a,b = pair
        # Empty spacing glyphs do not have collision geometry.
        if not self.pathdata(a) or not self.pathdata(b):
            return False
        g1,g2 = self.geometry(a),translate(self.geometry(b), xoff=self.advance(a)+value)
        return g1.intersects(g2)


def contour_class(base, side):
    rounded,square = (LEFT_ROUND,LEFT_SQUARE) if side=='left' else (RIGHT_ROUND,RIGHT_SQUARE)
    return 'round' if base in rounded else 'square' if base in square else base


def mark(ch):
    # ệ shares the circumflex group, but its dot is included in actual geometry.
    return ''.join(c for c in unicodedata.normalize('NFD',ch)[1:] if c!='\u0323')


def ordinary_groups(font):
    groups = defaultdict(list)
    ordinary = [(base,ch) for base,chars in ACCENTS.items() if base.islower() and base not in 'ci' for ch in chars]
    for base,ch in ordinary:
        for target in 'FTftr7':
            pair = ch+target if target=='7' else target+ch
            side = 'right' if target=='7' else 'left'
            # f and r share a group only if the same measured value is obtained.
            family = 'f' if target=='r' else target
            groups[family,mark(ch),contour_class(base,side),font.measured(pair)].append(pair)
    # Favor the agreed à/ù, etc. representatives and f over r.
    preferred = 'àùáúâûãñäüåůšž'
    def rank(pair):
        c = pair[0] if pair[1]=='7' else pair[1]
        return (pair[0]=='r', preferred.index(c) if c in preferred else len(preferred), pair)
    result = []
    for pairs in groups.values():
        pairs.sort(key=rank)
        result.append((pairs[0],pairs[1:]))
    return result


def exception_pairs():
    return list(dict.fromkeys(p for ch in EXCEPTIONS for ref in PRIORITY+EXCEPTIONS for p in (ch+ref,ref+ch)))


def checked_paths(paths):
    for p in paths:
        require(not p.exists() and not p.is_symlink(),f'Output already exists: {p}')


def csv_write(path,header,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(header); w.writerows(rows)


def specimen(font,pairs,path,title):
    # A slightly taller row accommodates both above-cap accents and descenders.
    row_height,baseline = 180,144
    nrows = (len(pairs)+1)//2
    height = 64+nrows*row_height
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="{height}" viewBox="0 0 1540 {height}">','<rect width="100%" height="100%" fill="white"/>']
    for i in range(1,nrows,2):
        svg.append(f'<rect x="0" y="{64+i*row_height}" width="1540" height="{row_height}" fill="#EFEFED"/>')
    svg.extend([f'<text x="24" y="32" font-family="Arial, sans-serif" font-size="24" font-weight="bold" fill="#101010">{html.escape(font.name)} {font.version} — {title}</text>',f'<text x="24" y="52" font-family="Arial, sans-serif" font-size="14" fill="#101010">{len(pairs)} pairs · 50-unit geometric reference · Tested values shown · Red = differs from Current</text>'])
    for j,pair in enumerate(pairs):
        i,col=divmod(j,2); a,b=pair; x=770*col; y=64+row_height*i
        cur,k=font.stored(pair),font.measured(pair)
        color,weight=('#800000','bold') if cur!=k else ('#101010','normal')
        svg.extend([f'<g id="pair-{j+1}"><text x="{x+24}" y="{y+22}" font-family="Arial, sans-serif" font-size="16" font-weight="{weight}" fill="{color}">{html.escape(pair)} current {cur:+d} tested {k:+d}</text>',f'<g fill="{color}" fill-rule="nonzero" transform="translate({x+310} {y+baseline}) scale(.12 -.12)"><path d="{font.pathdata(a)}"/><path transform="translate({font.advance(a)+k} 0)" d="{font.pathdata(b)}"/></g></g>'])
    svg.append('</svg>')
    text='\n'.join(svg)
    import xml.etree.ElementTree as ET
    require(len(ET.fromstring(text).findall('.//{http://www.w3.org/2000/svg}path'))==2*len(pairs),'Invalid SVG path count')
    with path.open('x',encoding='utf8') as stream:
        stream.write(text)


def test(font,directory,exceptions=False):
    prefix='Accent-Exceptions' if exceptions else 'Accent-Test'
    csvpath=directory/(prefix+'.csv'); svgpath=directory/(prefix+'.svg')
    mapping=directory/'Accent-Inheritance.csv'
    checked_paths([csvpath,svgpath]+([] if exceptions else [mapping]))
    directory.mkdir(parents=True,exist_ok=True)
    groups=[] if exceptions else ordinary_groups(font)
    pairs=exception_pairs() if exceptions else [p for p,_ in groups]
    require(len(pairs)==len(set(pairs)),'Duplicate representative pair')
    rows=[(p,font.stored(p),font.measured(p),'',font.sha) for p in pairs]
    csv_write(csvpath,['pair','current','tested','approved','font_sha256'],rows)
    specimen(font,pairs,svgpath,'I/i exceptions' if exceptions else 'Accent representatives')
    if not exceptions:
        links=[(p,q) for p,others in groups for q in others]
        csv_write(mapping,['source','inheritor'],links)
        print(f'{len(pairs)} representative pairs; {len(links)} inherited pairs.')
        print(mapping)
    else:
        print(f'{len(pairs)} unique exception pairs.')
    print(csvpath); print(svgpath)


def integer(s):
    require(re.fullmatch(r'[+-]?\d+',s) is not None, f'Invalid integer: {s!r}')
    v=int(s); require(-32768<=v<=32767,'Kerning value outside signed 16-bit range'); return v


def pair_key(font, pair):
    require(isinstance(pair,str) and len(pair)==2, f'Expected two Unicode characters: {pair!r}')
    return font.glyphkey(pair) if font is not None else pair


def approvals(font,path):
    seen=set(); result={}; hashes=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        require(reader.fieldnames==['pair','current','tested','approved','font_sha256'],f'Unexpected approval columns: {path}')
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), f'Invalid approval row in {path}')
            pair=row['pair']; pair_key(font,pair)
            require(pair not in seen,f'Duplicate pair in {path}: {pair}'); seen.add(pair)
            require(re.fullmatch(r'[0-9a-f]{64}',row['font_sha256']) is not None, 'Invalid source checksum')
            hashes.add(row['font_sha256'])
            current=integer(row['current']); integer(row['tested'])
            if font is not None:
                require(row['font_sha256']==font.sha,'Approval source font differs from measured font')
                require(current==font.stored(pair),f'Current value mismatch: {pair}')
            if row['approved'].strip(): result[pair]=integer(row['approved'].strip())
    require(len(hashes)==1, f"Expected one source checksum in {path}")
    return seen,result,next(iter(hashes))


def merge(dest,pair,value):
    require(pair not in dest or dest[pair]==value,f'Conflicting approved values for {pair}: {dest.get(pair)} vs {value}')
    dest[pair]=value


def pending_pairs(font,path):
    result={}; seen=set()
    if path:
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f,strict=True)
            require(next(reader,None)==['pair','value'],'Expected pair,value header in pending CSV')
            for row in reader:
                if not row or not any(x.strip() for x in row): continue
                require(len(row)==2,'Invalid pending CSV row')
                pair,value=row; key=pair_key(font,pair)
                require(key not in seen,f'Duplicate pending pair: {pair}'); seen.add(key)
                result[pair]=integer(value.strip())
    return result


def expand(font,args):
    checked_paths([args.output])
    require(font is not None or not args.inherit_base, "--inherit-base requires an OTF; use --font SOURCE.otf")
    seen,approved,source_sha=approvals(font,args.test_csv)
    # Recompute the source-specific safe grouping. The editable mapping may
    # omit links, but may not invent relationships outside that grouping.
    if font is not None:
        allowed={p:set(others) for p,others in ordinary_groups(font)}
        require(seen==set(allowed),'Representative CSV is incomplete or does not match this font')
    else:
        allowed=None
    accent=dict(approved); linked=set()
    with args.inheritance.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f,strict=True)
        require(next(reader,None)==['source','inheritor'],'Unexpected inheritance header')
        for row in reader:
            require(len(row)==2,'Invalid inheritance row')
            source,pair=row; pair_key(font,source); pair_key(font,pair)
            require(source in seen and pair not in seen, f'Invalid inheritance relationship: {source} -> {pair}')
            if allowed is not None:
                require(pair in allowed.get(source,set()),f'Invalid inheritance relationship: {source} -> {pair}')
            require(pair not in linked,f'Duplicate inherited pair: {pair}'); linked.add(pair)
            if source in approved: merge(accent,pair,approved[source])
    if args.exceptions:
        exc_seen,exc,exc_sha=approvals(font,args.exceptions)
        require(exc_sha==source_sha, "Exception and ordinary CSVs use different source fonts")
        require(exc_seen==set(exception_pairs()),'Exception CSV is incomplete')
        for pair,value in exc.items(): merge(accent,pair,value)
    pending=pending_pairs(font,args.base_pairs)
    result=dict(pending)
    for pair,value in accent.items(): merge(result,pair,value)
    # Existing approved pairs are not silently overwritten by base inheritance.
    # Explicitly approved representative expansion is intentional; collisions
    # in it stop output so the owner can adjust the value or remove a link.
    unsafe=[(p,v) for p,v in accent.items() if font.overlap(p,v)] if font is not None else []
    require(not unsafe,'Approved accent pairs touch/overlap; revise value or remove inherited link: '+', '.join(f'{p}={v}' for p,v in unsafe))
    if args.inherit_base:
        # Expand effective nonzero base pairs only. Preserve current nonzero
        # accented values, all explicit decisions, and dedicated-review pairs.
        variants={b:[b]+list(chars) for b,chars in ACCENTS.items() if b not in 'Ii'}
        reverse={}
        for cp,g in sorted(font.cmap.items()): reverse.setdefault(g,chr(cp))
        effective={a+b:v for (ga,gb),v in font.current.items() if v and (a:=reverse.get(ga)) is not None and (b:=reverse.get(gb)) is not None}
        effective.update(result)
        protected=set(allowed)|{q for qs in allowed.values() for q in qs}|set(exception_pairs())
        added=0; skipped=[]
        for pair,value in list(effective.items()):
            if not value or any(c in '\"\'‘’“”‚„‹›«»' for c in pair): continue
            a,b=pair
            for aa,bb in product(variants.get(a,[a]),variants.get(b,[b])):
                q=aa+bb
                if q==pair or q in result or q in protected or font.stored(q) or any(c in EXCEPTIONS for c in q): continue
                if font.overlap(q,value): skipped.append((q,value)); continue
                merge(result,q,value); added+=1
        print(f'Base inheritance: {added} proposed additional pairs; {len(skipped)} collision candidates withheld.')
        if skipped: print('Review withheld pairs: '+', '.join(f'{p}={v}' for p,v in skipped))
    require(result,'No approved pairs to export')
    # Detect aliases referring to the same underlying glyph pair.
    keys=[pair_key(font,p) for p in result]
    require(len(keys)==len(set(keys)),'Output contains duplicate glyph pairs through Unicode aliases')
    csv_write(args.output,['pair','value'],sorted(result.items()))
    print(f'{len(accent)} explicitly approved accent pairs; {len(result)} total output pairs: {args.output}')
    if font is None:
        print('CSV expansion only; no font or collision checks performed.')
    else:
        print('Review output; exhaustive collision audit and optical approval remain separate.')


def main():
    parser=argparse.ArgumentParser(description='Reduced Jimijon accented-character kerning review and explicit CSV expansion.')
    sub=parser.add_subparsers(dest='mode',required=True)
    for mode in ('test','exceptions'):
        p=sub.add_parser(mode); p.add_argument('font',type=Path); p.add_argument('--output-dir',type=Path,default=Path('.'))
    p=sub.add_parser('expand'); p.add_argument('font',type=Path,nargs='?',help='Optional source OTF (legacy syntax)'); p.add_argument('test_csv',type=Path); p.add_argument('inheritance',type=Path)
    p.add_argument('--font',dest='validation_font',type=Path,help='Optional OTF for source and collision validation')
    p.add_argument('--exceptions',type=Path); p.add_argument('--base-pairs',type=Path); p.add_argument('--inherit-base',action='store_true'); p.add_argument('-o','--output',type=Path,default=Path('Accent-Pairs.csv'))
    args=parser.parse_args()
    try:
        if args.mode=='expand':
            require(not (args.font and args.validation_font),'Specify only one source OTF')
            source=args.font or args.validation_font
            font=Font(source) if source is not None else None
            expand(font,args)
        else:
            source=args.font
            font=Font(source)
            test(font,args.output_dir,args.mode=='exceptions')
        if font is not None:
            require(hashlib.sha256(source.read_bytes()).hexdigest()==font.sha,'Source changed during operation')
    except Exception as exc:
        print(f'ERROR: {exc}',file=sys.stderr); return 1
    return 0

if __name__=='__main__': sys.exit(main())
