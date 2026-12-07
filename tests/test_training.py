import pytest

from syllabifier import get_language_profile
from syllabifier.training.dataset import (
    overlap_audit,
    split_examples,
    syllabic_copies,
    syllable_groups,
)
from syllabifier.training.evaluate import evaluate


def test_failed_monosyllable_prediction_is_not_scored_as_correct():
    def fail(phones):
        raise ValueError('unsupported phone')

    scores = evaluate(fail, [(['a'], [], 'lemma')])
    assert scores['word_accuracy'] == 0
    assert scores['failed'] == 1


def test_evaluation_measures_words_and_boundaries_separately():
    examples = [(['a', 't', 'a'], [0, 1], 'l1'),
        (['a', 'p', 'a'], [1, 0], 'l2')]
    scores = evaluate(lambda phones: [2], examples)
    assert scores['word_accuracy'] == 0.5
    assert scores['precision'] == 0.5
    assert scores['recall'] == 0.5
    assert scores['f1'] == 0.5
    assert scores['failed'] == 0


def test_split_keeps_all_members_of_a_lemma_together():
    examples = [(['a'], [], f'l{i}') for i in range(50)]
    examples += [(['a', 't'], [0], f'l{i}') for i in range(50)]
    parts = split_examples(examples)
    keys = [{example[2] for example in part} for part in parts]
    assert all(parts)
    assert not (keys[0] & keys[1] or keys[1] & keys[2] or keys[0] & keys[2])
    assert sum(map(len, parts)) == len(examples)
    assert parts == split_examples(examples)


def test_overlap_audit_distinguishes_homophones_and_conflicting_labels():
    parts = ([(('a', 't', 'a'), (0, 1), 'l1')], [], [
        (('a', 't', 'a'), (1, 0), 'l2')])
    audit = overlap_audit(parts)
    assert audit['cross_split_overlap']['train_test'] == {
        'phone_sequences': 1, 'identically_labeled': 0}
    assert audit['phone_sequences_with_conflicting_labels'] == 1


def test_source_boundaries_reconstruct_atomic_phones():
    phones = ['tʃ', 'a', 't', 't', 'o']
    groups = syllable_groups(phones, [0, 0, 1, 0])
    assert groups == [['tʃ', 'a', 't'], ['t', 'o']]
    assert [phone for group in groups for phone in group] == phones


@pytest.mark.parametrize('labels', [[0], [0, 2]])
def test_invalid_boundary_records_are_rejected(labels):
    with pytest.raises(ValueError):
        syllable_groups(['a', 't', 'a'], labels)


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
