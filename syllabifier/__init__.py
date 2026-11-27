'''Multilingual phonological syllabification of IPA phone sequences.'''

from .languages import (DEFAULT_METHODS, LANGUAGES, ConfigurationError,
    LanguageProfile, default_method, get_language)
from .learned import (ClassifierSyllabifier, CountSyllabifier,
    MaximalOnsetSyllabifier, RuleSyllabifier)
from .pallier import PallierSyllabifier
from .boundaries import Boundary
from .phones import Phone, phone_to_label, phones_to_label
from .syllabify_phraser import (
    analyse_phrase,
    analyse_syllable,
    analyse_word,
    is_valid_phrase,
    is_valid_syllable,
    is_valid_word,
)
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
    'analyse_phrase', 'analyse_syllable', 'analyse_word', 'boundaries',
    'boundary_indices', 'default_method',
    'check_syllabification', 'get_language', 'is_legal_syllable',
    'is_valid_phrase', 'is_valid_syllable', 'is_valid_word', 'phone_to_label',
    'phones_to_label', 'resyllabify_phones', 'syllabify',
]
