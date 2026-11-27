from .phones import phones_to_label
from .utils import B, R, RE


class Syllable:
    '''An ordered group of caller-owned phones.
    phones                  list of IPA strings or phone objects
    '''

    def __init__(self, phones, shared=None):
        if isinstance(phones, (str, bytes)):
            raise TypeError('phones must be a sequence, not a string')
        self.phones = list(phones)
        phones_to_label(self.phones)
        self.legality = None
        # The consonant this syllable shares with the previous one
        # (ambisyllabic; it belongs to both); see syllabifier.boundaries.
        self.shared = shared

    @property
    def label(self):
        return ' '.join(phones_to_label(self.phones))

    def __repr__(self):
        return f'{R}Syllable{RE} {B}phones {RE}{self.label}'

    def __eq__(self, other):
        if not hasattr(other, 'phones'):
            return NotImplemented
        return phones_to_label(self.phones) == phones_to_label(other.phones)

    __hash__ = None
