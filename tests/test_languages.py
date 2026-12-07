import pytest

from syllabifier import get_language_profile, resyllabify_phones, syllabify


@pytest.mark.parametrize('language,phones,groups', [
    ('fr', ['m', 'ɛ', 'z', 'ɔ̃'], [['m', 'ɛ'], ['z', 'ɔ̃']]),
    ('fr', ['t', 'a', 'b', 'l', 'o'], [['t', 'a'], ['b', 'l', 'o']]),
    ('fr', ['a', 't', 'l', 'a', 's'], [['a', 't'], ['l', 'a', 's']]),
    ('fr', ['p', 'o', 'ɛ', 't'], [['p', 'o'], ['ɛ', 't']]),
    ('it', ['p', 'a', 't', 't', 'o'], [['p', 'a', 't'], ['t', 'o']]),
    ('it', ['p', 'a', 'd', 'r', 'e'], [['p', 'a'], ['d', 'r', 'e']]),
    ('it', ['k', 'w', 'a', 'n', 't', 'o'],
        [['k', 'w', 'a', 'n'], ['t', 'o']]),
    ('it', ['p', 'a', 's', 't', 'a'], [['p', 'a', 's'], ['t', 'a']]),
    ('es', ['k', 'a', 's', 'a'], [['k', 'a'], ['s', 'a']]),
    ('es', ['a', 'b', 'l', 'a', 'ɾ'], [['a'], ['b', 'l', 'a', 'ɾ']]),
    ('es', ['a', 't', 'l', 'e', 't', 'a'],
        [['a'], ['t', 'l', 'e'], ['t', 'a']]),
    ('es', ['t', 'j', 'e', 'r', 'a'], [['t', 'j', 'e'], ['r', 'a']]),
    ('es', ['p', 'a', 'i', 's'], [['p', 'a'], ['i', 's']]),
])
def test_documented_experimental_conventions(language, phones, groups):
    assert resyllabify_phones(phones, language=language) == groups
    flat = [p for s in syllabify(phones, language=language) for p in s.phones]
    assert flat == phones


def test_interleaving_language_aliases_does_not_change_profiles():
    french = get_language_profile('fr')
    spanish = get_language_profile('es')
    assert french.canonical_label('r') == 'ʁ'
    assert spanish.canonical_label('r') == 'r'
    for language in ('fr', 'es', 'fr', 'it', 'es'):
        syllabify(['p', 'a', 'r', 'a'], language=language)
    assert french.canonical_label('r') == 'ʁ'
    assert spanish.canonical_label('r') == 'r'


def test_english_normalization_does_not_apply_dutch_phone_collapses():
    profile = get_language_profile('en')
    assert profile.canonical_label('w') == 'w'
    assert profile.canonical_label('g') == 'ɡ'
    assert profile.canonical_label('r') == 'ɹ'
    assert '*' not in profile.known
    phones = ['w', 'ɪ', 'g']
    assert resyllabify_phones(phones, language='en') == [phones]


@pytest.mark.parametrize('language', ['en', 'de'])
def test_explicit_syllabic_consonants_are_nuclei(language):
    profile = get_language_profile(language)
    assert profile.is_nucleus('l̩')
    assert profile.is_nucleus('n̩')
    phones = ['n̩', 't', 'l̩']
    groups = resyllabify_phones(phones, language=language)
    assert len(groups) == 2
    assert [p for group in groups for p in group] == phones


def test_atomic_affricate_is_not_a_consonant_cluster():
    assert resyllabify_phones(['a', 'tʃ', 'a'], language='it') == [
        ['a'], ['tʃ', 'a']]
    assert get_language_profile('it').is_legal_onset(['tʃ'])
    assert not get_language_profile('it').is_legal_onset(['t', 'ʃ'])


def test_italian_length_marked_geminate_is_kept_as_one_phone():
    groups = syllabify(['p', 'a', 'tː', 'o'], language='it')
    assert [p for s in groups for p in s.phones] == ['p', 'a', 'tː', 'o']


def test_explicit_diphthong_and_hiatus_have_different_nucleus_counts():
    assert len(syllabify(['p', 'ai̯', 's'], language='es')) == 1
    assert len(syllabify(['p', 'a', 'i', 's'], language='es')) == 2


def test_unicode_equivalent_nasal_vowels_are_accepted():
    decomposed = 'ɔ\u0303'
    groups = resyllabify_phones(['m', 'ɛ', 'z', decomposed], language='fr')
    assert groups == [['m', 'ɛ'], ['z', decomposed]]


