# Jimijon — Kerning Inheritance

The [directional inheritance map](kerning_inheritance.csv) defines the character-level assignments used by the production utilities. This reference explains those assignments and the approved exceptions. For measurement, specimen preparation and optical approval, follow the [kerning protocol](kerning-protocol.md). For font geometry and metrics, see the [design specifications](design-specifications.md).

The map contains 370 records: 364 Unicode characters and six unencoded glyph names. It describes inheritance, not the number of glyphs in the font or the number of stored kerning pairs. Shared glyph mappings can reduce the glyph count relative to the number of character records.

## Direction and precedence

The asterisk denotes a neighboring glyph. `*A` refers to the left side of A; `A*` refers to its right side. In a pair AB, consult the right-side assignment for A and the left-side assignment for B.

| CSV assignment | Meaning |
| --- | --- |
| Character | Inherit from that character on the designated side. |
| `independent` | No automatic source; review individually where appropriate. |
| `zero` | Default to zero kerning, subject to explicitly approved exceptions. |
| `excluded` | Not included in ordinary character-pair inheritance. |

These geometric groups are not OpenType kerning classes. They provide candidate values for individual pairs. Class representatives supply values to their members; individual members supply values to their own derivatives, not to sibling members. Follow intermediate inheritance chains on both sides. For example, an approved `*H` value can propagate through B and other eligible left-side members; an approved `*B` value does not propagate back to H or across to D.

Explicit pair approvals, including zero, take precedence over inherited candidates. Approved pair-specific accent and quotation rules supersede general assignments for the affected pairs. More specific inherited sources take precedence when at least as close in both directions and closer in at least one; conflicting equally specific or incomparable sources require review. Do not overwrite unrelated approved values. Check the actual geometry of each design before adopting inherited kerning.

## Basic alphanumeric classes

### Left-side classes

| Representative | Members |
| --- | --- |
| `*A` | A F |
| `*H` | B D H I K L M N P R b h k l t 1 |
| `*O` | C E G O Q 0 6 |
| `*U` | U W |
| `*a` | a c d e g o q |
| `*i` | i j |
| `*u` | m n p u w y |
| `*f` | f r |
| Independent | J S T V X Y Z s v x z 2 3 4 5 7 8 9 |

8 representatives and 18 additional independent sides.

### Right-side classes

| Representative | Members |
| --- | --- |
| `A*` | A M N 7 |
| `O*` | D O Q 0 9 |
| `H*` | H I J U W d l 4 |
| `K*` | K X |
| `a*` | a g h m n q |
| `b*` | b o p |
| `i*` | i j |
| `k*` | k x |
| `u*` | u w y |
| Independent | B C E F G L P R S T V Y Z c e f r s t v z 1 2 3 5 6 8 |

9 representatives and 27 additional independent sides.

Together, the two directions account for all 62 basic alphanumeric characters. The full and compact measurement sequences are specified in the kerning protocol. The numeral `0` inherits from `O` on both sides. Priority testing is selective; it does not restrict which pairs may be reviewed.

## Geometric review priorities

Overhangs (`F T t P V v 7`), underhangs (`J L`) and mid-notches (`B E F K R S X Z f r s v`) warrant attention where their facing profiles create uneven spacing. The following priority directions supplement the full and compact reference sequences in the kerning protocol.

| Target | Priority directions |
| --- | --- |
| F, f, L, t, 6 | Outgoing |
| J, 4, 7, 9, ?, period | Incoming |
| S, s, T, V, v, 2, 5 | Both |
| Opening curly double quote | Outgoing |
| Closing curly double quote | Incoming |

These 27 directions across 20 characters guide selective testing, not eligibility. Period may be reviewed on both sides, regardless of priority. Other directions remain subject to the current map and explicit approvals.

## Accented derivatives

The following table groups direct bilateral assignments from the CSV. Inheritance from the base letter is a starting point, not a requirement to maintain the same numerical value when accent geometry interferes. In particular, review lowercase accents against `T*`, `*T` and `*7`, with `V*` and `*V` as secondary priorities. Preserve approved optical exceptions and base-letter spacing rather than imposing a universal accent clearance.

| Base | Uppercase derivatives | Lowercase derivatives |
| --- | --- | --- |
| A / a | À Á Â Ã Ä Å Ā Ă Ą | à á â ã ä å ā ă ą |
| C / c | Ç Ć Ċ Č | ç ć ċ č |
| D / d | Ď | — |
| E / e | È É Ê Ë Ē Ė Ę Ě Ệ | è é ê ë ē ė ę ě ệ |
| G / g | Ğ Ġ Ģ | ğ ġ ģ |
| I / i | Ī Į İ | ī į |
| K / k | Ķ | ķ |
| L / l | Ĺ Ļ | ĺ ļ |
| N / n | Ñ Ń Ņ Ň | ñ ń ņ ň |
| O / o | Ò Ó Ô Õ Ö Ő | ò ó ô õ ö ő |
| R / r | Ŕ Ř | ŕ ř |
| S / s | Ś Ş Š Ș | ś ş š ș |
| T / t | Ť Ț | ț |
| U / u | Ù Ú Û Ü Ū Ů Ű Ų | ù ú û ü ū ů ű ų |
| W / w | Ŵ Ẁ Ẃ Ẅ | ŵ ẁ ẃ ẅ |
| Y / y | Ý Ŷ Ÿ Ỳ | ý ÿ ŷ ỳ |
| Z / z | Ź Ż Ž | ź ż ž |

The eight legacy accented I/i forms (`Ì Í Î Ï ì í î ï`) remain independent on both sides. Their spacing must not automatically inherit from I/i. Other I/i derivatives follow the table above.

Accented w forms inherit from w in both directions, subject to pair-level overrides. Wider base letterforms often allow the same spacing without accent interference. Accented i and y require particular care in overhang combinations.

