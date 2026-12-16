#!/usr/bin/env python3
# ================================================================
# JIMIJON LATIN CORE COMPLETION
# Version: 1.3.0 | Modified: 2026-12-12
# ================================================================
#
# PURPOSE
# Add the remaining GF Latin Core glyphs to the expanded Sharp font.
# Finalize layout for all four Jimijon designs, upright and oblique.
# Preserve existing glyphs and metrics except explicitly supplied $, ^ and §
# redraws; keep kerning and substitutions intact.
# The original glyph_import.py (1.1.0) remains unchanged.
#
# REQUIREMENTS
# Activate the existing virtual environment. Keep glyph_import.py
# (1.1.0 or compatible) and font_optimize.py beside this script.
# Dependencies: fontTools, Shapely, freetype-py.
#
# COMMANDS (from Font Engineering)
#
# 1. Add the 35 missing glyphs, preserving the current GPOS and GSUB:
# python3 latin_core.py add Distribution/Jimijon-Bold-2.090.otf \
#   "More Latin Core.txt" Jimijon-Sharp-Accented-Characters-Updated.txt \
#   2.091 --replacements "dollar caret section.txt" --dry-run
# --replacements is optional; when supplied, replace only $, ^ and §.
# Remove --dry-run to write the new font. No source is overwritten.
#
# 2. Finish kerning using the existing tools, THEN add mark positioning
#    and language-specific layout to the approved kerned font:
# python3 latin_core.py layout SOURCE.otf NEW_VERSION --dry-run
# Remove --dry-run after validation. The existing kerning tools accept
# kern-only GPOS, so do not finalize layout before kerning is complete.
#
# DESIGN
# Five supplied outlines: Þ þ ẞ ȷ ¶. Standard 0/50 sidebearings.
# Optional redraws: $, ASCII ^ and § only, same 0/50 sidebearings;
# preserve original glyph names, indices, Unicode mappings and kerning.
# Review kerning for all three redrawn glyphs before finalizing layout.
# Spacing marks: reuse exact chart shapes, 25/25 sidebearings; above marks
# aligned to the lowercase accent zone, like the existing grave accent.
# Combining marks: zero advance; anchor coordinates preserve the chart's
# vertical relationships. Canonical precomposed glyphs retain their
# individual approved outlines via ccmp. Generic mark and mkmk positions
# are starting points requiring optical review for non-precomposed text.
# Catalan dots: reuse middle dot; center at x-height/cap-height midpoint.
# Uppercase dot advance 50, balanced between L stems (75-unit side gaps
# for the approved Sharp L). Turkish dotted i duplicates existing i.
# No Latin Plus additions. The GF guide separately recommends U+25CC
# dotted circle; it is not part of this 324-glyph Core inventory.
# ================================================================

import argparse
import copy
import io
import math
import sys
import unicodedata as ud
import xml.etree.ElementTree as ET
from pathlib import Path
from fontTools import agl
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables import otTables
from fontTools.misc.roundTools import otRound
from fontTools.misc.transform import Transform
from fontTools.misc.xmlWriter import XMLWriter
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import font_optimize as opt
import glyph_import as gi

