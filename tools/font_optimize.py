#!/usr/bin/env python3
# ================================================================
# JIMIJON FONT OPTIMIZER
# Version: 3.0.0 | Modified: 2026-11-28
# ================================================================
#
# PURPOSE
#
# Reduces OTF file size through lossless CFF optimization and
# extraction of shared subroutines.
#
# REQUIREMENTS
#
# Python 3.10+, fontTools, freetype-py.
# Activate the existing virtual environment before running.
#
# Install dependencies if needed:
#   python3 -m pip install fonttools freetype-py
#
# On macOS, if FreeType cannot load:
#   brew install freetype
#
# ================================================================
# COMMAND
# ================================================================
#
#   python3 font_optimize.py SOURCE.otf
#
# Example:
#
#   python3 font_optimize.py Masters/JimijonStubbed-Bold-2.021.otf
#
# Output:
#   Distribution/JimijonStubbed-Bold-2.021.otf
#
# Output directory is relative to the script's location.
# The source filename and version are retained.
# No additional version argument is required.
#
# ================================================================
# OPTIMIZATION
# ================================================================
#
# Accepts optimized and unoptimized static non-CID CFF1 OTFs.
#
# Existing CFF subroutines are expanded and validated in memory
# before reoptimization.
#
# If the existing optimized encoding is equal to or smaller
# than the newly optimized encoding, retain the original.
#
# ================================================================
# VALIDATION
# ================================================================
#
# Verifies exact preservation of:
# - Glyph outlines, contour directions and bounds.
# - CFF widths and horizontal metrics.
# - Font metadata and version information.
# - OpenType layout and unrelated tables.
# - FreeType bitmap rendering and metrics at 12, 24, 48 and 96 px,
#   with and without hinting.
#
# Optical spacing and collision reviews remain separate.
#
# ================================================================
# SHARED API
# ================================================================
#
# Provides reusable functions for other production scripts:
#
#   optimize_bytes(data, filename)
#       Optimize font data in memory.
#   unoptimize_bytes(data, filename)
#       Expand existing CFF subroutines in memory.
#   output_path(filename, optimize)
#       Determine the appropriate output path.
#   write_output(path, data)
#       Write validated font data to disk.
#   build(source)
#       Execute the standalone optimization workflow.
#
# ================================================================
# SAFEGUARDS
# ================================================================
#
# - Never modifies or deletes the source font.
# - Never overwrites existing output files.
# - Refuses to overwrite a source already at its destination.
# - Preserves all version metadata.
# - Performs expansion and optimization entirely in memory.
# - Generates no intermediate font files.
# - Saves output only after validation passes.
#
# ================================================================

import argparse, hashlib, io, re, sys
from pathlib import Path
from collections import Counter
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.cffLib.specializer import specializeProgram
from fontTools.misc.psCharStrings import T2CharString
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen

VERSION_RE = re.compile(r"[0-9]+\.[0-9]{3}")
DRAW = {'rmoveto','hmoveto','vmoveto','rlineto','hlineto','vlineto','rrcurveto',
        'hhcurveto','vvcurveto','hvcurveto','vhcurveto','rcurveline','rlinecurve','endchar'}

def require(condition, message):
    if not condition:
        raise ValueError(message)


def version_key(version):
    require(isinstance(version, str) and VERSION_RE.fullmatch(version),
            f"Invalid version {version!r}; use e.g. 2.012")
    return tuple(map(int, version.split(".")))



def source_version(font, source):
    require(font.sfntVersion == "OTTO" and "CFF " in font and "CFF2" not in font
            and "fvar" not in font and "DSIG" not in font,
            "Expected an unsigned static CFF OTF")
    cff = font["CFF "].cff
    require(len(cff.fontNames) == 1, "Expected one CFF font")
    version = cff.topDictIndex[0].version
    version_key(version)
    require(source.suffix.lower() == ".otf" and source.stem.endswith("-" + version),
            f"Source filename must end in -{version}.otf")
    require(abs(font["head"].fontRevision - float(version)) <= 1 / 65536,
            "Source head and CFF versions disagree")
    for name_id in (3, 5):
        records = [n for n in font["name"].names if n.nameID == name_id]
        require(records and all(re.search(r"(?<![0-9])" + re.escape(version) + r"(?![0-9])", n.toUnicode())
                                for n in records), f"Source name ID {name_id} version mismatch")
    return version


