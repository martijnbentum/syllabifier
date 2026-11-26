'''Pallier's French syllabification rules, as used for Lexique's syll field.

Port of syllabation.awk (Christophe Pallier, 1993; last update 2004-05-13;
openlexicon scripts/french-syllabation, CC BY-SA 4.0) to IPA phone lists.
The script inserts a boundary in every vowel-to-vowel span, choosing the
rule by the consonants in the span:

    0 consonants                    V.V
    1 consonant                     V.CV
    glide glide                     VY.YV
    consonant glide                 V.CYV   (consonant: not liquid/glide)
    liquid glide                    V.LYV
    t/d + ʁ                         V.tʁV
    t/d + ʁ + glide                 V.tʁYV
    C1 + liquid                     V.C1LV  (C1: p k b ɡ f s ʃ v z ʒ)
    any other 2 to 6 consonants     VC.C...V (after the first consonant)

Spans of more than six consonants have no rule in the script; this port
splits them after the first consonant as well. The script's final-schwa
deletion is not ported: phones are taken as given.
'''

from .learned import _Syllabifier

GLIDES = frozenset({'j', 'w', 'ɥ'})
LIQUIDS = frozenset({'l', 'ʁ'})
C1 = frozenset({'p', 'k', 'b', 'ɡ', 'f', 's', 'ʃ', 'v', 'z', 'ʒ'})
DENTAL_R = frozenset({('t', 'ʁ'), ('d', 'ʁ')})


def _onset_length(cluster):
    '''Return how many consonants of a vowel-to-vowel span start the onset.
    cluster                 canonical consonant labels between two nuclei
    '''
    n = len(cluster)
    if n <= 1:
        return n
    if n == 2:
        first, second = cluster
        if first in GLIDES and second in GLIDES:
            return 1
        if second in GLIDES:
            return 2
        if tuple(cluster) in DENTAL_R:
            return 2
        if first in C1 and second in LIQUIDS:
            return 2
        return 1
    if n == 3 and tuple(cluster[:2]) in DENTAL_R and cluster[2] in GLIDES:
        return 3
    return n - 1


class PallierSyllabifier(_Syllabifier):
    '''French rule syllabifier reproducing Lexique's syll convention.
    language                must be fr
    profile                 LanguageProfile; omit to load the packaged one
    '''

    def __init__(self, language='fr', profile=None):
        from .languages import ConfigurationError

        if language != 'fr':
            raise ConfigurationError('pallier is a French method (fr only)')
        self._configure(language, profile)

    def _boundary(self, labels, left, right):
        return right - _onset_length(labels[left + 1:right])
