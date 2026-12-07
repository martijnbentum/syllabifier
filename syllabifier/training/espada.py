'''Read ESPADA (Spanish) pronunciations for LOCAL training only.

ESPADA is not redistributable: never commit or ship its data, tables derived from its
entries, or models trained on it. Train into .training-output/ only.

ESPADA has no lemma field, so inflected forms of one lemma can fall in
different splits; held-out scores are optimistic.
'''

import csv
import hashlib
from collections import Counter
from pathlib import Path

from .dataset import flatten_syllables, lemma_group_keys

DEFAULT_PATH = (Path(__file__).resolve().parents[2] / 'data' / 'espada'
    / 'SpanishAnnotatedDictionary.csv')
VOWELS = frozenset('aeiou')
TO_IPA = {'g': 'ɡ'}


def load_examples(path=None):
    '''Load ESPADA examples, inventory, and an aggregate audit (local only).
    path                    SpanishAnnotatedDictionary.csv; default
                            data/espada/
    '''
    path = Path(path or DEFAULT_PATH)
    stats, kept, pairs = Counter(), {}, []
    with path.open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            stats['source_rows'] += 1
            if any(c in row['IPA'] for c in '‎\xad'):
                stats['stray_characters'] += 1
                continue
            syllables = [_tokens(s) for s in row['IPA'].split()]
            if any(sum(p in VOWELS for p in s) != 1 for s in syllables):
                stats['invalid_nucleus_rows'] += 1
                continue
            phones, labels = flatten_syllables(syllables)
            key = ' '.join(phones)
            kept.setdefault(key, (phones, labels))
            pairs.append((key, row['Entry']))
    keys = lemma_group_keys(pairs)
    examples = [(phones, labels, keys[key])
        for key, (phones, labels) in sorted(kept.items())]
    used = sorted({p for phones, _, _ in examples for p in phones})
    inventory = {'nuclei': [p for p in used if p in VOWELS],
        'consonants': [p for p in used if p not in VOWELS]}
    audit = dict(stats)
    audit.update({'accepted_rows': len(pairs),
        'accepted_examples': len(examples),
        'groups': len(set(keys.values())),
        'source': 'ESPADA (LDC user agreement; local use only)',
        'source_file': path.name,
        'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'grouping': 'components of entry and pronunciation (no lemma field)',
        'normalization': 'tʃ -> t͡ʃ, g -> ɡ', 'deduplication':
            'one example per distinct pronunciation'})
    return examples, inventory, audit


def _tokens(syllable):
    '''Split one ESPADA syllable into phones (tʃ is one affricate).'''
    phones, i = [], 0
    while i < len(syllable):
        if syllable[i:i + 2] == 'tʃ':
            phones.append('t͡ʃ')
            i += 2
            continue
        phones.append(TO_IPA.get(syllable[i], syllable[i]))
        i += 1
    return phones
