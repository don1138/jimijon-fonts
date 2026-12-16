#!/usr/bin/env python3
"""Audit/normalize static CFF1 OTF and unhinted TrueType TTF outlines.

Install: python3 -m pip install fonttools shapely
Audit (default): python3 normalize-contours.py *.otf *.ttf
Write: python3 normalize-contours.py --fix --output-dir normalized *.ttf
CFF rewrite may discard glyph-level hints; opt in only after review:
  python3 normalize-contours.py --fix --allow-drop-cff-hints --output-dir normalized *.otf
Optional repair of CFF masters: --fix --repair (default 1-unit chamfer).
Regenerate TTFs from repaired masters and run normal --fix on the TTFs.
No source is overwritten. Output is verified after serialization.
"""
import argparse
from array import array
from collections import Counter
from copy import deepcopy
import glob
import json
import math
import shutil
from pathlib import Path
import sys
import tempfile

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, flagOnCurve, flagOverlapSimple, flagCubic
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.reverseContourPen import reversedContour
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.cffLib.transforms import desubroutinizeCharString
from shapely.geometry import Polygon

# Flattening is used ONLY for topology classification, not to edit outlines.
FLATNESS = 0.02  # font units
CLEARANCE = 0.10  # conservative boundary clearance for nesting
HINT_OPS = {'hstem','vstem','hstemhm','vstemhm','hintmask','cntrmask'}

class Segments(BasePen):
    def __init__(self):
        super().__init__(None)
        self.contours = []
        self.current = None
    def _moveTo(self, p):
        if self.current is not None: raise ValueError('unclosed contour')
        self.start = self.last = tuple(p)
        self.current = []
    def _add(self, *points):
        points = tuple(map(tuple, points))
        self.current.append((self.last, *points))
        self.last = points[-1]
    def _lineTo(self, p): self._add(p)
    def _qCurveToOne(self, a, b): self._add(a,b)
    def _curveToOne(self, a,b,c): self._add(a,b,c)
    def _closePath(self):
        if self.last != self.start: self._add(self.start)
        self.contours.append(self.current)
        self.current = None
    def _endPath(self): raise ValueError('open contour')
    def addComponent(self, *args, **kwargs): raise ValueError('component outline')


def midpoint(a,b): return ((a[0]+b[0])/2,(a[1]+b[1])/2)
def distance(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
def point_segment_dist(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    d=dx*dx+dy*dy
    if not d: return distance(p,a)
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/d))
    return distance(p,(a[0]+t*dx,a[1]+t*dy))


def flatten(seg, out, depth=0):
    if len(seg)==2 or max(point_segment_dist(p,seg[0],seg[-1]) for p in seg[1:-1]) <= FLATNESS:
        out.append(seg[-1]); return
    if depth >= 24: raise ValueError('curve flattening limit')
    levels=[seg]
    while len(levels[-1])>1:
        level=levels[-1]; levels.append(tuple(midpoint(a,b) for a,b in zip(level,level[1:])))
    flatten(tuple(l[0] for l in levels),out,depth+1)
    flatten(tuple(l[-1] for l in reversed(levels)),out,depth+1)


def classify(contours, cff):
    """Return wrong contour indices; reject ambiguous topology as a whole glyph."""
    polys=[]; signs=[]
    for contour in contours:
        if not contour: raise ValueError('empty or single-point contour')
        pts=[contour[0][0]]
        for seg in contour: flatten(seg,pts)
        # Ignore exact repeated vertices in topology calculation only.
        pts=[p for i,p in enumerate(pts) if i==0 or p!=pts[i-1]]
        p=Polygon(pts)
        if not p.is_valid or p.area <= FLATNESS**2:
            raise ValueError('self-intersecting or degenerate contour')
        polys.append(p); signs.append(p.exterior.is_ccw)
    depths=[0]*len(polys); parents=[[] for _ in polys]
    for i,p in enumerate(polys):
        for j,q in enumerate(polys[:i]):
            if p.boundary.distance(q.boundary) <= CLEARANCE:
                raise ValueError('touching, intersecting or near-touching contours')
            if p.contains(q): depths[j]+=1; parents[j].append(i)
            elif q.contains(p): depths[i]+=1; parents[i].append(j)
            elif p.intersects(q): raise ValueError('overlapping contours')
    # In each nested region, check that nonzero-winding fill is unchanged.
    # Reversing a same-direction nested contour could introduce a new hole.
    for i, d in enumerate(depths):
        winding=sum(1 if signs[j] else -1 for j in [i,*parents[i]])
        if bool(winding) != (d % 2 == 0):
            raise ValueError("normalization would change nonzero-winding fill")
    return [i for i,(ccw,d) in enumerate(zip(signs,depths)) if ccw != (cff ^ bool(d%2))]


