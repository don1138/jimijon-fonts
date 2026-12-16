#!/usr/bin/env python3
"""Jimijon functional glyph/layout additions v1.0.0 (2026-12-15).

Static Jimijon CFF1 OTFs, upright or oblique; fontTools only.
Adds two blank zero-width separators, a dotted circle, a dotless iogonek
alternate and six ligature caret records. No existing glyph artwork changes.
Copies iogonek kerning to its alternate in the original lookups. Existing
layout and glyph IDs are retained. Version increments independently per input.
Run with --dry-run first. Never overwrites existing outputs or input fonts.
Optional --inheritance-map kerning_inheritance.csv stages an updated copy.
"""
import argparse, copy, csv, io, math, re, sys, tempfile
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildAnchor, buildBaseRecord, buildLigCaretList

VERSION='1.0.0'
ALT='iogonek.dotless'
CIRCLE='uni25CC'
NEW={'uni2028':0x2028,'uni2029':0x2029,CIRCLE:0x25CC}
CARETS={'ff':[450],'fi':[450],'fl':[450],'ffi':[450,900],'ffl':[450,900],'st':[525]}
FAMILIES={'Jimijon','Jimijon Rounded','Jimijon Sanded','Jimijon Stubbed'}
MUTABLE={'CFF ','head','hhea','hmtx','maxp','OS/2','name','cmap','GSUB','GPOS','GDEF'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def load(data):
    return TTFont(io.BytesIO(data),checkChecksums=2,recalcTimestamp=False,recalcBBoxes=False)

def top(f):return f['CFF '].cff.topDictIndex[0]

def draw(f,g):
    p=RecordingPen(); f.getGlyphSet()[g].draw(p); return p.value

def bounds(rec):
    p=BoundsPen(None); replayRecording(rec,p); return p.bounds

def contours(rec):
    out=[]; part=[]
    for op,pts in rec:
        if op=='moveTo': require(not part,'Unclosed contour')
        part.append((op,pts))
        if op=='closePath':out.append(part);part=[]
    require(not part,'Unclosed contour'); return out

def near(a,b):
    return len(a)==len(b) and all(op==oq and len(p)==len(q) and all(abs(x-u)<=3/65536 and abs(y-v)<=3/65536 for (x,y),(u,v) in zip(p,q)) for (op,p),(oq,q) in zip(a,b))

def dot_circle(shear):
    # Eight 40-unit dots on a 300-unit centreline diameter; 340-unit ink
    # width upright, y=130..470, advance=390. Oblique uses the usual shear.
    p=RecordingPen(); k=4*(math.sqrt(2)-1)/3; r=20
    for i in range(8):
        a=i*math.pi/4; x=170+150*math.cos(a); y=300+150*math.sin(a)
        p.moveTo((x+r,y))
        p.curveTo((x+r,y+k*r),(x+k*r,y+r),(x,y+r))
        p.curveTo((x-k*r,y+r),(x-r,y+k*r),(x-r,y))
        p.curveTo((x-r,y-k*r),(x-k*r,y-r),(x,y-r))
        p.curveTo((x+k*r,y-r),(x+r,y-k*r),(x+r,y))
        p.closePath()
    return [(op,tuple((otRound((x+shear*y)*65536)/65536,otRound(y*65536)/65536) for x,y in pts)) for op,pts in p.value]

def add_cff(f,g,rec,advance):
    t=top(f); cs=t.CharStrings; priv=t.Private
    require(cs.charStringsAreIndexed and g not in cs.charStrings,'Unsupported glyph insertion')
    pen=T2CharStringPen(None if advance==priv.defaultWidthX else advance-priv.nominalWidthX,None,roundTolerance=0)
    replayRecording(rec,pen)
    cs.charStrings[g]=len(cs.charStringsIndex)
    cs.charStringsIndex.append(pen.getCharString(priv,f['CFF '].cff.GlobalSubrs,optimize=False))
    t.charset.append(g)
    f['hmtx'][g]=(advance,otRound(bounds(rec)[0]) if rec else 0)

def kern_groups(f):
    t=f['GPOS'].table; ids={i for r in t.FeatureList.FeatureRecord if r.FeatureTag=='kern' for i in r.Feature.LookupListIndex}
    require(ids and 'kern' not in f,'Unsupported kerning structure')
    groups={}; seen=set()
    for i in sorted(ids):
        l=t.LookupList.Lookup[i]; require(l.LookupType==2 and l.LookupFlag in (0,8),'Unsupported kern lookup')
        for j,s in enumerate(l.SubTable):
            require(s.Format==1 and s.ValueFormat1==4 and s.ValueFormat2==0,'Unsupported kern subtable')
            group={}
            for g,ps in zip(s.Coverage.glyphs,s.PairSet):
                for r in ps.PairValueRecord:
                    key=(g,r.SecondGlyph);require(key not in seen,'Duplicate pair');seen.add(key);group[key]=r.Value1.XAdvance
            groups[i,j]=group
    return groups

def alias_pairs(group):
    result=dict(group)
    for (a,b),v in group.items():
        for x in (a,ALT) if a=='iogonek' else (a,):
            for y in (b,ALT) if b=='iogonek' else (b,):
                result[x,y]=v
    return result

def extend_kern(f):
    old=kern_groups(f); gm=f.getReverseGlyphMap()
    for (i,j),group in old.items():
        s=f['GPOS'].table.LookupList.Lookup[i].SubTable[j]
        sets=dict(zip(s.Coverage.glyphs,s.PairSet))
        for a,ps in list(sets.items()):
            if a=='iogonek':sets[ALT]=copy.deepcopy(ps)
        for ps in sets.values():
            for r in list(ps.PairValueRecord):
                if r.SecondGlyph=='iogonek':
                    v=copy.deepcopy(r);v.SecondGlyph=ALT;ps.PairValueRecord.append(v)
            ps.PairValueRecord.sort(key=lambda r:gm[r.SecondGlyph]);ps.PairValueCount=len(ps.PairValueRecord)
        s.Coverage.glyphs=sorted(sets,key=gm.get);s.PairSet=[sets[g] for g in s.Coverage.glyphs];s.PairSetCount=len(s.PairSet)
    require(kern_groups(f)=={k:alias_pairs(v) for k,v in old.items()},'Kerning inheritance failed')

def extend_substitution(f):
    t=f['GSUB'].table; lookups=t.LookupList.Lookup
    ctx=[]
    for r in t.FeatureList.FeatureRecord:
        if r.FeatureTag!='ccmp':continue
        for i in r.Feature.LookupListIndex:
            l=lookups[i]
            if l.LookupType!=6:continue
            for s in l.SubTable:
                if s.Format==3 and s.InputGlyphCount==1 and s.LookAheadGlyphCount==1 and set(s.InputCoverage[0].glyphs)=={'i','j'} and len(s.SubstLookupRecord)==1:
                    ctx.append(s)
    require(len(ctx)==1,'Expected existing soft-dot ccmp context')
    s=ctx[0]; ref=s.SubstLookupRecord[0];l=lookups[ref.LookupListIndex]
    require(ref.SequenceIndex==0 and l.LookupType==1 and len(l.SubTable)==1 and l.SubTable[0].mapping=={'i':'dotlessi','j':'uni0237'},'Unexpected soft-dot mapping')
    require(len(s.LookAheadCoverage[0].glyphs)==11,'Unexpected above-mark inventory')
    s.InputCoverage[0].glyphs.append('iogonek');s.InputCoverage[0].glyphs.sort(key=f.getGlyphID)
    l.SubTable[0].mapping['iogonek']=ALT
    return s,l.SubTable[0]

def extend_marks(f,shear):
    t=f['GPOS'].table; ids={i for r in t.FeatureList.FeatureRecord if r.FeatureTag=='mark' for i in r.Feature.LookupListIndex}
    require(len(ids)==1,'Expected one mark lookup');l=t.LookupList.Lookup[next(iter(ids))]
    require(l.LookupType==4 and len(l.SubTable)==1,'Expected direct mark-to-base positioning')
    s=l.SubTable[0]; require(s.Format==1 and s.ClassCount==4,'Unexpected mark classes')
    classes={g:r.Class for g,r in zip(s.MarkCoverage.glyphs,s.MarkArray.MarkRecord)}
    require(classes.get('acutecomb')==0 and classes.get('commaaccentcomb')==1 and classes.get('cedillacomb')==2 and classes.get('ogonekcomb')==3,'Unexpected mark class order')
    rows=dict(zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord)); a=copy.deepcopy(rows['iogonek']);d=rows['dotlessi'].BaseAnchor[0]
    a.BaseAnchor[0]=copy.deepcopy(d)
    rows[ALT]=a
    # Above/below anchors at circle extrema; right-side ogonek at bottom-right
    # reference, using the same shear as all other anchors.
    rows[CIRCLE]=buildBaseRecord([buildAnchor(otRound(x+y*shear),y) for x,y in [(170,470),(170,130),(170,130),(276,174)]])
    s.BaseCoverage.glyphs=sorted(rows,key=f.getGlyphID);s.BaseArray.BaseRecord=[rows[g] for g in s.BaseCoverage.glyphs];s.BaseArray.BaseCount=len(rows)
    return s

