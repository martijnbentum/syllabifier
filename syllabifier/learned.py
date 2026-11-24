'''Dependency-free inference with per-language counts and linear weights.'''

import json
import math
from functools import lru_cache
from importlib import resources
from types import MappingProxyType

from .languages import ConfigurationError, get_language
from .phones import phones_to_label
from .syllables import Syllable


@lru_cache(maxsize=None)
def load_artifact(language, kind):
    '''Read a packaged artifact, failing explicitly when unavailable.
    language                language code
    kind                    counts or classifier
    '''
    path = resources.files('syllabifier').joinpath(
        'data', f'{language}_{kind}.json')
    try:
        with path.open(encoding='utf-8') as handle:
            return json.load(handle)
    except FileNotFoundError as error:
        raise ConfigurationError(
            f'{kind} model unavailable for {language}; '
            'use maximal_onset or supply a trained artifact') from error


def boundary_features(labels, boundary, profile):
    '''Features shared by training and inference.
    labels                  canonical IPA labels
    boundary                candidate syllable start index
    profile                 selected LanguageProfile
    '''
    window = []
    for offset in (-3, -2, -1, 0, 1, 2):
        index = boundary + offset
        window.append(labels[index] if 0 <= index < len(labels) else '#')
    l3, l2, l1, r1, r2, r3 = window
    features = [f'l1={l1}', f'l2={l2}', f'l3={l3}', f'r1={r1}',
        f'r2={r2}', f'r3={r3}', f'l2l1={l2} {l1}', f'l1r1={l1} {r1}',
        f'r1r2={r1} {r2}', f'l2l1r1={l2} {l1} {r1}',
        f'l1r1r2={l1} {r1} {r2}']
    cv = ['#' if label == '#' else
        ('V' if profile.is_nucleus(label) else 'C') for label in window]
    features.append('cv=' + ''.join(cv))
    return features


class _LearnedSyllabifier:
    '''Place exactly one boundary between consecutive nucleus phones.'''

    def _configure(self, language, artifact):
        self.profile = get_language(language)
        self.language = language
        if artifact.get('language') != language:
            raise ConfigurationError('model language does not match request')
        if artifact.get('profile_version') != 1:
            raise ConfigurationError('unsupported model profile version')

    def boundary_indices(self, phones):
        '''Predict syllable starts, excluding the initial zero position.
        phones                  IPA phone sequence
        '''
        labels = phones_to_label(phones)
        self.profile.check_known(labels)
        labels = self.profile.canonical_labels(labels)
        nuclei = self.profile.nucleus_indices(labels)
        if not nuclei:
            raise ValueError('phone sequence has no nucleus')
        return [max(range(left + 1, right + 1),
            key=lambda b: self.score(labels, b))
            for left, right in zip(nuclei, nuclei[1:])]

    def syllabify(self, phones):
        '''Return syllables preserving caller phone objects.
        phones                  IPA phone sequence
        '''
        if isinstance(phones, (str, bytes)):
            raise TypeError('phones must be a sequence, not a string')
        phones = list(phones)
        boundaries = self.boundary_indices(phones)
        return [Syllable(phones[start:end]) for start, end in
            zip([0] + boundaries, boundaries + [len(phones)])]


class CountSyllabifier(_LearnedSyllabifier):
    '''Score candidate boundaries with smoothed onset and coda counts.
    language                explicit language code
    counts                  artifact dict; omit to load packaged counts
    '''

    def __init__(self, language, counts=None):
        get_language(language)
        if counts is None:
            counts = load_artifact(language, 'counts')
        self._configure(language, counts)
        self.onsets = MappingProxyType(dict(counts['onsets']))
        self.codas = MappingProxyType(dict(counts['codas']))
        if any(not isinstance(n, (int, float)) or not math.isfinite(n)
                or n < 0 for n in (*self.onsets.values(),
                *self.codas.values())):
            raise ConfigurationError('counts must be finite and non-negative')
        self._onset_total = sum(self.onsets.values())
        self._coda_total = sum(self.codas.values())

    def score(self, labels, boundary):
        '''Return the log score of one boundary.
        labels                  canonical phone labels
        boundary                candidate syllable start
        '''
        start = boundary - 1
        while start >= 0 and not self.profile.is_nucleus(labels[start]):
            start -= 1
        end = boundary
        while end < len(labels) and not self.profile.is_nucleus(labels[end]):
            end += 1
        coda = ' '.join(labels[start + 1:boundary])
        onset = ' '.join(labels[boundary:end])
        return self._log_prob(self.codas, self._coda_total, coda) + (
            self._log_prob(self.onsets, self._onset_total, onset))

    @staticmethod
    def _log_prob(table, total, cluster):
        return math.log((table.get(cluster, 0) + 0.5) /
            (total + 0.5 * (len(table) + 1)))


class ClassifierSyllabifier(_LearnedSyllabifier):
    '''Linear boundary classifier with constrained decoding.
    language                explicit language code
    model                   artifact dict; omit to load packaged weights
    '''

    def __init__(self, language, model=None):
        get_language(language)
        if model is None:
            model = load_artifact(language, 'classifier')
        self._configure(language, model)
        self.weights = MappingProxyType(dict(model['weights']))
        self.intercept = model['intercept']
        values = (*self.weights.values(), self.intercept)
        if any(not isinstance(n, (int, float)) or not math.isfinite(n)
                for n in values):
            raise ConfigurationError('classifier weights must be finite')

    def score(self, labels, boundary):
        '''Return the linear score of one boundary.
        labels                  canonical phone labels
        boundary                candidate syllable start
        '''
        return self.intercept + sum(self.weights.get(feature, 0.0)
            for feature in boundary_features(labels, boundary, self.profile))

    def probability(self, phones, boundary):
        '''Return a local sigmoid score, not a calibrated word confidence.
        phones                  IPA phone sequence
        boundary                internal phone boundary index
        '''
        labels = phones_to_label(phones)
        self.profile.check_known(labels)
        if not isinstance(boundary, int) or not 0 < boundary < len(labels):
            raise ValueError('boundary must be an internal phone index')
        score = self.score(self.profile.canonical_labels(labels), boundary)
        if score >= 0:
            return 1 / (1 + math.exp(-score))
        value = math.exp(score)
        return value / (1 + value)