def recordings(font,name,cff):
    p=RecordingPen()
    if cff: font.getGlyphSet()[name].draw(p)
    else: font['glyf'][name].draw(p,font['glyf'])
    result=[]; current=[]
    for op,args in p.value:
        if op=='addComponent': raise ValueError('composite glyph; not rewritten')
        current.append((op,args))
        if op in ('closePath','endPath'):
            result.append(current); current=[]
    if current: raise ValueError('unterminated contour')
    return result


def segments(recordings_):
    p=Segments()
    for rec in recordings_: replayRecording(rec,p)
    return p.contours


def fingerprint(contours):
    """Exact multiset of undirected Bézier segments per contour.
    Ignore only zero-length straight lines. No sampling/rounding here.
    """
    out=[]
    for c in contours:
        ss=[]
        for seg in c:
            if len(seg)==2 and seg[0]==seg[1]: continue
            ss.append(min(seg,seg[::-1]))
        out.append(tuple(sorted(ss)))
    return sorted(out)


def has_point_refs(font):
    # Point numbers may be used for mark attachment, carets, or component attachment.
    # Refuse all TrueType changes if such references are present.
    seen=set()
    def walk(o):
        if id(o) in seen: return False
        if isinstance(o,(str,bytes,int,float,type(None),bool)): return False
        seen.add(id(o))
        if isinstance(o,(list,tuple)): return any(walk(x) for x in o)
        if isinstance(o,dict): return any(walk(x) for x in o.values())
        d=getattr(o,'__dict__',{})
        if any(k in d for k in ('AnchorPoint','CaretValuePoint','AttachPoint','PointIndex','BaseCoordPoint')): return True
        return walk(d)
    for tag in ('GPOS','GDEF','BASE','JSTF','MATH'):
        if tag in font and walk(font[tag].table): return True
    for n in font.getGlyphOrder():
        g=font['glyf'][n]
        if g.isComposite() and any(hasattr(c,'firstPt') or hasattr(c,'secondPt') for c in g.components): return True
    return False


def clean_ttf(g, wrong):
    """Operate on raw integer points; preserve all surviving curve controls."""
    coords=[]; flags=[]; ends=[]; start=0; removed=0
    overlap=bool(g.flags[0]&flagOverlapSimple) if len(g.flags) else False
    for i,end in enumerate(g.endPtsOfContours):
        c=list(g.coordinates[start:end+1]); f=[int(x)&~flagOverlapSimple for x in g.flags[start:end+1]]
        start=end+1
        if any(x&flagCubic for x in f): raise ValueError('cubic glyf flag not supported')
        # Only adjacent, equal on-curve points are guaranteed zero-length lines.
        keep=[]
        for j,(pt,fl) in enumerate(zip(c,f)):
            if keep and pt==keep[-1][0] and fl&flagOnCurve and keep[-1][1]&flagOnCurve:
                removed+=1; continue
            keep.append((pt,fl))
        if len(keep)>1 and keep[0][0]==keep[-1][0] and keep[0][1]&flagOnCurve and keep[-1][1]&flagOnCurve:
            keep.pop(); removed+=1
        if len(keep)<2: raise ValueError('degenerate point count after cleanup')
        if i in wrong: keep=keep[:1]+keep[:0:-1]
        coords.extend(x[0] for x in keep); flags.extend(x[1] for x in keep); ends.append(len(coords)-1)
    if overlap and flags: flags[0]|=flagOverlapSimple
    g.coordinates=GlyphCoordinates(coords); g.flags=array('B',flags); g.endPtsOfContours=ends
    return removed