def verify_existing_layout(original,v):
    # Undo exactly the added records on a separate verification copy, then
    # compare canonical compiled bytes of every existing layout table.
    before=kern_groups(original);require(kern_groups(v)=={k:alias_pairs(g) for k,g in before.items()},'Existing kerning changed')
    for i,j in before:
        s=v['GPOS'].table.LookupList.Lookup[i].SubTable[j]
        rows=[]
        for a,ps in zip(s.Coverage.glyphs,s.PairSet):
            if a==ALT:continue
            ps.PairValueRecord=[r for r in ps.PairValueRecord if r.SecondGlyph!=ALT];ps.PairValueCount=len(ps.PairValueRecord);rows.append((a,ps))
        s.Coverage.glyphs=[a for a,_ in rows];s.PairSet=[p for _,p in rows];s.PairSetCount=len(rows)
    t=v['GPOS'].table
    for l in t.LookupList.Lookup:
        if l.LookupType==4:
            for s in l.SubTable:
                rows=[(g,r) for g,r in zip(s.BaseCoverage.glyphs,s.BaseArray.BaseRecord) if g not in (ALT,CIRCLE)]
                s.BaseCoverage.glyphs=[g for g,_ in rows];s.BaseArray.BaseRecord=[r for _,r in rows];s.BaseArray.BaseCount=len(rows)
    for l in v['GSUB'].table.LookupList.Lookup:
        if l.LookupType==1:
            for s in l.SubTable:
                if s.mapping.get('iogonek')==ALT:del s.mapping['iogonek']
        elif l.LookupType==6:
            for s in l.SubTable:
                if s.Format==3 and s.InputGlyphCount==1 and set(s.InputCoverage[0].glyphs)=={'i','j','iogonek'}:s.InputCoverage[0].glyphs.remove('iogonek')
    g=v['GDEF'].table;g.LigCaretList=None
    for n in (*NEW,ALT):del g.GlyphClassDef.classDefs[n]
    for tag in ('GSUB','GPOS','GDEF'):
        require(v[tag].compile(v)==original[tag].compile(original),f'Existing {tag} changed outside additions')

