'''Syllabification and legality with explicit language and method selection.'''

from functools import lru_cache

from .colors import B, GR, R, RE
from .languages import ConfigurationError, default_method, get_language_profile
from .models import (ClassifierSyllabifier, CountSyllabifier,
    MaximalOnsetSyllabifier, RuleSyllabifier)
from .pallier import PallierSyllabifier
from .phones import phone_labels, phone_list
from .syllables import Syllable


METHODS = {'rules': RuleSyllabifier,
    'maximal_onset': MaximalOnsetSyllabifier,
    'counts': CountSyllabifier,
    'classifier': ClassifierSyllabifier,
    'pallier': PallierSyllabifier}


def syllabify(phones, language, method=None):
    '''Suggest syllabification without rewriting or duplicating phones.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name; None for the default

    A shared (ambisyllabic) consonant stays in the first syllable; the
    next syllable's .shared names it.
    '''
    return _packaged_model(language, method).syllabify(phones)


def group_phones(phones, language, method=None):
    '''Return the phones grouped by syllable, as lists of caller phones.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name; None for the default

    syllabify() without the Syllable objects, so without .shared; use
    syllabify() when the ambisyllabic marking is needed.
    '''
    return [s.phones for s in syllabify(phones, language, method)]


def boundary_indices(phones, language, method=None):
    '''Return syllable starts, excluding the initial zero position.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  None (the language's default_method),
                            rules, maximal_onset, counts, classifier,
                            or pallier (fr only)
    '''
    return _packaged_model(language, method).boundary_indices(phones)


def boundaries(phones, language, method=None):
    '''Return typed boundaries (syllabifier.boundaries.Boundary).
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name; None for the default

    Marks ambisyllabic (shared) consonants where the language profile
    enables it (Italian long consonants). Experimental: needs review.
    '''
    return _packaged_model(language, method).boundaries(phones)


def check_syllabification(syllables, language, method=None):
    '''Judge legality and agreement with the selected boundary method.
    syllables               non-empty sequence of syllable objects or lists
    language                explicit language code
    method                  boundary method name; None for the default
    '''
    if method is None:
        method = default_method(language)
    model = _packaged_model(language, method)
    original = phone_list(syllables)
    if not original:
        raise ValueError('no syllables to check')
    current = [Syllable(getattr(s, 'phones', s)) for s in original]
    for syllable in current:
        syllable.legality = Legality.judge(syllable, language, model.profile)
    flat = [p for s in current for p in s.phones]
    try:
        suggested = model.syllabify(flat)
    except ConfigurationError:
        raise
    except ValueError:
        suggested = None
    return Result(current, suggested, original, method=method)


def is_legal_syllable(syllable, language):
    '''Return phonotactic legality, independently of boundary prediction.
    syllable                object with .phones or phone list
    language                explicit language code
    '''
    return Legality.judge(syllable, language).ok


class Result:
    '''Analysis outcome preserving inputs, suggestions, and findings.

    ok requires both phonotactic legality and agreement with the selected
    method. uncheckable distinguishes invalid input from incorrect syllables.
    '''

    def __init__(self, current=None, suggested=None, input=None, error=None,
            method=None):
        self.current = current
        self.suggested = suggested
        self.input = input
        self.error = error
        self.method = method

    @property
    def uncheckable(self):
        return self.error is not None

    @property
    def _bad_syllable(self):
        return next((s for s in self.current or []
            if s.legality is not None and not s.legality.ok), None)

    @property
    def boundaries_match(self):
        if self.current is None or self.suggested is None:
            return False
        return [phone_labels(s.phones) for s in self.current] == [
            phone_labels(s.phones) for s in self.suggested]

    @property
    def ok(self):
        return not self.uncheckable and self._bad_syllable is None and (
            self.boundaries_match)

    @property
    def warnings(self):
        '''Advisory findings, such as unlisted codas, of legal syllables.'''
        return [s.legality.reason for s in self.current or []
            if s.legality is not None and s.legality.ok
            and s.legality.finding is not None]

    @property
    def reason(self):
        if self.error is not None:
            return self.error
        if self._bad_syllable is not None:
            return self._bad_syllable.legality.reason
        if self.boundaries_match:
            text = 'correct syllable boundaries'
        else:
            text = f'boundaries differ from {self.method}'
        return '; '.join([text] + self.warnings)

    @property
    def current_groups(self):
        if self.current is None:
            return None
        return [s.phones for s in self.current]

    @property
    def suggested_groups(self):
        if self.suggested is None:
            return None
        return [s.phones for s in self.suggested]

    def __bool__(self):
        return self.ok

    def __repr__(self):
        m = f'{R}Result{RE} {B}ok {RE}{self.ok} | '
        m += f'{B}reason {RE}{self.reason}'
        if self.method:
            m += f' {GR}{self.method}{RE}'
        return m

    def __str__(self):
        lines = [repr(self)]
        for name in ('current', 'suggested'):
            syllables = getattr(self, name)
            if syllables is not None:
                text = ' . '.join(s.label for s in syllables)
                lines.append(f'  {name:>9}: {text}')
        return '\n'.join(lines)


class Legality:
    '''Independent phonotactic findings for a single syllable.
    finding                 None, or no_nucleus, multiple_nuclei,
                            illegal_onset, or unlisted_coda
    offending_phones        canonical labels of the offending cluster

    Unlisted codas are advisory in this first version. Corpus-observed and
    experimental cluster tables do not establish universal illegality.
    '''

    def __init__(self, finding=None, offending_phones=()):
        self.finding = finding
        self.offending_phones = list(offending_phones)

    @classmethod
    def judge(cls, syllable, language, profile=None):
        '''Judge nucleus and clusters under the selected language profile.
        syllable                object with .phones or phone list
        language                explicit language code
        profile                 LanguageProfile; omit for the packaged one
        '''
        if profile is None:
            profile = get_language_profile(language)
        elif profile.language != language:
            raise ConfigurationError('profile language does not match request')
        phones = getattr(syllable, 'phones', syllable)
        labels = phone_labels(phones)
        profile.require_known(labels)
        labels = profile.canonical_labels(labels)
        nuclei = [i for i, label in enumerate(labels)
            if label in profile.nuclei]
        if not nuclei:
            return cls('no_nucleus')
        if len(nuclei) > 1:
            return cls('multiple_nuclei')
        nucleus = nuclei[0]
        onset, coda = labels[:nucleus], labels[nucleus + 1:]
        if onset and tuple(onset) not in profile.legal_onsets:
            return cls('illegal_onset', onset)
        if coda and tuple(coda) not in profile.codas:
            return cls('unlisted_coda', coda)
        return cls()

    @property
    def ok(self):
        return self.finding in (None, 'unlisted_coda')

    @property
    def reason(self):
        if self.finding is None:
            return 'legal'
        text = self.finding.replace('_', ' ')
        if self.offending_phones:
            return text + ': ' + ' '.join(self.offending_phones)
        return text

    def __bool__(self):
        return self.ok

    def __str__(self):
        return self.reason

    def __repr__(self):
        return f'{R}Legality{RE} {B}finding {RE}{self.finding or "legal"}'


def _packaged_model(language, method):
    '''Return the packaged model; None selects the default method.'''
    if method is None:
        method = default_method(language)
    return _build_packaged_model(language, method)


@lru_cache(maxsize=None)
def _build_packaged_model(language, method):
    '''Build the packaged model for a language and method name, once.'''
    if method not in METHODS:
        raise ConfigurationError(
            f'unknown method {method!r}: {tuple(METHODS)}')
    return METHODS[method](language=language)