require = opt.require
# Official GF_Latin_Core.nam repertoire (319 Unicode codepoints).
# https://github.com/googlefonts/glyphsets/blob/main/data/results/nam/GF_Latin_Core.nam
CORE_LETTERS = '''ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz
ÀÁÂÃÄÅĀĂĄÆÇĆĊČÐĎĐÈÉÊËĒĖĘĚĞĠĢĦÌÍÎÏĪĮİĶĹĻĽŁÑŃŅŇÒÓÔÕÖØŐŒŔŘŚŞŠȘẞÞŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ
àáâãäåāăąæçćċčðďđèéêëēėęěğġģħìíîïīįıȷķĺļľłñńņňòóôõöøőœŕřśşšșßþťțùúûüūůűųŵẁẃẅýŷÿỳźżžªº'''
CORE_OTHER = "0123456789!\"#'()*,-./:;?[\\]_{}¡«·»¿–—‘’‚“”„•…‹›$%&+<=>@^|~¢£¥€§©®°¶™×÷−`¨¯´¸ˆˇ˘˙˚˛˜˝"
# mark cp, glyph name, source chart character, source ID suffix, spacing cp/name
MARKS = [
    (0x0300,'gravecomb','À','Grave',0x0060,'grave'),
    (0x0301,'acutecomb','Á','Acute',0x00B4,'acute'),
    (0x0302,'circumflexcomb','Â','Circumflex',0x02C6,'circumflex'),
    (0x0303,'tildecomb','Ã','Tilde',0x02DC,'tilde'),
    (0x0304,'macroncomb','Ā','Macron',0x00AF,'macron'),
    (0x0306,'brevecomb','Ă','Breve',0x02D8,'breve'),
    (0x0307,'dotaccentcomb','İ','Dot-above',0x02D9,'dotaccent'),
    (0x0308,'dieresiscomb','Ä','Diaeresis',0x00A8,'dieresis'),
    (0x030A,'ringcomb','Å','Ring-above',0x02DA,'ring'),
    (0x030B,'hungarumlautcomb','Ő','Double-acute',0x02DD,'hungarumlaut'),
    (0x030C,'caroncomb','Č','Caron',0x02C7,'caron'),
    (0x0326,'commaaccentcomb','Ș','Comma-below',None,None),
    (0x0327,'cedillacomb','Ç','Cedilla',0x00B8,'cedilla'),
    (0x0328,'ogonekcomb','Ą','Ogonek',0x02DB,'ogonek'),
]
CORE = {ord(c) for c in CORE_LETTERS if not c.isspace()} | set(map(ord,CORE_OTHER+' \u00a0')) | {m[0] for m in MARKS}
INTERNAL = {'caroncomb.alt','idotaccent','periodcentered.loclCAT','periodcentered.loclCAT.case'}
ART = {'Uppercase-Thorn':0x00DE,'Lowercase-Thorn':0x00FE,'Uppercase-Eszett--Sharp-S-':0x1E9E,'Dotless-J':0x0237,'Pillcrow':0x00B6}
REPLACEMENTS = {'Dollar-Sign':0x0024, 'Caret':0x005E, 'Section-Mark':0x00A7}
MISSING = set(ART.values()) | {m[0] for m in MARKS} | {m[4] for m in MARKS if m[4] not in (None,0x60)}
assert len(CORE)==319 and len(MISSING)==31


def translated(rec, dx=0, dy=0):
    p=RecordingPen(); replayRecording(rec,TransformPen(p,Transform(1,0,0,1,dx,dy))); return p.value


def draw(font,name):
    p=RecordingPen(); font.getGlyphSet()[name].draw(p); return p.value


def chart_mark(groups,layer,ch,suffix):
    e=groups[ord(ch)]
    b=[x for x in e if x.get(gi.AFF,x.get('id','')).endswith('-base')]
    m=[x for x in e if x.get(gi.AFF,x.get('id','')).endswith('-'+suffix)]
    require(len(b)==len(m)==1,f'{ch}: expected one base and one {suffix} mark')
    gt=layer.transform(gi.matrix(e)); bt=gt.transform(gi.matrix(b[0]))
    tr=Transform(1,0,0,-1,-bt.dx,bt.dy).transform(gt)
    rec,_,deferred,_=gi.join_parts(list(gi.artwork(m[0],tr)),ch,False)
    require(not deferred,f'{ch}: incomplete mark extraction')
    return rec


def font_check(font, layout=False):
    ps=font['name'].getDebugName(6)
    angle=font['post'].italicAngle
    allowed={f'Jimijon{variant}-Bold{style}': a for variant in ('','Sanded','Stubbed','Rounded') for style,a in (('',0),('Oblique',-10))}
    require(font.sfntVersion=='OTTO' and 'CFF ' in font and font['head'].unitsPerEm==1000 and (ps in allowed and angle==allowed[ps] if layout else ps=='Jimijon-Bold' and angle==0),'Expected supported Jimijon CFF OTF (add mode requires upright Sharp)')
    opt.check_optimizable(font); opt.check_dependencies()
    cmap=font.getBestCmap()
    require(all(t.isUnicode() and t.format in (4,12) and t.cmap==cmap for t in font['cmap'].tables),'Unsupported cmap subtables')
    return cmap


