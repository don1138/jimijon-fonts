# Jimijon production tools

These utilities maintain the approved native CFF OpenType fonts, inspect kerning and outlines, and prepare TrueType copies. The repository also provides UFO interchange sources derived from the approved OTFs. These utilities are not an automated build from editable artwork. Run production operations against copies of the intended source fonts and retain the original versions.

For design rules and optical review procedures, see [design specifications](../sources/design-specifications.md), [kerning protocol](../sources/kerning-protocol.md) and [kerning inheritance](../sources/kerning-inheritance.md).

## Environment

Use Python 3.10 or newer and install the dependencies from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`freetype-py` requires a working FreeType library. The historical TrueType finalizer additionally uses the external `ttfautohint` executable; its original release used version 1.8.4. On macOS these native tools can be installed with Homebrew (`brew install freetype ttfautohint`). Fontspector and gftools are external review tools, not imports required by these scripts.

Keep the Python files together in `tools/`. The shared inheritance loader locates the CSVs in `sources/` relative to its own location, not the current working directory. The examples below run from the repository root. Substitute actual paths and an approved new version for the placeholders.

## Routine maintenance

| Utility | Purpose |
| --- | --- |
| `glyph_import.py` | Import or replace approved SVG artwork in supported native OTFs. |
| `svg_round.py` | Round selected SVG corners, including 25-unit and 50-unit presets. |
| `kerning_test.py` | Generate a full 146-position kerning specimen and diagnostic CSV. |
| `kerning_test_compact.py` | Generate compact 82-position specimens; expand, merge and approve pair records; audit the original Latin Core expansion workflow. |
| `kerning_map.py` | Shared validated directional map and pair-specific override loader; a library, not a command. |
| `kern_export.py` | Export stored kerning from supported OTFs and TTFs. |
| `kern_build.py` | Apply approved whole-unit pair updates to versioned OTFs, retaining unrelated values and layout. |
| `kern_inherit.py` | Extend a prior font's kerning to newly mapped characters under its baseline/import constraints; not a general rebuild of the final table. |
| `font_oblique.py` | Generate a 10-degree oblique from an approved upright source; preserve applicable layout and kerning. |
| `font_optimize.py` | Lossless CFF optimization with geometry and raster checks. |
| `normalize-contours.py` | Audit outlines; optionally write verified CFF or TrueType repairs. |
| `otf2ttf.py` | Convert native cubic CFF outlines to quadratic TrueType outlines. |
| `font_google.py` | Prepare normalized, versioned TrueType copies with single-weight family naming and composite caron reconstruction. |
| `ufo_restore_gdef.py` | Restore and verify GDEF glyph classifications and ligature carets after OTF-to-UFO extraction. |

Use `--help` to inspect supported command options. These scripts have operation-specific source constraints and version safeguards. An existing final font may not satisfy an import or migration script's expected input state.

### Kerning

```sh
python tools/kerning_test.py fonts/otf/Jimijon-Bold-2.098.otf J
python tools/kerning_test_compact.py test fonts/otf/Jimijon-Bold-2.098.otf J
python tools/kerning_test_compact.py expand APPROVED.csv --font fonts/otf/Jimijon-Bold-2.098.otf
python tools/kerning_test_compact.py merge MASTER.csv REVISIONS.csv
python tools/kern_export.py fonts/otf/Jimijon-Bold-2.098.otf
python tools/kern_build.py fonts/otf/Jimijon-Bold-2.098.otf APPROVED.csv 2.099 --optimize
```

The last command illustrates a *future* approved revision, not a pending change to the current distribution. Review measurements and inherited candidates before using BUILD. Negative values tighten; positive values loosen; explicit zero removes a pair. Measurement and CSV expansion are not optical approval. Use an appropriate output directory for generated review files. The full specimen utility retains its historical `Stubbed-VERSION-Kern-TARGET` filename convention, but the heading identifies the actual font.

The repository compact utility (1.11.0) reads both inheritance CSVs. EXPAND follows the character-level directional map, optionally restricted to the selected font's cmap. A pair-specific quotation correspondence applies when its source pair is explicitly supplied. An explicitly supplied target, including zero, always takes precedence. Single-quote correspondences remain manual. Unresolved general inheritance conflicts are reported, not guessed. The original 41-row specimen layout is unchanged. The extended specimen option uses mapped independent extended letters. The old Latin Core audit still expects its original before-and-after input structure; it is not a general collision auditor for the final family.

### Outputs

