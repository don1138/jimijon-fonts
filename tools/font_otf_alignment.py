#!/usr/bin/env python3
"""Jimijon production OTF alignment 1.0.0 (CFF1, fontTools).
Inspect the four named production masters; repair only Rounded source glyphs.
Preserve originals. Output only the two revised Rounded fonts.
"""
import argparse, io, math, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.misc.roundTools import otRound

NAMES=('JimijonRounded-Bold-2.077.otf','JimijonRounded-BoldOblique-2.027.otf','Jimijon-BoldOblique-2.028.otf','JimijonSanded-BoldOblique-2.028.otf')
GLYPHS=('m','n','ntilde','nacute','uni0146','ncaron')
S=math.tan(math.radians(10)); EPS=0.001
HINTS={'hstem','vstem','hstemhm','vstemhm','hintmask','cntrmask'}
M={ (449,-1),(478,-1),(622,-1),(651,-1),(654,599),(601,599) }
N={ (149,-1),(178,-1),(422,-1),(451,-1),(549,-1),(578,-1) }

def require(ok,msg):
    if not ok: raise ValueError(msg)

def load(data):
    return TTFont(io.BytesIO(data),recalcTimestamp=False,recalcBBoxes=False,checkChecksums=2)

def top(f): return f['CFF '].cff.topDictIndex[0]

def outline(f,n):
    p=RecordingPen(); cs=top(f).CharStrings[n]; cs.draw(p)
    require(all(op in ('moveTo','lineTo','curveTo','closePath') for op,_ in p.value),f'{n}: unsupported outline')
    return p.value, cs.width

def first(rec):
    i=next(i for i,(op,_) in enumerate(rec) if op=='closePath')
    return rec[:i+1]

def near(a,b,tol=EPS):
    return len(a)==len(b) and all(op==oq and len(p)==len(q) and all(abs(x-u)<=tol and abs(y-v)<=tol for (x,y),(u,v) in zip(p,q)) for (op,p),(oq,q) in zip(a,b))

def check_source(f,path,angle):
    t=top(f); ps=f['name'].getDebugName(6); v=t.version
    require(f.sfntVersion=='OTTO' and not hasattr(t,'ROS') and len(f.getGlyphOrder())==368 and f['head'].unitsPerEm==1000, f'{path.name}: unexpected font format/inventory')
    require(path.name==f'{ps}-{v}.otf' and abs(f['head'].fontRevision-float(v))<=1/65536 and f['post'].italicAngle==angle,f'{path.name}: name/version/angle mismatch')
    require(all(tag in f for tag in ('GSUB','GPOS','GDEF')),f'{path.name}: missing layout table')

def unshear(rec,s):
    return [(op,tuple((x-y*s,y) for x,y in pts)) for op,pts in rec]

