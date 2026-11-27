'''Read French Wiktionary pronunciations as training examples (first pass).

Input: data/wiktionary/fr_wiktionary.tsv (scripts/extract_wiktionary_fr.py).
Only phonemic transcriptions (between backslashes) of single words are
used. Notation is mapped to phone_mapper's French labels here; once
phone_mapper's French tables are final this mapping should move there.
'''

import csv
import hashlib
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from .lexique import NUCLEUS_TYPES, _components

DEFAULT_PATH = (Path(__file__).resolve().parents[2] / 'data' / 'wiktionary'
    / 'fr_wiktionary.tsv')
ALIASES = {'g': 'ɡ', 'r': 'ʁ', 'ʀ': 'ʁ', 'ɑ': 'a'}
STRIP = ('ˈ', 'ˌ', 'ː')
TIE = '͡'
COMBINING = ('̃',)


def _inventory():
    '''Return {French label: type} from phone_mapper.'''
    from phone_mapper import inventory

    return inventory.ipa_inventory['fra']


def clean(ipa):
    '''Return the phonemic string, or (None, reason) when it is unusable.
    ipa                     raw Wiktionary sounds[].ipa string
    '''
    text = unicodedata.normalize('NFC', ipa.strip())
    if not (text.startswith('\\') and text.endswith('\\')) or len(text) < 3:
        return None, 'not phonemic (\\...\\)'
    text = text[1:-1]
    if any(c in text for c in ' ‿'):
        return None, 'multiword'
    if '(' in text or ')' in text:
        return None, 'optional sound'
    for mark in STRIP:
        text = text.replace(mark, '')
    if not text or text.startswith('.') or text.endswith('.') or '..' in text:
        return None, 'empty syllable'
    return text, None


def tokenize(text, labels):
    '''Split a cleaned string into syllables of phone labels.
    text                    cleaned phonemic string with '.' boundaries
    labels                  known phone labels

    Combining tilde joins its base; a tie-bar affricate becomes two phones.
    Returns (syllables, None) or (None, reason).
    '''
    syllables = []
    for part in text.split('.'):
        phones, chars = [], list(part)
        while chars:
            char = chars.pop(0)
            if char == TIE:
                continue
            while chars and chars[0] in COMBINING:
                char += chars.pop(0)
            char = ALIASES.get(char, char)
            if char not in labels:
                return None, f'unknown symbol {char!r}'
            phones.append(char)
        syllables.append(phones)
    return syllables, None


def _syllables(row, types):
    '''Return (syllables, None) or (None, reason) for one row.'''
    text, reason = clean(row['ipa'])
    if text is None:
        return None, reason
    syllables, reason = tokenize(text, types)
    if syllables is None:
        return None, reason
    for syllable in syllables:
        if sum(types[p] in NUCLEUS_TYPES for p in syllable) != 1:
            return None, 'syllable without exactly one vowel'
    return syllables, None


def _labels(syllables):
    phones, labels = [], []
    for syllable in syllables:
        phones += syllable
        labels += [0] * (len(syllable) - 1) + [1]
    return tuple(phones), tuple(labels[:-1])


def load_examples(path=None, subset='all'):
    '''Load Wiktionary examples, inventory, and an aggregate audit.
    path                    fr_wiktionary.tsv; default data/wiktionary/
    subset                  'all', 'lemmas' (entries that are their own
                            lemma) or 'inflected'

    One example per distinct pronunciation; when editors syllabify the same
    phones differently the most frequent syllabification is kept and the
    conflict is counted. Grouping joins lemmas sharing a pronunciation.
    '''
    path = Path(path or DEFAULT_PATH)
    types = _inventory()
    stats, reasons, unknown = Counter(), Counter(), Counter()
    votes, pairs = defaultdict(Counter), []
    with path.open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle, delimiter='\t',
                quoting=csv.QUOTE_NONE):
            stats['source_rows'] += 1
            inflected = row['word'] != row['lemma']
            if subset == 'lemmas' and inflected or (
                    subset == 'inflected' and not inflected):
                continue
            if ' ' in row['word']:
                reasons['multiword entry'] += 1
                continue
            syllables, reason = _syllables(row, types)
            if syllables is None:
                key = reason.split(' ')[0] if reason.startswith(
                    'unknown') else reason
                reasons[key] += 1
                if reason.startswith('unknown'):
                    unknown[reason[15:]] += 1
                continue
            phones, labels = _labels(syllables)
            votes[phones][labels] += 1
            pairs.append((' '.join(phones), row['lemma']))
    keys = _components(pairs)
    examples, conflicts = [], 0
    for phones, counter in sorted(votes.items()):
        conflicts += len(counter) > 1
        labels = sorted(counter.items(), key=lambda x: (-x[1], x[0]))[0][0]
        examples.append((phones, labels, keys[' '.join(phones)]))
    used = sorted({p for phones, _, _ in examples for p in phones})
    inventory = {
        'nuclei': [p for p in used if types[p] in NUCLEUS_TYPES],
        'consonants': [p for p in used if types[p] not in NUCLEUS_TYPES]}
    audit = dict(stats)
    audit.update({'subset': subset, 'excluded': dict(reasons.most_common()),
        'unknown_symbols': dict(unknown.most_common(20)),
        'accepted_rows': len(pairs), 'accepted_examples': len(examples),
        'pronunciations_with_conflicting_syllabification': conflicts,
        'groups': len(set(keys.values())),
        'source': 'French Wiktionary (kaikki.org wiktextract)',
        'source_file': path.name,
        'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'grouping': 'connected components of lemma and pronunciation',
        'normalization': 'phonemic \\...\\ only; stress and length removed; '
            'g r ʀ ɑ -> ɡ ʁ ʁ a (as the French profile); tie-bar affricates split; phone_mapper fra '
            'inventory', 'deduplication': 'one example per distinct '
            'pronunciation, majority syllabification'})
    return examples, inventory, audit
