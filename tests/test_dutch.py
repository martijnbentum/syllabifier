'''Dutch (nl): rules (Booij 1995), models, ambisyllabicity, sonority.'''

import json
from importlib import resources

import pytest

from syllabifier import (ConfigurationError, LanguageProfile, boundaries,
    default_method, resyllabify_phones, syllabify)
from syllabifier.sonority import (SONORITY_SCALE, sonority_class,
    sonority_weights)


@pytest.mark.parametrize('phones,groups', [
    (['t', 'aː', 'f', 'ə', 'l'], [['t', 'aː'], ['f', 'ə', 'l']]),
    (['ɑ', 'p', 'r', 'ɪ', 'l'], [['ɑ'], ['p', 'r', 'ɪ', 'l']]),
    (['s', 't', 'r', 'aː', 't'], [['s', 't', 'r', 'aː', 't']]),
    (['h', 'ɛ', 'r', 'f', 's', 't'], [['h', 'ɛ', 'r', 'f', 's', 't']]),
    (['l', 'ɪ', 'ŋ', 'ə'], [['l', 'ɪ', 'ŋ'], ['ə']]),
])
def test_rules_and_maximal_onset_agree_on_plain_words(phones, groups):
    for method in ('rules', 'maximal_onset'):
        assert resyllabify_phones(phones, language='nl',
            method=method) == groups



@pytest.mark.parametrize('phones,rules,maximal', [
    # minimal rhyme: a short vowel cannot end a syllable (as.ter, ak.ne)
    ('ɑ s t ə r', 'ɑ s|t ə r', 'ɑ|s t ə r'),
    ('ɑ k n ə', 'ɑ k|n ə', 'ɑ|k n ə'),
    ('ɪ n d ʏ s t r i', 'ɪ n|d ʏ s|t r i', 'ɪ n|d ʏ|s t r i'),
    # obstruent + liquid stays an onset; its first consonant is shared
    ('m ɑ t r ɑ s', 'm ɑ|t r ɑ s', 'm ɑ|t r ɑ s'),
    # Booij's word-internal onsets pj tj kj and ʋr
    ('aː l t j ə', 'aː l|t j ə', 'aː l|t j ə'),
    ('b ɑ n t j ə', 'b ɑ n|t j ə', 'b ɑ n|t j ə'),
    ('b ɑ t j ə', 'b ɑ t|j ə', 'b ɑ|t j ə'),
    ('ɣ ə ʋ r eː v ə n', 'ɣ ə|ʋ r eː|v ə n', 'ɣ ə|ʋ r eː|v ə n'),
    # s + stop stays an onset after long vowels, diphthongs and schwa
    ('d œy s t ə r', 'd œy|s t ə r', 'd œy|s t ə r'),
    ('k l oː s t ə r', 'k l oː|s t ə r', 'k l oː|s t ə r'),
    ('m u s t ə', 'm u|s t ə', 'm u|s t ə'),
    ('ɣ ə s t aː n', 'ɣ ə|s t aː n', 'ɣ ə|s t aː n'),
])
def test_rules_follow_booij(phones, rules, maximal):
    for method, expected in (('rules', rules), ('maximal_onset', maximal)):
        groups = resyllabify_phones(phones.split(), language='nl',
            method=method)
        assert '|'.join(' '.join(g) for g in groups) == expected, method


def test_kept_onset_after_short_vowel_shares_its_first_consonant():
    marked = boundaries(['m', 'ɑ', 't', 'r', 'ɑ', 's'], language='nl',
        method='rules')
    assert marked[0].ambisyllabic and marked[0].shared_index == 2
    split = boundaries(['ɑ', 's', 't', 'ə', 'r'], language='nl',
        method='rules')
    assert not split[0].ambisyllabic


def test_minimal_rhyme_vowels_must_be_nuclei():
    data = _nl_data()
    data['minimal_rhyme'] = {'vowels': ['p']}
    with pytest.raises(ConfigurationError):
        LanguageProfile(data)


def _nl_data():
    '''The packaged Dutch profile as a dict.'''
    path = resources.files('syllabifier').joinpath('data', 'nl.json')
    return json.loads(path.read_text(encoding='utf-8'))

def test_old_spellings_are_aliases():
    assert resyllabify_phones(['n', 'iː', 'w'], language='nl') == [
        ['n', 'iː', 'w']]
    assert len(syllabify(['ʉ', 't', 'ɒː'], language='nl')) == 2


def test_voiced_h_is_accepted():
    # phone_mapper writes Dutch h as ɦ; the profile treats it as h
    for method in ('classifier', 'counts', 'rules', 'maximal_onset'):
        voiced = resyllabify_phones(['ɑ', 'ɦ', 'aː'], language='nl',
            method=method)
        plain = resyllabify_phones(['ɑ', 'h', 'aː'], language='nl',
            method=method)
        assert [len(g) for g in voiced] == [len(g) for g in plain]
        assert voiced[1][0] == 'ɦ'  # caller labels are kept


def test_default_is_the_rules():
    assert default_method('nl') == 'rules'
    assert resyllabify_phones(['t', 'aː', 'f', 'ə', 'l'], language='nl') == [
        ['t', 'aː'], ['f', 'ə', 'l']]


def test_consonant_after_short_vowel_is_marked_shared_in_place():
    marked = boundaries(['b', 'ɑ', 'k', 'ə', 'r'], language='nl',
        method='rules')
    assert marked[0].ambisyllabic and marked[0].index == 2
    assert marked[0].shared_index == 2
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
