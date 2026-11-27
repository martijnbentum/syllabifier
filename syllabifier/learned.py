'''Dependency-free boundary models: maximal onset, counts, and classifier.'''

import json
import math
from functools import lru_cache
from importlib import resources
from types import MappingProxyType

from .languages import ConfigurationError, LanguageProfile, get_language
from .phones import phones_to_label
from .syllables import Syllable
from .utils import B, R, RE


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
            'use rules or supply a trained artifact') from error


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


def _resolve_profile(language, profile):
    '''Return the packaged profile or check a caller-supplied one.'''
    if profile is None:
        return get_language(language)
    if not isinstance(profile, LanguageProfile):
        raise ConfigurationError('profile must be a LanguageProfile')
    if profile.language != language:
        raise ConfigurationError('profile language does not match request')
    return profile


def _require(artifact, keys, kind):
    '''Raise ConfigurationError naming any missing artifact keys.'''
    if not isinstance(artifact, dict):
        raise ConfigurationError(f'{kind} artifact must be a dict')
    missing = [key for key in keys if key not in artifact]
    if missing:
        raise ConfigurationError(
            f'{kind} artifact is missing {", ".join(missing)}')


def _cluster_table(artifact, name, kind):
    '''Return a non-empty mapping of cluster strings to counts.'''
    table = artifact[name]
    if not isinstance(table, dict) or not table:
        raise ConfigurationError(f'{kind} {name} must be a non-empty dict')
    return MappingProxyType(dict(table))


def _groups(phones, boundaries):
    '''Syllables from typed boundaries; shared phones are recorded.'''
    starts = [b.index for b in boundaries]
    syllables = [Syllable(phones[a:b]) for a, b in
        zip([0] + starts, starts + [len(phones)])]
    for boundary, syllable in zip(boundaries, syllables[1:]):
        if boundary.ambisyllabic:
            syllable.shared = phones[boundary.shared]
    return syllables


class _Syllabifier:
    '''Place exactly one boundary between consecutive nucleus phones.'''

    def _configure(self, language, profile):
        self.profile = _resolve_profile(language, profile)
        self.language = language

    def _check_artifact(self, artifact):
        if artifact.get('language') != self.language:
            raise ConfigurationError('model language does not match request')
        if artifact.get('profile_version') != 1:
            raise ConfigurationError('unsupported model profile version')

    def _boundary(self, labels, left, right):
        '''Return the best syllable start between two nuclei.'''
        return max(range(left + 1, right + 1),
            key=lambda b: self.score(labels, b))

    def boundaries(self, phones):
        '''Predict typed boundaries, marking ambisyllabic consonants.
        phones                  IPA phone sequence

        Ambisyllabic marking is experimental (syllabifier.boundaries).
        '''
        from .boundaries import mark

        raw = phones_to_label(phones)
        self.profile.check_known(raw)
        labels = self.profile.canonical_labels(raw)
        nuclei = self.profile.nucleus_indices(labels)
        if not nuclei:
            raise ValueError('phone sequence has no nucleus')
        starts = [self._boundary(labels, left, right)
            for left, right in zip(nuclei, nuclei[1:])]
        return mark(raw, starts, self.profile)

    def boundary_indices(self, phones):
        '''Predict syllable starts, excluding the initial zero position.
        phones                  IPA phone sequence

        A shared (ambisyllabic) consonant counts in the first syllable.
        '''
        return [b.index for b in self.boundaries(phones)]

    def syllabify(self, phones):
        '''Return syllables preserving caller phone objects.
        phones                  IPA phone sequence
        '''
        if isinstance(phones, (str, bytes)):
            raise TypeError('phones must be a sequence, not a string')
        phones = list(phones)
        return _groups(phones, self.boundaries(phones))

    def __repr__(self):
        return f'{R}{type(self).__name__}{RE} {B}language {RE}{self.language}'