The shared OTF writer retains `tools/Masters/` for unoptimized outputs and `tools/Distribution/` for optimized outputs; individual commands may have other documented destinations. Other utilities use the supplied output location or their own working-directory defaults. Do not commit generated working files into the distribution directories automatically. Only reviewed releases belong in `fonts/`.

### Source data

- [`kerning_inheritance.csv`](../sources/kerning_inheritance.csv): authoritative directional assignments, including the functional glyph additions.
- [`kerning_pair_overrides.csv`](../sources/kerning_pair_overrides.csv): 18 direct quotation-pair inheritance correspondences; contains no numerical kerning values.
- [`ALL KERN PAIRS.csv`](../sources/ALL%20KERN%20PAIRS.csv): 2,383 canonical nonzero pair records from the Stubbed Bold 2.031 reference. Numerical values are specific to that source; do not apply the table wholesale to other designs. Approved style-specific exceptions and additional pairs remain valid.

## UFO interchange sources

The eight UFO packages in `sources/` provide editable interchange copies of the corresponding native CFF OTFs in `fonts/otf/`. The OTFs remain the production baseline. The UFOs were extracted from the approved fonts, rather than used to create the original outlines.

### Regenerate a UFO

Install the optional extraction dependency in the existing Python environment:

```sh
python -m pip install 'ufo-extractor[script]==0.8.1'
```

From the repository root, extract a working copy of the approved OTF and restore its GDEF data:

```sh
workdir=$(mktemp -d)
cp fonts/otf/Jimijon-Bold-2.098.otf "$workdir/"
extractufo "$workdir/Jimijon-Bold-2.098.otf"
python tools/ufo_restore_gdef.py "$workdir/Jimijon-Bold-2.098.otf"
```

The resulting `Jimijon-Bold-2.098.otf.ufo` package is a directory. Review it before replacing the corresponding package in `sources/`. Repeat for the other styles as needed. The restoration utility checks glyph inventory and order and verifies exact GDEF and GPOS table matches before updating `features.fea`. It does not modify the source OTF.

### Experimental UFO compilation

To test compilation, install FontMake (`python -m pip install fontmake`) and run:

```sh
fontmake -u sources/Jimijon-Bold-2.098.otf.ufo \
  -o otf \
  --keep-overlaps \
  --no-production-names \
  --cff-round-tolerance 0 \
  --optimize-cff 0 \
  --output-path Jimijon-Bold-UFO-Test.otf
```

Validation of the corrected Sharp Bold UFO confirmed exact outline geometry, advance widths and Unicode mappings, with binary-identical GDEF and GPOS tables and equivalent GSUB substitutions. The experimental FontMake build retained those outlines and layout data with the options above, but seven sidebearings differed by one unit, CFF hinting was not preserved, and CFF and OS/2 metadata differed. Do not replace the published OTFs with these experimental builds. The remaining seven styles have not been independently checked to the same extent. A complete reproducible release build has not been established.

## Historical production operations

The following scripts are retained with the original operation logic. They are not commands to rerun against the published fonts.

| Utility | Original role and limitation |
| --- | --- |
| `accent_kern.py` | Earlier targeted accent specimens and inheritance; uses an older, narrower repertoire and separate approval records. |
| `latin_core.py` | Original staged Latin Core artwork import and layout completion; requires its specific source artwork and pre-completion OTFs. |
| `font_metadata.py` | Older metadata standardization; its language/layout constraints predate the finalized layout. |
| `font_functional.py` | Adds the separators, dotted circle, contextual dotless iogonek and ligature carets; those additions are already present in the distribution. |
| `font_otf_alignment.py` | Specific native Rounded outline repairs, with versioned source inputs. |
| `font_google_release.py` | Original v2.100 TrueType correction and hinting stage, with exact expected intermediate geometry. |
| `font_license_release.py` | Original final licensing and version update; requires its exact pre-license source versions and directory layout. |

The release history and expected intermediate inputs are recorded in the [changelog](../CHANGELOG.md). The historical intermediates and approved editable artwork are not all contained in the public repository. A bit-for-bit rebuild of the published release has not been established from this repository alone. In particular, the TrueType finalizer has source-specific repairs and must not be applied blindly to a new conversion of the final OTFs. Preserve the Reserved Font Name in the published editions.

## Third-party code

`otf2ttf.py` is the [FontTools conversion snippet](https://github.com/fonttools/fonttools/blob/main/Snippets/otf2ttf.py). Its MIT license is included in [LICENSE-fonttools.txt](LICENSE-fonttools.txt). The project-specific Python tools are licensed under the [MIT License](LICENSE.txt). The fonts are licensed separately under the [SIL Open Font License, Version 1.1](../OFL.txt).
