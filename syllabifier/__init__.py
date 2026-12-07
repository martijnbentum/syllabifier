'''Multilingual phonological syllabification of IPA phone sequences.'''

from .languages import (DEFAULT_METHODS, LANGUAGES, ConfigurationError,
    LanguageProfile, default_method, get_language_profile)
from .learned import (ClassifierSyllabifier, CountSyllabifier,
    MaximalOnsetSyllabifier, RuleSyllabifier)
from .pallier import PallierSyllabifier
from .boundaries import Boundary
from .phones import Phone, phone_to_label, phones_to_label
from .syllabifier import (
    METHODS,
    Legality,
    boundaries,
    Result,
    boundary_indices,
    check_syllabification,
    is_legal_syllable,
    resyllabify_phones,
    syllabify,
)
from .syllables import Syllable

__all__ = [
    'Boundary', 'DEFAULT_METHODS', 'LANGUAGES', 'METHODS',
    'ClassifierSyllabifier', 'ConfigurationError',
    'CountSyllabifier', 'LanguageProfile', 'Legality',
    'MaximalOnsetSyllabifier', 'PallierSyllabifier', 'Phone', 'Result',
    'RuleSyllabifier', 'Syllable',
    'boundaries',
    'boundary_indices', 'default_method',
    'check_syllabification', 'get_language_profile', 'is_legal_syllable',
    'phone_to_label',
    'phones_to_label', 'resyllabify_phones', 'syllabify',
]
