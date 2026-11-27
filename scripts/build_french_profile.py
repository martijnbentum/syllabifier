'''Write syllabifier/data/fr.json: explicit French onset rules.

Run with the training environment (needs phone_mapper and Lexique):

    .venv/bin/python scripts/build_french_profile.py [Lexique383.tsv]

The rule (maximal onset over a closed onset set):

- onsets (used to split): one consonant; obstruent + liquid, except
  t l, d l, v l (heterosyllabic medially: at.las); either of those + glide
  (ɑ̃.plwa emploi, ɛ̃.kʁwa.jabl incroyable). s + consonant is not an onset,
  so medial sC splits (ɛs.pʁi esprit) and longer clusters keep the longest
  legal onset (ɛks.plwa exploit).
- legal_onsets (legal, never used to split): further word-initial onsets
  of Lexique 3.83 occurring in at least MIN_TYPES pronunciations (st, ps,
  pn, ...).
- codas: codas this rule produces on Lexique 3.83 (MIN_TYPES or more
  pronunciations), plus every single consonant; advisory.

Inventory, aliases, and nuclei are kept from the current fr.json.
References and the points where the rule departs from them:
docs/french_rule_references.md.
'''
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from syllabifier.languages import LanguageProfile  # noqa: E402
from syllabifier.learned import MaximalOnsetSyllabifier  # noqa: E402
from syllabifier.training.dataset import syllable_groups  # noqa: E402
from syllabifier.training.lexique import load_examples  # noqa: E402

PROFILE = ROOT / 'syllabifier' / 'data' / 'fr.json'
OBSTRUENTS = ('p', 'b', 't', 'd', 'k', 'ɡ', 'f', 'v')
LIQUIDS = ('l', 'ʁ')
GLIDES = ('j', 'w', 'ɥ')
NOT_ONSETS = {('t', 'l'), ('d', 'l'), ('v', 'l')}
MIN_TYPES = 3


def rule_onsets(consonants):
    '''Return the onsets the French rule may split with.'''
    singles = [(c,) for c in sorted(consonants)]
    pairs = [(o, l) for o in OBSTRUENTS for l in LIQUIDS
        if (o, l) not in NOT_ONSETS]
    glided = [(c, g) for (c,) in singles if c not in GLIDES for g in GLIDES]
    glided += [pair + (g,) for pair in pairs for g in GLIDES]
    return set(singles + pairs + glided)


def _onset_and_coda(group, profile):
    nucleus = profile.nucleus_indices(group)[0]
    return tuple(group[:nucleus]), tuple(group[nucleus + 1:])


def corpus_tables(examples, profile):
    '''Word-initial onsets (Lexique) and codas under the French rule.'''
    model = MaximalOnsetSyllabifier('fr', profile)
    initial, codas = Counter(), Counter()
    for phones, _, _ in examples:
        phones = list(phones)
        starts = model.boundary_indices(phones)
        groups = [phones[a:b] for a, b in
            zip([0] + starts, starts + [len(phones)])]
        initial[_onset_and_coda(groups[0], profile)[0]] += 1
        for group in groups:
            codas[_onset_and_coda(group, profile)[1]] += 1
    return initial, codas


def build(lexique_path=None):
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    onsets = rule_onsets(data['consonants'])
    data.update(onsets=sorted(map(list, onsets)), legal_onsets=[], codas=[])
    profile = LanguageProfile(data)
    examples, _, audit = load_examples(lexique_path)
    initial, codas = corpus_tables(examples, profile)
    legal = {o for o, n in initial.items()
        if o and n >= MIN_TYPES and o not in onsets}
    coda_set = {c for c, n in codas.items() if c and n >= MIN_TYPES}
    coda_set |= {(c,) for c in data['consonants']}
    data['legal_onsets'] = sorted(map(list, legal))
    data['codas'] = sorted(map(list, coda_set))
    data['metadata'] = metadata(audit)
    return data


def metadata(audit):
    return {'status': 'experimental', 'method': 'maximal_onset',
        'rule': 'explicit French onset rule (scripts/build_french_profile.py)'
            ': single consonant; obstruent + liquid except tl dl vl; either '
            '+ glide. sC splits medially. Not Lexique syll (see method '
            'pallier for that convention).',
        'training_source': None, 'held_out_validation': False,
        'legal_onsets': f'word-initial Lexique 3.83 onsets in >= {MIN_TYPES} '
            'pronunciations; legality only, never used to split',
        'coda_policy': f'advisory; rule codas on Lexique 3.83 in >= '
            f'{MIN_TYPES} pronunciations plus all single consonants',
        'source': 'Lexique 3.83 (New & Pallier), CC BY-SA 4.0',
        'source_sha256': audit['source_sha256'],
        'coverage': ['Broad metropolitan-French phone inventory; coverage '
            'is descriptive, not a dialect requirement.',
            'Nasal vowels are single tokens; j, w, and ɥ are consonantal '
            'glides.',
            'ɑ is an alias of a (Lexique does not distinguish them); x '
            'occurs only in Spanish loans.',
            'No liaison, schwa insertion/deletion, or stress inference.'],
        'sources': ['https://pallier.org/extra/syllabif/syllabation.html',
            'http://www.lexique.org']}


def main():
    data = build(sys.argv[1] if len(sys.argv) > 1 else None)
    PROFILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')
    print(f'wrote {PROFILE}: {len(data["onsets"])} onsets, '
        f'{len(data["legal_onsets"])} legal onsets, '
        f'{len(data["codas"])} codas')


if __name__ == '__main__':
    main()
