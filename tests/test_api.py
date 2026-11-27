from types import SimpleNamespace

import pytest

from syllabifier import (
    ConfigurationError,
    Legality,
    Phone,
    Syllable,
    analyse_phrase,
    analyse_syllable,
    analyse_word,
    boundary_indices,
    check_syllabification,
    is_legal_syllable,
    is_valid_phrase,
    is_valid_syllable,
    is_valid_word,
    phone_to_label,
    phones_to_label,
    resyllabify_phones,
    syllabify,
)


def test_language_is_required():
    with pytest.raises(TypeError):
        syllabify(['a'])
    with pytest.raises(TypeError):
        analyse_word(SimpleNamespace(syllables=[]))


@pytest.mark.parametrize('phones', ['kasa', b'kasa'])
def test_plain_strings_are_not_phone_sequences(phones):
    with pytest.raises(TypeError, match='sequence'):
        syllabify(phones, language='es')
    with pytest.raises(TypeError, match='sequence'):
        phones_to_label(phones)


def test_duck_phones_preserve_identity_and_labels():
    phones = [SimpleNamespace(label=p) for p in ['t', 'a', 'b', 'r', 'o']]
    original = list(phones)
    groups = resyllabify_phones(phones, language='fr')
    assert [[p.label for p in group] for group in groups] == [
        ['t', 'a'], ['b', 'r', 'o']]
    flattened = [p for group in groups for p in group]
    assert all(a is b for a, b in zip(flattened, original))
    assert phones == original
    assert phones_to_label(phones) == ['t', 'a', 'b', 'r', 'o']


def test_phone_and_syllable_containers():
    phone = Phone('tʃ')
    assert phone_to_label(phone) == 'tʃ'
    assert phone == 'tʃ'
    assert hash(phone) == hash('tʃ')
    assert Syllable([phone]).label == 'tʃ'
    assert Syllable([phone]) == SimpleNamespace(phones=['tʃ'])
    with pytest.raises(TypeError):
        hash(Syllable([phone]))
    with pytest.raises(TypeError):
        phone_to_label(SimpleNamespace(label=4))


def test_container_materializes_an_iterator_once():
    phones = [Phone('k'), Phone('a')]
    syllable = Syllable(iter(phones))
    assert syllable.phones == phones
    assert syllable.phones[0] is phones[0]


@pytest.mark.parametrize('phones', [[], ['s'], ['x'], ['t', 's']])
def test_syllabification_requires_a_nucleus(phones):
    with pytest.raises(ValueError, match='nucleus'):
        syllabify(phones, language='es')


def test_illegal_syllable_and_advisory_coda_are_distinct():
    illegal = Legality.judge(['l', 'p', 'a'], language='es')
    assert illegal.illegal_onset
    assert not illegal.ok
    assert illegal.offending_phones == ['l', 'p']
    assert 'illegal onset' in illegal.reason
    advisory = Legality.judge(['a'] + ['p'] * 8, language='es')
    assert advisory.unlisted_coda
    assert advisory.ok
    assert bool(advisory)
    assert is_legal_syllable(['a'] + ['p'] * 8, language='es')


def test_missing_and_multiple_nuclei_are_findings():
    assert Legality.judge(['s'], language='es').no_nucleus
    assert Legality.judge(['a', 'i'], language='es').multiple_nuclei
    assert not is_legal_syllable(['a', 'i'], language='es')


def test_result_preserves_inputs_and_explains_boundary_difference():
    first = SimpleNamespace(phones=[Phone('k'), Phone('a'), Phone('s')])
    second = SimpleNamespace(phones=[Phone('a')])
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
    assert result.current[0].legality.no_nucleus
    assert result.suggested is None


@pytest.mark.parametrize('word', [
    SimpleNamespace(syllables=[]),
    SimpleNamespace(syllables=[['not-an-IPA-phone']]),
    SimpleNamespace(syllables=[SimpleNamespace(phones=[object()])]),
    SimpleNamespace(),
])
def test_input_failure_is_an_uncheckable_result(word):
    result = analyse_word(word, language='es')
    assert result.uncheckable
    assert not result.ok
    assert not bool(result)
    assert result.reason.startswith('could not analyse:')
    assert result.current is None
    assert result.suggested_groups is None
    assert not is_valid_word(word, language='es')


@pytest.mark.parametrize('language,method', [
    ('nl', 'maximal_onset'),
    ('es', 'unknown-method'),
    ('fr', 'classifier'),
])
def test_configuration_errors_are_not_hidden_as_input_failures(
        language, method):
    with pytest.raises(ConfigurationError):
        analyse_word(SimpleNamespace(syllables=[]), language=language,
            method=method)


def test_phrase_checks_both_cross_word_policies():
    left = SimpleNamespace(syllables=[Syllable(['a', 's'])])
    right = SimpleNamespace(syllables=[Syllable(['a'])])
    phrase = SimpleNamespace(words=[left, right],
        syllables=left.syllables + right.syllables)
    connected = analyse_phrase(phrase, language='es')
    separate = analyse_phrase(phrase, language='es',
        cross_word_boundaries=False)
    assert not connected.ok
    assert connected.suggested_groups == [['a'], ['s', 'a']]
    assert separate.ok
    assert separate.suggested_groups == [['a', 's'], ['a']]
    assert not is_valid_phrase(phrase, language='es')
    assert is_valid_phrase(phrase, language='es',
        cross_word_boundaries=False)


def test_analysis_helpers_use_duck_typed_segments():
    syllable = SimpleNamespace(phones=['tʃ', 'a'])
    word = SimpleNamespace(syllables=[syllable])
    assert analyse_syllable(syllable, language='es').ok
    assert is_valid_syllable(syllable, language='es')
    assert analyse_word(word, language='es').ok
    assert is_valid_word(word, language='es')


def test_empty_phrase_words_are_uncheckable():
    result = analyse_phrase(SimpleNamespace(words=[]), language='es',
        cross_word_boundaries=False)
    assert result.uncheckable
    assert not result.ok


def test_boundary_indices_agree_with_returned_syllables():
    phones = ['a', 't', 'l', 'e', 't', 'a']
    assert boundary_indices(phones, language='es') == [2, 4]
    lengths = [len(s.phones) for s in syllabify(phones, language='es')]
    assert lengths == [2, 2, 2]


def test_default_method_is_the_best_shipped_method_per_language():
    from syllabifier import DEFAULT_METHODS, LANGUAGES, default_method
    assert default_method('en') == 'classifier'
    assert default_method('de') == 'classifier'
    assert default_method('fr') == 'rules'
    assert set(DEFAULT_METHODS) == set(LANGUAGES)
    with pytest.raises(ConfigurationError):
        default_method('nl')


def test_results_name_the_resolved_default_method():
    first = SimpleNamespace(phones=[Phone('k'), Phone('æ'), Phone('t')])
    assert check_syllabification([first], language='en').method == (
        'classifier')
    assert check_syllabification([first], language='en',
        method='rules').method == 'rules'
