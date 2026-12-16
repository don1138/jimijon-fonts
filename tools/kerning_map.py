"""Shared, validated directional inheritance rules for Jimijon utilities."""
import csv
from functools import lru_cache
from pathlib import Path

# Repository data lives in sources/, not beside the executable scripts.
DATA_DIR = Path(__file__).resolve().parent.parent / 'sources'
MAP_PATH = DATA_DIR / 'kerning_inheritance.csv'
OVERRIDES_PATH = DATA_DIR / 'kerning_pair_overrides.csv'
STATUSES = frozenset(('independent', 'zero', 'excluded'))

class KerningMap:
    def __init__(self, path=MAP_PATH):
        self.rules = {}
        with Path(path).open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != ['character', 'left_source', 'right_source']:
                raise ValueError('Invalid inheritance map header')
            for row in reader:
                if len(row) != 3 or not row[0] or row[0] in STATUSES or row[0] in self.rules:
                    raise ValueError(f'Invalid or duplicate inheritance row at line {reader.line_num}')
                ch, left, right = row
                if (len(ch) != 1 and (left, right) != ('excluded', 'excluded')) or ((left == 'excluded') != (right == 'excluded')):
                    raise ValueError(f'Invalid excluded/internal assignment for {ch!r}')
                self.rules[ch] = (left, right)
        if not self.rules:
            raise ValueError('Empty inheritance map')
        for ch, values in self.rules.items():
            for side, source in zip(('left', 'right'), values):
                if source not in STATUSES and (len(source) != 1 or source not in self.rules):
                    raise ValueError(f'Invalid {side} inheritance source for {ch!r}: {source!r}')
        for ch in self.rules:
            for side in ('left', 'right'):
                chain = list(self.ancestors(ch, side, include_manual=True))
                if chain and self.assignment(chain[-1], side) in ('zero', 'excluded'):
                    raise ValueError(f'Inheritance into prohibited {side} source for {ch!r}')

    def assignment(self, ch, side):
        if side not in ('left', 'right'):
            raise ValueError(f'Unknown side: {side}')
        if ch not in self.rules:
            raise ValueError(f'No inheritance rule for {ch!r}')
        return self.rules[ch][side == 'right']

    def parent(self, ch, side, include_manual=False):
        source = self.assignment(ch, side)
        if source in STATUSES:
            return None
        # Protocol requires individually approved quote correspondences.
        if not include_manual and (ch, side, source) in (('‘','right','“'), ('’','left','”')):
            return None
        return source

    def ancestors(self, ch, side, include_manual=False):
        seen = {ch}
        while (source := self.parent(ch, side, include_manual)) is not None:
            if source in seen:
                raise ValueError(f'Cyclic {side} inheritance for {ch!r}')
            seen.add(source)
            yield source
            ch = source

    def independent(self, ch, side):
        # Manual-only relationships must be reviewed rather than expanded.
        return self.assignment(ch, side) == 'independent' or (
            self.parent(ch, side, include_manual=True) is not None and self.parent(ch, side) is None)

    def excluded(self, ch):
        return self.assignment(ch, 'left') == 'excluded'

    def zero_default(self, a, b):
        return self.assignment(a, 'right') == 'zero' or self.assignment(b, 'left') == 'zero'

    def validate_font(self, font):
        cmap = font.getBestCmap()
        if cmap is None:
            raise ValueError('Missing Unicode cmap')
        missing = set(map(chr, cmap)) - self.rules.keys()
        internal = set(font.getGlyphOrder()) - set(cmap.values())
        missing |= {g for g in internal if g not in self.rules or not self.excluded(g)}
        if missing:
            raise ValueError(f'Missing or invalid map records: {sorted(missing)!r}')
        return cmap

    def parents(self, side, cmap=None):
        chars = {c for c in self.rules if len(c) == 1} if cmap is None else set(map(chr, cmap))
        result = {}
        for ch in sorted(chars):
            # Traverse unmapped intermediate ancestors, retaining the nearest mapped source.
            source = next((s for s in self.ancestors(ch, side) if s in chars), None)
            if source is not None:
                result[ch] = source
        return result

@lru_cache(maxsize=1)
def load_map():
    return KerningMap()


@lru_cache(maxsize=1)
def load_pair_overrides():
    """Return direct pair-specific inheritance, not numerical approvals."""
    rules = load_map()
    result = {}
    with OVERRIDES_PATH.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ['source_pair', 'target_pair']:
            raise ValueError('Invalid pair override header')
        for row in reader:
            if len(row) != 2 or any(len(pair) != 2 for pair in row):
                raise ValueError(f'Invalid pair override at line {reader.line_num}')
            source, target = row
            if (source == target or target in result or
                    any(rules.excluded(ch) for ch in source + target) or
                    rules.zero_default(*target)):
                raise ValueError(f'Invalid or duplicate pair override: {row!r}')
            result[target] = source
    # Overrides are direct approved correspondences, not a second graph.
    if set(result).intersection(result.values()):
        raise ValueError('Chained pair overrides require explicit review')
    return result
