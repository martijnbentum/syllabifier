'''Write syllabifier/data/it.json: explicit Italian onset rule.

Run with the training environment (needs the PhonItalia data):

    .venv/bin/python scripts/build_italian_profile.py

The rule (longest onset from a closed set, which in effect is the shortest
legal onset with obstruent + liquid as a unit), as for French:

- onsets (used to split): one consonant; obstruent + liquid
  (p b t d k ɡ f v + l r), t l and d l included (a.tle.ta); either of
  those + glide (j w). s + consonant is not an onset, so it splits inside a
  word (pas.ta); geminates split (pat.to).
- max_coda 1 (Dell's one-consonant coda): when the rule would leave two
  coda consonants, the longest legal onset is used instead
  (in.stra.da.re, au.ste.ra, ak.kwjɛ.ta, ɛk.stra).
  See docs/italian_rule_references.md.
- legal_onsets (legal, never used to split): further word-initial onsets
  of PhonItalia in at least MIN_TYPES pronunciations (sp, st, str, ...).
- codas: codas this rule produces on PhonItalia (MIN_TYPES or more), plus
  every single consonant; advisory.

Nuclei (including falling diphthongs) and aliases are kept from the
current it.json; affricates use tie bars (phone_mapper notation), with the
untied spellings as aliases.
'''
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from syllabifier.languages import LanguageProfile  # noqa: E402
from syllabifier.learned import RuleSyllabifier  # noqa: E402
from syllabifier.training.phonitalia import load_examples  # noqa: E402

PROFILE = ROOT / 'syllabifier' / 'data' / 'it.json'
OBSTRUENTS = ('p', 'b', 't', 'd', 'k', 'ɡ', 'f', 'v')
LIQUIDS = ('l', 'r')
GLIDES = ('j', 'w')
NOT_ONSETS = set()
MAX_CODA = 1
TIED = {'tʃ': 't͡ʃ', 'dʒ': 'd͡ʒ', 'ts': 't͡s', 'dz': 'd͡z'}
# [z] is a largely predictable variant of /s/; PhonItalia writes s for
# both, MAUS (Common Voice) writes z. Convention.
ALIASES = {'z': 's'}
MIN_TYPES = 3


def rule_onsets(consonants):
    '''Return the onsets the Italian rule may split with.'''
    singles = [(c,) for c in sorted(consonants)]
    pairs = [(o, l) for o in OBSTRUENTS for l in LIQUIDS
        if (o, l) not in NOT_ONSETS]
    glided = [(c, g) for (c,) in singles if c not in GLIDES for g in GLIDES]
    glided += [pair + (g,) for pair in pairs for g in GLIDES]
    return set(singles + pairs + glided)


def inventory(data, examples):
    '''Tied affricates; add PhonItalia consonants missing from the profile.'''
    consonants = {TIED.get(c, c) for c in data['consonants']}
    consonants |= {p for phones, _, _ in examples for p in phones
        if p not in data['nuclei']}
    consonants -= set(ALIASES)
    aliases = {k: v for k, v in data.get('aliases', {}).items()
        if v not in TIED and k not in TIED.values()}
    aliases.update(TIED)
    aliases.update(ALIASES)
    return sorted(consonants), aliases


def _onset_coda(group, profile):
    nucleus = profile.nucleus_indices(group)[0]
    return tuple(group[:nucleus]), tuple(group[nucleus + 1:])


def corpus_tables(examples, profile):
    '''Word-initial onsets (PhonItalia) and codas under the rule.'''
    model = RuleSyllabifier('it', profile)
    initial, codas = Counter(), Counter()
    for phones, _, _ in examples:
        phones = list(phones)
        starts = model.boundary_indices(phones)
        groups = [phones[a:b] for a, b in
            zip([0] + starts, starts + [len(phones)])]
        initial[_onset_coda(groups[0], profile)[0]] += 1
        for group in groups:
            codas[_onset_coda(group, profile)[1]] += 1
    return initial, codas


def build():
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    examples, _, audit = load_examples()
    data['consonants'], data['aliases'] = inventory(data, examples)
    onsets = rule_onsets(data['consonants'])
    data.update(onsets=sorted(map(list, onsets)), legal_onsets=[], codas=[],
        max_coda=MAX_CODA, ambisyllabic={'long_consonants': True})
    initial, _ = corpus_tables(examples, LanguageProfile(data))
    legal = {o for o, n in initial.items()
        if o and n >= MIN_TYPES and o not in onsets}
    data['legal_onsets'] = sorted(map(list, legal))
    _, codas = corpus_tables(examples, LanguageProfile(data))
    coda_set = {c for c, n in codas.items() if c and n >= MIN_TYPES}
    coda_set |= {(c,) for c in data['consonants']}
    data['legal_onsets'] = sorted(map(list, legal))
    data['codas'] = sorted(map(list, coda_set))
    data['metadata'] = metadata(data.get('metadata', {}), audit)
    return data


def metadata(old, audit):
    return {'status': 'experimental', 'method': 'rules',
        'rule': 'explicit Italian onset rule (scripts/build_italian_profile'
            '.py): single consonant; obstruent + liquid (tl dl included); '
            'either + glide; at most one coda consonant (max_coda 1). sC '
            'splits after a vowel (pas.ta), starts the syllable after a '
            'consonant (in.stra.da.re); geminates split.',
        'held_out_validation': False,
        'agreement': 'PhonItalia 1.10: 99.3% word accuracy (see '
            'docs/italian_rule_references.md)',
        'legal_onsets': f'word-initial PhonItalia onsets in >= {MIN_TYPES} '
            'pronunciations; legality only, never used to split',
        'coda_policy': f'advisory; rule codas on PhonItalia in >= '
            f'{MIN_TYPES} pronunciations plus all single consonants',
        'source': 'PhonItalia 1.10 (Goslin, Galluzzi & Romani 2014) via '
            'phonItaliaR, CC BY 4.0',
        'source_sha256': audit['source_sha256'],
        'geminates': 'two phones (t t) split normally; a long phone (tː) '
            'is decided as t and marked ambisyllabic (shared by both '
            'syllables; experimental, needs review in practice)',
        'coverage': [line for line in old.get('coverage', [])
            if 'sC' not in line and 'single tokens' not in line
            and 'Both s and z' not in line and 'z is an alias' not in line
            and 'Affricates are' not in line and 's + consonant' not in line
            and 'Doubled consonant' not in line] + [
            'Geminates: doubled tokens (t t) are split between them; a long '
            'consonant (tː, as in Common Voice) is decided as t and marked '
            'ambisyllabic (experimental, needs review).',
            'z is an alias of s (a largely predictable variant of /s/; '
            'PhonItalia writes s, MAUS z); caller phones are unchanged.',
            'Affricates are single tokens with tie bars (t͡ʃ); untied '
            'spellings are aliases. Explicit falling diphthong tokens carry a '
            'non-syllabic diacritic.',
            's + consonant splits inside a word (pas.ta), following the '
            'phonological literature and PhonItalia; speakers are divided.'],
        'sources': ['https://doi.org/10.3758/s13428-013-0400-8',
            'https://github.com/stefanocoretta/phonItaliaR']}


def main():
    data = build()
    PROFILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')
    print(f'wrote {PROFILE}: {len(data["onsets"])} onsets, '
        f'{len(data["legal_onsets"])} legal onsets, '
        f'{len(data["codas"])} codas')


if __name__ == '__main__':
    main()
