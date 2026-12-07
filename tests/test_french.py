'''French methods: explicit rules, Pallier, counts, and the Lexique loader.'''

import pytest

from syllabifier import (ConfigurationError, CountSyllabifier,
    PallierSyllabifier, get_language_profile, resyllabify_phones)
from syllabifier.training.counts import count_onsets_codas

# Lexique code -> IPA (phone_mapper.lexique), only for readable fixtures.
LEXIQUE = {'E': 'ɛ', 'O': 'ɔ', 'R': 'ʁ', '8': 'ɥ', 'S': 'ʃ', 'Z': 'ʒ',
    'g': 'ɡ', '@': 'ɑ̃', '§': 'ɔ̃', '5': 'ɛ̃', '°': 'ə', '9': 'œ', '2': 'ø'}


def ipa(syll):
    '''Lexique syll ('a-bEj') -> syllables of IPA phones.'''
    return [[LEXIQUE.get(c, c) for c in s] for s in syll.split('-')]


def flat(groups):
    return [p for group in groups for p in group]


# Examples from Pallier's README (openlexicon scripts/french-syllabation).
@pytest.mark.parametrize('syll', ['a-bEj', 'a-dRwa', 'buj-waR', 'kas-tOR',
    'Ek-splwa', 'gal-Ri', 'mad-lEn', 'Op-stRy-e', 'pO-l8e', 'pO-Et',
    'sO-tREl', 'sOn-Ri', 'stag-ne', 'ta-twe', 'vjEj-Ri'])
def test_pallier_reproduces_its_documented_examples(syll):
    groups = ipa(syll)
    model = PallierSyllabifier('fr')
    assert [s.phones for s in model.syllabify(flat(groups))] == groups


def test_pallier_is_french_only():
    with pytest.raises(ConfigurationError):
        PallierSyllabifier('en')


@pytest.mark.parametrize('expected', [
    'ɑ̃.plwa',         # emploi: obstruent + liquid + glide onset
    'ɛ̃.kʁwa.jabl',    # incroyable
    'ɛs.pʁi',         # esprit: medial s + consonant splits
    'ɛks.plwa',       # exploit: longest legal onset
    'katʁ.vɛ̃',        # quatre-vingts without schwa
    'at.las',         # t l is not an onset
    'de.vlo.pe',      # v l is an onset (Dell 1995, Laporte, Pallier)
    'le.ʒis.la.tif',  # sibilant + liquid is not an onset
    'mu.ʃwaʁ',        # consonant + glide
    'pa.ʁa.plɥi',
])
def test_french_rules(expected):
    groups = [list(s) for s in expected.split('.')]
    groups = [_atoms(g) for g in groups]
    assert resyllabify_phones(flat(groups), language='fr') == groups


def _atoms(chars):
    '''Join combining characters (nasal tilde) to their base letter.'''
    out = []
    for c in chars:
        if c == '̃':
            out[-1] += c
        else:
            out.append(c)
    return out


def test_french_word_initial_clusters_are_legal_but_never_split():
    french = get_language_profile('fr')
    assert french.is_legal_onset(['s', 't'])
    assert not french.is_split_onset(['s', 't'])
    assert french.is_split_onset(['p', 'l', 'w'])


def counts(onsetless):
    return {'language': 'fr', 'profile_version': 1,
        'onsets': {'': 1000, 'p': 1, 'l': 1},
        'codas': {'': 1, 'p': 1, 'p l': 1000},
        'onsetless_after_coda': onsetless}


def test_count_model_keeps_an_onset_when_training_never_lacked_one():
    phones = ['a', 'p', 'l', 'a']
    assert CountSyllabifier('fr', counts(1)).boundary_indices(phones) == [3]
    assert CountSyllabifier('fr', counts(0)).boundary_indices(phones) == [2]


def test_training_counts_onsetless_syllables_after_a_coda():
    profile = get_language_profile('de')
    examples = [(('a', 'p', 'ɛ', 'n'), (0, 1, 0), 'a'),
        (('a', 'p', 'a'), (1, 0), 'b')]
    result = count_onsets_codas(examples, profile)
    assert result['onsetless_after_coda'] == 1


