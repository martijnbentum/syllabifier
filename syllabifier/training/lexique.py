'''Read Lexique 3.83 (French) pronunciations as training examples.'''

import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

DEFAULT_PATH = (Path(__file__).resolve().parents[2] / 'data' / 'lexique'
    / 'Lexique383' / 'Lexique383.tsv')
NUCLEUS_TYPES = ('vowel', 'diphthong')


def _phone_tables():
    '''Return the Lexique -> IPA table and the French inventory types.'''
    from phone_mapper import inventory, lexique

    return lexique.lexique_to_ipa['fra'], inventory.ipa_inventory['fra']


def _read_rows(path):
    '''Yield source rows; Lexique is tab-separated without quoting.'''
    with Path(path).open(encoding='utf-8', newline='') as handle:
        yield from csv.DictReader(handle, delimiter='\t',
            quoting=csv.QUOTE_NONE)


def _syllables(row, to_ipa):
    '''Return syll as lists of IPA phones; KeyError for unknown symbols.'''
    return [[to_ipa[symbol] for symbol in syllable]
        for syllable in row['syll'].split('-')]


def _labels(syllables):
    '''Return flat phones and boundary-after-phone labels.'''
    phones, labels = [], []
    for syllable in syllables:
        phones += syllable
        labels += [0] * (len(syllable) - 1) + [1]
    return tuple(phones), tuple(labels[:-1])


def _components(pairs):
    '''Group pronunciations that share a lemma, transitively.
    pairs                   (pronunciation, lemma) tuples

    Returns {pronunciation: key}; the key is the component's smallest
    pronunciation, so it is deterministic and independent of row order.
    '''
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for phon, lemma in pairs:
        left, right = find(('p', phon)), find(('l', lemma))
        if left != right:
            parent[max(left, right)] = min(left, right)
    members = defaultdict(list)
    for phon, _ in pairs:
        members[find(('p', phon))].append(phon)
    return {phon: 'c:' + min(group) for group in members.values()
        for phon in group}


def load_examples(path=None):
    '''Load Lexique examples, source inventory, and an aggregate audit.
    path                    Lexique383.tsv; default data/lexique/ in the repo

    One example per distinct pronunciation. The grouping key joins all
    lemmas that share a pronunciation, so splits are disjoint in both
    lemma and pronunciation.
    '''
    path = Path(path or DEFAULT_PATH)
    to_ipa, types = _phone_tables()
    stats, kept, pairs = Counter(), {}, []
    for row in _read_rows(path):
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
        example = _labels(syllables)
        if kept.setdefault(row['phon'], example) != example:
            raise ValueError(f'conflicting syll for one phon: {row["phon"]}')
        pairs.append((row['phon'], row['lemme']))
    keys = _components(pairs)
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