def prepare(source):
    data=source.read_bytes();original=load(data);f=load(data)
    require(f.sfntVersion=='OTTO' and 'CFF ' in f and not {'CFF2','fvar','DSIG'}.intersection(f.reader.keys()),'Expected unsigned static CFF1 OTF')
    require({'GPOS','GSUB','GDEF'}<=set(f.reader.keys()),'Missing layout tables')
    t=top(f); old=t.version; ps=f['name'].getDebugName(6);style=f['name'].getDebugName(2)
    require(f['name'].getDebugName(1) in FAMILIES and style in ('Bold','Bold Oblique') and f['head'].unitsPerEm==1000,'Unexpected Jimijon font')
    require(re.fullmatch(r'\d+\.\d{3}',old) and source.name==f'{ps}-{old}.otf' and abs(f['head'].fontRevision-float(old))<=1/65536,'Filename/version mismatch')
    major,rev=old.split('.');require(int(rev)<999,'Revision overflow');new=f'{major}.{int(rev)+1:03d}'
    angle=f['post'].italicAngle;require(angle==(-10 if style=='Bold Oblique' else 0),'Unexpected slant');shear=math.tan(math.radians(-angle))
    order=f.getGlyphOrder()[:]; cmap=f.getBestCmap().copy()
    require(len(order)==364 and len(cmap)==361 and not set(NEW.values()).intersection(cmap) and not set((*NEW,ALT)).intersection(order),'Expected original 364-glyph inventory')
    require(cmap.get(0x12f)=='iogonek' and not hasattr(t,'ROS'),'Unexpected iogonek/CFF')
    rec=draw(original,'iogonek'); pieces=contours(rec); dot=[p for p in pieces if bounds(p)[1]>600]; body=[p for p in pieces if bounds(p)[3]<=600.001]
    require(len(dot)==1 and len(body)+1==len(pieces) and body,'Cannot isolate iogonek dot safely')
    alternate=[op for p in body for op in p];require(bounds(alternate)[1]<0 and abs(bounds(alternate)[3]-600)<.001,'Unexpected iogonek geometry')
    require(near(dot[0],next(p for p in contours(draw(original,'i')) if bounds(p)[1]>600)) or all(abs(x-y)<1 for x,y in zip(bounds(dot[0]),bounds(next(p for p in contours(draw(original,'i')) if bounds(p)[1]>600)))),'iogonek dot does not match i')
    planned={'uni2028':([],0),'uni2029':([],0),CIRCLE:(dot_circle(shear),390),ALT:(alternate,f['hmtx']['iogonek'][0])}
    # CFF charset can be the same list as TTFont glyphOrder; append exactly once.
    require(t.charset==order,'Unexpected CFF charset')
    for n,(r,w) in planned.items():add_cff(f,n,r,w)
    f.setGlyphOrder(t.charset[:]);t.numGlyphs=len(t.charset);f['maxp'].numGlyphs=len(t.charset)
    for sub in f['cmap'].tables:
        require(sub.isUnicode() and sub.format in (4,12),'Unsupported cmap subtable')
        sub.cmap.update({cp:n for n,cp in NEW.items()})
    g=f['GDEF'].table;require(g.LigCaretList is None and g.AttachList is None,'Existing GDEF carets/attachments need review')
    require(g.GlyphClassDef.classDefs.get('iogonek')==1,'Unexpected iogonek GDEF class')
    g.GlyphClassDef.classDefs.update({n:1 for n in planned})
    # Only actual liga outputs, not ccmp composites, receive carets.
    liga={r.LigGlyph:len(r.Component) for feat in f['GSUB'].table.FeatureList.FeatureRecord if feat.FeatureTag=='liga' for i in feat.Feature.LookupListIndex for s in f['GSUB'].table.LookupList.Lookup[i].SubTable for ls in s.ligatures.values() for r in ls}
    require(liga=={k:len(v) for k,v in CARETS.items()},'Unexpected ligature inventory')
    require(all(0<x<f['hmtx'][n][0] for n,coords in CARETS.items() for x in coords),'Caret outside advance')
    g.LigCaretList=buildLigCaretList(CARETS,{},f.getReverseGlyphMap())
    extend_substitution(f);extend_marks(f,shear);extend_kern(f)
    os2=f['OS/2'];oldbits=os2.getUnicodeRanges();os2.recalcUnicodeRanges(f);os2.setUnicodeRanges(oldbits|os2.getUnicodeRanges());os2.updateFirstAndLastCharIndex(f)
    # Recalculate actual horizontal extrema for the added glyphs. Preserve vertical metrics.
    t.recalcFontBBox();f['head'].xMin,f['head'].yMin,f['head'].xMax,f['head'].yMax=map(otRound,t.FontBBox)
    require(f['head'].yMax<=os2.usWinAscent and -f['head'].yMin<=os2.usWinDescent,'New outlines exceed clipping metrics')
    f['hhea'].recalc(f);t.version=new;f['head'].fontRevision=float(new)
    for n in f['name'].names:
        if n.nameID in (3,5):
            s=n.toUnicode();require(old in s,'Missing original version in name');n.string=s.replace(old,new,1).encode(n.getEncoding())
    for tag in set(original.reader.keys())-MUTABLE:
        raw=DefaultTable(tag);raw.data=original.reader[tag];f[tag]=raw
    expected_metrics=f['hmtx'].metrics.copy(); expected_layout={tag:f[tag].compile(f) for tag in ('GPOS','GSUB','GDEF')}
    buf=io.BytesIO();f.save(buf);result=buf.getvalue();v=load(result)
    require(set(v.reader.keys())==set(original.reader.keys()) and v.getGlyphOrder()==order+list(planned),'Glyph/table inventory mismatch')
    require(v.getBestCmap()=={**cmap,**{cp:n for n,cp in NEW.items()}},'Incorrect cmap')
    require(v['hmtx'].metrics==expected_metrics and all(v['hmtx'][n]==original['hmtx'][n] for n in order),'Existing metrics changed')
    require(top(v).version==new and abs(v['head'].fontRevision-float(new))<=1/65536,'Version mismatch')
    for tag in set(original.reader.keys())-MUTABLE:require(v.reader[tag]==original.reader[tag],f'Unrelated table changed: {tag}')
    for tag,expected in expected_layout.items():require(v.reader[tag]==expected,f'Serialized {tag} mismatch')
    verify_existing_layout(original,v)
    # A fresh pair of readers retains untouched CFF bytecode for comparison.
    # Require original charstrings and every existing subroutine to survive.
    oa,va=load(data),load(result);ot,vt=top(oa),top(va)
    require(all(ot.CharStrings[n].bytecode==vt.CharStrings[n].bytecode for n in order),'Original charstring encoding changed')
    for aa,bb in [(oa['CFF '].cff.GlobalSubrs,va['CFF '].cff.GlobalSubrs),(getattr(ot.Private,'Subrs',[]),getattr(vt.Private,'Subrs',[]))]:
        require(len(aa)==len(bb) and all(a.bytecode==b.bytecode for a,b in zip(aa,bb)),'Original subroutine encoding changed')
    require(all(getattr(original['hhea'],k)==getattr(v['hhea'],k) for k in ('ascent','descent','lineGap','caretSlopeRise','caretSlopeRun','caretOffset')),'Existing vertical/caret metrics changed')
    require(all(getattr(original['OS/2'],k)==getattr(v['OS/2'],k) for k in ('sTypoAscender','sTypoDescender','sTypoLineGap','usWinAscent','usWinDescent')),'Existing vertical metrics changed')
    for n in order:require(draw(original,n)==draw(v,n),f'Existing outline changed: {n}')
    for n,(r,w) in planned.items():require(near(draw(v,n),r),f'New outline differs: {n}');require(top(v).CharStrings[n].width==w,f'New CFF width differs: {n}')
    require(source.read_bytes()==data,'Source changed')
    print(f'PASS: {source.name} -> {ps}-{new}.otf; 364 existing outlines/advances and original layout preserved; 4 glyphs added, six ligature carets.')
    return f'{ps}-{new}.otf',result

