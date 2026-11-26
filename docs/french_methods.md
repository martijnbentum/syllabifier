# French methods

Two rule methods and two trainable models. Which
convention French should follow is undecided; the blind annotation in
`docs/annotation/` is meant to decide it. Source audit:
[lexique_audit.md](lexique_audit.md).

| method | what it does |
| --- | --- |
| `maximal_onset` (default) | Explicit French onset rule, built into `fr.json` by `scripts/build_french_profile.py`: onsets are one consonant, obstruent + liquid (not `tl dl vl`), or either + glide; `s` + consonant splits medially; longer clusters keep the longest legal onset. |
| `pallier` | Port of Pallier's `syllabation.awk`, the rules that produced Lexique's `syll` (100% agreement on all 70,997 Lexique pronunciations). |
| `counts`, `classifier` | Trainable from Lexique (`--language fr`); not shipped, since they learn Lexique's (Pallier's) convention. |

## Results

Lexique 3.83 test split (7,048 pronunciations, lemma- and
pronunciation-disjoint), agreement with Lexique `syll`:

| method | word accuracy | boundary F1 |
| --- | --- | --- |
| rules (`maximal_onset`) | 0.982 | 0.991 |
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
