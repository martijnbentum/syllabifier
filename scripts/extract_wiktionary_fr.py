'''Extract French word pronunciations from the French Wiktionary dump.

Run with:

    .venv/bin/python scripts/extract_wiktionary_fr.py \
        data/wiktionary/fr-raw-wiktextract-data.jsonl.gz \
        data/wiktionary/fr_wiktionary.tsv

Input: the kaikki.org wiktextract dump of fr.wiktionary (all languages).
Output: one row per (word, lemma, pos, ipa) for French entries, where lemma
is the word an inflected form points to (senses form_of), else the word
itself, and ipa is the raw sounds[].ipa string. Cleaning happens in
syllabifier/training/wiktionary.py so that it stays auditable.
'''
import gzip
import json
import sys


def lemma_of(entry):
    '''Return the first form_of target, or the entry's own word.'''
    for sense in entry.get('senses', []):
        for form in sense.get('form_of', []):
            if form.get('word'):
                return form['word']
    return entry['word']


def main():
    source, target = sys.argv[1], sys.argv[2]
    rows = set()
    with gzip.open(source, 'rt', encoding='utf-8') as handle:
        for line in handle:
            entry = json.loads(line)
            if entry.get('lang_code') != 'fr':
                continue
            lemma = lemma_of(entry)
            for sound in entry.get('sounds', []):
                ipa = sound.get('ipa')
                if ipa and '\t' not in ipa and '\n' not in ipa:
                    rows.add((entry['word'], lemma, entry.get('pos', ''),
                        ipa))
    with open(target, 'w', encoding='utf-8') as out:
        out.write('word\tlemma\tpos\tipa\n')
        for row in sorted(rows):
            out.write('\t'.join(row) + '\n')
    print(f'wrote {target}: {len(rows)} rows')


if __name__ == '__main__':
    main()
