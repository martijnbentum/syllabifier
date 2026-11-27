'''Load independent IPA inventories and phonotactics for each language.'''

import json
import unicodedata
from functools import lru_cache
from importlib import resources
from types import MappingProxyType

from .utils import B, R, RE


LANGUAGES = ('en', 'de', 'fr', 'it', 'es', 'nl')

# Default method per language: the best-performing shipped method.
# Evidence: README "Default method per language", docs/celex_evaluation.json
# (en, de), docs/french_methods.md and docs/french_rule_references.md (fr),
# docs/romance_profiles.md (it, es: the only method available).
DEFAULT_METHODS = {'en': 'classifier', 'de': 'classifier', 'fr': 'rules',
    'it': 'rules', 'es': 'rules', 'nl': 'classifier'}


class ConfigurationError(ValueError):
    '''Invalid language, method, or model configuration.'''


class LanguageProfile:
    '''Inventory and cluster tables for one language.
    data                    decoded language profile JSON

    'onsets' are the onsets the rule method may create. Optional
    'legal_onsets' are additional onsets the legality check accepts but the
    rule does not use to split words, such as rare loanword onsets.
    Optional 'max_coda' limits the consonants the rule leaves in a coda
    (Italian: 1, as Dell's one-consonant coda); see RuleSyllabifier.
    Optional 'minimal_rhyme' (Dutch, Booij 1995) lists 'vowels' that
    cannot end a syllable and 'shared_onsets' (two-consonant onset starts
    kept after such a vowel, their first consonant shared). Optional
    'split_clusters' lists onset starts whose first consonant closes an
    open syllable, except after the nuclei in 'not_after'. Both only
    change the rule method.
    '''

    def __init__(self, data):
        self.language = data['language']
        self.name = data['name']
        self.nuclei = frozenset(data['nuclei'])
        self.consonants = frozenset(data['consonants'])
        self.known = self.nuclei | self.consonants
        self.aliases = MappingProxyType(dict(data.get('aliases', {})))
        self.onsets = frozenset(tuple(c) for c in data['onsets'])
        self.legal_onsets = self.onsets | frozenset(
            tuple(c) for c in data.get('legal_onsets', []))
        self.codas = frozenset(tuple(c) for c in data['codas'])
        self.max_coda = data.get('max_coda')
        self.sonority = MappingProxyType({k: tuple(v) for k, v in
            data.get('sonority', {}).items()})
        self.ambisyllabic = MappingProxyType(dict(data.get('ambisyllabic',
            {})))
        rhyme = data.get('minimal_rhyme', {})
        self.minimal_rhyme_vowels = frozenset(rhyme.get('vowels', []))
        self.shared_onsets = frozenset(
            tuple(c) for c in rhyme.get('shared_onsets', []))
        split = data.get('split_clusters', {})
        self.split_clusters = frozenset(
            tuple(c) for c in split.get('clusters', []))
        self.split_not_after = frozenset(split.get('not_after', []))
        self.metadata = MappingProxyType(dict(data.get('metadata', {})))
        self._validate()

    def _validate(self):
        if self.max_coda is not None and (not isinstance(self.max_coda, int)
                or isinstance(self.max_coda, bool) or self.max_coda < 0):
            raise ConfigurationError('max_coda must be a non-negative integer')
        if not self.nuclei or self.nuclei & self.consonants:
            raise ConfigurationError('invalid nucleus/consonant inventory')
        vowels = self.ambisyllabic.get('after_vowels', [])
        if set(vowels) - self.nuclei:
            raise ConfigurationError('after_vowels must be nuclei')
        classified = {p for v in self.sonority.values() for p in v}
        if classified - self.consonants:
            raise ConfigurationError('sonority classes must be consonants')
        if self.ambisyllabic.get('placement', 'first') not in (
                'first', 'second', 'keep'):
            raise ConfigurationError(
                "placement must be 'first', 'second' or 'keep'")
        if set(self.aliases) & self.known:
            raise ConfigurationError('aliases shadow canonical phones')
        if set(self.aliases.values()) - self.known:
            raise ConfigurationError('aliases target unknown phones')
        if (self.minimal_rhyme_vowels | self.split_not_after) - self.nuclei:
            raise ConfigurationError('minimal_rhyme and split_clusters '
                'vowels must be nuclei')
        for cluster in self.shared_onsets | self.split_clusters:
            if len(cluster) != 2:
                raise ConfigurationError(
                    'shared_onsets and split_clusters are consonant pairs')
        for cluster in (self.legal_onsets | self.codas | self.shared_onsets
                | self.split_clusters):
            if set(cluster) - self.consonants:
                raise ConfigurationError('cluster contains a non-consonant')

    def __repr__(self):
        m = f'{R}LanguageProfile{RE} {B}language {RE}{self.language} | '
        m += f'{B}nuclei {RE}{len(self.nuclei)} | '
        m += f'{B}consonants {RE}{len(self.consonants)}'
        return m

    def canonical_label(self, label):
        '''Normalize Unicode and map a language-specific input alias.
        label                   IPA phone label
        '''
        label = unicodedata.normalize('NFC', label)
        label = self.aliases.get(label, label)
        if self._long_base(label) is not None:
            return self._long_base(label)
        return label

    def _long_base(self, label):
        '''Short counterpart of a length-marked consonant, if enabled.'''
        if not self.ambisyllabic.get('long_consonants'):
            return None
        if not label.endswith('ː') or len(label) < 2:
            return None
        base = self.aliases.get(label[:-1], label[:-1])
        return base if base in self.consonants else None

    def is_long_consonant(self, label):
        '''Return whether a label is a length-marked consonant (tː).
        label                   IPA phone label
        '''
        label = unicodedata.normalize('NFC', label)
        return self._long_base(self.aliases.get(label, label)) is not None

    def canonical_labels(self, labels):
        '''Return canonical labels without rewriting caller phones.
        labels                  list of IPA labels
        '''
        return [self.canonical_label(label) for label in labels]

    def check_known(self, labels):
        '''Raise ValueError for phones outside this language inventory.
        labels                  list of IPA labels
        '''
        for label in labels:
            if self.canonical_label(label) not in self.known:
                raise ValueError(
                    f'unknown phone symbol for {self.language}: {label!r}')

    def is_nucleus(self, label):
        '''Return whether a phone is a nucleus, including syllabic phones.
        label                   IPA phone label
        '''
        return self.canonical_label(label) in self.nuclei

    def nucleus_indices(self, labels):
        '''Return indices of the nucleus phones.
        labels                  list of IPA labels
        '''
        return [i for i, label in enumerate(labels)
            if self.is_nucleus(label)]

    def is_legal_onset(self, labels):
        '''Check the legality onset table; the empty onset is legal.
        labels                  list of IPA labels
        '''
        return not labels or tuple(self.canonical_labels(labels)) in (
            self.legal_onsets)

    def is_split_onset(self, labels):
        '''Check whether maximal onset may create this onset.
        labels                  list of IPA labels
        '''
        return not labels or tuple(self.canonical_labels(labels)) in (
            self.onsets)

    def is_legal_coda(self, labels):
        '''Check the advisory coda table; the empty coda is legal.
        labels                  list of IPA labels
        '''
        return not labels or tuple(self.canonical_labels(labels)) in (
            self.codas)


@lru_cache(maxsize=None)
def default_method(language):
    '''Return the method used when none is given, for one language.
    language                explicit language code: en, de, fr, it, es, or nl

    The default is the best-performing shipped method; see the README
    section "Default method per language" for scores and documents.
    '''
    if language not in LANGUAGES:
        raise ConfigurationError(
            f'unsupported language {language!r}; choose from {LANGUAGES}')
    return DEFAULT_METHODS[language]


def get_language(language):
    '''Load a language profile. Variety metadata is descriptive only.
    language                explicit language code: en, de, fr, it, es, or nl
    '''
    if language not in LANGUAGES:
        raise ConfigurationError(
            f'unsupported language {language!r}; choose from {LANGUAGES}')
    path = resources.files('syllabifier').joinpath(
        'data', f'{language}.json')
    with path.open(encoding='utf-8') as handle:
        data = json.load(handle)
    if data['language'] != language:
        raise ConfigurationError('profile language does not match filename')
    return LanguageProfile(data)
