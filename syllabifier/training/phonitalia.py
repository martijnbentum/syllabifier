'''Read PhonItalia 1.10 (Italian) pronunciations as training examples.

The PhonItalia -> IPA mapping lives here for now; it
moves to phone_mapper after its Italian review. Labels follow the
phone_mapper notation: IPA g, tie bars on affricates. Geminates are two
phones, as in PhonItalia's PhoneSyll (ab.bat.ta).
'''

import csv
import hashlib
from collections import Counter
from pathlib import Path

from .lexique import _components

DEFAULT_PATH = (Path(__file__).resolve().parents[2] / 'data' / 'phonitalia'
    / 'phonItalia-1.10-wordforms.tsv')
TO_IPA = {'a': 'a', 'e': 'e', 'i': 'i', 'o': 'o', 'u': 'u', 'E': 'ɛ',
    'O': 'ɔ', 'p': 'p', 'b': 'b', 't': 't', 'd': 'd', 'k': 'k', 'G': 'ɡ',
    'f': 'f', 'v': 'v', 's': 's', 'm': 'm', 'n': 'n', 'l': 'l', 'r': 'r',
    'c': 't͡ʃ', 'g': 'd͡ʒ', 'z': 't͡s', 'Z': 'd͡z', 'S': 'ʃ', 'L': 'ʎ',
    'N': 'ɲ', 'j': 'j', 'w': 'w'}
VOWELS = frozenset('aeiouɛɔ')


def _rows(path):
    with Path(path).open(encoding='utf-8', newline='') as handle:
        yield from csv.DictReader(handle, delimiter='\t',
            quoting=csv.QUOTE_NONE)


def _example(syll):
    '''Return (phones, labels) from a PhoneSyll string.'''
    syllables = [[TO_IPA[c] for c in part] for part in syll.split('.')]
    phones, labels = [], []
    for syllable in syllables:
        phones += syllable
        labels += [0] * (len(syllable) - 1) + [1]
    return tuple(phones), tuple(labels[:-1])


def load_examples(path=None):
    '''Load PhonItalia examples, source inventory, and an aggregate audit.
    path                    word-form table; default data/phonitalia/

    One example per distinct pronunciation (the first syllabification for
    the 4 pronunciations with two). Grouping joins lemmas that share a
    pronunciation, as for Lexique.
    '''
    path = Path(path or DEFAULT_PATH)
    stats, kept, pairs = Counter(), {}, []
    for row in _rows(path):
        stats['source_rows'] += 1
        if "'" in row['word']:
            stats['apostrophe_rows'] += 1
            continue
        example = _example(row['PhoneSyll'])
        if kept.setdefault(row['Phones'], example) != example:
            stats['conflicting_syllabification_rows'] += 1
        pairs.append((row['Phones'], row['lemma']))
    keys = _components(pairs)
    examples = [(phones, labels, keys[source])
        for source, (phones, labels) in sorted(kept.items())]
    used = sorted({p for phones, _, _ in examples for p in phones})
    inventory = {'nuclei': [p for p in used if p in VOWELS],
        'consonants': [p for p in used if p not in VOWELS]}
    audit = dict(stats)
    audit.update({'accepted_rows': len(pairs),
        'accepted_examples': len(examples),
        'groups': len(set(keys.values())), 'source': 'PhonItalia 1.10',
        'source_file': path.name,
        'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'grouping': 'connected components of lemma and pronunciation',
        'normalization': 'PhonItalia code -> IPA (syllabifier/training/'
            'phonitalia.py TO_IPA); geminates as two phones',
        'deduplication': 'one example per distinct pronunciation'})
    return examples, inventory, audit
