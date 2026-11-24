'''Train onset/coda frequencies and the corresponding rule baseline.'''

from collections import Counter

from .dataset import syllable_groups


def count_onsets_codas(examples, profile):
    '''Count clusters around the single nucleus of every training syllable.
    examples                (phones, boundary labels, grouping key) triples
    profile                 language profile with nucleus definitions
    '''
    onsets, codas = Counter(), Counter()
    for phones, labels, _ in examples:
        for group in syllable_groups(phones, labels):
            nuclei = profile.nucleus_indices(group)
            if len(nuclei) != 1:
                raise ValueError('training syllable must have one nucleus')
            nucleus = nuclei[0]
            onsets[' '.join(group[:nucleus])] += 1
            codas[' '.join(group[nucleus + 1:])] += 1
    return {'onsets': dict(sorted(onsets.items())),
        'codas': dict(sorted(codas.items()))}