def revise_name(text, old, new):
    return re.sub(r"(?<![0-9])" + re.escape(old) + r"(?![0-9])", new, text)



def name_records(font, old=None, new=None):
    return sorted((n.nameID, n.platformID, n.platEncID, n.langID,
                   revise_name(n.toUnicode(), old, new) if old and n.nameID in (3, 5) else n.toUnicode())
                  for n in font["name"].names)



def load(data):
    return TTFont(io.BytesIO(data), recalcTimestamp=False, recalcBBoxes=False, checkChecksums=2)

def top(f): return f['CFF '].cff.topDictIndex[0]


def split(prog):
 out=[];a=[]
 for x in prog:
  a.append(x)
  if isinstance(x,str):out.append(tuple(a));a=[]
 require(not a,'Unterminated Type 2 operation');return out
def flat(seq):return [x for c in seq for x in c]
@lru_cache(maxsize=100000)
def nbytes(seq):
 c=T2CharString(program=flat(seq));c.compile();return len(c.bytecode)
def subr(f):
 t=top(f);subrs=f['CFF '].cff.GlobalSubrs;require(not len(subrs) and not getattr(t.Private,'Subrs',[]),'Existing subroutines unsupported')
 groups={}; skipped=[]
 for g in f.getGlyphOrder():
  c=t.CharStrings[g];c.decompile()
  if any((isinstance(x,str) and x not in DRAW) or not isinstance(x,(int,float,str)) for x in c.program):
   skipped.append(g);continue
  require(c.program and c.program[-1]=='endchar',f'Invalid program: {g}')
  cmds=split(specializeProgram(c.program,maxstack=48,preserveTopology=True))
  require(all(s[-1] in DRAW for s in cmds),f'Unsupported drawing operation: {g}')
  groups[g]=cmds
 # Greedy repeated complete commands, no width-bearing first op, endchar or nested calls.
 for idx in range(200):
  counts=Counter()
  for cmds in groups.values():
   for i in range(1,len(cmds)-1):
    for j in range(i+1,min(i+13,len(cmds))):
     if cmds[j-1][-1]=='callgsubr':break
     counts[tuple(cmds[i:j])]+=1
  cand=[]
  for seq,n in counts.items():
   if n<2:continue
   k=nbytes(seq);gain=(k-2)*n-k-3
   if gain>0:cand.append((gain,seq,k))
  if not cand:break
  success=False
  for _,seq,k in sorted(cand,key=lambda z:z[0],reverse=True):
   replacement=(idx-107,'callgsubr');new={};n=0;length=len(seq)
   for g,cmds in groups.items():
    out=[];i=0
    while i<len(cmds):
     if i>0 and i+length<len(cmds) and tuple(cmds[i:i+length])==seq:out.append(replacement);i+=length;n+=1
     else:out.append(cmds[i]);i+=1
    new[g]=out
   if (k-2)*n-k-3<=0:continue
   subrs.append(T2CharString(program=flat(seq)+['return'],private=t.Private,globalSubrs=subrs));groups=new;success=True;break
  if not success:break
 for g,cmds in groups.items():t.CharStrings[g].setProgram(flat(cmds))
 return skipped,len(subrs)


def outline(f,g):
    c=top(f).CharStrings[g]; p=RecordingPen(); c.draw(p)
    b=BoundsPen(None); c.draw(b)
    return p.value,b.bounds,c.width

