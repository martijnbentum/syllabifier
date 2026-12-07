'''Read IPA labels from caller phones without language-specific mutation.'''


def phone_labels(phones):
    '''Read labels without ever splitting an IPA string into characters.
    phones                  sequence of IPA strings or phone objects
    '''
    return [phone_label(phone) for phone in phone_list(phones)]


def phone_label(phone):
    '''Read a label from a string or caller-owned phone object.
    phone                   IPA string or object with a .label attribute
    '''
    label = phone if isinstance(phone, str) else getattr(phone, 'label', None)
    if not isinstance(label, str) or not label:
        raise TypeError('each phone must be a non-empty IPA label or object')
    return label


def phone_list(phones):
    '''Return phones as a list; a string is refused, never split.
    phones                  sequence or iterator of phones
    '''
    if isinstance(phones, (str, bytes)):
        raise TypeError('phones must be a sequence of phones, not a string')
    return list(phones)
