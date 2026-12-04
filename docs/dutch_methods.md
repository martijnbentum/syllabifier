# Dutch methods

Ported from `dutch_syllabifier` 0.1.32; the rule then revised after
Booij (1995) and checked against CELEX and native-speaker judgments. Profile
built by `scripts/build_dutch_profile.py`.

| method | what it does |
| --- | --- |
| `classifier` (default) | Trained on CELEX Dutch (aggregate weights). |
| `counts` | Trained on CELEX Dutch. |
| `rules` | Maximal onset over the onset table, plus Booij's minimal rhyme constraint (below). `ɑs.tər`, `ɑk.nə`, `mɑ.trɑs` (`t` shared), `bɑn.tjə`, `dœy.stər`. |
| `maximal_onset` | Longest legal onset: dutch_syllabifier's output, except where the added onsets `pj tj kj ʋr` apply (`aːl.tjə`, `ɣə.ʋreː.vən`). |

Labels: phone_mapper's aligned Dutch notation (native `i y u` short, loan
`iː yː`, `œy ɛi ɑu`, `ʋ`, IPA g, tie bars) plus every dutch_syllabifier
label; old spellings are aliases (`ʉ` → `ʏ`, `ɒː` → `ɔː`, `w` → `ʋ`,
`uː` → `u`, `a` → `aː` etc.). phone_mapper's `ɦ` is accepted as `h`
(alias; the trained models use `h`).

## The rule (Booij 1995)

Booij, *The Phonology of Dutch* (1995), §3.3–3.5:

- **Onsets** (§3.5.2): dutch_syllabifier's table already matched Booij's
  onset constraints (no `tl dl sr zr zl`, no `h` or `ŋ` in clusters,
  `sm sn kn`, `s` + C(C)). Added: word-internal `pj tj kj` (his (32):
  `riempje`, `traantje`, `koninkje`) and `ʋr` (`wreed`). Booij excludes
  `dj zj bj vj` as onsets; they stay out.
- **Minimal Rhyme Constraint** (§3.3, §3.4.2): a rhyme has at least two
  positions, so a short vowel (`ɑ ɛ ɪ ɔ ʏ`; schwa counts as long) cannot
  end a syllable. It overrides maximal onset: `as-ter`, `as-pect`,
  `ak-ne` (his (17)), and makes a single consonant after a short vowel
  ambisyllabic (`adder`, `engel`).
- **Domains** (§3.4.1): compound members and prefixes are separate
  syllabification domains (`hand|appel`, `ont|aard`). A phone-only rule
  cannot see these; they are most of the remaining errors.
- Booij gives no judgment for intervocalic `st` after a long vowel (his
  note 17: intuitions vary, Rietveld 1983).

The profile encodes this as:

- `minimal_rhyme`: `vowels` (the short vowels) and `shared_onsets`
  (obstruent + liquid starts, not `s`). After a short vowel, an onset of
  two or more consonants gives its first consonant to the coda, unless it
  starts with a shared onset pair; then it stays and its first consonant
  is marked shared. `rules` only.
- After long vowels, diphthongs and schwa, maximal onset stands:
  `dœy.stər`, `kloː.stər`, `ɣə.staːn`. Booij gives no rule here; he notes
  that intuitions on intervocalic `st` vary (his note 17, Rietveld 1983)
  and that the `s` may be ambisyllabic at the surface.

Native-speaker judgments (convention, no literature source): `ma.tras`
(clear), `ban.tje`, `dui.ster` and `kloo.ster` (`duis.ter` also
acceptable); elsewhere the profile follows Booij.

### What CELEX says

On monomorphemic lemmas (CELEX morphological status M), CELEX never leaves
a short vowel at the end of a syllable unless the next consonant is marked
ambisyllabic. After a short vowel, every two-consonant cluster is split
(`ɑs.tər`, `bɑt.jə`), except obstruent + liquid, which stays an onset with
its first consonant shared (`mɑ[t]rɑs`, `ɑ[d]rɛs`, `ɑ[b]rikoːs`). After a
long vowel, `st` is mostly split (238 vs 119; the onsets are mostly
superlatives such as `bleu.stə`).

