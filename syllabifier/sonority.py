'''Sonority classes and weights of phones, per language.

Ported from dutch_syllabifier.sonority. Consonant classes come from the
language profile's 'sonority' block (Dutch only so far); every nucleus is
of the vowel class. Weights are the index on SONORITY_SCALE.
'''

from functools import lru_cache

from .languages import ConfigurationError, get_language_profile
from .phones import phone_label

# class ranking, least -> most sonorous; the weight is the scale index
SONORITY_SCALE = ('stop', 'fricative', 'nasal', 'liquid', 'glide', 'vowel')
SONORITY_WEIGHTS = {name: i for i, name in enumerate(SONORITY_SCALE)}


def sonority_class(phone, language):
    '''Return the sonority class name of one phone.
    phone                   IPA string or object with a .label attribute
    language                explicit language code (nl so far)
    '''
    profile = get_language_profile(language)
    label = profile.canonical_label(phone_label(phone))
    table = _sonority_table(language)
    if label not in table:
        raise ValueError(f'unknown phone, no sonority class: {label!r}')
    return table[label]


def sonority_weight(phone, language):
    '''Return the sonority weight of one phone (higher = more sonorous).
    phone                   IPA string or object with a .label attribute
    language                explicit language code (nl so far)
    '''
    return SONORITY_WEIGHTS[sonority_class(phone, language)]


def sonority_classes(phones, language):
    '''Return the sonority class name of each phone.
    phones                  list of IPA strings or objects with .label
    language                explicit language code (nl so far)
    '''
    return [sonority_class(phone, language) for phone in phones]


def sonority_weights(phones, language):
    '''Return the sonority weight of each phone.
    phones                  list of IPA strings or objects with .label
    language                explicit language code (nl so far)
    '''
    return [sonority_weight(phone, language) for phone in phones]


@lru_cache(maxsize=None)
def _sonority_table(language):
    '''Return the phone -> class table of a packaged profile, built once.'''
    profile = get_language_profile(language)
    if not profile.sonority:
        raise ConfigurationError(
            f'no sonority classes for {profile.language}')
    table = {p: name for name, phones in profile.sonority.items()
        for p in phones}
    table.update({p: 'vowel' for p in profile.nuclei})
    return table