def cff_has_hints(cs):
    # Independent charstring instance; desubroutinization can cache subr expansions.
    # Do not deep-copy the whole CFF object per glyph.
    from fontTools.misc.psCharStrings import T2CharString
    cs.decompile()
    copy=T2CharString(program=list(cs.program),private=cs.private,globalSubrs=cs.globalSubrs)
    desubroutinizeCharString(copy)
    return any(isinstance(x,str) and x in HINT_OPS for x in copy.program)


def rewrite_cff(font,n,rec,wrong):
    top=font['CFF '].cff.topDictIndex[0]; old=top.CharStrings[n]
    private=old.private; width=font['hmtx'][n][0]
    delta=None if width==private.defaultWidthX else width-private.nominalWidthX
    pen=T2CharStringPen(delta,None,roundTolerance=0)
    for i,contour in enumerate(rec):
        replayRecording(list(reversedContour(list(contour))) if i in wrong else contour,pen)
    top.CharStrings[n]=pen.getCharString(private=private,globalSubrs=old.globalSubrs)
    # Force evaluation of actual CFF width, not just the hmtx value.
    temp=RecordingPen(); top.CharStrings[n].draw(temp)
    if top.CharStrings[n].width != width: raise ValueError('CFF advance mismatch')


# Repairs are opt-in, limited to CFF masters; regenerate TrueType from them.
MICRO = 0.0001

def segment_recordings(cs):
    out=[]
    for c in cs:
        r=[('moveTo',(c[0][0],))]
        for seg in c:
            r.append(({2:'lineTo',3:'qCurveTo',4:'curveTo'}[len(seg)], tuple(seg[1:])))
        r.append(('closePath',()))
        out.append(r)
    return out


def repair_micro(cs):
    """Remove only microscopic closing lines, snapping the preceding endpoint."""
    result=[]; count=0
    for c in cs:
        c=list(c)
        if len(c)>1 and len(c[-1])==2 and 0<distance(*c[-1])<=MICRO:
            c.pop(); c[-1]=(*c[-1][:-1],c[0][0]); count+=1
        result.append(c)
    return result,count


def split_contacts(cs):
    """Separate self-touching loops at exact repeated on-curve vertices."""
    out=[]; count=0; queue=list(cs)
    while queue:
        c=queue.pop(0); seen={}; split=False
        for j,seg in enumerate(c):
            pt=seg[0]
            if pt in seen:
                i=seen[pt]
                a,b=c[i:j],c[j:]+c[:i]
                if len(a)<3 or len(b)<3: raise ValueError('ambiguous self-touching loop')
                queue[:0]=[a,b]; count+=1; split=True; break
            seen[pt]=j
        if not split: out.append(c)
    return out,count


def poly(c):
    pts=[c[0][0]]
    for seg in c: flatten(seg,pts)
    return Polygon(pts)


def filled(cs):
    # Polygonize all boundary segments and evaluate actual nonzero winding.
    from shapely.ops import unary_union, polygonize
    ps=[poly(c) for c in cs]
    if not all(p.is_valid for p in ps): raise ValueError('ambiguous repair topology')
    faces=list(polygonize(unary_union([p.boundary for p in ps])))
    return unary_union([f for f in faces if sum((1 if p.exterior.is_ccw else -1) for p in ps if p.covers(f.representative_point()))])