def prepare_map(source, fonts):
    """Return an updated COPY of the current map, with no unrelated edits."""
    from kerning_map import KerningMap
    before=source.read_bytes();text=before.decode('utf-8-sig')
    m=KerningMap(source)
    additions={chr(cp):('zero','zero') for cp in NEW.values()}
    additions[ALT]=('excluded','excluded')
    newrows=[]
    for ch,rule in additions.items():
        if ch in m.rules:require(m.rules[ch]==rule,f'Existing map rule for {ch!r} conflicts')
        else:newrows.append((ch,*rule))
    if not newrows: result=before
    else:
        ending='\r\n' if b'\r\n' in before else '\n'
        out=io.StringIO(newline='');csv.writer(out,lineterminator=ending).writerows(newrows)
        result=before+(b'' if before.endswith(b'\n') else ending.encode())+out.getvalue().encode('utf8')
    with tempfile.TemporaryDirectory() as d:
        check=Path(d)/source.name;check.write_bytes(result);newmap=KerningMap(check)
        require(newmap.rules=={**m.rules,**additions},'Unexpected map change')
        for data in fonts:newmap.validate_font(load(data))
    require(source.read_bytes()==before,'Inheritance map changed during preparation')
    print(f'PASS: inheritance map; {len(newrows)} new rules, all existing rules preserved.')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sources',nargs='+',type=Path);p.add_argument('--output-dir',type=Path,default=Path('functional-v3'));p.add_argument('--dry-run',action='store_true');p.add_argument('--inheritance-map',type=Path,help='Validate and stage an updated copy of the current CSV in output-dir');p.add_argument('--version',action='version',version=VERSION);a=p.parse_args()
    try:
        outputs=[];seen=set()
        for source in a.sources:
            name,data=prepare(source);dest=a.output_dir/name;require(dest not in seen and not dest.exists() and not dest.is_symlink(),f'Output already exists or duplicated: {dest}');seen.add(dest);outputs.append((dest,data))
        font_count=len(outputs)
        if a.inheritance_map:
            dest=a.output_dir/a.inheritance_map.name
            require(not dest.exists() and not dest.is_symlink() and dest not in seen,f'Output already exists or duplicated: {dest}')
            outputs.append((dest,prepare_map(a.inheritance_map,[data for _,data in outputs])))
        if not a.dry_run:
            a.output_dir.mkdir(parents=True,exist_ok=True)
            for dest,data in outputs:
                with dest.open('xb') as stream:stream.write(data)
        print(f'{"Dry run: validated" if a.dry_run else "Wrote"} {font_count} OTFs'+('; no files written.' if a.dry_run else f' to {a.output_dir}.'))
    except Exception as e:p.exit(1,f'ERROR: {e}\n')

if __name__=='__main__':main()
