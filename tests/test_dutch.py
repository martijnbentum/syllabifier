'''Dutch (nl): port of dutch_syllabifier, models, ambisyllabicity, sonority.'''

import pytest

from syllabifier import (ConfigurationError, boundaries, default_method,
    resyllabify_phones, syllabify)
from syllabifier.sonority import (SONORITY_SCALE, sonority_class,
    sonority_weights)


@pytest.mark.parametrize('phones,groups', [
    (['t', 'aː', 'f', 'ə', 'l'], [['t', 'aː'], ['f', 'ə', 'l']]),
    (['ɑ', 'p', 'r', 'ɪ', 'l'], [['ɑ'], ['p', 'r', 'ɪ', 'l']]),
    (['s', 't', 'r', 'aː', 't'], [['s', 't', 'r', 'aː', 't']]),
    (['h', 'ɛ', 'r', 'f', 's', 't'], [['h', 'ɛ', 'r', 'f', 's', 't']]),
    (['l', 'ɪ', 'ŋ', 'ə'], [['l', 'ɪ', 'ŋ'], ['ə']]),
])
def test_rules_reproduce_dutch_syllabifier(phones, groups):
    for method in ('rules', 'maximal_onset'):
        assert resyllabify_phones(phones, language='nl',
            method=method) == groups


def test_old_spellings_are_aliases():
    assert resyllabify_phones(['n', 'iː', 'w'], language='nl') == [
        ['n', 'iː', 'w']]
    assert len(syllabify(['ʉ', 't', 'ɒː'], language='nl')) == 2


def test_default_is_the_classifier():
    assert default_method('nl') == 'classifier'
    assert resyllabify_phones(['t', 'aː', 'f', 'ə', 'l'], language='nl') == [
        ['t', 'aː'], ['f', 'ə', 'l']]


def test_consonant_after_short_vowel_is_marked_shared_in_place():
    marked = boundaries(['b', 'ɑ', 'k', 'ə', 'r'], language='nl',
        method='rules')
    assert marked[0].ambisyllabic and marked[0].index == 2
    assert marked[0].shared == 2
    first, second = syllabify(['b', 'ɑ', 'k', 'ə', 'r'], language='nl',
        method='rules')
    assert second.phones == ['k', 'ə', 'r'] and second.shared == 'k'
    long_vowel = boundaries(['b', 'aː', 'k', 'ə', 'r'], language='nl',
        method='rules')
    assert not long_vowel[0].ambisyllabic


def test_sonority_classes_are_ported():
    assert sonority_class('p', 'nl') == 'stop'
    assert sonority_class('ʋ', 'nl') == 'glide'
    assert sonority_class('w', 'nl') == 'glide'
    assert sonority_class('œy', 'nl') == 'vowel'
    assert sonority_weights(['p', 'l', 'aː'], 'nl') == [
        SONORITY_SCALE.index('stop'), SONORITY_SCALE.index('liquid'),
        SONORITY_SCALE.index('vowel')]
    with pytest.raises(ConfigurationError):
        sonority_class('p', 'it')