def verify(original,data,old,new,skipped=(), *, allow_subr_change=False):
    with load(data) as result:
        require(set(result.reader.keys())==set(original.reader.keys()),'Table set changed')
        for tag in original.reader.keys():
            if tag not in {'head','name','CFF '}:
                require(original.reader[tag]==result.reader[tag],f'Table changed: {tag}')
        require(result.getGlyphOrder()==original.getGlyphOrder(),'Glyph order changed')
        require(name_records(result)==name_records(original,old,new),'Name metadata changed unexpectedly')
        require(abs(result['head'].fontRevision-float(new))<=1/65536,'Head version mismatch')
        a=bytearray(original.reader['head']); b=bytearray(result.reader['head']); a[8:12]=b[8:12]
        if old!=new: a[4:8]=b[4:8]
        require(a==b,'Unexpected head change')
        a,b=top(original),top(result)
        require(b.version==new,'CFF version mismatch')
        require(original['CFF '].cff.fontNames==result['CFF '].cff.fontNames,'CFF name changed')
        require(a.charset==b.charset and a.Encoding==b.Encoding,'CFF charset/encoding changed')
        for p in (set(a.rawDict)|set(b.rawDict))-{'version','charset','Encoding','CharStrings','Private'}:
            require(a.rawDict.get(p)==b.rawDict.get(p),f'CFF property changed: {p}')
        pa,pb=dict(a.Private.rawDict),dict(b.Private.rawDict)
        if allow_subr_change:
            pa.pop('Subrs',None); pb.pop('Subrs',None)
        require(pa==pb,'Private dictionary changed')
        if old==new:
            require(original.reader['name']==result.reader['name'],'Name table bytes changed')
        for g in skipped:
            require(a.CharStrings[g].bytecode==b.CharStrings[g].bytecode,f'Skipped glyph bytes changed: {g}')
        for g in original.getGlyphOrder():
            require(outline(original,g)==outline(result,g),f'Outline, bounds or CFF width changed: {g}')
        return len(result.getGlyphOrder()),result.reader.tables['CFF '].length

def raster_check(before,after,count):
    import freetype
    a=freetype.Face.from_bytes(before); b=freetype.Face.from_bytes(after)
    require(a.num_glyphs==b.num_glyphs==count,'FreeType glyph count mismatch')
    def bitmap(face,i,flags):
        face.load_glyph(i,flags); g=face.glyph; p=g.bitmap; m=g.metrics
        return (g.bitmap_left,g.bitmap_top,p.width,p.rows,p.pitch,p.pixel_mode,p.num_grays,
                g.advance.x,g.advance.y,m.width,m.height,m.horiBearingX,m.horiBearingY,
                m.horiAdvance,m.vertBearingX,m.vertBearingY,m.vertAdvance,bytes(p.buffer))
    for extra in (0,freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_NO_AUTOHINT):
        flags=freetype.FT_LOAD_RENDER|extra
        for px in (12,24,48,96):
            a.set_pixel_sizes(0,px); b.set_pixel_sizes(0,px)
            for i in range(count):
                require(bitmap(a,i,flags)==bitmap(b,i,flags),f'Rendering mismatch: glyph {i}, {px}px, flags {flags}')
    return count*8

def output_path(filename, optimize):
    """Use one fixed destination tree relative to the installed scripts."""
    return Path(__file__).resolve().parent / ('Distribution' if optimize else 'Masters') / Path(filename).name


def check_destination(path, *inputs):
    require(all(path.resolve() != Path(i).resolve() for i in inputs),
            f'Output conflicts with input: {path}')
    require(not path.exists() and not path.is_symlink(), f'Output already exists: {path}')