def repair_contact(cs, step):
    """Cut a straight-sided counter corner, never an exterior curve."""
    cs, splits=split_contacts(cs)
    original=[list(c) for c in cs]; ps=[poly(c) for c in cs]
    if not all(p.is_valid for p in ps): raise ValueError('invalid contact loops')
    count=0
    for i,c in enumerate(cs):
        # Only a hole contained by a larger contour is eligible.
        parents=[j for j,p in enumerate(ps) if j!=i and p.area>ps[i].area and p.covers(ps[i])]
        if not parents: continue
        for k in range(len(c)):
            pt=c[k][0]; prev=c[k-1]; nxt=c[k]
            if not any(any(q[0]==pt for q in original[j]) for j in parents): continue
            if len(prev)!=2 or len(nxt)!=2: raise ValueError('contact is not a straight-sided corner')
            a,b=prev[0],nxt[-1]
            def trim(q):
                dx,dy=q[0]-pt[0],q[1]-pt[1]; scale=max(abs(dx),abs(dy))
                if scale<=step: raise ValueError('corner too short')
                return tuple(round(v*65536)/65536 for v in (pt[0]+dx*step/scale,pt[1]+dy*step/scale))
            u,v=trim(a),trim(b)
            # Rotate to contact, then replace it with the two trimmed endpoints.
            rot=c[k:]+c[:k]
            cs[i]=[(v,*rot[0][1:]),*rot[1:-1],(*rot[-1][:-1],u),(u,v)]
            count+=1; break
    if not count: raise ValueError('no eligible exact counter contact')
    classify(cs,True)
    before,after=filled(original),filled(cs)
    if before.difference(after).area>0.00001 or after.difference(before).area>count*step*step*1.1:
        raise ValueError('repair changed unexpected filled area')
    return cs,count,splits


def raw_tables(font):
    return {str(t): font.reader[t] for t in font.reader.keys()}


