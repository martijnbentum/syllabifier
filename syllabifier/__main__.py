'''Syllabify explicitly tokenized IPA from the command line.'''

import argparse

from . import LANGUAGES, METHODS, syllabify


def main():
    '''Read phone tokens as separate arguments; never split their labels.'''
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', required=True, choices=LANGUAGES)
    parser.add_argument('--method', choices=list(METHODS),
        help='default: the language\'s best method (default_method)')
    parser.add_argument('phones', nargs='+', help='one argument per IPA phone')
    args = parser.parse_args()
    try:
        syllables = syllabify(args.phones, args.language, args.method)
    except (ValueError, TypeError) as error:
        parser.error(str(error))
    print(' . '.join(s.label for s in syllables))


if __name__ == '__main__':
    main()