def add_glyphs(font, artwork_path, chart_path, replacement_path=None):
    cmap=font_check(font); order=font.getGlyphOrder()[:]; top=opt.top(font); cs=top.CharStrings
    require(cs.charStringsAreIndexed,'Expected indexed CFF')
    require(CORE-set(cmap)==MISSING,'Unexpected missing Core inventory: '+ ' '.join(f'U+{cp:04X}' for cp in sorted(CORE-set(cmap))))
    require(not INTERNAL.intersection(order),'Internal glyph already exists')
    groups,_,layer=gi.load_chart(chart_path)
    added={}; mapping={}; replaced={}
    def install(name,cp,rec,advance,replace=False):
        if replace:
            require(cp in REPLACEMENTS.values() and cmap.get(cp)==name and name in order,
                    f'Unauthorized replacement: {name}')
            require(sum(n==name for n in cmap.values())==1,f'{name}: shared glyph would change another character')
            require(name not in replaced,f'Duplicate replacement: {name}')
        else:
            require(name not in order and (cp is None or cp not in cmap),f'Existing glyph or mapping: {name}')
        _,geo=gi.shape(rec); lsb=otRound(gi.bounds(rec)[0]); advance=otRound(advance)
        require(0<=advance<=65535 and -32768<=lsb<=32767,f'{name}: invalid metrics')
        p=T2CharStringPen(None if advance==top.Private.defaultWidthX else advance-top.Private.nominalWidthX,None,roundTolerance=0)
        replayRecording(rec,p); char=p.getCharString(top.Private,font['CFF '].cff.GlobalSubrs)
        if replace:
            cs.charStringsIndex[cs.charStrings[name]]=char
            replaced[name]=(geo,advance,lsb)
        else:
            cs.charStrings[name]=len(cs.charStringsIndex); cs.charStringsIndex.append(char); top.charset.append(name); order.append(name)
            added[name]=(geo,advance,lsb)
            if cp is not None: mapping[cp]=name
        font['hmtx'][name]=(advance,lsb)
        print(f'{"U+%04X"%cp if cp is not None else "internal"} {name}: advance {advance}, LSB {lsb}' + (' [replace]' if replace else ''),flush=True)
    root=ET.parse(artwork_path).getroot(); require(root.tag==gi.NS+'svg' and root.get('viewBox')=='0 0 1000 1300','Unexpected artwork canvas')
    items={e.get('id'):e for e in root if e.get('id')!='GUIDES'}
    require(set(items)==set(ART),'Unexpected artwork inventory')
    for ident,cp in ART.items():
        rec,_,adv,_,deferred,_=gi.extract_standalone(chr(cp),items[ident],gi.matrix(root),False)
        require(not deferred,'Incomplete artwork extraction')
        install(agl.UV2AGL.get(cp,f'uni{cp:04X}'),cp,rec,adv)
    for cp,name,base,suffix,spcp,spname in MARKS:
        rec=chart_mark(groups,layer,base,suffix); x0,y0,x1,y1=gi.bounds(rec)
        # The mark origin is its attachment reference, not its ink edge.
        # For ogonek the right edge of the attachment is the reference.
        # For acute/grave preserve the authored lateral optical offset.
        if cp==0x0328: refx=x1
        elif cp==0x0300: refx=(x0+x1)/2+50
        elif cp==0x0301: refx=(x0+x1)/2-50
        else: refx=(x0+x1)/2
        refy=800 if cp<0x0326 else 0
        install(name,cp,translated(rec,-refx,-refy),0)
        if spcp not in (None,0x60):
            # Match the existing standalone grave's Y zone. Below marks
            # retain their baseline-relative design placement.
            dy=620-y0 if cp<0x0326 else 0
            install(spname,spcp,translated(rec,25-x0,dy),otRound(x1-x0)+50)
    rec=chart_mark(groups,layer,'Ľ','Alternate-caron'); x0,y0,x1,y1=gi.bounds(rec)
    install('caroncomb.alt',None,translated(rec,-x0,-800),0)
    i=cmap[ord('i')]; install('idotaccent',None,draw(font,i),font['hmtx'][i][0])
    dot=draw(font,cmap[0x00B7]); x0,y0,x1,y1=gi.bounds(dot); w=x1-x0; mid=(y0+y1)/2
    install('periodcentered.loclCAT',None,translated(dot,-x0,300-mid),otRound(w)+50)
    L=cmap[ord('L')]; La=font['hmtx'][L][0]
    # The left L stem is 200 units wide in Sharp. Set symmetric gaps
    # to its facing stem and the following L, not to the lower foot.
    lwidth=gi.bounds(draw(font,cmap[ord('l')]))[2]
    capadv=50; leftx=(lwidth+La+capadv-w)/2-La
    install('periodcentered.loclCAT.case',None,translated(dot,leftx-x0,400-mid),capadv)
    if replacement_path is not None:
        root=ET.parse(replacement_path).getroot()
        require(root.tag==gi.NS+'svg' and root.get('viewBox')=='0 0 1000 1300','Unexpected replacement artwork canvas')
        shapes=[e for e in root if e.get('id')!='GUIDES']
        items={e.get('id'):e for e in shapes}
        require(len(shapes)==len(REPLACEMENTS) and set(items)==set(REPLACEMENTS),'Expected exactly Dollar-Sign, Caret and Section-Mark artwork')
        for ident,cp in REPLACEMENTS.items():
            require(cp in cmap,f'Missing source glyph U+{cp:04X}')
            rec,_,adv,lsb,deferred,_=gi.extract_standalone(chr(cp),items[ident],gi.matrix(root),False)
            require(not deferred and lsb==0,'Incomplete replacement extraction or invalid LSB')
            install(cmap[cp],cp,rec,adv,replace=True)
    require(len(replaced)==(len(REPLACEMENTS) if replacement_path is not None else 0),'Unexpected replacement count')
    require(len(added)==35 and len(mapping)==31,'Unexpected addition count')
    font.setGlyphOrder(order); top.numGlyphs=len(order); font['maxp'].numGlyphs=len(order)
    for t in font['cmap'].tables: t.cmap.update(mapping)
    top.recalcFontBBox(); font['head'].xMin,font['head'].yMin,font['head'].xMax,font['head'].yMax=top.FontBBox
    require(font['head'].yMax<=font['OS/2'].usWinAscent and -font['head'].yMin<=font['OS/2'].usWinDescent,'New glyph exceeds clipping metrics')
    font['hhea'].recalc(font)
    os2=font['OS/2']; oldbits=os2.getUnicodeRanges(); os2.recalcUnicodeRanges(font); os2.setUnicodeRanges(oldbits|os2.getUnicodeRanges()); os2.updateFirstAndLastCharIndex(font)
    return added,mapping,replaced


