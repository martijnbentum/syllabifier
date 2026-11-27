# French syllabification annotation

Independent evaluation set for the French methods (see
docs/lexique_audit.md). 300 Common Voice French word pronunciations
(canonical MAUS forms, phone_mapper IPA), sampled per cluster type with
seed 0: 202 where the methods disagree, the rest where they agree,
plus 35 ordinary words.

Files:

- `fr_blind.tsv`: what annotators get. Word, phones, and empty columns.
- `fr_model_annotation.tsv`, `fr_triage.tsv`: a blind model (Claude) pass
  used for triage only (transcription / ambiguous / clear); not for
  annotators and not a substitute for them. See docs/french_methods.md.
- `fr_key.tsv`: not for annotators. Why each item was sampled, its
  cluster categories, Common Voice token count, and the output of each
  method (rules = maximal_onset with the explicit French rule, pallier,
  counts, classifier, and MAUS's own syllabification).

## Instructions for annotators

Give each annotator a copy of `fr_blind.tsv` only. Work alone; do not
discuss items or look up a syllabifier or dictionary.

- Syllabify the pronunciation as given (France French, careful speech of
  this word on its own). Do not add or remove phones: if a schwa is
  missing in the phones, syllabify without it.
- `syllabification`: the phones with ` . ` between syllables, e.g.
  `ɛ k s . p l w a`.
- `alternatives`: other syllabifications you also find acceptable,
  separated by ` | `. Leave empty if only one is acceptable.
- `comment`: optional (unsure, odd transcription, foreign word, ...).

## Scoring

Per cluster category (fr_key.tsv `categories`), not only overall: a
method is correct on an item when its output equals an annotator's
syllabification or one of the alternatives. Report agreement between the
two annotators before comparing methods.

# Native-speaker sheet (compact)

`fr_native_blind.tsv` (101 items) replaces `fr_blind.tsv` for human
annotation. Built from the 281 words the blind model triage
marked ambiguous (`fr_triage.tsv`, `fr_model_annotation_large.tsv`),
grouped by the cluster at stake, plus targeted clusters from
`docs/french_rule_references.md` (`vʁ`, `tl`, `ps`, `dl`):

| type | items | purpose |
| --- | ---: | --- |
| test | 71 | contested clusters: `ks`/`bs` + consonant (coda size), `vl`/`pl`/`tʁ` after schwa loss, `vʁ`, affricates, `ʁ` + glide, `tl`, sibilant + liquid, `kt`/`gz`/`ps`, compounds and linking across hyphens |
| control | 25 | easy words where all four methods and the model agree (single consonant, obstruent + liquid, other two-consonant clusters, consonant + glide, hiatus, three consonants) |
| repeat | 5 | test words shown a second time under another id (self-consistency) |

Give annotators `fr_native_blind.tsv` only, with the instructions above.
`fr_native_key.tsv` holds item type, pattern, Common Voice token count,
the expected answer for controls, every method's output and the model
annotation; never show it to annotators.

Assessing an annotator:

- Controls: share of the 25 where the annotation (main answer or an
  alternative) equals `expected`. Below about 90% (more than 2 misses),
  check the instructions were understood before using their test items.
- Repeats: the 5 pairs should get the same main answer.
- With two annotators: agreement on test items, per pattern.

Then score each method per pattern on the test items, counting a method
correct when it gives an annotator's main answer or a listed alternative.
