from .phones import phones_to_label


class Syllable:
    '''An ordered group of caller-owned phones.
    phones                  list of IPA strings or phone objects
    '''

    def __init__(self, phones):
        if isinstance(phones, (str, bytes)):
            raise TypeError('phones must be a sequence, not a string')
        self.phones = list(phones)
        phones_to_label(self.phones)
        self.legality = None

    @property
    def label(self):
        return ' '.join(phones_to_label(self.phones))

    def __repr__(self):
        return f'Syllable({phones_to_label(self.phones)!r})'

    def __eq__(self, other):
        if not hasattr(other, 'phones'):
            return NotImplemented
        return phones_to_label(self.phones) == phones_to_label(other.phones)

    __hash__ = None
