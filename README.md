# syllabifier

A dependency-free runtime for phonological syllabification of **IPA phone
lists**, with explicit language and method selection.

This is a local first version. English and German have CELEX-derived profiles
and trained count/classifier models. French has an explicit onset rule and
Pallier's Lexique rules, both under evaluation (see
[French methods](docs/french_methods.md)). Italian has an explicit onset rule
checked against PhonItalia (see [Italian references](docs/italian_rule_references.md)).
Spanish has an explicit onset rule checked against ESPADA and Common Voice
Spanish (see [Spanish methods](docs/spanish_methods.md)). Dutch is ported from `dutch_syllabifier`; its rule follows Booij (1995)
(minimal rhyme: `ɑs.tər`, `mɑ.trɑs`) and is checked against CELEX
(see [Dutch methods](docs/dutch_methods.md)).

| Language | Code | Maximal onset | Counts / classifier |
| --- | --- | --- | --- |
| English | `en` | CELEX-observed clusters | CELEX-trained |
| German | `de` | CELEX-observed clusters | CELEX-trained |
| French | `fr` | Explicit onset rule; `pallier` method | Trainable from Lexique, not shipped |
| Italian | `it` | Explicit onset rule (PhonItalia-checked) | PhonItalia-trained, shipped as options |
| Spanish | `es` | Explicit onset rule | Unavailable |
| Dutch | `nl` | Booij (1995) rule: dutch_syllabifier onsets + pj tj kj ʋr, minimal rhyme | CELEX-trained |

## Default method per language

Without a `method` argument each language uses its default method, the
best-performing shipped one unless the table says otherwise; `default_method(language)` returns it, and results name the method
used (`Result.method`).

| Language | Default | Why | Evidence |
| --- | --- | --- | --- |
| English | `classifier` | 0.973 word accuracy on held-out CELEX words (counts 0.941, rules 0.904) | [CELEX audit](docs/celex_audit.md), [scores](docs/celex_evaluation.json) |
| German | `classifier` | 0.977 (counts 0.817, rules 0.726) | as above |
| French | `rules` | matches speaker experiments (Goslin & Frauenfelder 2001, Goslin & Floccia 2007) and the theory (Dell 1995, Laporte); best shipped method on French Wiktionary (0.954; Pallier 0.948) | [French methods](docs/french_methods.md), [references](docs/french_rule_references.md) |
| Italian | `rules` | explicit onset rule (`pas.ta`, `in.stra.da.re`, `a.tlɛ.ta`, `pat.to`): 0.994 word accuracy on held-out PhonItalia words (previous table 0.866); `classifier` (0.996) and `counts` (0.951) are shipped as options; the default stays the transparent rule, the gap being mostly PhonItalia's prefix splits | [Italian methods](docs/italian_methods.md), [PhonItalia audit](docs/phonitalia_audit.md), [references](docs/italian_rule_references.md) |
| Dutch | `rules` | Booij's (1995) syllabification rules; chosen for running speech, where the classifier gives ŋ onsets and CELEX morpheme splits (`nat.uur.lijk`). On held-out CELEX Dutch words the classifier scores higher (0.944; rules 0.834, counts 0.832, maximal onset 0.795) and stays available as `method='classifier'`; `maximal_onset` is dutch_syllabifier's output plus Booij's pj tj kj ʋr onsets | [Dutch methods](docs/dutch_methods.md) |
| Spanish | `rules` | explicit onset rule (`a.tle.ta`, `tɾans.poɾ.te`): 0.999 agreement with ESPADA and on Common Voice Spanish; no trained models (no licensed syllabified source) | [Spanish methods](docs/spanish_methods.md) |

Scores are agreement with one source's syllabification conventions (CELEX,
Wiktionary), not universal correctness. Pass `method=` to choose another
method, e.g. `method='pallier'` for French Lexique compatibility.

Source varieties describe coverage. Users decide whether a model suits their
pronunciations; the API does not require a dialect match. Known-phone checks
still apply to the selected inventory.

## Setup

Use Python 3.12 and uv from this repository:

```bash
uv venv .venv --python 3.12
uv sync
.venv/bin/python -m pytest
```

Install this checkout into another uv-managed project with
`uv add /path/to/syllabifier`. No public package release has been made.

## Syllabification

