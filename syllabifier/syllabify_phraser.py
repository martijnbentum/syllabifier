'''Analyse duck-typed phraser segments without importing phraser.'''

from .languages import ConfigurationError
from .syllabifier import Result, _context, check_syllabification


def _analyse(read_syllables, language, method):
    _, _, name = _context(language, method)
    try:
        return check_syllabification(read_syllables(), language, method)
    except ConfigurationError:
        raise
    except (ValueError, TypeError, AttributeError) as error:
        return Result(error=f'could not analyse: {error}', method=name)


def analyse_syllable(syllable, language, method='maximal_onset'):
    '''Analyse a syllable and preserve uncheckable input as a Result.
    syllable                object with .phones
    language                explicit language code
    method                  boundary method name or model instance
    '''
    return _analyse(lambda: [syllable], language, method)


def analyse_word(word, language, method='maximal_onset'):
    '''Analyse stored word boundaries.
    word                    object with .syllables
    language                explicit language code
    method                  boundary method name or model instance
    '''
    return _analyse(lambda: word.syllables, language, method)


def analyse_phrase(phrase, language, cross_word_boundaries=True,
        method='maximal_onset'):
    '''Analyse a connected sequence or each word independently.
    phrase                  object with .syllables and optionally .words
    language                explicit language code
    cross_word_boundaries   allow boundaries to move between words
    method                  boundary method name or model instance
    '''
    _, _, name = _context(language, method)
    if cross_word_boundaries:
        return _analyse(lambda: phrase.syllables, language, method)
    try:
        words = list(phrase.words)
        if not words:
            raise ValueError('no words to check')
        parts = [check_syllabification(w.syllables, language, method)
            for w in words]
    except ConfigurationError:
        raise
    except (ValueError, TypeError, AttributeError) as error:
        return Result(error=f'could not analyse: {error}', method=name)
    suggested = None if any(p.suggested is None for p in parts) else [
        s for part in parts for s in part.suggested]
    return Result(current=[s for part in parts for s in part.current],
        suggested=suggested, input=[s for part in parts for s in part.input],
        method=name)


def is_valid_syllable(syllable, language, method='maximal_onset'):
    '''Return whether a stored syllable passes analysis.
    syllable                object with .phones
    language                explicit language code
    method                  boundary method name or model instance
    '''
    return analyse_syllable(syllable, language, method).ok


def is_valid_word(word, language, method='maximal_onset'):
    '''Return whether stored word boundaries pass analysis.
    word                    object with .syllables
    language                explicit language code
    method                  boundary method name or model instance
    '''
    return analyse_word(word, language, method).ok


def is_valid_phrase(phrase, language, cross_word_boundaries=True,
        method='maximal_onset'):
    '''Return whether phrase analysis passes under the selected policy.
    phrase                  object with .syllables and optionally .words
    language                explicit language code
    cross_word_boundaries   allow boundaries to move between words
    method                  boundary method name or model instance
    '''
    return analyse_phrase(phrase, language, cross_word_boundaries, method).ok
