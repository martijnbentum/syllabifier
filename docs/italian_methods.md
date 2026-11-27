# Italian methods

Source audit: [phonitalia_audit.md](phonitalia_audit.md);
rule and literature: [italian_rule_references.md](italian_rule_references.md).

| method | what it does |
| --- | --- |
| `rules` (default) | Explicit onset rule, built into `it.json` by `scripts/build_italian_profile.py`: one consonant, obstruent + liquid (`tl dl` included), either + glide; at most one coda consonant (`max_coda: 1`). `pas.ta`, `in.stra.da.re`, `a.tlɛ.ta`, `pat.to`. |
| `classifier`, `counts` | Trained on PhonItalia 1.10; shipped as options. |
| `maximal_onset` | Longest legal onset (`pa.sta`); for comparison. |

Profile conventions: affricates with tie bars (`t͡ʃ`, untied aliases);
`z` is an alias of `s` (PhonItalia writes `s`, MAUS `z`; convention); long consonants (`tː`) are decided as their short counterpart
and marked ambisyllabic (shared by both syllables; experimental, needs
review in practice).

## PhonItalia (held-out test split, 8,818 pronunciations)

| method | word accuracy | boundary F1 |
| --- | ---: | ---: |
| `rules` | 0.994 | 0.998 |
| `classifier` | 0.996 | 0.998 |
| `counts` | 0.951 | 0.983 |
| `maximal_onset` | 0.897 | 0.963 |
| previous hand-written table | 0.866 | 0.950 |

## Common Voice Italian (WebMAUS)

Input: WebMAUS canonical phones of 55,386 Common Voice word types
(84,358 clips). Long consonants (`tː`, 4.8% of phone tokens) are accepted
through the ambisyllabic marking; 1.1% of word tokens fail (words without
a vowel, e.g. clitics).

Reference: PhonItalia's syllabification of the same word, for the 30,833
polysyllabic word types (470,101 tokens) whose WebMAUS phones equal
PhonItalia's after normalising notation (doubled consonants as one long
phone, `z` → `s`, `ŋ` → `n`). WebMAUS's own syllable boundaries (its
canonical syllable tier) are scored against the same reference.

| method | word types | word tokens |
| --- | ---: | ---: |
| `rules` | 0.9955 | 0.9982 |
| `classifier` | 0.9991 | 0.9999 |
| `counts` | 0.956 | 0.974 |
| `maximal_onset` | 0.895 | 0.931 |
| WebMAUS's own boundaries | 0.892 | 0.930 |

- WebMAUS's syllabification follows maximal onset (agreement 0.975): it
  puts `s` + consonant in the onset (`mo.stra.re`), where PhonItalia and
  the rule split it (`mos.tra.re`). This is a difference in convention,
  not in the phones; Italian speakers are undecided on it (Bertinetto
  2004).
- The rule's misses are prefixed words (`tras.pa.ren.te`, PhonItalia
  `tra.spa…`); the classifier's are mostly compounds.
- `counts` was 0.910 before `z` became an alias of `s` (it had never seen
  an onset `z` in PhonItalia); its remaining errors are `s` + consonant.

## Ambisyllabic marking on Common Voice

Long consonants marked shared: 168,393 tokens between vowels (`pot͡sː.o`),
25,829 before a consonant (`atː.ra`), a few after a consonant. Not marked:
long consonants at word edges (`hall`, `miss`) and WebMAUS
spelling-to-sound errors on foreign words (`kiwi` → `kmːevui`). Whether
"shared, counted in the first syllable" suits time-aligned use still needs
review.
