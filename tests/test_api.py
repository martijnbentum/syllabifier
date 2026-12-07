from types import SimpleNamespace

import pytest

from syllabifier import (
    ConfigurationError,
    Legality,
    Syllable,
    boundary_indices,
    check_syllabification,
    is_legal_syllable,
    phone_label,
    phone_labels,
    resyllabify_phones,
    syllabify,
)


def test_language_is_required():
    with pytest.raises(TypeError):
        syllabify(['a'])


@pytest.mark.parametrize('phones', ['kasa', b'kasa'])
def test_plain_strings_are_not_phone_sequences(phones):
    with pytest.raises(TypeError, match='sequence'):
        syllabify(phones, language='es')
    with pytest.raises(TypeError, match='sequence'):
        phone_labels(phones)


def test_duck_phones_preserve_identity_and_labels():
    phones = [SimpleNamespace(label=p) for p in ['t', 'a', 'b', 'r', 'o']]
    original = list(phones)
    groups = resyllabify_phones(phones, language='fr')
    assert [[p.label for p in group] for group in groups] == [
        ['t', 'a'], ['b', 'r', 'o']]
    flattened = [p for group in groups for p in group]
    assert all(a is b for a, b in zip(flattened, original))
    assert phones == original
    assert phone_labels(phones) == ['t', 'a', 'b', 'r', 'o']


def test_phone_and_syllable_containers():
    phone = SimpleNamespace(label='tʃ')
    assert phone_label(phone) == 'tʃ'
    assert Syllable([phone]).label == 'tʃ'
    assert Syllable([phone]) == SimpleNamespace(phones=['tʃ'])
    with pytest.raises(TypeError):
        hash(Syllable([phone]))
    with pytest.raises(TypeError):
        phone_label(SimpleNamespace(label=4))


def test_container_materializes_an_iterator_once():
    phones = [SimpleNamespace(label='k'), SimpleNamespace(label='a')]
    syllable = Syllable(iter(phones))
    assert syllable.phones == phones
    assert syllable.phones[0] is phones[0]


@pytest.mark.parametrize('phones', [[], ['s'], ['x'], ['t', 's']])
def test_syllabification_requires_a_nucleus(phones):
    with pytest.raises(ValueError, match='nucleus'):
        syllabify(phones, language='es')


def test_illegal_syllable_and_advisory_coda_are_distinct():
    illegal = Legality.judge(['l', 'p', 'a'], language='es')
    assert illegal.finding == 'illegal_onset'
    assert not illegal.ok
    assert illegal.offending_phones == ['l', 'p']
    assert 'illegal onset' in illegal.reason
    advisory = Legality.judge(['a'] + ['p'] * 8, language='es')
    assert advisory.finding == 'unlisted_coda'
    assert advisory.ok
    assert bool(advisory)
    assert is_legal_syllable(['a'] + ['p'] * 8, language='es')


def test_missing_and_multiple_nuclei_are_findings():
    assert Legality.judge(['s'], language='es').finding == 'no_nucleus'
    assert (Legality.judge(['a', 'i'], language='es').finding
        == 'multiple_nuclei')
    assert not is_legal_syllable(['a', 'i'], language='es')


def test_result_preserves_inputs_and_explains_boundary_difference():
    first = SimpleNamespace(phones=[SimpleNamespace(label=p)
        for p in ['k', 'a', 's']])
    second = SimpleNamespace(phones=[SimpleNamespace(label='a')])
    result = check_syllabification([first, second], language='es')
    assert not result.ok
    assert not result.uncheckable
    assert not result.boundaries_match
    assert result.input[0] is first
    assert result.current_groups[0][0] is first.phones[0]
    assert result.suggested_groups[1][0] is first.phones[-1]
    assert 'rules' in result.reason
    assert 'suggested' in str(result)
    assert 'ok' in repr(result) and 'False' in repr(result)


def test_correct_syllables_receive_legality():
    result = check_syllabification([['k', 'a'], ['s', 'a']], language='es')
    assert result.ok
    assert bool(result)
    assert all(s.legality.ok for s in result.current)
    assert result.reason == 'correct syllable boundaries'


def test_nucleus_free_check_is_incorrect_not_uncheckable():
    result = check_syllabification([['s']], language='es')
    assert not result.ok
    assert not result.uncheckable
    assert result.current[0].legality.finding == 'no_nucleus'
    assert result.suggested is None


@pytest.mark.parametrize('language,method', [
    ('xx', 'maximal_onset'),
    ('es', 'unknown-method'),
    ('fr', 'classifier'),
])
def test_configuration_errors_are_not_hidden_as_input_failures(
        language, method):
    with pytest.raises(ConfigurationError):
        check_syllabification([['a']], language=language, method=method)


def test_boundary_indices_agree_with_returned_syllables():
    phones = ['a', 't', 'l', 'e', 't', 'a']
    assert boundary_indices(phones, language='es') == [1, 4]
    lengths = [len(s.phones) for s in syllabify(phones, language='es')]
    assert lengths == [1, 3, 2]


def test_default_method_is_the_best_shipped_method_per_language():
    from syllabifier import DEFAULT_METHODS, LANGUAGES, default_method
    assert default_method('en') == 'classifier'
    assert default_method('de') == 'classifier'
    assert default_method('fr') == 'rules'
    assert set(DEFAULT_METHODS) == set(LANGUAGES)
    with pytest.raises(ConfigurationError):
        default_method('xx')


def test_results_name_the_resolved_default_method():
    first = SimpleNamespace(phones=[SimpleNamespace(label=p)
        for p in ['k', 'æ', 't']])
    assert check_syllabification([first], language='en').method == (
        'classifier')
    assert check_syllabification([first], language='en',
        method='rules').method == 'rules'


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
