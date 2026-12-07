from .colors import B, R, RE
from .phones import phone_labels, phone_list


class Syllable:
    '''An ordered group of caller-owned phones.
    phones                  list of IPA strings or phone objects
    shared                  the phone this syllable shares with the previous
                            one (ambisyllabic; it belongs to both), or None
    '''

    def __init__(self, phones, shared=None):
        self.phones = phone_list(phones)
        self.legality = None
        self.shared = shared

    @property
    def label(self):
        return ' '.join(phone_labels(self.phones))

    def __repr__(self):
        return f'{R}Syllable{RE} {B}phones {RE}{self.label}'

    def __eq__(self, other):
        if not hasattr(other, 'phones'):
            return NotImplemented
        return phone_labels(self.phones) == phone_labels(other.phones)

    __hash__ = None


def syllables_from_boundaries(phones, boundaries):
    '''Group phones into syllables; shared phones are recorded.
    phones                  list of caller phones
    boundaries              Boundary objects (syllabifier.boundaries)
    '''
    starts = [b.index for b in boundaries]
    syllables = [Syllable(phones[a:b]) for a, b in
        zip([0] + starts, starts + [len(phones)])]
    for boundary, syllable in zip(boundaries, syllables[1:]):
        if boundary.ambisyllabic:
            syllable.shared = phones[boundary.shared_index]
    return syllables
