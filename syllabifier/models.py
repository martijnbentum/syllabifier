'''Dependency-free boundary models: rules, maximal onset, counts, classifier.

Internal methods work on canonical labels (LanguageProfile.canonical_label)
and test them against the profile tables directly.
'''

import json
import math
from functools import lru_cache
from importlib import resources

from .boundaries import typed_boundaries
from .colors import B, R, RE
from .languages import ConfigurationError, get_language_profile
from .phones import phone_labels, phone_list
from .syllables import syllables_from_boundaries


class BoundaryModel:
    '''Place exactly one boundary between consecutive nucleus phones.
    language                explicit language code
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language, profile=None):
        if profile is None:
            profile = get_language_profile(language)
        elif profile.language != language:
            raise ConfigurationError('profile language does not match request')
        self.profile = profile
        self.language = language

    def syllabify(self, phones):
        '''Return syllables preserving caller phone objects.
        phones                  IPA phone sequence
        '''
        phones = phone_list(phones)
        return syllables_from_boundaries(phones, self.boundaries(phones))

    def boundaries(self, phones):
        '''Predict typed boundaries, marking ambisyllabic consonants.
        phones                  IPA phone sequence

        Ambisyllabic marking is experimental (syllabifier.boundaries).
        '''
        raw = phone_labels(phones)
        self.profile.require_known(raw)
        labels = self.profile.canonical_labels(raw)
        nuclei = [i for i, label in enumerate(labels)
            if label in self.profile.nuclei]
        if not nuclei:
            raise ValueError('phone sequence has no nucleus')
        starts = [self._syllable_start(labels, left, right)
            for left, right in zip(nuclei, nuclei[1:])]
        return typed_boundaries(raw, labels, starts, self.profile)

    def boundary_indices(self, phones):
        '''Predict syllable starts, excluding the initial zero position.
        phones                  IPA phone sequence

        A shared (ambisyllabic) consonant counts in the first syllable.
        '''
        return [b.index for b in self.boundaries(phones)]

    def _syllable_start(self, labels, left, right):
        '''Return the best syllable start between two nuclei.'''
        return max(range(left + 1, right + 1),
            key=lambda b: self.score(labels, b))

    def _check_artifact(self, artifact):
        if artifact.get('language') != self.language:
            raise ConfigurationError('model language does not match request')
        if artifact.get('profile_version') != 1:
            raise ConfigurationError('unsupported model profile version')

    def __repr__(self):
        return f'{R}{type(self).__name__}{RE} {B}language {RE}{self.language}'


class RuleSyllabifier(BoundaryModel):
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

    def _is_onset(self, labels):
        return not labels or tuple(labels) in self.profile.onsets

    def _syllable_start(self, labels, left, right):
        start = right
        for candidate in range(left + 1, right):
            if self._is_onset(labels[candidate:right]):
                start = candidate
                break
        limit = self.profile.max_coda
        if limit is None or start - left - 1 <= limit:
            return self._close_short_vowel(labels, left, right, start)
        for candidate in range(left + 1, min(left + 2 + limit, right + 1)):
            onset = tuple(labels[candidate:right])
            if not onset or onset in self.profile.legal_onsets:
                return candidate
        return start

    def _close_short_vowel(self, labels, left, right, start):
        '''Move the first onset consonant into an open syllable's coda.

        Dutch (Booij 1995): after a short vowel (minimal_rhyme), unless the
        onset starts with a shared_onsets pair (ma.tras, t shared): as.ter,
        ak.ne, bat.je. After other nuclei maximal onset stands (dui.ster).
        '''
        profile = self.profile
        if start != left + 1 or right - left - 1 < 2:
            return start
        pair, vowel = tuple(labels[left + 1:left + 3]), labels[left]
        if vowel not in profile.minimal_rhyme_vowels:
            return start
        close = pair not in profile.shared_onsets
        if close and self._is_onset(labels[left + 2:right]):
            return left + 2
        return start


class MaximalOnsetSyllabifier(RuleSyllabifier):
    '''Give each syllable the longest legal onset (maximum onset principle).

    Uses every legal onset, the split table plus 'legal_onsets', so a
    cluster that can start a word also starts a syllable (French e.ste).
    language                explicit language code
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def _is_onset(self, labels):
        return not labels or tuple(labels) in self.profile.legal_onsets

    def _close_short_vowel(self, labels, left, right, start):
        return start


class CountSyllabifier(BoundaryModel):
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
        super().__init__(language, profile)
        if counts is None:
            counts = load_packaged_model(language, 'counts')
        self._check_artifact(counts)
        self.onsetless_after_coda = counts['onsetless_after_coda']
        self.onsets = counts['onsets']
        self.codas = counts['codas']
        self._onset_total = sum(self.onsets.values())
        self._coda_total = sum(self.codas.values())

    def score(self, labels, boundary):
        '''Return the log score of one boundary.
        labels                  canonical phone labels
        boundary                candidate syllable start
        '''
        return self._score(labels, boundary, self._onset(labels, boundary))

    def _syllable_start(self, labels, left, right):
        last = right + 1
        if right > left + 1 and not self.onsetless_after_coda:
            last = right
        candidates = range(left + 1, last)
        onsets = {b: self._onset(labels, b) for b in candidates}
        seen = [b for b in candidates if self.onsets.get(onsets[b], 0) > 0]
        return max(seen or candidates,
            key=lambda b: self._score(labels, b, onsets[b]))

    def _score(self, labels, boundary, onset):
        return self._log_prob(self.codas, self._coda_total,
            self._coda(labels, boundary)) + self._log_prob(self.onsets,
            self._onset_total, onset)

    def _onset(self, labels, boundary):
        end = boundary
        while end < len(labels) and labels[end] not in self.profile.nuclei:
            end += 1
        return ' '.join(labels[boundary:end])

    def _coda(self, labels, boundary):
        start = boundary - 1
        while start >= 0 and labels[start] not in self.profile.nuclei:
            start -= 1
        return ' '.join(labels[start + 1:boundary])

    @staticmethod
    def _log_prob(table, total, cluster):
        return math.log((table.get(cluster, 0) + 0.5) /
            (total + 0.5 * (len(table) + 1)))


class ClassifierSyllabifier(BoundaryModel):
    '''Linear boundary classifier with constrained decoding.
    language                explicit language code
    model                   artifact dict; omit to load packaged weights
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language, model=None, profile=None):
        super().__init__(language, profile)
        if model is None:
            model = load_packaged_model(language, 'classifier')
        self._check_artifact(model)
        self.weights = model['weights']
        self.intercept = model['intercept']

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
        labels = phone_labels(phones)
        self.profile.require_known(labels)
        if not isinstance(boundary, int) or not 0 < boundary < len(labels):
            raise ValueError('boundary must be an internal phone index')
        score = self.score(self.profile.canonical_labels(labels), boundary)
        if score >= 0:
            return 1 / (1 + math.exp(-score))
        value = math.exp(score)
        return value / (1 + value)


@lru_cache(maxsize=None)
def load_packaged_model(language, kind):
    '''Read a packaged model artifact, failing explicitly when unavailable.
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
        ('V' if label in profile.nuclei else 'C') for label in window]
    features.append('cv=' + ''.join(cv))
    return features
