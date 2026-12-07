import json
from importlib import resources

import pytest

from syllabifier import (
    ClassifierSyllabifier,
    ConfigurationError,
    CountSyllabifier,
    MaximalOnsetSyllabifier,
    RuleSyllabifier,
    check_syllabification,
    get_language_profile,
    syllabify,
)
from syllabifier.languages import LanguageProfile
from syllabifier.training.dataset import syllabic_copies


def profile_without_onset(language, onset):
    path = resources.files('syllabifier').joinpath(
        'data', f'{language}.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    data['onsets'] = [c for c in data['onsets'] if c != onset]
    return LanguageProfile(data)


def test_maximal_onset_uses_a_supplied_profile():
    phones = ['k', 'a', 'p', 'l', 'a']
    assert syllabify(phones, 'es')[1].phones == ['p', 'l', 'a']
    model = MaximalOnsetSyllabifier('es', profile_without_onset(
        'es', ['p', 'l']))
    assert model.boundary_indices(phones) == [3]
    assert syllabify(phones, 'es', method=model)[1].phones == ['l', 'a']


def test_supplied_profile_must_match_the_language():
    with pytest.raises(ConfigurationError, match='language'):
        MaximalOnsetSyllabifier('it', get_language_profile('es'))


def test_supplied_profile_drives_legality_in_checks():
    model = MaximalOnsetSyllabifier('es', profile_without_onset(
        'es', ['p', 'l']))
    stored = [['k', 'a', 'p'], ['l', 'a']]
    assert not check_syllabification(stored, 'es').ok
    assert check_syllabification(stored, 'es', method=model).ok


def test_count_model_avoids_onsets_unseen_in_training():
    counts = {'language': 'en', 'profile_version': 1,
        'onsets': {'': 1, 'ɹ': 1}, 'codas': {'': 1000, 'p': 1, 'p ɹ': 1},
        'onsetless_after_coda': 1}
    model = CountSyllabifier('en', counts)
    labels = ['æ', 'p', 'ɹ', 'ɪ']
    assert model.score(labels, 1) > model.score(labels, 2)
    assert model.boundary_indices(labels) == [2]


@pytest.mark.parametrize('factory,artifact,match', [
    (CountSyllabifier, {'language': 'en', 'profile_version': 1,
        'onsets': {'': 1}}, 'missing codas'),
    (CountSyllabifier, {'language': 'en', 'profile_version': 1,
        'onsets': {}, 'codas': {'': 1}, 'onsetless_after_coda': 0},
        'non-empty'),
    (ClassifierSyllabifier, {'language': 'en', 'profile_version': 1,
        'weights': {'l1=p': 1.0}}, 'missing intercept'),
    (ClassifierSyllabifier, {'language': 'en', 'profile_version': 1,
        'intercept': 0.0, 'weights': {}}, 'non-empty'),
])
def test_malformed_artifacts_raise_configuration_errors(
        factory, artifact, match):
    with pytest.raises(ConfigurationError, match=match):
        factory('en', artifact)


@pytest.mark.parametrize('syllables', [
    [['k', 'æ', 'ʒ', 'b']],
    [['k', 'æ', 'ʒ', 'b'], ['k', 'æ']],
    [['k', 'æ'], ['k', 'æ', 'ʒ', 'b']],
])
def test_unlisted_coda_warning_is_always_reported(syllables):
    result = check_syllabification(syllables, 'en')
    assert result.ok
    assert result.warnings == ['unlisted coda: ʒ b']
    assert result.reason == (
        'correct syllable boundaries; unlisted coda: ʒ b')


def test_legal_result_without_warnings_has_plain_reason():
    result = check_syllabification([['k', 'æ'], ['k', 'æ']], 'en')
    assert result.warnings == []
    assert result.reason == 'correct syllable boundaries'


def test_syllabic_copies_only_follow_obstruents():
    profile = get_language_profile('de')
    examples = [
        (('h', 'aː', 'b', 'ə', 'n'), (0, 1, 0, 0), 'haben'),
        (('k', 'a', 'l', 'ə', 'n'), (0, 1, 0, 0), 'after sonorant'),
        (('z', 'eː', 'ə', 'n'), (0, 1, 0), 'after vowel'),
    ]
    assert syllabic_copies(examples, profile) == [
        (('h', 'aː', 'b', 'n̩'), (0, 1, 0), 'haben')]


def test_syllabic_copies_keep_later_boundaries():
    profile = get_language_profile('de')
    examples = [(('h', 'a', 'n', 'd', 'ə', 'l', 'n', 't'),
        (0, 1, 0, 0, 0, 0, 0), 'handelnd')]
    [(phones, labels, _)] = syllabic_copies(examples, profile)
    assert phones == ('h', 'a', 'n', 'd', 'l̩', 'n', 't')
    assert labels == (0, 1, 0, 0, 0, 0)


def test_legal_only_onsets_split_only_under_maximal_onset():
    path = resources.files('syllabifier').joinpath('data', 'en.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    data['onsets'] = [c for c in data['onsets'] if c != ['p', 't']]
    data['legal_onsets'] = [['p', 't']]
    profile = LanguageProfile(data)
    from syllabifier import Legality
    assert Legality.judge(['p', 't', 'ə'], 'en', profile).ok
    phones = ['k', 'æ', 'p', 't', 'ɪ', 'n']
    assert RuleSyllabifier('en', profile).boundary_indices(phones) == [3]
    assert MaximalOnsetSyllabifier('en', profile).boundary_indices(
        phones) == [2]
