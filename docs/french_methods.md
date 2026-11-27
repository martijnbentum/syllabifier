# French methods

Two rule methods and two trainable models. Which
convention French should follow is undecided; the blind annotation in
`docs/annotation/` is meant to decide it. Source audit:
[lexique_audit.md](lexique_audit.md).

| method | what it does |
| --- | --- |
| `rules` (default) | Explicit French onset rule, built into `fr.json` by `scripts/build_french_profile.py`: onsets are one consonant, obstruent + liquid (not `tl dl`), or either + glide; `s` + consonant splits medially; longer clusters keep the longest rule onset (in effect the shortest legal onset, obstruent + liquid as a unit). Closest to Laporte (1992); references and disagreements in [french_rule_references.md](french_rule_references.md). |
| `maximal_onset` | Maximum onset principle: longest onset that can start a French word (`onsets` + `legal_onsets`), so `ɛ.ste`, `ɛk.spʁɛ`. For comparison; matched speakers worst in Goslin & Frauenfelder (2001). |
| `pallier` | Port of Pallier's `syllabation.awk`, the rules that produced Lexique's `syll` (100% agreement on all 70,997 Lexique pronunciations). |
| `counts`, `classifier` | Trainable from Lexique (`--language fr`); not shipped, since they learn Lexique's (Pallier's) convention. |

## Results

Lexique 3.83 test split (7,048 pronunciations, lemma- and
pronunciation-disjoint), agreement with Lexique `syll`:

| method | word accuracy | boundary F1 |
| --- | --- | --- |
| `rules` | 0.982 | 0.991 |
| `pallier` | 1.000 | 1.000 |
| `counts` | 0.983 | 0.991 |
| `classifier` | 0.9997 | 0.9999 |

Common Voice French (33,753 polysyllabic canonical word types, MAUS
transcription), agreement per cluster with the explicit rule. This
measures distance from the rule, not correctness: the rule method scores
1.0 by construction.

| cluster | n | rules | pallier | counts | classifier | MAUS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| single consonant, hiatus, obstruent + liquid | 50,041 | 1.000 | 1.000 | 1.000 | 1.000 | ≥0.997 |
| other two consonants | 6,765 | 1.000 | 0.995 | 1.000 | 0.988 | 0.657 |
| s + consonant | 2,593 | 1.000 | 0.958 | 0.946 | 0.959 | 0.887 |
| consonant + glide | 1,301 | 0.997 | 0.997 | 0.993 | 0.997 | 1.000 |
| three or more consonants | 1,187 | 0.997 | 0.582 | 0.794 | 0.591 | 0.718 |
| obstruent + liquid + glide | 91 | 1.000 | 0.440 | 0.791 | 0.363 | 1.000 |

## Where the conventions differ

- **Pallier/Lexique** split every cluster of three or more consonants
  after its first consonant, also obstruent + liquid + glide: `ɑ̃p.lwa`
  (emploi), `ɛ̃k.ʁwa.jabl` (incroyable), `ɛk.splwa` (exploit).
- **Explicit rule:** `ɑ̃.plwa`, `ɛ̃.kʁwa.jabl`, `ɛks.plwa`.
- **Both** split medial `s` + consonant (`ɛs.pʁi`); the previous hand-written
  profile did not (`ɛ.spʁi`).
- **Classifier on unseen input:** forms without Lexique's schwa get
  boundaries no rule gives (`ka.tʁvɛ̃` quatre-vingts, `do.nʁe` donnerai).
- **Counts, before the onset fix:** left syllables without an onset
  (`debwt.e`). Lexique has no onsetless syllable after a coda, so the count
  model now forbids it for French (`onsetless_after_coda` is 0); English
  and German keep it (about 4% of their CELEX boundaries).
- **MAUS's own syllabification** makes onsets such as `ʁm`, `dm`; it is not
  a usable reference.

## Not handled

- Realized phones (MAUS `MAU` tier): 7.3% of Common Voice word tokens
  fail, mostly clitics without a vowel (`d'`, `j'` realized as `d`, `ʒ`)
  and inserted `ʔ`. Realized, utterance-level syllabification is a later
  step.
- `ʔ`, `θ`, `ð` (MAUS French only) are not in the French profile.

## Model triage of the annotation sheet (not human annotation)