def xml(obj):
    buf=io.BytesIO(); writer=XMLWriter(buf); obj.toXML(writer,None); return buf.getvalue()


def langmap(t):
    out={}
    for sr in t.ScriptList.ScriptRecord:
        s=sr.Script
        if s.DefaultLangSys is not None: out[sr.ScriptTag,'dflt']=s.DefaultLangSys
        out.update({(sr.ScriptTag,r.LangSysTag):r.LangSys for r in s.LangSysRecord})
    return out


def merge_layout(old,new):
    """Append only the new lookups; remap feature and context indices."""
    old_l=old.LookupList.Lookup; new_l=new.LookupList.Lookup; offset=len(old_l)
    def walk(obj,seen):
        if isinstance(obj,(list,tuple)):
            for item in obj: walk(item,seen)
        elif isinstance(obj,dict):
            for item in obj.values(): walk(item,seen)
        elif hasattr(obj,'__dict__') and id(obj) not in seen:
            seen.add(id(obj))
            if isinstance(obj,(otTables.SubstLookupRecord,otTables.PosLookupRecord)):
                obj.LookupListIndex+=offset
            for v in vars(obj).values(): walk(v,seen)
    walk(new_l,set()); old_l.extend(new_l); old.LookupList.LookupCount=len(old_l)
    of=old.FeatureList.FeatureRecord; nf=new.FeatureList.FeatureRecord
    for f in nf: f.Feature.LookupListIndex=[i+offset for i in f.Feature.LookupListIndex]
    # Keep separate feature records for localized feature variants.
    combined=of+nf; ordered=sorted(range(len(combined)),key=lambda i:combined[i].FeatureTag)
    index={prior:after for after,prior in enumerate(ordered)}
    oldlangs=langmap(old); newlangs=langmap(new); nold=len(of)
    old_defaults={k:copy.deepcopy(v) for k,v in oldlangs.items()}
    allkeys=set(oldlangs)|set(newlangs)
    scripts={r.ScriptTag:r for r in old.ScriptList.ScriptRecord}
    for script,lang in sorted(allkeys):
        key=(script,lang)
        prior=old_defaults.get(key) or old_defaults.get((script,'dflt')) or old_defaults.get(('DFLT','dflt'))
        ext=newlangs.get(key)
        # A new language inherits the original default features; old
        # languages keep their existing feature associations exactly.
        features=list(prior.FeatureIndex) if prior else []
        req=prior.ReqFeatureIndex if prior else 0xffff
        if ext:
            require(ext.ReqFeatureIndex==0xffff,'Unexpected required feature in extension')
            features.extend(nold+i for i in ext.FeatureIndex)
        ls=otTables.LangSys(); ls.LookupOrder=None; ls.ReqFeatureIndex=0xffff if req==0xffff else index[req]
        ls.FeatureIndex=sorted(set(index[i] for i in features)); ls.FeatureCount=len(ls.FeatureIndex)
        if script not in scripts:
            sr=otTables.ScriptRecord(); sr.ScriptTag=script; sr.Script=otTables.Script(); sr.Script.DefaultLangSys=None; sr.Script.LangSysRecord=[]; scripts[script]=sr
        s=scripts[script].Script
        if lang=='dflt': s.DefaultLangSys=ls
        else:
            s.LangSysRecord=[r for r in s.LangSysRecord if r.LangSysTag!=lang]
            lr=otTables.LangSysRecord(); lr.LangSysTag=lang; lr.LangSys=ls; s.LangSysRecord.append(lr)
            s.LangSysRecord.sort(key=lambda r:r.LangSysTag)
        s.LangSysCount=len(s.LangSysRecord)
    old.ScriptList.ScriptRecord=[scripts[k] for k in sorted(scripts)]; old.ScriptList.ScriptCount=len(scripts)
    old.FeatureList.FeatureRecord=[combined[i] for i in ordered]; old.FeatureList.FeatureCount=len(combined)


