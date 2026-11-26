from types import SimpleNamespace

import pytest

from syllabifier import (
    ClassifierSyllabifier,
    ConfigurationError,
    CountSyllabifier,
    Phone,
    analyse_word,
    boundary_indices,
    check_syllabification,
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
    assert boundary_indices(PHONES, language='en', method=model) == [2]
    groups = syllabify(PHONES, language='en', method=model)
    assert [s.phones for s in groups] == [['æ', 'p'], ['r', 'ɪ']]


def test_selected_model_controls_boundary_validation():
    model = ClassifierSyllabifier(language='en', model=classifier_artifact())
    stored = [['æ', 'p'], ['r', 'ɪ']]
    assert not check_syllabification(stored, language='en').boundaries_match
    result = check_syllabification(stored, language='en', method=model)
    assert result.boundaries_match
    assert result.ok
    word = SimpleNamespace(syllables=stored)
    assert analyse_word(word, language='en', method=model).ok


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


def test_model_preserves_caller_objects_and_does_not_mutate_artifact():
    artifact = classifier_artifact()
    model = ClassifierSyllabifier(language='en', model=artifact)
    artifact['weights']['l1r1=p ɹ'] = -100.0
    phones = [Phone(p) for p in PHONES]
    groups = model.syllabify(phones)
    assert [len(s.phones) for s in groups] == [2, 2]
    flat = [p for s in groups for p in s.phones]
    assert all(a is b for a, b in zip(flat, phones))


def test_model_materializes_an_iterator_once():
    model = ClassifierSyllabifier(language='en', model=classifier_artifact())
    phones = [Phone(p) for p in PHONES]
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


def test_wrong_language_model_is_rejected_before_input_analysis():
    model = ClassifierSyllabifier(language='en', model=classifier_artifact())
    with pytest.raises(ConfigurationError, match='language'):
        analyse_word(SimpleNamespace(syllables=[]), language='de',
            method=model)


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


@pytest.mark.parametrize('artifact', [
    {'language': 'en', 'profile_version': 1,
        'onsets': {'p': -1}, 'codas': {}, 'onsetless_after_coda': 0},
    {'language': 'en', 'profile_version': 1,
        'onsets': {'p': float('inf')}, 'codas': {},
        'onsetless_after_coda': 0},
])
def test_invalid_count_weights_are_rejected(artifact):
    with pytest.raises(ConfigurationError):
        CountSyllabifier(language='en', counts=artifact)


def test_nonfinite_classifier_weight_is_rejected():
    artifact = classifier_artifact()
    artifact['weights']['l1=p'] = float('nan')
    with pytest.raises(ConfigurationError):
        ClassifierSyllabifier(language='en', model=artifact)
