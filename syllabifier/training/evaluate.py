'''Evaluate phone-boundary predictions without hiding inference failures.'''


def gold_boundaries(labels):
    '''Return syllable start indices, excluding the start of the word.'''
    return [index + 1 for index, label in enumerate(labels) if label]


def evaluate(predict, examples):
    '''Score exact words, boundary precision/recall/F1, and failures.
    predict                 callable returning boundary start indices
    examples                (phones, boundary labels, grouping key) triples

    Failed predictions always count as incorrect words, even monosyllables.
    Boundary F1 is micro-averaged and failures contribute false negatives.
    '''
    if not examples:
        raise ValueError('cannot evaluate an empty example set')
    correct, failed, tp, fp, fn = 0, 0, 0, 0, 0
    for phones, labels, _ in examples:
        gold = gold_boundaries(labels)
        try:
            predicted = predict(phones)
        except ValueError:
            failed += 1
            fn += len(gold)
            continue
        correct += predicted == gold
        gold_set, predicted_set = set(gold), set(predicted)
        tp += len(gold_set & predicted_set)
        fp += len(predicted_set - gold_set)
        fn += len(gold_set - predicted_set)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    return {'word_accuracy': correct / len(examples),
        'precision': precision, 'recall': recall, 'f1': f1,
        'n': len(examples), 'failed': failed}