def audit(path, args):
    font=TTFont(path,recalcBBoxes=False,recalcTimestamp=False)
    if any(t in font for t in ('fvar','gvar','CFF2')): raise ValueError('variable/CFF2 fonts are not supported')
    cff='CFF ' in font
    if not cff and 'glyf' not in font: raise ValueError('unsupported outline format')
    if cff and hasattr(font['CFF '].cff.topDictIndex[0],'FDArray'): raise ValueError('CID-keyed CFF not supported')
    orig_tables=raw_tables(font); order=font.getGlyphOrder(); metrics=dict(font['hmtx'].metrics)
    if 'DSIG' in font and args.fix: raise ValueError('digital signature present; modification would invalidate it')
    if cff:
        with TTFont(path) as source_font:
            source_set=source_font['CFF '].cff; source_cff=source_set.topDictIndex[0]
            old_programs={n:source_cff.CharStrings[n].bytecode for n in order}
            old_global=[c.bytecode for c in source_set.GlobalSubrs]
            old_local=[c.bytecode for c in getattr(source_cff.Private,'Subrs',[])]
            old_private={k:v for k,v in source_cff.Private.rawDict.items() if k!='Subrs'}
        if any(x is None for x in old_programs.values()): raise ValueError('unable to capture original CFF charstring bytecode')
    cmap=font.getBestCmap(); expected={}; changed=[]; skipped=[]; findings=[]
    counts=Counter({k:0 for k in ('contours','wrong_contours','zero_length_lines','affected_glyphs','contours_reversed','points_removed','cff_hinted_glyphs_rewritten','micro_closures_removed','counter_chamfers','self_touch_loops_split')})
    global_block=None
    if not cff:
        if any(t in font for t in ('fpgm','prep','cvt ')) or any(getattr(font['glyf'][n],'program',None) is not None and font['glyf'][n].program.getBytecode() for n in order):
            global_block='TrueType instructions present; point edits could invalidate hinting'
        elif has_point_refs(font): global_block='point-index references present in layout or composite glyphs'
        elif any(font['glyf'][n].isComposite() for n in order): global_block='composites present; component geometry/point order must be reviewed'
    for n in order:
        try:
            rec=recordings(font,n,cff); seg=segments(rec)
            expected[n]=fingerprint(seg)
            repaired=None; micro=chamfers=splits=0
            if cff and args.repair and args.fix:
                candidate,micro=repair_micro(seg)
                if micro:
                    classify(candidate,cff); repaired=candidate
                else:
                    try: classify(seg,cff)
                    except ValueError as exc:
                        if str(exc) not in ('self-intersecting or degenerate contour','touching, intersecting or near-touching contours'): raise
                        repaired,chamfers,splits=repair_contact(seg,args.chamfer)
                if repaired is not None:
                    rec=segment_recordings(repaired); seg=repaired
            wrong=classify(seg,cff)
            zeros=sum(len(s)==2 and s[0]==s[1] for c in seg for s in c)
            counts['contours']+=len(seg); counts['wrong_contours']+=len(wrong); counts['zero_length_lines']+=zeros
            if repaired is None and not wrong and (cff or not zeros): continue
            counts['affected_glyphs']+=1
            item={'glyph':n,'wrong_contours':wrong,'zero_length_lines':zeros}
            if repaired is not None:
                item['proposed_repair']={'micro_closures_removed':micro,'counter_chamfers':chamfers,'self_touch_loops_split':splits,'chamfer_units':args.chamfer if chamfers else None}
            findings.append(item)
            if cff and not wrong and repaired is None: continue
            if cff:
                top=font['CFF '].cff.topDictIndex[0]; old=top.CharStrings[n]
                hinted=cff_has_hints(old); item['has_cff_hints']=hinted
            if not args.fix: continue
            if global_block: raise ValueError(global_block)
            if cff:
                if hinted and not args.allow_drop_cff_hints: raise ValueError('CFF glyph hints present; explicit opt-in required')
                try:
                    rewrite_cff(font,n,rec,wrong)
                    new=segments(recordings(font,n,cff))
                    if fingerprint(new)!=fingerprint(seg) or classify(new,cff): raise ValueError('outline verification failed')
                    if repaired is not None:
                        expected[n]=fingerprint(new)
                        counts['micro_closures_removed']+=micro
                        counts['counter_chamfers']+=chamfers
                        counts['self_touch_loops_split']+=splits
                        item['repair_applied']=True
                except Exception:
                    top.CharStrings[n]=old; raise
                counts['cff_hinted_glyphs_rewritten']+=int(hinted)
            else:
                glyf=font['glyf']; old=deepcopy(glyf[n])
                try:
                    removed=clean_ttf(glyf[n],wrong)
                    new=segments(recordings(font,n,cff))
                    if fingerprint(new)!=expected[n] or classify(new,cff): raise ValueError('outline verification failed')
                except Exception:
                    glyf[n]=old; raise
                counts['points_removed']+=removed
            counts['contours_reversed']+=len(wrong); changed.append(n)
        except Exception as e:
            skipped.append({'glyph':n,'reason':str(e)})
    result={'input':str(path),'format':'CFF1 OTF' if cff else 'TrueType TTF','glyphs':len(order),'counts':dict(counts),'findings':findings,'changed_glyphs':changed,'manual_review':skipped,'output':None,'verification':None}
    if args.fix and changed:
        dest=args.output_dir/path.name
        if dest.resolve()==path.resolve() or dest.exists(): raise ValueError(f'output already exists or is input: {dest}')
        args.output_dir.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.output_dir) as td:
            # Point-reference inspection loads OpenType layout tables. FontTools
            # otherwise recompiles loaded tables on save, which can change their
            # binary encoding even when no layout data was edited. Unload these
            # read-only tables so the writer copies the original bytes verbatim.
            # Keep the strict post-save byte comparison below for every protected table.
            if not cff:
                for tag in ('GPOS','GDEF','BASE','JSTF','MATH','GSUB'):
                    font.tables.pop(tag, None)
            tmp=Path(td)/path.name; font.save(tmp,reorderTables=False)
            check=TTFont(tmp,recalcBBoxes=False,recalcTimestamp=False)
            if check.getGlyphOrder()!=order or dict(check['hmtx'].metrics)!=metrics or check.getBestCmap()!=cmap: raise ValueError('post-save glyph order/metrics/cmap verification failed')
            raw=raw_tables(check)
            allowed={'CFF ','head'} if cff else {'glyf','loca','maxp','head'}
            if set(raw)!=set(orig_tables): raise ValueError('table set changed')
            unexpected=[t for t in raw if t not in allowed and raw[t]!=orig_tables[t]]
            if unexpected: raise ValueError(f'unexpected table changes: {unexpected}')
            # Head checksum adjustment is expected; all other head fields must match.
            if raw['head'][:8]+raw['head'][12:] != orig_tables['head'][:8]+orig_tables['head'][12:]: raise ValueError('unexpected head changes')
            if cff:
                saved_set=check['CFF '].cff; saved=saved_set.topDictIndex[0]
                if [c.bytecode for c in saved_set.GlobalSubrs]!=old_global or [c.bytecode for c in getattr(saved.Private,'Subrs',[])]!=old_local:
                    raise ValueError('CFF subroutine bytecode changed')
                if {k:v for k,v in saved.Private.rawDict.items() if k!='Subrs'}!=old_private:
                    raise ValueError('CFF private dictionary changed')
                for n in order:
                    if n not in changed and saved.CharStrings[n].bytecode!=old_programs[n]:
                        raise ValueError(f'untouched CFF charstring changed: {n}')
            for n,fp in expected.items():
                new=segments(recordings(check,n,cff))
                if fingerprint(new)!=fp: raise ValueError(f'post-save geometry differs: {n}')
                if n in changed and classify(new,cff): raise ValueError(f'post-save winding incorrect: {n}')
                if cff and n in changed:
                    cs=check['CFF '].cff.topDictIndex[0].CharStrings[n]
                    cs.draw(RecordingPen())
                    if cs.width!=metrics[n][0]: raise ValueError(f'post-save CFF advance differs: {n}')
            check.close(); tmp.replace(dest)
        result['output']=str(dest); result['verification']='PASS: exact undirected Bézier segments (except zero-length lines and explicitly reported repairs), metrics, glyph order, cmap and all non-outline tables; head checksum adjustment excepted'
    elif args.fix and args.repair and not skipped:
        # Provide complete OTF batch, including unchanged masters.
        dest=args.output_dir/path.name
        if dest.resolve()==path.resolve() or dest.exists(): raise ValueError(f'output already exists or is input: {dest}')
        args.output_dir.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,dest)
        if dest.read_bytes()!=path.read_bytes():
            dest.unlink(); raise ValueError('unchanged file copy verification failed')
        result['output']=str(dest); result['verification']='PASS: unchanged byte-for-byte copy'
    font.close()
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs',nargs='+',help='OTF/TTF files or glob patterns')
    ap.add_argument('--repair',action='store_true',help='opt in to microscopic CFF closing-line cleanup and exact counter-contact chamfers; regenerate TTFs from repaired OTFs')
    ap.add_argument('--chamfer',type=int,choices=(1,2),default=1,help='counter chamfer in units (default 1)')
    ap.add_argument('--fix',action='store_true',help='write verified output; default is read-only audit')
    ap.add_argument('--allow-drop-cff-hints',action='store_true',help='allow rewritten CFF glyphs to lose glyph-level hints')
    ap.add_argument('--output-dir',type=Path,default=Path('normalized'))
    ap.add_argument('--report',type=Path,default=Path('normalize-contours-report.json'))
    args=ap.parse_args()
    if args.report.exists(): ap.error(f'report already exists: {args.report}')
    paths=[]
    for s in args.inputs:
        matches=glob.glob(s) if not Path(s).is_file() else [s]
        if not matches: ap.error(f'no matching input: {s}')
        paths.extend(Path(p) for p in matches)
    paths=list(dict.fromkeys(p.resolve() for p in paths)); results=[]; failed=False
    for path in paths:
        try:
            r=audit(path,args); results.append(r)
            print(f'{path.name}: {r["counts"]}; {len(r["changed_glyphs"])} rewritten, {len(r["manual_review"])} manual review; output={r["output"]}')
            failed |= bool(r['manual_review'])
        except Exception as e:
            failed=True; results.append({'input':str(path),'error':str(e)}); print(f'{path.name}: ERROR: {e}',file=sys.stderr)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps({'mode':'fix' if args.fix else 'audit','fonts':results},indent=2)+'\n',encoding='utf-8')
    print(f'Report: {args.report}')
    return 1 if failed else 0

if __name__=='__main__': sys.exit(main())