def write_output(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        try:
            stream.write(data)
            stream.flush()
            require(path.read_bytes()==data, 'Saved output differs from validated bytes')
        except BaseException:
            stream.close(); path.unlink(); raise
    print(f'Output: {path}')
    print('SHA-256: '+hashlib.sha256(data).hexdigest())
    return path


def check_dependencies():
    import freetype
    require(hasattr(freetype.Face,'from_bytes'),'Update freetype-py')


def check_optimizable(f):
    t=top(f)
    require(not hasattr(t,'ROS') and not hasattr(t,'FDArray'),'CID fonts unsupported')


def subroutine_counts(f):
    return len(f['CFF '].cff.GlobalSubrs), len(getattr(top(f).Private,'Subrs',[]))


def unoptimize_bytes(before, filename):
    """Expand existing CFF subroutines in memory; verify lossless expansion."""
    with load(before) as f, load(before) as original:
        old=source_version(f,Path(filename))
        check_optimizable(f)
        global_count,local_count=subroutine_counts(f)
        if not (global_count or local_count):
            return before
        check_dependencies()
        f['CFF '].cff.desubroutinize()
        require(subroutine_counts(f)==(0,0),'Residual subroutines after expansion')
        require(not hasattr(top(f).Private,'Subrs'),'Residual local subroutine dictionary')
        buf=io.BytesIO(); f.save(buf); after=buf.getvalue()
        count,_=verify(original,after,old,old,allow_subr_change=True)
        comparisons=raster_check(before,after,count)
        print(f'PASS: expanded {global_count} global and {local_count} local subroutines in memory; {count} exact outlines and {comparisons} identical FreeType comparisons.',flush=True)
        return after


def optimize_bytes(before, filename):
    """Return validated optimized bytes, with no filesystem output."""
    check_dependencies()
    with load(before) as original:
        old=source_version(original,Path(filename))
        check_optimizable(original)
        already_optimized=any(subroutine_counts(original))
        expanded=unoptimize_bytes(before,filename)
        with load(expanded) as f, load(expanded) as baseline:
            print('Optimizing CFF instructions and extracting shared subroutines...',flush=True)
            skipped,num=subr(f)
            buf=io.BytesIO(); f.save(buf); candidate=buf.getvalue()
            print('Verifying serialized outlines, metadata, metrics and layout...',flush=True)
            count,_=verify(baseline,candidate,old,old,skipped)
        # Keep an already optimized encoding if recompression does not improve it.
        if already_optimized and len(candidate)>=len(before):
            after=before
            num=sum(subroutine_counts(original))
            print('Existing optimized encoding is no larger; retaining it.')
        else:
            require(len(candidate)<len(before),'Optimization did not reduce file size')
            after=candidate
        count,cffsize=verify(original,after,old,old,allow_subr_change=True)
        print('Verifying FreeType rendering with and without hinting...',flush=True)
        comparisons=raster_check(before,after,count)
        print(f'PASS: all {count} decoded outlines, contour directions, bounds and CFF widths preserved exactly.')
        print('PASS: name, metrics, GPOS, GSUB and unrelated tables preserved; version unchanged.')
        print(f'PASS: {comparisons} identical FreeType bitmap and metric comparisons.')
        print(f'Subroutines: {num}; hinted/unsupported glyphs skipped during optimization: {len(skipped)}.')
        print(f'CFF: {original.reader.tables["CFF "].length:,} -> {cffsize:,} bytes')
        print(f'Font: {len(before):,} -> {len(after):,} bytes ({100*(1-len(after)/len(before)):.2f}% smaller)')
        return after


def build(source):
    source=Path(source)
    output=output_path(source.name,True)
    check_destination(output,source)
    before=source.read_bytes()
    after=optimize_bytes(before,source.name)
    require(source.read_bytes()==before,'Source changed during optimization')
    return write_output(output,after)


def main():
    p=argparse.ArgumentParser(description='Losslessly optimize a static Jimijon CFF OTF without changing its version')
    p.add_argument('source',type=Path); a=p.parse_args()
    try: build(a.source)
    except Exception as exc: print(f'ERROR: {exc}',file=sys.stderr); return 1
    return 0

if __name__=='__main__': sys.exit(main())
