'''Load CELEX examples, and the example helpers shared by all sources.

CELEX records are streamed without writing a parser cache.
'''

import hashlib
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


CELEX_NAMES = {'en': 'english', 'de': 'german', 'nl': 'dutch'}
SYLLABIC = {'n': 'n̩', 'l': 'l̩', 'm': 'm̩'}
SONORANTS = frozenset({'l', 'm', 'n', 'ŋ', 'r', 'j', 'w'})
SYLLABIC_COPY_RULE = ('schwa + n/l/m after an obstruent within one '
    'syllable becomes n̩/l̩/m̩; boundaries unchanged')


def load_examples(language, celex_data=None):
    '''Load CELEX examples, source inventory, and an aggregate audit.
    language                en or de
    celex_data              optional licensed CELEX root directory

    Returns (examples, inventory, audit). Identical phones/labels within
    one lemma are deduplicated; different labels are retained and audited.
    Alternate pronunciations share the primary record's grouping key.
    '''
    if language not in CELEX_NAMES:
        raise ValueError('CELEX training supports en, de and nl')
    from celex import parser

    name = CELEX_NAMES[language]
    header = parser.languages[name].read_text().split()
    path = _source_path(language, celex_data)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    stats, roles, examples = Counter(), defaultdict(set), []
    seen = set()
    with path.open(encoding='latin-1') as source:
        for line in source:
            stats['source_rows'] += 1
            primary = parser.parse_line(line.rstrip('\r\n'), header, name)
            if primary is None:
                stats['unparsable_rows'] += 1
                continue
            key = _lemma_key(primary)
            variants = [primary] + primary.pronunciations
            stats['alternate_pronunciations'] += len(variants) - 1
            for word in variants:
                example = _record(word, key, roles, stats, language)
                if example is None:
                    continue
                if example in seen:
                    stats['duplicates_within_lemma'] += 1
                    continue
                seen.add(example)
                examples.append(example)
    conflicts = {phone: sorted(types) for phone, types in roles.items()
        if len(types) != 1}
    if conflicts:
        raise ValueError(f'inconsistent CELEX phone roles: {conflicts}')
    nuclei = sorted(phone for phone, types in roles.items()
        if next(iter(types)) != 'consonant')
    consonants = sorted(set(roles) - set(nuclei))
    inventory = {'nuclei': nuclei, 'consonants': consonants}
    audit = dict(stats)
    for name in ('source_rows', 'unparsable_rows',
            'alternate_pronunciations', 'multiword_pronunciations',
            'empty_pronunciations', 'invalid_nucleus_pronunciations',
            'duplicates_within_lemma', 'normalized_source_phone_tokens',
            'linking_r_tokens_retained'):
        audit.setdefault(name, 0)
    audit.update({'accepted_examples': len(examples),
        'source': 'CELEX-2', 'source_file': path.name,
        'source_sha256': digest,
        'phone_roles': {phone: sorted(types)
            for phone, types in sorted(roles.items())},
        'grouping': 'primary lemma id; word id when lemma id is missing',
        'ambisyllabicity': 'CELEX exporter partition; no duplicated phones',
        'normalization': 'NFC; DISC g -> ɡ; DISC w -> w; '
            'English r/R -> ɹ; German R -> r',
        'linking_r_policy': 'retain DISC R as rhotic phone; optional '
            'linking semantics are not generated at inference'})
    return examples, inventory, audit


def syllable_groups(phones, labels):
    '''Group phones using boundary-after-phone labels.
    phones                  tokenized IPA phones
    labels                  binary labels of length len(phones) - 1
    '''
    if len(labels) != len(phones) - 1:
        raise ValueError('boundary labels do not match the phone sequence')
    if any(label not in (0, 1) for label in labels):
        raise ValueError('boundary labels must be binary')
    groups, start = [], 0
    for index, label in enumerate(labels):
        if label:
            groups.append(phones[start:index + 1])
            start = index + 1
    groups.append(phones[start:])
    return groups


def flatten_syllables(syllables):
    '''Return flat phones and boundary-after-phone labels (inverse of
    syllable_groups).
    syllables               list of phone lists
    '''
    phones, labels = [], []
    for syllable in syllables:
        phones += syllable
        labels += [0] * (len(syllable) - 1) + [1]
    return tuple(phones), tuple(labels[:-1])


def lemma_group_keys(pairs):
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


def _lemma_key(word):
    '''Group all pronunciations and inflections by the primary lemma.'''
    if word.id_number_lemma and word.id_number_lemma > 0:
        return f'l{word.id_number_lemma}'
    return f'w{word.id_number}'