```python
from syllabifier import syllabify, resyllabify_phones, boundary_indices

syllabify(['k', 'a', 's', 'a'], language='es')
# [Syllable(['k', 'a']), Syllable(['s', 'a'])]

boundary_indices(['k', 'a', 's', 'a'], language='es')
# [2]

resyllabify_phones(['p', 'a', 't', 't', 'o'], language='it')
# [['p', 'a', 't'], ['t', 'o']]
```

Input must be a sequence of phone labels or objects with `.label`. A plain
IPA string is rejected. Multi-character phones such as `tʃ`, diphthongs, and
nasal vowels remain atomic. No spelling, stress, or morphology is required.
Explicitly syllabic consonants such as `l̩` can be nuclei in the CELEX profiles.
Separate vowel phones form separate nuclei; use a supported diphthong token
or explicit glide where that is the intended transcription.

Italian geminates provisionally use doubled tokens so a boundary can fall
between them. A single `tː` is not silently expanded. Caller phone objects and
labels are never rewritten, even when lookup accepts an alias.

```python
from syllabifier import ClassifierSyllabifier, CountSyllabifier

model = ClassifierSyllabifier(language='en')
groups = model.syllabify(['k', 'æ', 't'])
starts = model.boundary_indices(['k', 'æ', 't'])

# Equivalent method selection through the shared API:
groups = syllabify(['k', 'æ', 't'], language='en', method='classifier')
groups = syllabify(['k', 'æ', 't'], language='en', method=model)
```

Methods are `rules`, `maximal_onset`, `counts`, `classifier`, and
`pallier` (French only); the default depends on the language (see above), with the classes `RuleSyllabifier`,
`MaximalOnsetSyllabifier`, `CountSyllabifier`, `ClassifierSyllabifier`, and
`PallierSyllabifier`.

| method | splits with | French | English / German | Italian / Spanish |
| --- | --- | --- | --- | --- |
| `rules` | longest onset in the profile's split table (`onsets`) | explicit onset rule | onsets of the CELEX training split | authored tables |
| `maximal_onset` | longest legal onset (`onsets` + `legal_onsets`) | maximum onset principle (`ɛ.ste`) | also rare legal onsets (`p t`) | as `rules` |
| `pallier` | Pallier's rules (Lexique `syll`) | yes | – | – |

On held-out CELEX words `maximal_onset` scores 0.900 (English) and 0.724
(German) word accuracy against 0.904 and 0.726 for `rules`. The count
model only considers boundaries whose onset occurs in its training
counts, and never leaves a syllable after a coda without an onset unless its
training data had such syllables (English and German do; French does not). Unsupported languages, unavailable or malformed
models, and mismatched model languages raise `ConfigurationError`. Unknown
phone labels and missing nuclei raise `ValueError`. There is no fallback to
another language or method.

### Ambisyllabic consonants (experimental, needs review)

Some consonants belong to two syllables. `boundaries()` returns typed
boundaries (`Boundary`, kind `normal` or `ambisyllabic`); a profile's
`ambisyllabic` block says when a consonant is shared, after any method has
placed the boundary:

- `long_consonants`: a length-marked consonant (Italian `tː`, as in Common
  Voice / MAUS) is decided as its short counterpart and marked shared;