One blind agent (Claude) annotated `docs/annotation/fr_blind.tsv` without
seeing the key, the methods, or this file:
`docs/annotation/fr_model_annotation.tsv`, grouped in
`docs/annotation/fr_triage.tsv`. It does not replace native annotators:
it shares the training data and likely the preferences of the model that
wrote the explicit rule, so agreement with the rule is partly circular.

| group | items | use |
| --- | ---: | --- |
| transcription | 63 | phone string looks wrong; fix or drop before human annotation |
| ambiguous | 24 | medium/low confidence or alternatives; the set for native speakers |
| clear | 213 | one acceptable answer |

Transcription problems are mostly MAUS G2P errors on place and foreign
names (`i` for glide `j` in bief/vienne, spurious `ɥ` after `ɲ` in -igney,
missing vowels, silent letters pronounced), missing `-t-` liaison and
elided `s'`/`n'`. The disagreement sample over-selects such words.

Ambiguous items: `b s` + consonant (obstiné, substance), `v l` after
schwa loss (développe, enveloppe), `d ʒ` / `t s` as affricate or split
(adjudant, schwartzenberg), enchaînement across a hyphen.

On the 213 clear items (sampled mostly where methods disagree), share
matching the agent's answer: rules 0.991, counts 0.836, MAUS 0.624,
pallier 0.531, classifier 0.484. The rules' two misses are compound
boundaries (`ʃɛf.ljø` chef-lieu, `ʁiŋ.wɑ̃` stiring-wendel): morphology the
phone-only rule cannot see.

## French Wiktionary (first pass)

Source: kaikki.org wiktextract dump of fr.wiktionary
(`data/wiktionary/fr-raw-wiktextract-data.jsonl.gz`, 737 MB, sha256
`33c7b73b…`, CC BY-SA), extracted by `scripts/extract_wiktionary_fr.py`
to `data/wiktionary/fr_wiktionary.tsv` (word, lemma, pos, ipa; 1,851,369
rows). Loader: `syllabifier/training/wiktionary.py`; training:
`python -m syllabifier.training --language fr --source wiktionary`
(base-word entries only).

Cleaning (first pass; the symbol mapping moves to phone_mapper once its
French tables are final): phonemic `\…\` only; multiword entries,
optional sounds `(ə)`, syllables without exactly one vowel and unknown
symbols (`ʎ`, `h`, nasal `ã ẽ õ`, `ɪ ʊ`, …) excluded; stress and length
removed; `g r ʀ ɑ` → `ɡ ʁ ʁ a`; tie-bar affricates split.

| | all | base words | inflected forms |
| --- | ---: | ---: | ---: |
| accepted rows | 1,662,875 | 266,801 | 1,396,074 |
| distinct pronunciations | 750,748 | 209,673 | 696,214 |
| conflicting syllabifications | 1,961 | 446 | 1,002 |

79% of rows are inflected forms, probably generated from the base word;
they can follow another convention than the base word (développés
`de.vlɔ.pe`, développer `dɛv.lɔ.pe`). Results below use base words.

Wiktionary's convention is close to Dell (1995): one coda consonant in
longer clusters (`ɛk.spʁɛ`, `ɔp.sti.ne`), obstruent + liquid + glide kept
(`ɑ̃.plwa`), `s` + consonant split (`ɛs.pʁi`), sibilant + liquid split;
but `a.tlɛt` and `dɛv.lɔ.pe`.

Agreement with Wiktionary on held-out base words (21,017, word accuracy):

| method | word | other 2 C | s + C | 3+ C | obstr. + liquid + glide |
| --- | ---: | ---: | ---: | ---: | ---: |
| `rules` | 0.954 | 0.961 | 0.861 | 0.825 | 0.906 |
| `pallier` | 0.948 | 0.958 | 0.841 | 0.793 | 0.340 |
| `maximal_onset` | 0.900 | 0.867 | 0.559 | 0.863 | 0.906 |
| counts, trained on Wiktionary | 0.931 | 0.951 | 0.663 | 0.882 | 0.774 |
| classifier, trained on Wiktionary | 0.965 | 0.969 | 0.888 | 0.890 | 0.906 |

Of the hand-written methods, `rules` agrees best; Wiktionary and the rules
differ mainly on longer clusters (Wiktionary follows Dell's one-consonant
coda, the speakers in Goslin & Frauenfelder 2001 did not). The
Wiktionary-trained classifier learns that convention. About 4% of
obstruent + liquid and 0.4% of single-consonant boundaries disagree with
every method; not yet inspected (editor variation, compounds).