Remaining monomorphemic differences from CELEX:

- `ŋ` after a short vowel: CELEX puts the shared `ŋ` in the onset
  (`zɪ.ŋən`); placement `keep` leaves it where the rule puts it
  (`zɪŋ.ən`, as dutch_syllabifier). Both mark it shared.
- Diminutives: CELEX follows morphology (`aːl.tjə` but `bɑnt.jə`,
  `aːt.jə`); the rule gives `bɑn.tjə` (Booij's surface form, native-speaker
  judgment).
- Stem-final consonants before `-te`, `-ste`, `-en` (`bɪts.tə`,
  `bɑrs.tə`): morphology.

## CELEX Dutch (held-out test split, 29,991 words)

| method | word accuracy | boundary F1 |
| --- | ---: | ---: |
| `classifier` | 0.944 | 0.977 |
| `rules` | 0.828 | 0.926 |
| `counts` | 0.832 | 0.929 |
| `maximal_onset` | 0.795 | 0.910 |

Before the Booij revision `rules` = `maximal_onset` scored 0.785 / 0.906.
On the monomorphemic lemmas of the test split (CELEX morphological
status M, 3,619 words): classifier 0.983, rules 0.967, maximal onset
0.943. Steps on the test split (scratch evaluation, CELEX pronunciations
with ambisyllabic flags, 28,435 words): maximal onset 0.778, + `pj tj kj`
0.786, + minimal rhyme 0.821, + `ʋr` 0.822. Splitting `s` + stop after
long vowels as well would match CELEX better (0.827, 0.834 on the full
test split), since CELEX mostly splits there; the profile follows
Booij's maximal onset instead. Dropping word-internal `sp st sk` onsets
altogether is worse (0.774: compounds and superlatives). Remaining errors
are mostly compounds and prefixes.

## Compatibility with dutch_syllabifier

Before the revision, `rules` and `maximal_onset` gave exactly
dutch_syllabifier's syllables on 294,392 distinct phone sequences (all
CELEX Dutch words and all Common Voice Dutch canonical forms) for every
input both accept. Now `maximal_onset` differs on 2.9% of CELEX phone
sequences (8,192 of 281,670), all through the added onsets (`tj` 6,233,
`kj` 877, `pj` 735, `ʋr` 359); `rules` differs more (minimal rhyme).
There is no frozen copy of the old table; callers migrating
from dutch_syllabifier get the new onsets.

## Ambisyllabic consonants (experimental, needs review)

CELEX marks a consonant as ambisyllabic in 19.5% of Dutch words, always
after a short vowel (`ɑ ɪ ɔ ɛ ʏ`). The profile marks as shared a single
consonant between a short vowel and a vowel (`ambisyllabic.after_vowels`)
and the first consonant of a kept obstruent + liquid onset after a short
vowel (`minimal_rhyme.shared_onsets`: `mɑ.trɑs`), with placement `keep`:
the method's boundary is not moved and the `Boundary` / `Syllable.shared`
carry the mark.

Against CELEX's marking (all Dutch words): precision 0.917, recall 0.986
(single consonants only: 0.946 / 0.958). False alarms are prefix and
compound boundaries (`ɑf.raːt`, `ɔp.loːp`, `ɔn.aː…`), which Booij puts in
separate domains.

## Sonority

`syllabifier.sonority` ports dutch_syllabifier's sonority classes and
weights (`sonority_class(phone, language)`, `sonority_weights(phones,
language)`), with `d͡ʒ ʔ` as stops and `θ ð` as fricatives added for the
aligned inventory. Only Dutch has sonority classes so far.

## References

- Booij, G. (1995). *The Phonology of Dutch*. Oxford: Clarendon.
- Gussenhoven, C. (1992). Dutch. *Journal of the International Phonetic
  Association* 22, 45–47 (Illustrations of the IPA; inventory and stress,
  nothing on syllabification).

## Open points

- Morphology (compound and prefix boundaries) as optional input.
