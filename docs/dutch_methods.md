# Dutch methods

Ported from `dutch_syllabifier` 0.1.32 (which stays
untouched until its callers migrate). Profile built by
`scripts/build_dutch_profile.py`.

| method | what it does |
| --- | --- |
| `classifier` (default) | Trained on CELEX Dutch (aggregate weights). |
| `counts` | Trained on CELEX Dutch. |
| `rules`, `maximal_onset` | Maximal onset over dutch_syllabifier's legal onset table; identical for Dutch and identical to dutch_syllabifier. Callers that rely on that behaviour (phraser) should ask for `method='maximal_onset'`. |

Labels: phone_mapper's aligned Dutch notation (native `i y u` short, loan
`iː yː`, `œy ɛi ɑu`, `ʋ`, IPA g, tie bars) plus every dutch_syllabifier
label; old spellings are aliases (`ʉ` → `ʏ`, `ɒː` → `ɔː`, `w` → `ʋ`,
`uː` → `u`, `a` → `aː` etc.).

## Compatibility with dutch_syllabifier

On 294,392 distinct phone sequences (all CELEX Dutch words and all Common
Voice Dutch canonical forms), `rules` gives exactly the same syllables as
`dutch_syllabifier.syllabify` for every input both accept (294,085). 125
inputs are rejected by both (old notation such as `iːː`, no vowel); 182
are now accepted (aligned labels `d͡ʒ`, `iu`, ...).

## CELEX Dutch (held-out test split, 29,991 words)

| method | word accuracy | boundary F1 |
| --- | ---: | ---: |
| `classifier` | 0.944 | 0.977 |
| `counts` | 0.832 | 0.929 |
| `rules` / `maximal_onset` | 0.785 | 0.906 |

dutch_syllabifier (old labels and split): classifier 0.946, counts 0.840,
maximal onset 0.799. Remaining errors are mostly compounds.

## Ambisyllabic consonants (experimental, needs review)

CELEX marks a consonant as ambisyllabic in 19.5% of Dutch words, always
after a short vowel (`ɑ ɪ ɔ ɛ ʏ`), mostly before a vowel (`appel`,
`bakker`). The profile marks a single consonant between a short vowel and
a vowel as shared (`ambisyllabic.after_vowels`), with placement `keep`:
the method's boundary is not moved, so plain output stays as before
(`bɑ.kər`, `lɪŋ.ə`) and the `Boundary` / `Syllable.shared` carry the mark.

Against CELEX's marking (all Dutch words): precision 0.948, recall 0.958.
False alarms are mostly prefix and compound boundaries (`ɑn.eː.roː.bə`);
misses are mostly a short vowel before obstruent + liquid (`ɑ.troː…`,
`fɑ.brik`), where CELEX also shares the first consonant of the cluster.

## Sonority

`syllabifier.sonority` ports dutch_syllabifier's sonority classes and
weights (`sonority_class(phone, language)`, `sonority_weights(phones,
language)`), with `d͡ʒ ʔ` as stops and `θ ð` as fricatives added for the
aligned inventory. Only Dutch has sonority classes so far.

## Still to do

- Literature check of the Dutch rule and the ambisyllabicity rule (Booij
  1995, Gussenhoven 2009; native-speaker judgments).
- Migrate the callers (phraser: phonology/syllabify.py, CGN and Common
  Voice Dutch loaders; fiemrok: sonority), then archive dutch_syllabifier.