def repair(data,path,reference=None):
    f=load(data); shear=S if 'Oblique' in path.name else 0
    check_source(f,path,-10 if shear else 0); t=top(f); order=f.getGlyphOrder()[:]
    original={n:outline(f,n) for n in order}; original_bounds={n:t.CharStrings[n].calcBounds(t.CharStrings) for n in GLYPHS}; raw={tag:f.reader[tag] for tag in f.reader.keys() if tag not in {'CFF ','head','name'}}
    expanded=load(data);expanded['CFF '].cff.desubroutinize()
    expected={}; bases={n:first(unshear(original[n][0],shear)) for n in GLYPHS}
    for n in GLYPHS:
        rec,w=original[n]; base=bases[n]
        require(near(base,bases['m' if n=='m' else 'n']),f'{n}: unexpected base contour')
        if reference is not None: require(near(base,reference[n]),f'{n}: oblique not a 10-degree shear of upright source')
        coords=M if n=='m' else N; hits=[]; result=[]
        for j,(op,pts) in enumerate(rec):
            points=[]
            for x,y in pts:
                key=(round(x-y*shear),round(y))
                if j<len(base) and key in coords:
                    require(abs(x-y*shear-key[0])<EPS and abs(y-key[1])<EPS,f'{n}: unexpected point position')
                    yy=0 if key[1]==-1 else 600
                    xx=otRound((x+(yy-y)*shear)*65536)/65536
                    points.append((xx,yy)); hits.append(key)
                else: points.append((x,y))
            result.append((op,tuple(points)))
        require(len(hits)==6 and set(hits)==coords,f'{n}: expected six specific source points')
        c=top(expanded).CharStrings[n];c.decompile();require(not HINTS.intersection(x for x in c.program if isinstance(x,str)),f'{n}: source hints require review')
        require(w==f['hmtx'][n][0],f'{n}: width mismatch')
        priv=t.Private;pen=T2CharStringPen(None if w==priv.defaultWidthX else w-priv.nominalWidthX,None,roundTolerance=0)
        replayRecording(result,pen);t.CharStrings[n]=pen.getCharString(priv,f['CFF '].cff.GlobalSubrs,optimize=False);expected[n]=(result,w)
    # Preserve existing global bounds, spacing and layout; verify calculated bounds still fit.
    old_box=tuple(t.FontBBox);t.recalcFontBBox();require(tuple(t.FontBBox)==old_box,'Global CFF bounds changed')
    old=t.version;major,rev=old.split('.');new=f'{major}.{int(rev)+1:03d}';t.version=new;f['head'].fontRevision=float(new)
    for r in f['name'].names:
        if r.nameID in (3,5):
            v=r.toUnicode();require(old in v,'Version absent in name record');r.string=v.replace(old,new,1).encode(r.getEncoding())
    for tag,b in raw.items():
        tab=DefaultTable(tag);tab.data=b;f[tag]=tab
    buf=io.BytesIO();f.save(buf);out=buf.getvalue();v=load(out)
    require(v.getGlyphOrder()==order and set(v.reader.keys())==set(f.reader.keys()),'Glyph/table inventory changed')
    for tag,b in raw.items():require(v.reader[tag]==b,f'{tag}: protected table changed')
    for n in order:
        r,w=outline(v,n);er,ew=expected.get(n,original[n]);require(w==ew and (near(r,er,2/65536) if n in expected else r==er),f'{n}: unexpected serialized outline/width change')
    for n in GLYPHS:
        bounds=top(v).CharStrings[n].calcBounds(top(v).CharStrings); old_bounds=original_bounds[n]
        require(abs(bounds[0]-old_bounds[0])<EPS and abs(bounds[2]-old_bounds[2])<EPS and abs(bounds[3]-old_bounds[3])<EPS and abs(bounds[1]-max(old_bounds[1],0 if old_bounds[1]>=-1.001 else old_bounds[1]))<EPS, f'{n}: unexpected bounds change')
        require(otRound(bounds[0])==v['hmtx'][n][1], f'{n}: LSB inconsistent with corrected bounds')
    require(top(v).version==new and v['name'].getDebugName(5)=='Version '+new and abs(v['head'].fontRevision-float(new))<=1/65536,'Version mismatch')
    return path.name.replace(old,new),out,bases

def audit_cusp(data,path):
    f=load(data);check_source(f,path,-10);rec,_=outline(f,'aogonek');r=unshear(rec,S)
    # At y=200 the two cubic segments meet in a designed, tangent cusp.
    # On opposite sides of its tangent, their remaining control points are separated.
    hits=[]
    for i,(op,a) in enumerate(r[:-1]):
        if op=='curveTo' and abs(a[-1][0]-400)<EPS and abs(a[-1][1]-200)<EPS and r[i+1][0]=='curveTo':
            b=r[i+1][1];p=r[i-1][1][-1];cx,cy=a[-1]
            require(abs(a[-2][0]-cx)<EPS and abs(b[0][0]-cx)<EPS and a[-3][0]<cx-1 and p[0]<cx-1 and b[1][0]>cx+1 and b[2][0]>cx+1, f'{path.name}: cubic cusp differs from expected design')
            require(p[1]<=a[0][1]<=a[1][1]<cy and cy>b[0][1]>b[1][1]>b[2][1], f'{path.name}: unexpected cusp progression')
            hits.append(max(abs(a[-2][0]-cx),abs(b[0][0]-cx)))
    require(len(hits)==1,f'{path.name}: expected exactly one designed cusp')
    return hits[0]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input-dir',type=Path,default=Path('functional-v3'));p.add_argument('--output-dir',type=Path,default=Path('otf-corrections'));a=p.parse_args()
    paths=[a.input_dir/n for n in NAMES];require(all(x.is_file() for x in paths),'Missing source(s): '+', '.join(str(x) for x in paths if not x.is_file()));require(not a.output_dir.exists(),'Output directory already exists; choose a new one')
    data=[x.read_bytes() for x in paths];results=[]
    for path,b in zip(paths[2:],data[2:]):
        e=audit_cusp(b,path);print(f'PASS: {path.name}; cubic cusp tangent within {e:.8f} units; no source edit',flush=True)
    name,b,base=repair(data[0],paths[0]);results.append((name,b));print(f'PASS: {paths[0].name} -> {name}; 6 glyphs, 36 points; protected tables unchanged',flush=True)
    name,b,_=repair(data[1],paths[1],base);results.append((name,b));print(f'PASS: {paths[1].name} -> {name}; 6 glyphs, 36 points; protected tables unchanged',flush=True)
    require(all(x.read_bytes()==b for x,b in zip(paths,data)),'Source file changed')
    a.output_dir.mkdir(parents=True)
    for name,b in results:(a.output_dir/name).write_bytes(b)
    print(f'Wrote two revised CFF1 OTFs to {a.output_dir}; originals untouched.')
if __name__=='__main__': main()