- `after_vowels`: a single consonant between vowels after one of these
  short vowels is shared (Dutch: `bɑ.kər`), and so is the first consonant
  of a kept obstruent + liquid onset after one (`mɑ.trɑs`, from the
  profile's `minimal_rhyme`); checked against CELEX's ambisyllabic
  marking, precision 0.917, recall 0.986.

`placement` says where the shared consonant goes in plain output: `first`
(Italian), `second`, or `keep` (Dutch: the method's boundary is unchanged).

```python
from syllabifier import boundaries, syllabify

boundaries(['p', 'a', 'tː', 'o'], language='it')
# [Boundary index 3 | shared 2]
syllables = syllabify(['p', 'a', 'tː', 'o'], language='it')
# [['p', 'a', 'tː'], ['o']]; syllables[1].shared == 'tː'
```

In `boundary_indices()` and `syllabify()` the shared consonant counts in the
first syllable; `Syllable.shared` on the next syllable names it. Doubled
consonants (`t t`) keep an ordinary boundary between them. Whether this works
in practice (e.g. for time-aligned syllables) still needs review.

Every model accepts an optional `profile`, a `LanguageProfile` used instead of
the packaged one, for example to run a freshly trained model from a training
output folder:

```python
import json
from syllabifier import ClassifierSyllabifier, LanguageProfile

folder = '.training-output/de'
profile = LanguageProfile(json.load(open(f'{folder}/de.json')))
weights = json.load(open(f'{folder}/de_classifier.json'))
model = ClassifierSyllabifier('de', weights, profile)
```

German `l̩`, `m̩`, and `n̩` are accepted as nuclei. CELEX German never uses
them, so the German classifier is trained on synthetic copies of training
words in which schwa plus `n`/`l`/`m` after an obstruent is written as the
syllabic consonant, with unchanged boundaries.

## Legality and stored boundaries

```python
from syllabifier import Legality, check_syllabification, is_legal_syllable

verdict = Legality.judge(['k', 'a'], language='es')
assert verdict.ok
result = check_syllabification([['k', 'a'], ['s', 'a']], language='es')
assert result.ok
```

Legality is a separate phonotactic judgment. Findings are `no_nucleus`,
`multiple_nuclei`, `illegal_onset`, and `unlisted_coda`. Unlisted codas are
advisory and do not make a syllable illegal. These tables are not exhaustive
linguistic authorities: CELEX clusters are observed in all accepted CELEX
words; the Romance profiles are provisional authored tables. CELEX profiles
distinguish onsets `rules` may create (`onsets`, from the training
split) from rarer onsets that are only accepted as legal (`legal_onsets`,
such as English `p t`), so with `rules` a word like *captain* is split
`k æ p . t ɪ n`; `maximal_onset` uses both tables (`k æ . p t ɪ n`).

Boundary checking accepts the same `method` selection. `Result.ok` requires
both legal current syllables and boundaries matching that method.
`Result.boundaries_match` exposes agreement separately. Advisory findings
such as unlisted codas do not affect `ok`; they are listed in
`Result.warnings` and appended to `Result.reason`. Results retain
`.current`, `.suggested`, `.input`, `.reason`, `.warnings`, `.uncheckable`,
`.current_groups`, `.suggested_groups`, and `.method`.

## phraser and duck-typed objects

```python
from syllabifier import analyse_word, analyse_phrase, is_valid_phrase

# word.syllables holds syllables with .phones:
result = analyse_word(word, language='en', method='classifier')

# Check a flat phrase, allowing boundaries to move across words:
result = analyse_phrase(phrase, language='en')

# Or keep each word independent (requires phrase.words):
result = analyse_phrase(phrase, language='en', cross_word_boundaries=False)
valid = is_valid_phrase(phrase, language='en', cross_word_boundaries=False)
```

Also available: `analyse_syllable`, `is_valid_syllable`, and `is_valid_word`.
The analysis helpers turn malformed input into falsy uncheckable Results;
configuration errors still raise so an unavailable model cannot masquerade
as bad input. A well-formed syllable with no nucleus receives a failing
legality verdict. It is distinct from an input the wrapper cannot read.
No phraser import is required. Phrase checking only regroups supplied phones;
it does not generate liaison, deletions, or other connected-speech changes.

## Command line

```bash
.venv/bin/python -m syllabifier --language es k a s a
# k a . s a
```

Each phone is a separate shell argument. Quote labels when needed.

## Training and evaluation

English/German/Dutch training needs the adjacent `../celex` checkout and
licensed CELEX-2 data (Baayen, Piepenbrock & Gulikers 1995, *The CELEX
Lexical Database*, CD-ROM, Linguistic Data Consortium, LDC96L14; cite it
with any work based on the CELEX-derived models); French training reads Lexique 3.83 from the ignored `data/lexique/`
folder (or `--lexique-data`). Install training dependencies with
`uv sync --group train`; the train group uses a `../phone_mapper`
checkout (phone tables).
Write to an explicit output directory:

```bash
.venv/bin/python -m syllabifier.training --language en \
    --output .training-output/en
```

See [CELEX audit](docs/celex_audit.md) and
[evaluation results](docs/celex_evaluation.json) for normalization corrections,
source hashes, exclusions, pronunciation variants, split/overlap audits, and
measured scores. Homophones shared across lemmas can occur in different
splits; the audit reports this alongside lemma-disjoint evaluation.
Scores measure agreement with CELEX boundaries, not universal linguistic
correctness. The CLI does not overwrite installed package data by default.

See [Romance profile conventions](docs/romance_profiles.md) for the current
French/Italian/Spanish rules and limitations. Source attribution and the
licences of derived data files are in [NOTICE.md](NOTICE.md).
