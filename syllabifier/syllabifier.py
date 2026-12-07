'''Syllabification and legality with explicit language and method selection.'''

from functools import lru_cache

from .languages import ConfigurationError, default_method, get_language_profile
from .phones import phones_to_label
from .syllables import Syllable
from .utils import B, GR, R, RE


METHODS = ('rules', 'maximal_onset', 'counts', 'classifier', 'pallier')


def syllabify(phones, language, method=None):
    '''Suggest syllabification without rewriting or duplicating phones.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name or model instance

    A shared (ambisyllabic) consonant stays in the first syllable; the
    next syllable's .shared names it.
    '''
    from .learned import _groups

    phones = _phone_list(phones)
    _, model, _ = _context(language, method)
    return _groups(phones, model.boundaries(phones))


def resyllabify_phones(phones, language, method=None):
    '''Regroup input phone objects into lists of phones.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name or model instance
    '''
    return [s.phones for s in syllabify(phones, language, method)]


def boundary_indices(phones, language, method=None):
    '''Return syllable starts, excluding the initial zero position.
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  None (the language's default_method),
                            rules, maximal_onset, counts, classifier,
                            pallier
                            (fr only), or a model instance
    '''
    _, model, _ = _context(language, method)
    return model.boundary_indices(phones)


def boundaries(phones, language, method=None):
    '''Return typed boundaries (syllabifier.boundaries.Boundary).
    phones                  list of IPA strings or objects with .label
    language                explicit language code
    method                  boundary method name or model instance

    Marks ambisyllabic (shared) consonants where the language profile
    enables it (Italian long consonants). Experimental: needs review.
    '''
    _, model, _ = _context(language, method)
    return model.boundaries(phones)


def check_syllabification(syllables, language, method=None):
    '''Judge legality and agreement with the selected boundary method.
    syllables               non-empty sequence of syllable objects or lists
    language                explicit language code
    method                  boundary method name or model instance
    '''
    profile, _, method_name = _context(language, method)
    original = _phone_list(syllables)
    if not original:
        raise ValueError('no syllables to check')
    current = [Syllable(getattr(s, 'phones', s)) for s in original]
    for syllable in current:
        syllable.legality = Legality.judge(syllable, language, profile)
    flat = [p for s in current for p in s.phones]
    try:
        suggested = syllabify(flat, language, method)
    except ConfigurationError:
        raise
    except ValueError:
        suggested = None
    return Result(current, suggested, original, method=method_name)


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
        return [phones_to_label(s.phones) for s in self.current] == [
            phones_to_label(s.phones) for s in self.suggested]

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

    Unlisted codas are advisory in this first version. Corpus-observed and
    experimental cluster tables do not establish universal illegality.
    '''

    _FINDINGS = ('no_nucleus', 'multiple_nuclei', 'illegal_onset',
        'unlisted_coda')
    _FATAL = ('no_nucleus', 'multiple_nuclei', 'illegal_onset')

    def __init__(self, no_nucleus=False, multiple_nuclei=False,
            illegal_onset=False, unlisted_coda=False, offending_phones=()):
        self.no_nucleus = no_nucleus
        self.multiple_nuclei = multiple_nuclei
        self.illegal_onset = illegal_onset
        self.unlisted_coda = unlisted_coda
        self.offending_phones = list(offending_phones)

    @classmethod
    def legal(cls):
        return cls()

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
        labels = phones_to_label(phones)
        profile.check_known(labels)
        labels = profile.canonical_labels(labels)
        nuclei = profile.nucleus_indices(labels)
        if not nuclei:
            return cls(no_nucleus=True)
        if len(nuclei) > 1:
            return cls(multiple_nuclei=True)
        nucleus = nuclei[0]
        onset, coda = labels[:nucleus], labels[nucleus + 1:]
        if not profile.is_legal_onset(onset):
            return cls(illegal_onset=True, offending_phones=onset)
        if not profile.is_legal_coda(coda):
            return cls(unlisted_coda=True, offending_phones=coda)
        return cls.legal()

    @property
    def ok(self):
        return not any(getattr(self, flag) for flag in self._FATAL)

    @property
    def finding(self):
        return next((flag for flag in self._FINDINGS
            if getattr(self, flag)), None)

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


@lru_cache(maxsize=None)
def _packaged_model(language, method):
    from .learned import (ClassifierSyllabifier, CountSyllabifier,
        MaximalOnsetSyllabifier, RuleSyllabifier)
    from .pallier import PallierSyllabifier
    factory = {'rules': RuleSyllabifier,
        'maximal_onset': MaximalOnsetSyllabifier,
        'counts': CountSyllabifier,
        'classifier': ClassifierSyllabifier,
        'pallier': PallierSyllabifier}[method]
    return factory(language=language)


def _context(language, method):
    '''Resolve configuration before handling potentially invalid input.'''
    get_language_profile(language)
    if method is None:
        method = default_method(language)
    if isinstance(method, str):
        if method not in METHODS:
            raise ConfigurationError(f'unknown method {method!r}: {METHODS}')
        model = _packaged_model(language, method)
        return model.profile, model, method
    from .learned import _Syllabifier
    if not isinstance(method, _Syllabifier):
        raise ConfigurationError('method must be a name or syllabifier model')
    if method.language != language:
        raise ConfigurationError('method model language does not match request')
    return method.profile, method, type(method).__name__


def _phone_list(phones):
    if isinstance(phones, (str, bytes)):
        raise TypeError('phones must be a sequence of phones, not a string')
    return list(phones)
