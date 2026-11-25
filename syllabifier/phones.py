'''Phone containers and conversion without language-specific mutation.'''

from .utils import B, R, RE


class Phone:
    '''A phone label; language validation happens at analysis time.
    label                   one IPA phone, including multi-character phones
    '''

    def __init__(self, label):
        if not isinstance(label, str) or not label:
            raise ValueError('phone label must be a non-empty string')
        self._label = label

    @property
    def label(self):
        return self._label

    def __repr__(self):
        return f'{R}Phone{RE} {B}label {RE}{self.label}'

    def __eq__(self, other):
        if isinstance(other, str):
            return self.label == other
        if isinstance(other, Phone):
            return self.label == other.label
        return NotImplemented

    def __hash__(self):
        return hash(self.label)


def phone_to_label(phone):
    '''Read a label from a string or caller-owned phone object.
    phone                   IPA string or object with a .label attribute
    '''
    label = phone if isinstance(phone, str) else getattr(phone, 'label', None)
    if not isinstance(label, str) or not label:
        raise TypeError('each phone must be a non-empty IPA label or object')
    return label


def phones_to_label(phones):
    '''Read labels without ever splitting an IPA string into characters.
    phones                  sequence of IPA strings or phone objects
    '''
    if isinstance(phones, (str, bytes)):
        raise TypeError('phones must be a sequence of phones, not a string')
    return [phone_to_label(phone) for phone in phones]
