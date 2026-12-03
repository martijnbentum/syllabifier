'''Write syllabifier/data/nl.json: Dutch, ported from dutch_syllabifier.

Run with the training environment (needs phone_mapper and the sibling
dutch_syllabifier checkout):

    .venv/bin/python scripts/build_dutch_profile.py [../dutch_syllabifier]

- onsets: dutch_syllabifier's legal onsets plus Booij's (1995: 36-38)
  word-internal pj tj kj (riempje, traantje, koninkje) and ʋr (wreed),
  all used to split; maximal_onset is
  dutch_syllabifier's output except where these onsets apply.
- minimal_rhyme (rules only, Booij 1995: 25-32): a short vowel cannot end
  a syllable. An onset of two or more consonants after one gives its first
  consonant to the coda (as.ter, ak.ne, bat.je), except obstruent + liquid
  (not s), which stays and shares its first consonant (ma.tras, as CELEX).
- split_clusters (rules only): s + voiceless stop is split after long
  vowels and diphthongs too (duis.ter; CELEX, native-speaker judgment), not
  after schwa (prefix ge.sta…).
- codas: dutch_syllabifier's legal codas (advisory).
- labels: the union of dutch_syllabifier's inventory and phone_mapper's
  aligned Dutch inventory (native i y u short, loan iː yː, œy ɛi ɑu,
  IPA g, tie bars). Old spellings stay accepted as aliases: ʉ -> ʏ,
  ɒː -> ɔː, w -> ʋ, uː -> u, ɦ -> h (phone_mapper's Dutch h; the
  trained models use h), and the short forms of long tense vowels
  (a -> aː, e -> eː, o -> oː, ø -> øː, œ -> œː).
- ambisyllabic: a single consonant between vowels after a short vowel
  (ɑ ɛ ɪ ɔ ʏ) is shared (bɑ.kər, appel); placement 'keep' leaves the
  method's boundary unchanged (rules output equals dutch_syllabifier) and
  only marks it. Experimental.
- sonority: dutch_syllabifier's consonant classes (syllabifier.sonority).
'''
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from syllabifier.languages import LanguageProfile  # noqa: E402

PROFILE = ROOT / 'syllabifier' / 'data' / 'nl.json'
SHORT_VOWELS = ['ɑ', 'ɛ', 'ɪ', 'ɔ', 'ʏ']
BOOIJ_ONSETS = [('p', 'j'), ('t', 'j'), ('k', 'j'), ('ʋ', 'r')]
SPLIT_CLUSTERS = [['s', 'p'], ['s', 't'], ['s', 'k']]
# consonants phone_mapper adds to the Dutch inventory (loans, MAUS)
EXTRA_SONORITY = {'d͡ʒ': 'stop', 'ʔ': 'stop', 'ð': 'fricative',
    'θ': 'fricative'}
ALIASES = {'ʉ': 'ʏ', 'ɒː': 'ɔː', 'w': 'ʋ', 'g': 'ɡ', 'ɦ': 'h', 'uː': 'u',
    'a': 'aː', 'e': 'eː', 'o': 'oː', 'ø': 'øː', 'œ': 'œː', 'dʒ': 'd͡ʒ',
    'ui': 'œy'}


def _load(source, name):
    return json.loads((source / 'dutch_syllabifier' / 'data' / name)
        .read_text(encoding='utf-8'))


def _canonical(label):
    return ALIASES.get(label, label)


def build(source):
    from phone_mapper import inventory

    nld = inventory.ipa_inventory['nld']
    old_nuclei = set(_load(source, 'vowels.json')) | set(
        _load(source, 'diphthongs.json'))
    new_nuclei = {k for k, v in nld.items()
        if v in ('vowel', 'diphthong')}
    nuclei = {_canonical(p) for p in old_nuclei | new_nuclei} - set(ALIASES)
    consonants = {_canonical(p) for p in set(_load(source, 'consonants.json'))
        | {k for k, v in nld.items() if v == 'consonant'}} - set(ALIASES)
    clusters = lambda name: sorted({tuple(_canonical(p) for p in c)
        for c in _load(source, name)})
    onsets = sorted(set(clusters('legal_onsets.json')) | set(BOOIJ_ONSETS))
    sonority = {k: {_canonical(p) for p in v} for k, v in
        _load(source, 'sonority_classes.json').items()}
    for phone, name in EXTRA_SONORITY.items():
        sonority[name].add(phone)
    sonority = {k: sorted(v) for k, v in sonority.items()}
    classified = {p for v in sonority.values() for p in v}
    data = {'language': 'nl', 'name': 'Dutch', 'nuclei': sorted(nuclei),
        'consonants': sorted(consonants), 'aliases': ALIASES,
        'onsets': [list(c) for c in onsets],
        'codas': [list(c) for c in clusters('legal_codas.json')],
        'ambisyllabic': {'after_vowels': SHORT_VOWELS,
            'placement': 'keep'},
        'minimal_rhyme': {'vowels': SHORT_VOWELS,
            'shared_onsets': shared_onsets(onsets, sonority)},
        'split_clusters': {'clusters': SPLIT_CLUSTERS, 'not_after': ['ə']},
        'sonority': sonority, 'metadata': metadata(sorted(
            consonants - classified))}
    LanguageProfile(data)
    return data


def shared_onsets(onsets, sonority):
    '''Obstruent (not s) + liquid onset starts, kept after short vowels.'''
    obstruents = (set(sonority['stop']) | set(sonority['fricative'])) - {'s'}
    pairs = {c[:2] for c in onsets if len(c) >= 2
        and c[0] in obstruents and c[1] in sonority['liquid']}
    return [list(c) for c in sorted(pairs)]


def metadata(unclassified):
    return {'status': 'ported from dutch_syllabifier 0.1.32; rule after '
            'Booij (1995), checked against CELEX',
        'method': 'rules',
        'rule': 'maximal onset over the dutch_syllabifier onset table plus '
            'pj tj kj ʋr (Booij 1995); rules adds the minimal rhyme '
            'constraint and split_clusters (docs/dutch_methods.md)',
        'ambisyllabic': 'single consonant after a short vowel (ɑ ɛ ɪ ɔ ʏ) '
            'before a vowel is shared; the boundary stays where the method '
            'puts it (placement keep); '
            'experimental, checked against CELEX (docs/dutch_methods.md)',
        'sonority_unclassified': unclassified,
        'coda_policy': 'advisory; dutch_syllabifier legal codas',
        'coverage': ['Labels follow the aligned phone_mapper Dutch notation; '
            'dutch_syllabifier spellings are accepted as aliases.',
            'Post-vocalic glides j and ʋ are consonants; œy ɛi ɑu are single '
            'nuclei.']}


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        ROOT.parent / 'dutch_syllabifier')
    data = build(source)
    PROFILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')
    print(f'wrote {PROFILE}: {len(data["nuclei"])} nuclei, '
        f'{len(data["consonants"])} consonants, {len(data["onsets"])} onsets, '
        f'{len(data["codas"])} codas; unclassified sonority '
        f'{data["metadata"]["sonority_unclassified"]}')


if __name__ == '__main__':
    main()
