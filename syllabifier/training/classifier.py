'''Optional sparse logistic-regression training; inference stays pure Python.'''

from collections import Counter


def candidate_positions(phones, labels, profile):
    '''Yield canonical phones, candidate start index, and binary target.
    phones                  tokenized IPA phones
    labels                  boundary-after-phone labels
    profile                 language profile used at inference
    '''
    canonical = profile.canonical_labels(phones)
    nuclei = profile.nucleus_indices(canonical)
    for left, right in zip(nuclei, nuclei[1:]):
        for boundary in range(left + 1, right + 1):
            yield canonical, boundary, labels[boundary - 1]


def _feature_counts(examples, profile):
    '''Count features at decoder-compatible boundary candidates.'''
    from ..learned import boundary_features

    counts = Counter()
    for phones, labels, _ in examples:
        for canonical, boundary, _ in candidate_positions(
                phones, labels, profile):
            counts.update(boundary_features(canonical, boundary, profile))
    return counts


def _build_matrix(examples, vocabulary, profile):
    '''Build a binary sparse feature matrix and target vector.'''
    import numpy as np
    from scipy.sparse import csr_matrix

    from ..learned import boundary_features

    indices, indptr, targets = [], [0], []
    for phones, labels, _ in examples:
        for canonical, boundary, target in candidate_positions(
                phones, labels, profile):
            features = boundary_features(canonical, boundary, profile)
            row = {vocabulary[f] for f in features if f in vocabulary}
            indices.extend(sorted(row))
            indptr.append(len(indices))
            targets.append(target)
    values = np.ones(len(indices), dtype=np.float64)
    shape = (len(targets), len(vocabulary))
    matrix = csr_matrix((values, indices, indptr), shape=shape)
    return matrix, np.array(targets)


def train_classifier(examples, profile, min_count=3, c=1.0):
    '''Train a deterministic sparse L1 boundary classifier.
    examples                (phones, boundary labels, grouping key) triples
    profile                 language profile used at inference
    min_count               minimum feature occurrence count
    c                       inverse regularization strength
    '''
    from sklearn.linear_model import LogisticRegression

    counts = _feature_counts(examples, profile)
    features = sorted(f for f, count in counts.items() if count >= min_count)
    vocabulary = {feature: index for index, feature in enumerate(features)}
    matrix, targets = _build_matrix(examples, vocabulary, profile)
    if not len(features) or len(set(targets)) != 2:
        raise ValueError('classifier needs features and both target classes')
    print(f'training {matrix.shape[0]} candidates, {len(features)} features',
        flush=True)
    model = LogisticRegression(l1_ratio=1, solver='liblinear', C=c,
        random_state=0, max_iter=1000)
    model.fit(matrix, targets)
    weights = {feature: float(model.coef_[0][index])
        for feature, index in vocabulary.items()
        if model.coef_[0][index] != 0}
    return {'intercept': float(model.intercept_[0]), 'weights': weights}