class RuleSyllabifier(_Syllabifier):
    '''Give each syllable the longest onset in the profile's split table.

    The split table ('onsets') is the language's syllabification rule: for
    French the explicit onset rule, for English and German the onsets
    observed in the CELEX training split, for Italian and Spanish the
    authored tables. Onsets that are only legal ('legal_onsets', e.g.
    word-initial French st) never split a word, except when the profile's
    'max_coda' would otherwise be exceeded: then the longest legal onset
    that keeps the coda within the limit is used (Italian in.stra.da.re,
    not ins.tra.da.re).
    language                explicit language code
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language, profile=None):
        self._configure(language, profile)

    def _is_onset(self, labels):
        return self.profile.is_split_onset(labels)

    def _boundary(self, labels, left, right):
        boundary = right
        for candidate in range(left + 1, right):
            if self._is_onset(labels[candidate:right]):
                boundary = candidate
                break
        limit = self.profile.max_coda
        if limit is None or boundary - left - 1 <= limit:
            return self._close(labels, left, right, boundary)
        for candidate in range(left + 1, min(left + 2 + limit, right + 1)):
            if self.profile.is_legal_onset(labels[candidate:right]):
                return candidate
        return boundary

    def _close(self, labels, left, right, boundary):
        '''Move the first onset consonant into an open syllable's coda.

        Dutch (Booij 1995): after a short vowel (minimal_rhyme), unless the
        onset starts with a shared_onsets pair (ma.tras, t shared): as.ter,
        ak.ne, bat.je; after other nuclei for split_clusters: duis.ter.
        '''
        profile = self.profile
        if boundary != left + 1 or right - left - 1 < 2:
            return boundary
        pair, vowel = tuple(labels[left + 1:left + 3]), labels[left]
        if vowel in profile.minimal_rhyme_vowels:
            close = pair not in profile.shared_onsets
        else:
            close = (pair in profile.split_clusters
                and vowel not in profile.split_not_after)
        if close and self._is_onset(labels[left + 2:right]):
            return left + 2
        return boundary


class MaximalOnsetSyllabifier(RuleSyllabifier):
    '''Give each syllable the longest legal onset (maximum onset principle).

    Uses every legal onset, the split table plus 'legal_onsets', so a
    cluster that can start a word also starts a syllable (French e.ste).
    language                explicit language code
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def _is_onset(self, labels):
        return self.profile.is_legal_onset(labels)

    def _close(self, labels, left, right, boundary):
        return boundary


class CountSyllabifier(_Syllabifier):
    '''Score boundaries with smoothed onset and coda counts.

    Only boundaries whose onset occurs in the count table are considered;
    unseen onsets are used only when no seen onset is possible. When no
    training syllable after a coda lacked an onset (onsetless_after_coda
    is 0), a consonant cluster is never placed entirely in the coda.
    language                explicit language code
    counts                  artifact dict; omit to load packaged counts
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language, counts=None, profile=None):
        self._configure(language, profile)
        if counts is None:
            counts = load_artifact(language, 'counts')
        _require(counts, ('onsets', 'codas', 'onsetless_after_coda'),
            'counts')
        self._check_artifact(counts)
        self.onsetless_after_coda = counts['onsetless_after_coda']
        self.onsets = _cluster_table(counts, 'onsets', 'counts')
        self.codas = _cluster_table(counts, 'codas', 'counts')
        if any(not isinstance(n, (int, float)) or not math.isfinite(n)
                or n < 0 for n in (*self.onsets.values(),
                *self.codas.values())):
            raise ConfigurationError('counts must be finite and non-negative')
        if (not isinstance(self.onsetless_after_coda, int)
                or self.onsetless_after_coda < 0):
            raise ConfigurationError(
                'onsetless_after_coda must be a non-negative integer')
        self._onset_total = sum(self.onsets.values())
        self._coda_total = sum(self.codas.values())

    def _onset(self, labels, boundary):
        end = boundary
        while end < len(labels) and not self.profile.is_nucleus(labels[end]):
            end += 1
        return ' '.join(labels[boundary:end])

    def _coda(self, labels, boundary):
        start = boundary - 1
        while start >= 0 and not self.profile.is_nucleus(labels[start]):
            start -= 1
        return ' '.join(labels[start + 1:boundary])

    def _boundary(self, labels, left, right):
        last = right + 1
        if right > left + 1 and not self.onsetless_after_coda:
            last = right
        candidates = range(left + 1, last)
        seen = [b for b in candidates
            if self.onsets.get(self._onset(labels, b), 0) > 0]
        return max(seen or candidates, key=lambda b: self.score(labels, b))

    def score(self, labels, boundary):
        '''Return the log score of one boundary.
        labels                  canonical phone labels
        boundary                candidate syllable start
        '''
        return self._log_prob(self.codas, self._coda_total,
            self._coda(labels, boundary)) + self._log_prob(self.onsets,
            self._onset_total, self._onset(labels, boundary))

    @staticmethod
    def _log_prob(table, total, cluster):
        return math.log((table.get(cluster, 0) + 0.5) /
            (total + 0.5 * (len(table) + 1)))


class ClassifierSyllabifier(_Syllabifier):
    '''Linear boundary classifier with constrained decoding.
    language                explicit language code
    model                   artifact dict; omit to load packaged weights
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language, model=None, profile=None):
        self._configure(language, profile)
        if model is None:
            model = load_artifact(language, 'classifier')
        _require(model, ('intercept', 'weights'), 'classifier')
        self._check_artifact(model)
        self.weights = _cluster_table(model, 'weights', 'classifier')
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
