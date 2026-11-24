# English and German source audit

These locally generated aggregate artifacts use CELEX-2 word-form
phonology. Licensed lexical records are not included. The code license
does not grant rights to the original CELEX database. This first version
has not been published; review applicable source terms before any
redistribution of derived artifacts.

## Transcription decisions

- The source parser uses one DISC character per phone. Its shared
  phone-mapper table contains Dutch-oriented or non-IPA exports, so the
  adapter corrects DISC `g` to `ɡ`, `w` to `w`, English `r`/`R` to `ɹ`,
  and German `R` to `r`. Unicode labels are normalized to NFC.
- DISC `R` denotes possible linking r. It is retained as one rhotic
  phone for a fixed partition. The model neither predicts optional r
  insertion nor removes r from caller input. This representation is a
  source-convention choice, not a claim about citation-form phonetics.
- Source vowel distinctions are preserved, including German `ai`, `au`,
  and `ɔy` alongside other diphthong labels. Input `aɪ` aliases native
  German `ai` and English `ɑɪ`; other source diphthongs stay single phones.
- English source records explicitly contain `l̩`, `m̩`, `n̩`, and `ŋ̩`.
  This German source contains no explicit syllabic-consonant phones.
  German `l̩`, `m̩`, and `n̩` support is authored nucleus support, with no
  corresponding CELEX training examples or measured accuracy claim.
- Ambisyllabic phones follow the existing CELEX exporter partition and
  occur once. They are not duplicated into adjacent syllables.

Source conventions: [CELEX English guide][english-guide] and
[CELEX German guide][german-guide].

[english-guide]: https://catalog.ldc.upenn.edu/docs/LDC96L14/eug_let.pdf
[german-guide]: https://catalog.ldc.upenn.edu/docs/LDC96L14/gug_a4.pdf

## Training and evaluation

English alternate pronunciations are included under the primary lemma
key. Identical phones and labels within a lemma are deduplicated. All
lemma-family records remain in the same partition. Missing lemma IDs
fall back to the word ID. Splitting uses MD5 of that key modulo ten:
bucket zero is test, one is development, and the rest are training.

The inventory uses observed source phone roles, plus the explicitly
documented authored German nuclei above. Onset/coda tables and both
learned models use training records only. The cluster
tables are observed CELEX partitions, not independently vetted claims
about every legal onset or coda. Unlisted codas remain advisory.

No development or test tuning was performed. Classifier training uses
the existing three-phone feature window, sparse L1 logistic regression,
minimum feature frequency three, C=1, and random state zero. Artifacts
record source checksums, tool versions, split sizes, and normalization.

Lemma-disjoint splits can still share pronunciations across homophones
and distinct lexical entries. The JSON report counts this overlap and
contradictory labels. It also reports the test subset whose complete
phone sequences never occur in training. Accuracy means agreement with
the source boundary convention, not independent linguistic validation.

| Language | Model | Test examples | Word accuracy | Boundary F1 |
| --- | --- | ---: | ---: | ---: |
| en | maximal_onset | 13,429 | 0.9040 | 0.9480 |
| en | counts | 13,429 | 0.9407 | 0.9682 |
| en | classifier | 13,429 | 0.9728 | 0.9857 |
| de | maximal_onset | 32,044 | 0.7257 | 0.8781 |
| de | counts | 32,044 | 0.8168 | 0.9235 |
| de | classifier | 32,044 | 0.9776 | 0.9913 |

All reported test predictions completed without errors.
Failures, if any, always count as incorrect words, even monosyllables.
Packaged core predictions were checked against the training predictors on
every held-out example for all three methods: 13,429 English and 32,044
German examples. All boundaries and recomputed evaluation metrics matched.

## Source exclusions

| Language | Source rows | Alternate pronunciations | Multiword | Invalid nucleus | Unparsable rows | Within-lemma duplicates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| en | 160,595 | 96,228 | 58,317 | 81 | 0 | 65,374 |
| de | 365,530 | 0 | 44,429 | 6 | 2 | 233 |

Exclusion counts refer to pronunciations except source and
unparsable rows. Deduplication occurs after normalization and filtering.
See [celex_evaluation.json](celex_evaluation.json) for complete counts,
source checksums, observed phone roles, and all model metrics.