## Extended letterform assignments

| Character | Left source | Right source |
| --- | --- | --- |
| Ð | Đ | Đ |
| Đ | independent | D |
| đ | d | independent |
| ð | d | independent |
| ď | d | independent |
| Ħ | independent | independent |
| ħ | independent | h |
| ı | u | u |
| ȷ | u | u |
| Ľ | L | independent |
| ľ | l | independent |
| Ł | independent | independent |
| ł | independent | independent |
| Ø | O | O |
| ø | o | o |
| ß | A | independent |
| ẞ | A | independent |
| Þ | H | independent |
| þ | H | b |
| ť | t | independent |

`Ð` shares the `Đ` glyph; it is a mapping alias rather than an independently designed kerning form. The current CSV assigns dotless `ı` and `ȷ` to `u` on both sides. Both stroked O forms inherit their corresponding O/o base on both sides. These current assignments supersede earlier working references that specified independent sides or different sources.

## Ligature inheritance

| Ligature | Left source | Right source |
| --- | --- | --- |
| Æ | A | E |
| æ | a | e |
| Œ | O | E |
| œ | o | e |
| ﬀ | f | f |
| ﬁ | f | i |
| ﬂ | f | l |
| ﬃ | f | i |
| ﬄ | f | l |
| ﬆ | s | independent |

The encoded `ﬆ` (U+FB06) represents the substituted st glyph. Its outgoing side is independent. Ligature substitution alone does not create external kerning; inspect the shaped result and verify the effective pair values. Review ligature-to-ligature combinations independently when necessary. Existing approved zero overrides for `ﬆ2`, `ﬆ7`, `ﬆT` and `ﬆV` supersede inherited proposals.

## Punctuation

| Character | Left source | Right source |
| --- | --- | --- |
| . | independent | independent |
| , | . | independent |
| … | . | independent |
| “ | zero | independent |
| ‘ | zero | “ |
| ” | independent | zero |
| ’ | ” | zero |
| ! | independent | zero |
| ¡ | zero | independent |
| ? | independent | zero |
| ¿ | zero | independent |

Period supplies its incoming values to comma and ellipsis (`*.` → `*,`, `*…`). The outgoing sides of all three are independent. They remain eligible for approved optical kerning; the map does not automatically inherit outgoing period values.

Curly quotes normally receive kerning only on their inward-facing sides. The shared `kerning_map.py` loader treats the double-to-single quote correspondences as manual-only relationships, not automatic expansion. Review and approve them explicitly. The approved quotation-specific groups are:

| Reference pair | Letters eligible for corresponding inheritance |
| --- | --- |
| `“a` | a c d e f g o q r s |
| `a”` | a b e g h m n o p q |

These are pair-specific assignments, not changes to the general geometric classes. Preserve variant-specific values and separately approved single-quotation exceptions. Straight quotes do not inherit from curly quotes.

The directional zero defaults for ordinary and inverted exclamation and question marks are as shown above. The available side is independent, not automatically kerned; previously approved exceptions remain valid.

## Zero defaults and exclusions

The CSV is the complete authority for zero defaults. The characters below have `zero` assigned on both sides; the directional defaults in the punctuation table also apply. Preserve approved nonzero exceptions and do not interpret zero defaults as a prohibition on measurement or collision review.

```text
" # $ % & ' ( ) * + - / : ; < = > @ [ \
] ^ _ ` { | } ~ ¢ £ ¥ § ¨ © « ® ¯ ° ´ ¶
· ¸ » × ÷ ˆ ˇ ˘ ˙ ˚ ˛ ˜ ˝ – — ‚ „ • ‰ ′
″ ‹ › € ₿ ™ − ◌
```

All twelve ordinary spacing characters, the line and paragraph separators, and the dotted circle also default to zero on both sides. Superscript and subscript numerals and ordinal indicators are independent on both sides. Do not infer inherited full-size numeral values for their scaled forms.

Fourteen combining marks and the following six unencoded glyph names are excluded from ordinary character-pair inheritance:

- `.notdef`
- `caroncomb.alt`
- `idotaccent`
- `periodcentered.loclCAT`
- `periodcentered.loclCAT.case`
- `iogonek.dotless`

Combining marks use OpenType positioning. The excluded internal names are not ordinary Unicode pair inputs; specialized layout and kerning code may explicitly handle them where appropriate (including the dotless iogonek alternate). Exclusion from character inheritance is not a claim that a glyph never participates in layout or positioning.

## Production and maintenance

- Keep the CSV header `character,left_source,right_source` and UTF-8 encoding. Preserve actual Unicode characters, including invisible spaces and separators. Do not introduce an index column.
- The shared loader validates unique records, source references, inheritance cycles and prohibited inheritance into zero or excluded sources. Validate the map against the source font's cmap and unencoded glyph inventory before production.
- Expand inheritance only as required for the approved operation. For an expanded inventory, extend the existing kerning baseline to new characters rather than blindly regenerating every historical pair.
- Keep numerical values and explicit zero decisions in the approved pair records, not in this map. The canonical Stubbed repertoire establishes reference coverage; each design retains its own values and legitimate additional pairs.
- Review accent-specific `T` and `7` assignments, quotation-specific groups and independent extended characters against actual contours. Historical numerical approvals and rejected alternatives belong in the [changelog](../CHANGELOG.md) and the corresponding approval records, not in universal inheritance tables.
- Resolve conflicting proposals, inspect optical spacing and validate contact or overlap before applying new kerning. Preserve approved existing values unless explicitly superseded. Store only necessary nonzero entries in the production font.
- Update this reference alongside any approved changes to the CSV. Do not change an assignment merely to reconcile an older document; the current production map takes precedence.
