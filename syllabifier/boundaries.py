'''Typed syllable boundaries, including ambisyllabic (shared) consonants.

Status: experimental, needs review in practice.

Any method places ordinary boundaries; a profile's 'ambisyllabic' block
then marks consonants that belong to both syllables:

- long_consonants: a length-marked consonant (Italian tː) is shared;
  methods decide on its short counterpart (t).
- after_vowels: a single consonant between vowels after one of these
  (short) vowels is shared, as proposed for Dutch (bakker, zonnig); so
  is the first consonant of a 'minimal_rhyme' shared onset (ma.tras).

A shared consonant ends the first syllable and starts the next. In plain
boundary indices and syllable groups it belongs to one of them, set by the
profile's 'placement': 'first' (default; Italian patː.o, as MAUS),
'second', or 'keep' (leave the method's boundary where it is and only
mark it; Dutch, so rules output equals dutch_syllabifier: bɑ.kər,
lɪŋ.ə). The Boundary (kind 'ambisyllabic') and Syllable.shared record
that it belongs to both. Caller phones are never rewritten or duplicated.
'''

from .colors import B, R, RE

NORMAL = 'normal'
AMBISYLLABIC = 'ambisyllabic'


class Boundary:
    '''A syllable start, optionally with a consonant shared across it.
    index                   start of the next syllable (phone index)
    kind                    'normal' or 'ambisyllabic'
    shared_index            index of the shared phone, or None
    '''

    def __init__(self, index, kind=NORMAL, shared_index=None):
        self.index = index
        self.kind = kind
        self.shared_index = shared_index

    @property
    def ambisyllabic(self):
        return self.kind == AMBISYLLABIC

    def __repr__(self):
        m = f'{R}Boundary{RE} {B}index {RE}{self.index}'
        if self.ambisyllabic:
            m += f' | {B}shared_index {RE}{self.shared_index}'
        return m

    def __eq__(self, other):
        if not isinstance(other, Boundary):
            return NotImplemented
        return (self.index, self.kind, self.shared_index) == (
            other.index, other.kind, other.shared_index)

    __hash__ = None


def typed_boundaries(labels, starts, profile):
    '''Return Boundary objects for syllable starts decided by a method.
    labels                  caller labels (length marks kept)
    starts                  syllable start indices from a method
    profile                 LanguageProfile

    A shared consonant next to a boundary is placed in the first or the
    second syllable according to the profile's 'placement'; it is marked
    either way.
    '''
    placement = profile.ambisyllabic.get('placement', 'first')
    boundaries = []
    for start in starts:
        if _is_shared(labels, start, profile):
            shared = start
        elif _is_shared(labels, start - 1, profile):
            shared = start - 1
        else:
            boundaries.append(Boundary(start))
            continue
        index = {'first': shared + 1, 'second': shared,
            'keep': start}[placement]
        boundaries.append(Boundary(index, AMBISYLLABIC, shared))
    return boundaries


def _is_shared(labels, position, profile):
    '''Return whether the consonant at position belongs to both syllables.
    labels                  caller labels (length marks kept)
    position                phone index next to a boundary
    profile                 LanguageProfile with an 'ambisyllabic' block
    '''
    if not 0 < position < len(labels) - 1:
        return False
    label = labels[position]
    if profile.is_nucleus(label):
        return False
    if profile.ambisyllabic.get('long_consonants') and (
            profile.is_long_consonant(label)):
        return True
    vowels = profile.ambisyllabic.get('after_vowels')
    if not vowels:
        return False
    before = profile.canonical_label(labels[position - 1])
    after = profile.canonical_label(labels[position + 1])
    if before not in vowels:
        return False
    return profile.is_nucleus(after) or (
        before in profile.minimal_rhyme_vowels
        and (profile.canonical_label(label), after) in profile.shared_onsets)
