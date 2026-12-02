'''Write syllabifier/data/es.json: explicit Spanish onset rule.

Run with:

    .venv/bin/python scripts/build_spanish_profile.py

Authored from the rule only (no corpus-derived tables; ESPADA is not
redistributable and is used for evaluation only):

- onsets (used to split): one consonant; obstruent + liquid
  (p b t d k ɡ f and the approximant variants β ð ɣ, + l ɾ r), t l
  included (a.tle.ta; Mexican / most Latin American Spanish;
  Castilian at.le.ta may need a variant); any consonant +
  glide (j w); obstruent + liquid + glide.
- legal_onsets (legal, never used to split): rare word-initial clusters
  ps, pn, ɡn, mn (psicología, pneumático, gnomo, mnemotecnia).
- no coda limit: two-consonant codas (tɾans.poɾ.te, ins.ti.tu.to).
- codas: the current advisory table plus every single consonant.

Nuclei and aliases are kept from the current es.json; the affricate uses
a tie bar (t͡ʃ), with tʃ as alias.
'''
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from syllabifier.languages import LanguageProfile  # noqa: E402

PROFILE = ROOT / 'syllabifier' / 'data' / 'es.json'
OBSTRUENTS = ('p', 'b', 't', 'd', 'k', 'ɡ', 'f', 'β', 'ð', 'ɣ')
LIQUIDS = ('l', 'ɾ', 'r')
GLIDES = ('j', 'w')
NOT_ONSETS = {('d', 'l'), ('ð', 'l')}
LEGAL_ONLY = [('p', 's'), ('p', 'n'), ('ɡ', 'n'), ('m', 'n')]
TIED = {'tʃ': 't͡ʃ'}
# Allophones written by WebMAUS (Common Voice): nasal place variants and
# voiced s; ʃ (loanwords, ch in some dialects) is a consonant.
# Convention.
ALIASES = {'ŋ': 'n', 'ɱ': 'n', 'z': 's'}
EXTRA_CONSONANTS = ('ʃ',)


def rule_onsets(consonants):
    '''Return the onsets the Spanish rule may split with.'''
    singles = [(c,) for c in sorted(consonants)]
    pairs = [(o, l) for o in OBSTRUENTS for l in LIQUIDS
        if (o, l) not in NOT_ONSETS and o in consonants]
    glided = [(c, g) for (c,) in singles if c not in GLIDES for g in GLIDES]
    glided += [pair + (g,) for pair in pairs for g in GLIDES]
    return set(singles + pairs + glided)


def build():
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    consonants = {TIED.get(c, c) for c in data['consonants']}
    consonants = sorted((consonants | set(EXTRA_CONSONANTS)) - set(ALIASES))
    aliases = {k: v for k, v in data.get('aliases', {}).items()
        if v not in TIED and k not in TIED.values()}
    aliases.update(TIED)
    aliases.update(ALIASES)
    onsets = rule_onsets(consonants)
    codas = {tuple(TIED.get(p, p) for p in c) for c in data['codas']}
    codas |= {(c,) for c in consonants}
    old = data.get('metadata', {})
    data.update(consonants=consonants, aliases=aliases,
        onsets=sorted(map(list, onsets)),
        legal_onsets=sorted(map(list, set(LEGAL_ONLY) - onsets)),
        codas=sorted(map(list, codas)))
    data.pop('max_coda', None)
    data['metadata'] = metadata(old)
    LanguageProfile(data)
    return data


def metadata(old):
    return {'status': 'experimental', 'method': 'rules',
        'rule': 'explicit Spanish onset rule (scripts/build_spanish_profile'
            '.py): single consonant; obstruent + liquid (tl included); any '
            'consonant + glide; obstruent + liquid + glide; codas may hold '
            'two consonants.',
        'variant_note': 'tl is an onset (a.tle.ta) as in Mexican and most '
            'Latin American Spanish; Castilian splits it (at.le.ta) and '
            'may need a variant (Hualde & Carrasco 2009).',
        'held_out_validation': False,
        'agreement': 'see docs/spanish_methods.md',
        'legal_onsets': 'authored rare word-initial clusters (ps pn ɡn mn)',
        'coda_policy': 'advisory; authored table plus single consonants',
        'coverage': [line for line in old.get('coverage', [])
            if 'tl' not in line and 't.l' not in line
            and 'allophones' not in line] + [
            'ŋ and ɱ are aliases of n, z of s (allophones written by '
            'WebMAUS); ʃ is a consonant (loanwords). Caller phones are '
            'unchanged.'],
        'sources': old.get('sources', [])}


def main():
    data = build()
    PROFILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')
    print(f'wrote {PROFILE}: {len(data["onsets"])} onsets, '
        f'{len(data["legal_onsets"])} legal onsets, '
        f'{len(data["codas"])} codas')


if __name__ == '__main__':
    main()