def layout_features(font):
    cmap=font_check(font, layout=True); order=font.getGlyphOrder()
    shear=math.tan(math.radians(-font['post'].italicAngle))
    def upright_bounds(name):
        pen=RecordingPen()
        replayRecording(draw(font,name),TransformPen(pen,Transform(1,0,-shear,1,0,0)))
        return gi.bounds(pen.value)
    def anchor(x,y):
        return f'<anchor {otRound(x+shear*y)} {otRound(y)}>'
    # Explicit kern records are unchanged; IgnoreMarks permits kerning
    # through intervening nonspacing combining glyphs.
    gpos=font['GPOS'].table
    kern_indices={idx for f in gpos.FeatureList.FeatureRecord if f.FeatureTag=='kern' for idx in f.Feature.LookupListIndex}
    for idx in kern_indices:
        lookup=gpos.LookupList.Lookup[idx]
        require(lookup.LookupType==2,'Unsupported kerning lookup type')
        lookup.LookupFlag |= 0x0008
    # Classify original ligature outputs, not canonical compositions.
    ligatures=set()
    for lookup in font['GSUB'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            typ=lookup.LookupType
            if typ==7: typ,sub=sub.ExtensionLookupType,sub.ExtSubTable
            if typ==4:
                ligatures.update(lig.LigGlyph for records in sub.ligatures.values() for lig in records)
    require(set(('ff','fi','fl','ffi','ffl','st'))<=ligatures,'Missing expected ligatures')
    require(CORE<=set(cmap) and INTERNAL<=set(order),'Complete glyph inventory first')
    require('GDEF' not in font,'GDEF already exists; unsupported layout baseline')
    for tag in ('GSUB','GPOS'):
        require(tag in font and font[tag].table.Version==0x10000,'Expected existing simple '+tag)
    require({x.FeatureTag for x in font['GPOS'].table.FeatureList.FeatureRecord}=={'kern'},'Expected kern-only GPOS; layout already present or unsupported')
    require(not ({x.FeatureTag for x in font['GSUB'].table.FeatureList.FeatureRecord}&{'ccmp','locl'}),'Layout already present')
    gn=lambda c:cmap[ord(c)]
    marks={cp:name for cp,name,*_ in MARKS}
    # Existing canonical compositions are preferred to synthetic positioning.
    fea=['languagesystem DFLT dflt;','languagesystem latn dflt;','languagesystem latn CAT;','languagesystem latn TRK;','languagesystem latn AZE;']
    comp=[]
    for cp,name in sorted(cmap.items()):
        nfd=ud.normalize('NFD',chr(cp)); cps=list(map(ord,nfd))
        if len(cps)>1 and all(x in cmap for x in cps) and all(x in marks for x in cps[1:]):
            comp.append((cps,name))
    fea+=['feature ccmp {','lookup CanonicalCompose {']
    for cps,name in sorted(comp,key=lambda x:(-len(x[0]),x[0])):
        fea.append('sub '+' '.join(cmap[x] for x in cps)+' by '+name+';')
    fea+=['} CanonicalCompose;','lookup SoftDotted {',
          'sub ['+gn('i')+' '+gn('j')+"]' ["+' '.join(name for cp,name in marks.items() if cp<0x0326)+'] by ['+gn('ı')+' '+gn('ȷ')+'];',
          '} SoftDotted;','} ccmp;','feature locl {','script latn;','language CAT exclude_dflt;',
          f"sub {gn('l')} {gn('·')}' {gn('l')} by periodcentered.loclCAT;",
          f"sub {gn('L')} {gn('·')}' {gn('L')} by periodcentered.loclCAT.case;",
          'language TRK exclude_dflt;',f"sub {gn('i')} by idotaccent;",'language AZE exclude_dflt;',f"sub {gn('i')} by idotaccent;",'} locl;']
    # Mark classes: one shared top anchor, separate attached bottom forms.
    for cp,name in marks.items():
        cls='TOP' if cp<0x0326 else {0x0326:'COMMA',0x0327:'CEDILLA',0x0328:'OGONEK'}[cp]
        fea.append(f'markClass {name} <anchor 0 0> @MC_{cls};')
    # Alternate caron is used through canonical composition, not as an
    # interchangeable combining mark for arbitrary bases.
    letters={name for cp,name in cmap.items() if ud.category(chr(cp)).startswith('L')}
    letters.add('idotaccent')
    gs=font.getGlyphSet()
    bounds={n:upright_bounds(n) for n in letters}
    fea+=['feature mark {']
    for n in sorted(letters):
        bb=bounds[n]
        if bb is None: continue
        x0,y0,x1,y1=bb; mid=otRound((x0+x1)/2); right=otRound(x1)
        # For descenders, generic bottom placement goes below the lowest
        # ink; precomposed letters use their exact existing artwork.
        low=min(0,otRound(y0)); high=otRound(y1)
        fea.append(f'pos base {n} {anchor(mid,high)} mark @MC_TOP {anchor(mid,low)} mark @MC_COMMA {anchor(mid,low)} mark @MC_CEDILLA {anchor(right,low)} mark @MC_OGONEK;')
    fea+=['} mark;','feature mkmk {']
    for cp,n in marks.items():
        x0,y0,x1,y1=upright_bounds(n); mid=otRound((x0+x1)/2)
        if cp<0x0326: fea.append(f'pos mark {n} {anchor(mid,otRound(y1))} mark @MC_TOP;')
        else: fea.append(f'pos mark {n} {anchor(mid,otRound(y0))} mark @MC_COMMA {anchor(mid,otRound(y0)-20)} mark @MC_CEDILLA {anchor(otRound(x1),otRound(y0)-50)} mark @MC_OGONEK;')
    fea+=['} mkmk;']
    # Compile only an extension in a scratch font. The old font's lookup
    # objects are never passed to the feature compiler for reconstruction.
    tmp=TTFont(); tmp.setGlyphOrder(order)
    addOpenTypeFeaturesFromString(tmp,'\n'.join(fea))
    for tag in ('GSUB','GPOS'):
        merge_layout(font[tag].table,tmp[tag].table)
    # Preserve the i's kerning for its localized duplicate. Existing
    # pair-position records are retained, and only new endpoint records
    # are added via a separate lookup.
    from fontTools.otlLib.builder import buildPairPosGlyphs, buildLookup, buildValue
    i=gn('i'); pairs={}
    for lookup in font['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType!=2: continue
        for sub in lookup.SubTable:
            require(sub.Format==1 and sub.ValueFormat1==4 and sub.ValueFormat2==0,'Unsupported old kerning format')
            for a,ps in zip(sub.Coverage.glyphs,sub.PairSet):
                for rec in ps.PairValueRecord:
                    b=rec.SecondGlyph; k=rec.Value1.XAdvance
                    if i in (a,b) and k:
                        for aa in ([a,'idotaccent'] if a==i else [a]):
                            for bb in ([b,'idotaccent'] if b==i else [b]):
                                if 'idotaccent' in (aa,bb): pairs[aa,bb]=(buildValue({'XAdvance':k}),None)
    if pairs:
        gpos=font['GPOS'].table; lookups=gpos.LookupList.Lookup
        lookups.append(buildLookup(buildPairPosGlyphs(pairs,font.getReverseGlyphMap()),flags=0x0008)); gpos.LookupList.LookupCount=len(lookups)
        for f in gpos.FeatureList.FeatureRecord:
            if f.FeatureTag=='kern': f.Feature.LookupListIndex.append(len(lookups)-1); f.Feature.LookupCount=len(f.Feature.LookupListIndex)
    # Mark classification is explicit; legacy spacing marks are base glyphs.
    font['GDEF']=tmp['GDEF']; gdef=font['GDEF'].table
    require(gdef.GlyphClassDef is not None,'Missing GDEF classes')
    cls=gdef.GlyphClassDef.classDefs
    for n in marks.values(): cls[n]=3
    cls['caroncomb.alt']=3
    for n in order:
        if n=='.notdef' or n in cls: continue
        cls[n]=2 if n in ('ff','fi','fl','ffi','ffl','st') else 1
    for n in ligatures: cls[n]=2
    # Canonical composition lookups are evaluated before existing liga
    # lookups by the shaping engine's ccmp stage. Existing pair values
    # remain unchanged; the only original lookup edit is IgnoreMarks.
    print(f'Added ccmp ({len(comp)} canonical sequences), locl, mark, mkmk, GDEF; {len(pairs)} localized i kerning pairs.')


def bitmap(face,i,flags):
    face.load_glyph(i,flags); g=face.glyph; m=g.metrics; p=g.bitmap
    return (g.bitmap_left,g.bitmap_top,p.width,p.rows,p.pitch,p.pixel_mode,p.num_grays,g.advance.x,g.advance.y,m.width,m.height,m.horiBearingX,m.horiBearingY,m.horiAdvance,m.vertBearingX,m.vertBearingY,m.vertAdvance,bytes(p.buffer))


def run(source,version,mode,artwork_path=None,chart_path=None,dry_run=False,replacement_path=None):
    require(mode=='add' or replacement_path is None,'Replacement artwork is supported only in add mode')
    before=source.read_bytes(); inputs={p:p.read_bytes() for p in (artwork_path,chart_path,replacement_path) if p is not None}
    font=opt.load(before); orig=opt.load(before); old=opt.source_version(font,source)
    require(opt.version_key(version)>opt.version_key(old),'New version must exceed source version')
    cmap=font_check(font, layout=(mode=='layout')); oldorder=font.getGlyphOrder()[:]
    output=opt.output_path(source.stem[:-len(old)]+version+'.otf',True)
    if not dry_run: opt.check_destination(output,source,*inputs)
    old_layout={tag:[xml(x) for x in orig[tag].table.LookupList.Lookup] for tag in ('GSUB','GPOS')}
    if mode=='layout':
        gpos=orig['GPOS'].table
        for idx in {idx for f in gpos.FeatureList.FeatureRecord if f.FeatureTag=='kern' for idx in f.Feature.LookupListIndex}:
            expected=copy.deepcopy(gpos.LookupList.Lookup[idx]); expected.LookupFlag |= 0x0008
            old_layout['GPOS'][idx]=xml(expected)
    if mode=='add':
        added,mapping,replaced=add_glyphs(font,artwork_path,chart_path,replacement_path)
        changed={'head','hhea','maxp','OS/2','name','cmap','CFF ','hmtx'}
    else:
        added={}; mapping={}; replaced={}; layout_features(font); changed={'head','name','CFF ','GSUB','GPOS','GDEF'}
    font['head'].fontRevision=float(version); opt.top(font).version=version
    for n in font['name'].names:
        if n.nameID in (3,5): n.string=opt.revise_name(n.toUnicode(),old,version).encode(n.getEncoding())
    for tag in orig.reader.keys():
        if tag not in changed:
            raw=DefaultTable(tag); raw.data=orig.reader[tag]; font[tag]=raw
    buf=io.BytesIO(); font.save(buf); data=buf.getvalue(); v=opt.load(data); vt=opt.top(v)
    require(v.getGlyphOrder()==oldorder+list(added),'Glyph order changed')
    expected=dict(cmap); expected.update(mapping)
    require(all(t.cmap==expected for t in v['cmap'].tables),'Unexpected cmap change')
    require(CORE<=set(expected) and INTERNAL<=set(v.getGlyphOrder()) and '.notdef' in v.getGlyphOrder(),'Core inventory incomplete')
    for tag in orig.reader.keys():
        if tag not in changed: require(v.reader[tag]==orig.reader[tag],f'Unrelated {tag} changed')
    require(opt.name_records(v)==opt.name_records(orig,old,version) and vt.version==version and abs(v['head'].fontRevision-float(version))<=1/65536,'Version or metadata mismatch')
    require(opt.subroutine_counts(v)==opt.subroutine_counts(orig),'Subroutine count changed')
    oldtop=opt.top(orig)
    require(vt.Private.rawDict==oldtop.Private.rawDict,'CFF private dictionary changed')
    for a,b in zip(orig['CFF '].cff.GlobalSubrs,v['CFF '].cff.GlobalSubrs): require(a.bytecode==b.bytecode,'Global subroutine changed')
    for a,b in zip(getattr(oldtop.Private,'Subrs',[]),getattr(vt.Private,'Subrs',[])): require(a.bytecode==b.bytecode,'Local subroutine changed')
    for n in oldorder:
        if n in replaced: continue
        require(vt.CharStrings[n].bytecode==oldtop.CharStrings[n].bytecode and v['hmtx'][n]==orig['hmtx'][n] and opt.outline(v,n)==opt.outline(orig,n),f'Existing glyph changed: {n}')
    for n,(geo,adv,lsb) in {**added,**replaced}.items():
        rec,_,width=opt.outline(v,n); _,actual=gi.shape(rec)
        require(gi.near(geo,actual) and width==adv and v['hmtx'][n]==(adv,lsb),f'Imported outline or metrics changed: {n}')
    for tag,lookups in old_layout.items():
        require([xml(x) for x in v[tag].table.LookupList.Lookup[:len(lookups)]]==lookups,f'Existing {tag} lookup changed')
    import freetype
    a,b=freetype.Face.from_bytes(before),freetype.Face.from_bytes(data)
    require(a.num_glyphs==len(oldorder) and b.num_glyphs==len(v.getGlyphOrder()),'Raster glyph counts differ')
    for extra in (0,freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_NO_AUTOHINT):
        for size in (12,24,48,96):
            a.set_pixel_sizes(0,size); b.set_pixel_sizes(0,size); flags=freetype.FT_LOAD_RENDER|extra
            for i,n in enumerate(oldorder):
                if n in replaced: bitmap(b,i,flags); continue
                require(bitmap(a,i,flags)==bitmap(b,i,flags),f'Existing raster differs: {n} at {size}px')
            for i in range(len(oldorder),b.num_glyphs): bitmap(b,i,flags)
    require(source.read_bytes()==before and all(p.read_bytes()==value for p,value in inputs.items()),'Input changed during build')
    print(f'PASS: {len(added)} added glyphs; {len(replaced)} replaced; {len(mapping)} new Unicode mappings; {len(v.getGlyphOrder())} glyphs; {len(expected)} encoded characters.')
    preserved=len(oldorder)-len(replaced)
    print(f'PASS: {preserved} original glyphs, {preserved*8} raster comparisons, existing GPOS/GSUB lookup contents and metadata preserved (layout mode: kern IgnoreMarks enabled).')
    if mode=='layout': print('PASS: layout includes explicit ligature classifications and style-aware mark anchors.')
    if replaced: print('PASS: replacement outlines and metrics verified; original glyph IDs and mappings retained. Review $, ^ and § kerning.')
    print('PASS: all 319 Core Unicode values and four internal glyphs present; .notdef present.')
    if mode=='add': print('Layout deferred: run layout mode after completing kerning.')
    print('Not tested: optical approval, application installation, exhaustive collisions or text shaping; layout positioning requires review.')
    if dry_run: print('Dry run only — no font written.'); return data
    opt.write_output(output,data); return data


def main():
    parser=argparse.ArgumentParser(description='Complete Jimijon GF Latin Core: Sharp glyph import and all-style layout')
    sub=parser.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('add',help='Add missing Core glyphs; preserve GPOS and GSUB bytes')
    a.add_argument('source',type=Path); a.add_argument('artwork',type=Path); a.add_argument('chart',type=Path); a.add_argument('version'); a.add_argument('--dry-run',action='store_true')
    a.add_argument('--replacements',type=Path,help='SVG/TXT with exactly Dollar-Sign, Caret and Section-Mark redraws')
    l=sub.add_parser('layout',help='Finalize OpenType mark and localized layout after kerning')
    l.add_argument('source',type=Path); l.add_argument('version'); l.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    try: run(args.source,args.version,args.mode,getattr(args,'artwork',None),getattr(args,'chart',None),args.dry_run,getattr(args,'replacements',None))
    except Exception as e: print(f'ERROR: {e}',file=sys.stderr); return 1
    return 0

if __name__=='__main__': sys.exit(main())