LEXIQUE_ROWS = [
    ('ortho', 'phon', 'lemme', 'syll'),
    ('emploi', '@plwa', 'emploi', '@p-lwa'),
    ('employé', '@plwaje', 'employer', '@-plwa-je'),
    ('a priori', 'apRijoRi', 'a priori', 'a-pRi-jo-Ri'),
    ("l'", 'l', 'le', 'l'),
    ('vers', 'vER', 'vers', 'vER'),
    ('vert', 'vER', 'vert', 'vER'),
    ('verts', 'vER', 'vert', 'vER'),
]


def test_lexique_loader(tmp_path):
    pytest.importorskip('phone_mapper.lexique')
    from syllabifier.training.lexique import load_examples

    path = tmp_path / 'Lexique383.tsv'
    path.write_text('\n'.join('\t'.join(row) for row in LEXIQUE_ROWS) + '\n',
        encoding='utf-8')
    examples, inventory, audit = load_examples(path)
    assert audit['multiword_rows'] == 1
    assert audit['invalid_nucleus_rows'] == 1
    assert audit['accepted_examples'] == 3
    by_phones = {phones: (labels, key) for phones, labels, key in examples}
    assert by_phones[('ɑ̃', 'p', 'l', 'w', 'a')][0] == (0, 1, 0, 0)
    assert ('v', 'ɛ', 'ʁ') in by_phones
    assert 'ɑ̃' in inventory['nuclei'] and 'ɥ' not in inventory['nuclei']
    assert audit['groups'] == 3


@pytest.mark.parametrize('method,expected', [
    ('rules', 'ɛs.te'), ('maximal_onset', 'ɛ.ste'), ('pallier', 'ɛs.te')])
def test_french_methods_on_s_plus_consonant(method, expected):
    phones = ['ɛ', 's', 't', 'e']
    groups = resyllabify_phones(phones, language='fr', method=method)
    assert '.'.join(''.join(g) for g in groups) == expected


@pytest.mark.parametrize('method,expected', [
    ('rules', 'ɛks.pʁɛ'), ('maximal_onset', 'ɛk.spʁɛ'), ('pallier', 'ɛk.spʁɛ')])
def test_french_methods_on_three_consonants(method, expected):
    phones = ['ɛ', 'k', 's', 'p', 'ʁ', 'ɛ']
    groups = resyllabify_phones(phones, language='fr', method=method)
    assert '.'.join(''.join(g) for g in groups) == expected


def test_french_default_method_is_rules():
    phones = ['ɑ̃', 'p', 'l', 'w', 'a']
    assert resyllabify_phones(phones, language='fr') == resyllabify_phones(
        phones, language='fr', method='rules')


WIKTIONARY_ROWS = [
    ('word', 'lemma', 'pos', 'ipa'),
    ('emploi', 'emploi', 'noun', '\\ɑ̃.plwa\\'),
    ('emplois', 'emploi', 'noun', '\\ɑ̃.plwa\\'),
    ('exprès', 'exprès', 'adj', '\\ɛk.spʁɛ\\'),
    ('budget', 'budget', 'noun', '\\byd.ʒɛ\\'),
    ('pas mal', 'pas mal', 'adv', '\\pɑ mal\\'),
    ('fenêtre', 'fenêtre', 'noun', '\\f(ə).nɛtʁ\\'),
    ('grand', 'grand', 'adj', '[ɡʁɑ̃]'),
    ('athlète', 'athlète', 'noun', '\\a.tlɛt\\'),
]


def test_wiktionary_loader(tmp_path):
    pytest.importorskip('phone_mapper.lexique')
    from syllabifier.training.wiktionary import clean, load_examples

    assert clean('\\f(ə).nɛtʁ\\') == (None, 'optional sound')
    assert clean('[ɡʁɑ̃]') == (None, 'not phonemic (\\...\\)')
    path = tmp_path / 'fr_wiktionary.tsv'
    path.write_text('\n'.join('\t'.join(r) for r in WIKTIONARY_ROWS) + '\n',
        encoding='utf-8')
    examples, _, audit = load_examples(path)
    by_phones = {phones: labels for phones, labels, _ in examples}
    assert by_phones[('ɛ', 'k', 's', 'p', 'ʁ', 'ɛ')] == (0, 1, 0, 0, 0)
    assert by_phones[('a', 't', 'l', 'ɛ', 't')] == (1, 0, 0, 0)
    assert audit['excluded'] == {'multiword entry': 1, 'optional sound': 1,
        'not phonemic (\\...\\)': 1}
    assert audit['accepted_examples'] == 4
    lemmas = load_examples(path, subset='lemmas')[2]
    assert lemmas['accepted_rows'] == 4