@pytest.mark.parametrize('language', ['fr', 'it', 'es'])
def test_experimental_status_is_visible_in_metadata(language):
    metadata = get_language_profile(language).metadata
    assert 'experimental' in str(metadata).lower()


@pytest.mark.parametrize('word,expected', [
    ('pasta', [['p', 'a', 's'], ['t', 'a']]),
    ('instradare', [['i', 'n'], ['s', 't', 'r', 'a'], ['d', 'a'], ['r', 'e']]),
    ('austera', [['a', 'w'], ['s', 't', 'ɛ'], ['r', 'a']]),
    ('atleta', [['a'], ['t', 'l', 'ɛ'], ['t', 'a']]),
    ('acquieta', [['a', 'k'], ['k', 'w', 'j', 'ɛ'], ['t', 'a']]),
    ('extra', [['ɛ', 'k'], ['s', 't', 'r', 'a']]),
])
def test_italian_rule_with_one_coda_consonant(word, expected):
    phones = [p for group in expected for p in group]
    assert resyllabify_phones(phones, language='it') == expected


def test_max_coda_must_be_a_non_negative_integer():
    import json
    from importlib import resources
    from syllabifier import ConfigurationError, LanguageProfile
    path = resources.files('syllabifier').joinpath('data', 'it.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    for bad in (-1, 'one', True):
        with pytest.raises(ConfigurationError):
            LanguageProfile(dict(data, max_coda=bad))


def test_italian_long_consonant_is_shared_by_both_syllables():
    from syllabifier import Boundary, boundaries, syllabify
    phones = ['p', 'a', 'tː', 'o']
    assert boundaries(phones, language='it') == [
        Boundary(3, 'ambisyllabic', 2)]
    first, second = syllabify(phones, language='it')
    assert first.phones == ['p', 'a', 'tː'] and second.phones == ['o']
    assert second.shared == 'tː' and first.shared is None
    cluster = syllabify(['a', 'tː', 'r', 'a'], language='it')
    assert [s.phones for s in cluster] == [['a', 'tː'], ['r', 'a']]
    assert cluster[1].shared == 'tː'


def test_doubled_geminates_keep_a_normal_boundary():
    from syllabifier import Boundary, boundaries
    assert boundaries(['p', 'a', 't', 't', 'o'], language='it') == [
        Boundary(3)]


def test_after_vowels_marks_a_single_consonant_as_shared():
    import json
    from importlib import resources
    from syllabifier import LanguageProfile
    from syllabifier.learned import RuleSyllabifier
    path = resources.files('syllabifier').joinpath('data', 'it.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    data['ambisyllabic'] = {'after_vowels': ['a']}
    model = RuleSyllabifier('it', LanguageProfile(data))
    marked = model.boundaries(['b', 'a', 'k', 'e', 'r'])
    assert marked[0].ambisyllabic and marked[0].shared_index == 2
    assert not model.boundaries(['b', 'e', 'k', 'e', 'r'])[0].ambisyllabic


def test_long_consonants_are_rejected_without_the_profile_option():
    from syllabifier import syllabify
    with pytest.raises(ValueError):
        syllabify(['p', 'a', 'tː', 'o'], language='es')


def test_italian_z_is_an_alias_of_s_and_kept_in_output():
    from syllabifier import get_language_profile
    assert get_language_profile('it').canonical_label('z') == 's'
    for method in ('rules', 'counts', 'classifier'):
        groups = resyllabify_phones(['m', 'a', 'r', 'k', 'e', 'z', 'e'],
            language='it', method=method)
        assert groups == [['m', 'a', 'r'], ['k', 'e'], ['z', 'e']]


@pytest.mark.parametrize('phones,expected', [
    ('tɾanspoɾte', 'tɾans.poɾ.te'),
    ('institito', 'ins.ti.ti.to'),
    ('atʃwaɾ', 'a.tʃwaɾ'),
    ('abɾiɾ', 'a.bɾiɾ'),
    ('pasta', 'pas.ta'),
])
def test_spanish_rule(phones, expected):
    tokens = ['t͡ʃ' if p == 'ʃ' else p for p in phones.replace('tʃ', 'ʃ')]
    groups = resyllabify_phones(tokens, language='es')
    joined = '.'.join(''.join(g) for g in groups).replace('t͡ʃ', 'tʃ')
    assert joined == expected
