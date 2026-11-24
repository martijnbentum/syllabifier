'''Load independent IPA inventories and phonotactics for each language.'''

import json
import unicodedata
from functools import lru_cache
from importlib import resources
from types import MappingProxyType


LANGUAGES = ('en', 'de', 'fr', 'it', 'es')


class ConfigurationError(ValueError):
    '''Invalid language, method, or model configuration.'''


class LanguageProfile:
    '''Inventory and cluster tables for one language.
    data                    decoded language profile JSON
    '''

    def __init__(self, data):
        self.language = data['language']
        self.name = data['name']
        self.nuclei = frozenset(data['nuclei'])
        self.consonants = frozenset(data['consonants'])
        self.known = self.nuclei | self.consonants
        self.aliases = MappingProxyType(dict(data.get('aliases', {})))
        self.onsets = frozenset(tuple(c) for c in data['onsets'])
        self.codas = frozenset(tuple(c) for c in data['codas'])
        self.metadata = MappingProxyType(dict(data.get('metadata', {})))
        self._validate()

    def _validate(self):
        if not self.nuclei or self.nuclei & self.consonants:
            raise ConfigurationError('invalid nucleus/consonant inventory')
        if set(self.aliases) & self.known:
            raise ConfigurationError('aliases shadow canonical phones')
        if set(self.aliases.values()) - self.known:
            raise ConfigurationError('aliases target unknown phones')
        for cluster in self.onsets | self.codas:
            if set(cluster) - self.consonants:
                raise ConfigurationError('cluster contains a non-consonant')

    def canonical_label(self, label):
        '''Normalize Unicode and map a language-specific input alias.
        label                   IPA phone label
        '''
        label = unicodedata.normalize('NFC', label)
        return self.aliases.get(label, label)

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
        '''Check a canonical onset whitelist; the empty onset is legal.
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
def get_language(language):
    '''Load a language profile. Variety metadata is descriptive only.
    language                explicit language code: en, de, fr, it, or es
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
