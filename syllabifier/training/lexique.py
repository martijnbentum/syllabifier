'''Read Lexique 3.83 (French) pronunciations as training examples.'''

import csv
import hashlib
from collections import Counter
from pathlib import Path

from .dataset import flatten_syllables, lemma_group_keys

DEFAULT_PATH = (Path(__file__).resolve().parents[2] / 'data' / 'lexique'
    / 'Lexique383' / 'Lexique383.tsv')
NUCLEUS_TYPES = ('vowel', 'diphthong')


def load_examples(path=None):
    '''Load Lexique examples, source inventory, and an aggregate audit.
    path                    Lexique383.tsv; default data/lexique/ in the repo

    One example per distinct pronunciation. The grouping key joins all
    lemmas that share a pronunciation, so splits are disjoint in both
    lemma and pronunciation.
    '''
    from phone_mapper.inventory import ipa_inventory
    from phone_mapper.lexique import lexique_to_ipa

    path = Path(path or DEFAULT_PATH)
    to_ipa = lexique_to_ipa['fra']
    types = ipa_inventory['fra']
    stats, kept, pairs = Counter(), {}, []
    with path.open(encoding='utf-8', newline='') as handle:
        # Lexique is tab-separated without quoting.
        for row in csv.DictReader(handle, delimiter='\t',
                quoting=csv.QUOTE_NONE):
            stats['source_rows'] += 1
            if ' ' in row['ortho']:
                stats['multiword_rows'] += 1
                continue
            syllables = _syllables(row, to_ipa)
            nuclei = [sum(types[p] in NUCLEUS_TYPES for p in s)
                for s in syllables]
            if any(count != 1 for count in nuclei):
                stats['invalid_nucleus_rows'] += 1
                continue
            example = flatten_syllables(syllables)
            if kept.setdefault(row['phon'], example) != example:
                raise ValueError(
                    f'conflicting syll for one phon: {row["phon"]}')
            pairs.append((row['phon'], row['lemme']))
    keys = lemma_group_keys(pairs)
    examples = [(phones, labels, keys[phon])
        for phon, (phones, labels) in sorted(kept.items())]
    used = sorted({p for phones, _, _ in examples for p in phones})
    inventory = {
        'nuclei': [p for p in used if types[p] in NUCLEUS_TYPES],
        'consonants': [p for p in used if types[p] not in NUCLEUS_TYPES]}
    audit = dict(stats)
    audit.update({'accepted_rows': len(pairs),
        'accepted_examples': len(examples),
        'groups': len(set(keys.values())),
        'source': 'Lexique 3.83', 'source_file': path.name,
        'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'grouping': 'connected components of lemma and pronunciation',
        'normalization': 'phone_mapper.lexique.lexique_to_ipa[fra]',
        'deduplication': 'one example per distinct phon'})
    return examples, inventory, audit


def _syllables(row, to_ipa):
    '''Return syll as lists of IPA phones; KeyError for unknown symbols.'''
    return [[to_ipa[symbol] for symbol in syllable]
        for syllable in row['syll'].split('-')]
