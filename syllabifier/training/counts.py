'''Count onsets and codas of training syllables for the counts model.'''

from collections import Counter

from .dataset import syllable_groups


def count_onsets_codas(examples, profile):
    '''Count clusters around the single nucleus of every training syllable.
    examples                (phones, boundary labels, grouping key) triples
    profile                 language profile with nucleus definitions
    '''
    onsets, codas, onsetless = Counter(), Counter(), 0
    for phones, labels, _ in examples:
        previous_coda = ''
        for group in syllable_groups(phones, labels):
            nuclei = profile.nucleus_indices(group)
            if len(nuclei) != 1:
                raise ValueError('training syllable must have one nucleus')
            nucleus = nuclei[0]
            onset = ' '.join(group[:nucleus])
            onsetless += bool(previous_coda) and not onset
            onsets[onset] += 1
            previous_coda = ' '.join(group[nucleus + 1:])
            codas[previous_coda] += 1
    return {'onsets': dict(sorted(onsets.items())),
        'codas': dict(sorted(codas.items())),
        'onsetless_after_coda': onsetless}
