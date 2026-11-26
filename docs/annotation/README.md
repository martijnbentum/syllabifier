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
