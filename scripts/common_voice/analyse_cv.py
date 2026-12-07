'''Compare Common Voice MAUS onsets with the syllabifier onset tables.

Usage: python analyse_cv.py <folder with <iso>.json> <output folder>
Writes report.md and summary.json. Run with the syllabifier .venv.
'''
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from phone_mapper.maus import maus_sampa_to_ipa

from syllabifier import (ClassifierSyllabifier, CountSyllabifier,
    MaximalOnsetSyllabifier, get_language_profile)

ISO = {'en': 'eng', 'de': 'deu', 'fr': 'fra', 'it': 'ita', 'es': 'spa'}
VOWEL_CHARS = set('aeiouyæɑɒɐəɛɜɪɔøœʊʌʏɨʉɘɵɤɯɚɝ')
LANGUAGE_MAP = {'de': {'ʁ': 'r', 'ʀ': 'r', 'ç': 'x'}}
AFFRICATES = ('tʃ', 'ts', 'dʒ', 'dz')
THRESHOLDS = (1, 2, 3, 5, 10)


class Mapper:
    '''Map MAUS SAMPA symbols to profile-compatible IPA labels.'''

    def __init__(self, language):
        self.language = language
        self.table = maus_sampa_to_ipa[ISO[language]]
        self.stats = Counter()

    def symbol(self, sym, realized):
        if realized and sym.endswith('_cl'):
            return []
        if realized and sym.endswith('_rl'):
            sym = sym[:-3]
        ipa = self.table.get(sym)
        if ipa is None:
            self.stats[f'unmapped {sym}'] += 1
            return None
        if ipa.startswith('('):
            return []
        ipa = unicodedata.normalize('NFC', ipa.replace('͡', ''))
        if ipa == 'ʔ':
            self.stats['glottal stop dropped'] += 1
            return []
        ipa = LANGUAGE_MAP.get(self.language, {}).get(ipa, ipa)
        if self.language == 'it':
            return self._italian(ipa)
        return [ipa]

    def _italian(self, ipa):
        if ipa.endswith('ː') and ipa[0] not in VOWEL_CHARS:
            base = ipa[:-1]
            self.stats['italian geminate split'] += 1
            if base in AFFRICATES:
                return [base[0], base]
            return [base, base]
        if len(ipa) == 2 and ipa[0] in 'wj' and ipa[1] in VOWEL_CHARS:
            return [ipa[0], ipa[1]]
        return [ipa]

    def phones(self, symbols, realized=False):
        out = []
        for sym in symbols:
            mapped = self.symbol(sym, realized)
            if mapped is None:
                return None
            out += mapped
        return out


def is_vowel(label, profile):
    canonical = profile.canonical_label(label)
    if canonical in profile.nuclei:
        return True
    if canonical in profile.consonants:
        return False
    return canonical[0] in VOWEL_CHARS


def onset(phones, profile):
    '''Consonants before the first vowel; Italian doubles are collapsed.

    MAUS writes intrinsically long Italian consonants (ʃ ʎ ɲ ts dz) as
    geminates even word-initially, where no geminate contrast exists.
    '''
    out = []
    for phone in phones:
        if is_vowel(phone, profile):
            labels = profile.canonical_labels(out)
            if profile.language == 'it':
                labels = [p for i, p in enumerate(labels)
                    if i == 0 or p != labels[i - 1]]
            return tuple(labels)
        out.append(phone)
    return None


def status(cluster, profile):
    if cluster in profile.onsets:
        return 'split'
    if cluster in profile.legal_onsets:
        return 'legal only'
    return 'absent'


class OnsetTally:
    '''Token and word-type counts per onset, with example words.'''

    def __init__(self):
        self.tokens = Counter()
        self.types = Counter()
        self.examples = defaultdict(Counter)

    def add(self, cluster, word, count):
        self.tokens[cluster] += count
        self.types[cluster] += 1
        self.examples[cluster][word] += count

    def rows(self, profile):
        rows = []
        for cluster in self.tokens:
            examples = [w for w, _ in self.examples[cluster].most_common(3)]
            rows.append({'onset': ' '.join(cluster),
                'status': status(cluster, profile),
                'unknown_phones': sorted(set(cluster) - profile.consonants),
                'tokens': self.tokens[cluster],
                'types': self.types[cluster], 'examples': examples})
        return sorted(rows, key=lambda r: -r['types'])


def parse_kas(text, mapper):
    syllables = []
    for part in text.split(' . '):
        phones = mapper.phones(part.split())
        if phones is None:
            return None
        if phones:
            syllables.append(phones)
    return syllables


def models(language):
    out = {'maximal_onset': MaximalOnsetSyllabifier(language)}
    if language in ('en', 'de'):
        out['counts'] = CountSyllabifier(language)
        out['classifier'] = ClassifierSyllabifier(language)
    return out


def agreement(words, profile, language):
    '''Compare MAUS KAS syllabification with the syllabifier methods.'''
    stats = Counter()
    methods = models(language)
    correct = Counter()
    for syllables in words:
        flat = [p for s in syllables for p in s]
        if any(profile.canonical_label(p) not in profile.known for p in flat):
            stats['unknown phone'] += 1
            continue
        nuclei = len(profile.nucleus_indices(profile.canonical_labels(flat)))
        if nuclei != len(syllables):
            stats['nucleus count differs'] += 1
            continue
        if nuclei < 2:
            continue
        stats['compared'] += 1
        gold, position = [], 0
        for syllable in syllables[:-1]:
            position += len(syllable)
            gold.append(position)
        for name, model in methods.items():
            correct[name] += model.boundary_indices(flat) == gold
    compared = stats['compared']
    return {'word_types': dict(stats), 'agreement': {name: count / compared
        for name, count in correct.items()} if compared else {}}