def _source_path(language, celex_data):
    '''Find the licensed source without changing environment variables.'''
    from celex.locations import word_form_path

    name = CELEX_NAMES[language]
    if celex_data is None:
        return word_form_path(name)
    folder, prefix = {'en': ('ENGLISH', 'EPW'), 'de': ('GERMAN', 'GPW'),
        'nl': ('DUTCH', 'DPW')}[language]
    return Path(celex_data) / folder / prefix / f'{prefix}.CD'


def celex_phone_to_ipa(phone, language):
    '''Correct shared DISC mappings for the selected source language.
    phone                   source CELEX Phone object
    language                en, de, or nl

    Linking R is retained as a rhotic phone, not a conditional marker.
    The source's optional-linking interpretation is documented in the audit.
    '''
    if language == 'nl':
        label = _dutch_disc_to_ipa()[phone.disc]
        return unicodedata.normalize('NFC', label)
    overrides = {'g': 'ɡ', 'w': 'w'}
    if language == 'en':
        overrides.update({'r': 'ɹ', 'R': 'ɹ'})
    else:
        overrides['R'] = 'r'
    label = overrides.get(phone.disc, phone.ipa)
    return unicodedata.normalize('NFC', label)


@lru_cache(maxsize=None)
def _dutch_disc_to_ipa():
    '''Return phone_mapper's Dutch DISC -> IPA table, loaded once.'''
    from phone_mapper import celex_disc

    return celex_disc.disc_to_ipa['nld']


def _record(word, key, roles, stats, language):
    '''Extract one pronunciation and record explicit nucleus roles.'''
    from celex.training_data import word_to_example

    if word.multiword:
        stats['multiword_pronunciations'] += 1
        return None
    if not word.phones:
        stats['empty_pronunciations'] += 1
        return None
    _, labels = word_to_example(word)
    phones = [celex_phone_to_ipa(p, language) for p in word.phones]
    for phone, label in zip(word.phones, phones):
        roles[label].add(phone.phoneme_type)
        if label != phone.ipa:
            stats['normalized_source_phone_tokens'] += 1
        if phone.disc == 'R':
            stats['linking_r_tokens_retained'] += 1
    groups = syllable_groups(phones, labels)
    offset = 0
    for group in groups:
        source = word.phones[offset:offset + len(group)]
        nuclei = sum(phone.phoneme_type != 'consonant'
            for phone in source)
        if nuclei != 1:
            stats['invalid_nucleus_pronunciations'] += 1
            return None
        offset += len(group)
    stats['accepted_pronunciations_before_deduplication'] += 1
    return tuple(phones), tuple(labels), key


def split_examples(examples):
    '''Deterministic lemma-disjoint 80/10/10 train/dev/test split.'''
    parts = [[], [], []]
    for example in examples:
        digest = hashlib.md5(example[2].encode('utf-8')).hexdigest()
        bucket = int(digest, 16) % 10
        part = 2 if bucket == 0 else 1 if bucket == 1 else 0
        parts[part].append(example)
    return tuple(parts)


def overlap_audit(parts):
    '''Count pronunciation leakage and contradictory labels, without text.'''
    names = ('train', 'dev', 'test')
    phones = [set(example[0] for example in part) for part in parts]
    exact = [set((p, b) for p, b, _ in part) for part in parts]
    overlap = {}
    for left in range(3):
        for right in range(left + 1, 3):
            key = f'{names[left]}_{names[right]}'
            overlap[key] = {
                'phone_sequences': len(phones[left] & phones[right]),
                'identically_labeled': len(exact[left] & exact[right])}
    labels = defaultdict(set)
    for part in parts:
        for sequence, boundary, _ in part:
            labels[sequence].add(boundary)
    return {'cross_split_overlap': overlap,
        'phone_sequences_with_conflicting_labels': sum(
            len(values) > 1 for values in labels.values())}


def _make_syllabic(group, profile):
    '''Return a syllable with its first eligible schwa+sonorant merged.'''
    for index in range(1, len(group) - 1):
        before, phone, after = group[index - 1:index + 2]
        if phone != 'ə' or after not in SYLLABIC:
            continue
        if profile.is_nucleus(before) or before in SONORANTS:
            continue
        if SYLLABIC[after] not in profile.nuclei:
            continue
        return group[:index] + [SYLLABIC[after]] + group[index + 2:]
    return group


def syllabic_copies(examples, profile):
    '''Synthetic copies with explicit syllabic consonants.
    examples                (phones, boundary labels, grouping key) triples
    profile                 language profile that lists n̩/l̩/m̩ as nuclei

    Each copy keeps the source syllable boundaries; examples without an
    eligible schwa+sonorant are skipped. See SYLLABIC_COPY_RULE.
    '''
    copies = []
    for phones, labels, key in examples:
        groups = [list(g) for g in syllable_groups(list(phones), labels)]
        changed = [_make_syllabic(g, profile) for g in groups]
        if changed == groups:
            continue
        copies.append((*flatten_syllables(changed), key))
    return copies
