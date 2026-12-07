import json
from importlib import resources
from types import SimpleNamespace

import pytest

from syllabifier import (
    ClassifierSyllabifier,
    ConfigurationError,
    CountSyllabifier,
    LanguageProfile,
    Legality,
    MaximalOnsetSyllabifier,
    RuleSyllabifier,
    boundary_indices,
    get_language_profile,
    syllabify,
)


PHONES = ['æ', 'p', 'r', 'ɪ']


def count_artifact(language='en'):
    return {'language': language, 'profile_version': 1,
        'onsets': {'ɹ': 1000, 'p ɹ': 1, '': 1},
        'codas': {'p': 1000, 'p ɹ': 1, '': 1}, 'onsetless_after_coda': 1}


def classifier_artifact(language='en'):
    return {'language': language, 'profile_version': 1,
        'intercept': -3.0, 'weights': {'l1r1=p ɹ': 12.0}}


@pytest.mark.parametrize('factory,artifact', [
    (CountSyllabifier, count_artifact()),
    (ClassifierSyllabifier, classifier_artifact()),
])
def test_hand_weighted_models_choose_a_nonmaximal_boundary(factory, artifact):
    keyword = 'counts' if factory is CountSyllabifier else 'model'
    model = factory(language='en', **{keyword: artifact})
    assert boundary_indices(PHONES, language='en') == [1]
    assert model.boundary_indices(PHONES) == [2]
    groups = model.syllabify(PHONES)
    assert [s.phones for s in groups] == [['æ', 'p'], ['r', 'ɪ']]


def test_classifier_probability_is_stable_for_extreme_scores():
    positive = classifier_artifact()
    positive['intercept'] = 1000.0
    model = ClassifierSyllabifier(language='en', model=positive)
    assert model.probability(PHONES, 2) == 1.0
    positive['intercept'] = -1000.0
    model = ClassifierSyllabifier(language='en', model=positive)
    assert model.probability(PHONES, 2) == 0.0
    for boundary in (0, len(PHONES), -1, 1.5):
        with pytest.raises(ValueError):
            model.probability(PHONES, boundary)


def test_model_preserves_caller_objects():
    model = ClassifierSyllabifier(language='en', model=classifier_artifact())
    phones = [SimpleNamespace(label=p) for p in PHONES]
    groups = model.syllabify(phones)
    assert [len(s.phones) for s in groups] == [2, 2]
    flat = [p for s in groups for p in s.phones]
    assert all(a is b for a, b in zip(flat, phones))


def test_model_materializes_an_iterator_once():
    model = ClassifierSyllabifier(language='en', model=classifier_artifact())
    phones = [SimpleNamespace(label=p) for p in PHONES]
    groups = model.syllabify(iter(phones))
    assert [s.phones for s in groups] == [phones[:2], phones[2:]]
    assert groups[0].phones[0] is phones[0]


@pytest.mark.parametrize('factory,keyword,artifact', [
    (CountSyllabifier, 'counts', count_artifact('de')),
    (ClassifierSyllabifier, 'model', classifier_artifact('de')),
])
def test_wrong_language_artifact_is_rejected(factory, keyword, artifact):
    with pytest.raises(ConfigurationError, match='language'):
        factory(language='en', **{keyword: artifact})


@pytest.mark.parametrize('method', ['counts', 'classifier'])
def test_missing_models_do_not_silently_fall_back(method):
    with pytest.raises(ConfigurationError, match='unavailable'):
        syllabify(['p', 'a'], language='fr', method=method)


@pytest.mark.parametrize('method', ['counts', 'classifier'])
@pytest.mark.parametrize('language,phones', [
    ('en', ['r', 'ɪ', 'ð', 'm̩']),
    ('de', ['n̩', 't', 'l̩']),
])
def test_packaged_models_support_explicit_syllabic_nuclei(
        method, language, phones):
    groups = syllabify(phones, language=language, method=method)
    assert len(groups) == 2
    assert [p for s in groups for p in s.phones] == phones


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
    assert model.syllabify(phones)[1].phones == ['l', 'a']


def test_supplied_profile_must_match_the_language():
    with pytest.raises(ConfigurationError, match='language'):
        MaximalOnsetSyllabifier('it', get_language_profile('es'))


def test_count_model_avoids_onsets_unseen_in_training():
    counts = {'language': 'en', 'profile_version': 1,
        'onsets': {'': 1, 'ɹ': 1}, 'codas': {'': 1000, 'p': 1, 'p ɹ': 1},
        'onsetless_after_coda': 1}
    model = CountSyllabifier('en', counts)
    labels = ['æ', 'p', 'ɹ', 'ɪ']
    assert model.score(labels, 1) > model.score(labels, 2)
    assert model.boundary_indices(labels) == [2]


def test_legal_only_onsets_split_only_under_maximal_onset():
    path = resources.files('syllabifier').joinpath('data', 'en.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    data['onsets'] = [c for c in data['onsets'] if c != ['p', 't']]
    data['legal_onsets'] = [['p', 't']]
    profile = LanguageProfile(data)
    assert Legality.judge(['p', 't', 'ə'], 'en', profile).ok
    phones = ['k', 'æ', 'p', 't', 'ɪ', 'n']
    assert RuleSyllabifier('en', profile).boundary_indices(phones) == [3]
    assert MaximalOnsetSyllabifier('en', profile).boundary_indices(
        phones) == [2]