def analyse(language, data):
    profile = get_language_profile(language)
    mapper = Mapper(language)
    initial, medial, realized = OnsetTally(), OnsetTally(), OnsetTally()
    words, kas_tokens, skipped = [], 0, 0
    for key, count in data['kas'].items():
        word, text = key.split('\t')
        syllables = parse_kas(text, mapper)
        if not syllables:
            skipped += 1
            continue
        kas_tokens += count
        words.append(syllables)
        first = onset([p for s in syllables for p in s], profile)
        if first:
            initial.add(first, word, count)
        for syllable in syllables[1:]:
            cluster = onset(syllable, profile)
            if cluster:
                medial.add(cluster, word, count)
    for key, count in data['mau'].items():
        word, text = key.split('\t')
        phones = mapper.phones(text.split(), realized=True)
        cluster = onset(phones, profile) if phones else None
        if cluster:
            realized.add(cluster, word, count)
    unknown = Counter()
    for tally in (initial, medial):
        for cluster, count in tally.tokens.items():
            for phone in cluster:
                if phone not in profile.consonants:
                    unknown[phone] += count
    return {'language': language, 'clips': data['clips'],
        'extraction_errors': data['errors'],
        'kas_word_types': len(data['kas']), 'kas_tokens': kas_tokens,
        'kas_types_skipped_unmapped': skipped,
        'mapping': dict(mapper.stats.most_common()),
        'unknown_onset_phones': dict(unknown.most_common()),
        'initial': initial.rows(profile), 'medial': medial.rows(profile),
        'realized_initial': realized.rows(profile),
        'profile_onsets_unseen': sorted(' '.join(c) for c in profile.onsets
            if c and c not in initial.tokens and c not in medial.tokens),
        'maus_agreement': agreement(words, profile, language)}


def threshold_counts(rows):
    absent = [r for r in rows if r['status'] == 'absent']
    return {f'types>={n}': sum(r['types'] >= n for r in absent)
        for n in THRESHOLDS}


def status_counts(rows):
    return dict(Counter(r['status'] for r in rows))


def table(rows, limit):
    lines = ['| onset | word types | tokens | examples | not in inventory |',
        '| --- | ---: | ---: | --- | --- |']
    for r in rows[:limit]:
        lines.append(f"| `{r['onset']}` | {r['types']:,} | {r['tokens']:,} | "
            f"{', '.join(r['examples'])} | "
            f"{' '.join(r['unknown_phones']) or ''} |")
    return '\n'.join(lines)


def section(result):
    language = result['language']
    out = [f'## {language}', '',
        f"{result['clips']:,} clips; {result['kas_word_types']:,} "
        f"word/pronunciation types; {result['kas_tokens']:,} word tokens "
        f"used; {result['kas_types_skipped_unmapped']:,} types skipped for "
        'unmapped symbols.', '',
        f"Mapping notes: {result['mapping'] or 'none'}", '',
        'Onset phones not in the profile inventory (tokens): '
        f"{result['unknown_onset_phones'] or 'none'}", '']
    for name, title in (('initial', 'Word-initial canonical onsets (KAS)'),
            ('medial', 'Word-internal onsets in MAUS syllabification (KAS)'),
            ('realized_initial', 'Word-initial realized onsets (MAU)')):
        rows = result[name]
        absent = [r for r in rows if r['status'] == 'absent']
        out += [f'### {title}', '',
            f'Distinct onsets by profile status: {status_counts(rows)}. '
            f'Absent onsets by word-type threshold: '
            f'{threshold_counts(rows)}.', '']
        if absent:
            limit = 25 if name == 'initial' else 12
            out += [f'Absent from the profile, most word types first '
                f'(top {limit}):', '', table(absent, limit), '']
    unseen = result['profile_onsets_unseen']
    out += ['### Profile onsets never seen in Common Voice', '',
        f"{len(unseen)}: " + (', '.join(f'`{o}`' for o in unseen) or 'none'),
        '']
    agreement = result['maus_agreement']
    scores = ', '.join(f'{k} {v:.3f}' for k, v in
        agreement['agreement'].items())
    out += ['### Agreement with MAUS syllabification (word types)', '',
        f"{agreement['word_types']}; agreement: {scores or 'n/a'}", '']
    return '\n'.join(out)


def main():
    source, output = Path(sys.argv[1]), Path(sys.argv[2])
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for language, iso in ISO.items():
        path = source / f'{iso}.json'
        if not path.exists():
            print(f'missing {path}')
            continue
        print(f'analysing {language}', flush=True)
        results[language] = analyse(language, json.loads(path.read_text()))
    (output / 'summary.json').write_text(json.dumps(results,
        ensure_ascii=False, indent=1))
    report = ['# Common Voice onset report', '',
        'Aggregate comparison of WebMAUS onsets in Common Voice TextGrids '
        'with the syllabifier onset tables. Nothing is merged into any '
        'profile.', ''] + [section(r) for r in results.values()]
    (output / 'report.md').write_text('\n'.join(report))
    print('wrote', output / 'report.md')


if __name__ == '__main__':
    main()
