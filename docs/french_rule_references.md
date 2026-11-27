# French onset rule: references and check

The explicit French rule (`scripts/build_french_profile.py`,
default `maximal_onset` for `fr`) against published descriptions of French
syllabification. "Read" means the source text itself was read; "secondary"
means only another paper's description of it was available.

## References

1. Goslin, J., Content, A., Goldman, J.-P., & Frauenfelder, U. H. (1999).
   Human and machine syllabification in French: A comparison. *Proceedings
   of the 2nd Linguistic Studies Workshop (Journées d'Études Linguistiques)*,
   Nantes. https://archive-ouverte.unige.ch/unige:83127 — **read in full**.
   Compares five algorithms on the BDLEX lexicon and with 22 native French
   speakers (nonword syllable repetition).
2. Goslin, J., & Frauenfelder, U. H. (2001). A comparison of theoretical and
   human syllabification. *Language and Speech*, 44(4), 409–436.
   https://doi.org/10.1177/00238309010440040101 — **not read** (publisher
   page refused access); journal version of 1. Search summaries of its
   abstract: phonotactic procedures beat sonority ones; speakers prefer
   single-consonant onsets except obstruent + liquid, kept together.
3. Laporte, É. (1992). Phonetic syllables in French: combinatorics,
   structure and formal definitions. *Acta Linguistica Hungarica*, 41
   (1–4), 175–189 (year and title as on Laporte's publication list,
   http://igm.univ-mlv.fr/~laporte/publi_en.html; 1 cites it as 1993) —
   **secondary** (via 1): "divides consonant clusters just before
   last consonant in clusters, disallowing segmentation of OBLI [obstruent +
   liquid] clusters"; extase `ɛks.taz`, admettre `ad.mɛtʁ`.
4. Dell, F. (1995). Consonant clusters and phonological syllables in French.
   *Lingua*, 95, 5–26 — **secondary** (via 1): "allows no more than one
   consonant in the coda of non-final syllables but considers only part of
   the OBstruent LIquid clusters (OBLI) class as indivisible onset
   clusters"; extase `ɛk.staz`.
5. Pallier, C. (1999, updated 2004). Syllabation des représentations
   phonétiques de Brulex et de Lexique.
   https://pallier.org/extra/syllabif/syllabation.html — **read**; and
   `syllabation.awk` (openlexicon, `scripts/french-syllabation`) — **read**.
   States the choice rests "essentiellement sur nos intuitions
   personnelles", follows Pulgram on its examples, at most one coda
   consonant in non-final syllables; cites Laeufer (1992) and Pallier
   (1994), not Dell or Laporte.
6. Goslin, J. (2002). *A comparison of theoretical and human
   syllabification*. PhD thesis, Department of Computer Science,
   University of Sheffield.
   https://tecfa.unige.ch/perso/goslin/publications/thesis_goslin.html —
   **abstract read**: speakers give "preference ... to minimal legal
   syllable onsets, excepting OBLI clusters, which are tautosyllabic";
   vowel aperture also matters ("an open vowel inducing closed syllables,
   and vice versa"); a consonant is often ambisyllabic when a legal onset
   could start before it.

Not accessible to automated retrieval, needs institutional
access: Dell (1995) (ScienceDirect refused; ResearchGate/Academia copies
need a login), Goslin & Frauenfelder (2001) (UNIGE file
`Goslin_UF_01.pdf` is "Restricted"; SAGE refused), Laporte (1992) (no
online copy found), and Côté, "French" (handbook chapter, UNIL
repository behind a CAPTCHA).

Findings of 1 used below: speakers agree with Laporte on 97.9% of cluster
types and with Dell on 95.7%; with maximal onset (longest onset that
occurs word-initially) on only 78.3%. Dell's misses are plosive + fricative
+ plosive clusters (e.g. `kst`); Laporte's only miss is `/vr/`, which the
speakers did not keep as an onset. Speakers were least consistent on
plosive + liquid, fricative + plosive, fricative + liquid and plosive +
fricative clusters.

## Rule versus references

| rule decision | example | references | status |
| --- | --- | --- | --- |
| one consonant between vowels starts the next syllable | `ka.do` | 1 (>99% of speakers), 3, 4, 5 | agrees |
| obstruent + liquid is an onset | `ta.bl…`, `a.pʁi` | 1, 2, 3, 5, 6 | agrees |
| `tl`, `dl` are not onsets | `at.las` | 5 (atlas `at-las`) | agrees with 5; not covered by 1–4 |
| `vʁ` is an onset | `u.vʁiʁ` | 1: speakers split `/vr/` | **disagrees** with the speakers in 1; agrees with 3, 5 |
| `vl` is not an onset | `dev.lɔ.pe` | 5 keeps `vl` (`v` is in its C1 class) | **disagrees** with 5; not covered by 1–4 |
| sibilant + liquid (`sl zl ʃl ʒl sʁ`) is not an onset | `le.ʒis.la.tif` | 5 keeps them (`s z ʃ ʒ` are in C1); 3 and 4 say "obstruent + liquid" without listing members | **disagrees** with 5; unclear for 3, 4 |
| other two-consonant clusters split | `kos.tym`, `aʁ.dɑ̃` | 1, 3, 4, 5, 6 (minimal onsets) | agrees |
| medial `s` + consonant splits | `ɛs.pʁi`, `kas.tɔʁ` | 3, 4, 5 | agrees |
| three or more consonants: boundary before the longest legal onset, so the coda may hold two consonants | `ɛks.taz`, `ɛks.plwa` | 3 (`ɛks.taz`); speakers in 1 side with 3 against 4 on `kst` | agrees with 3 and the speakers; **disagrees** with 4 and 5 (one coda consonant: `ɛk.staz`, `ɛk.splwa`) |
| consonant + glide is an onset | `mu.ʃwaʁ`, `ta.twe` | 5 | agrees with 5; not covered by 1–4 |
| obstruent + liquid + glide is an onset | `ɑ̃.plwa`, `ɛ̃.kʁwa.jabl` | 5 splits after the first consonant (`ɑ̃p.lwa`) | **disagrees** with 5; no other source |
| word-initial-only clusters (`st ps pn`) never split a word | `ɛ̃s.tɑ̃` | 1: maximal onset over word-initial onsets matches speakers worst | agrees |
| affricates `tʃ dʒ ts dz` split | `by.dʒɛ` → `byd.ʒɛ` | none | **no source** |

Overall the rule is closest to Laporte (1993) as described in 1, extended
with glides. That is also the procedure that matched speakers best.

## Disagreements and gaps to resolve

1. `vʁ`: the one cluster where speakers in 1 departed from Laporte, and
   the rule follows Laporte (`u.vʁiʁ`, `ɛ̃.vʁe`). Common in real words, so
   worth checking with native speakers.
2. `vl` and sibilant + liquid: the rule splits them, Pallier keeps them
   together. Dell's "only part of the OBLI class" may refer to exactly
   these, but that needs Dell (1995) itself.
3. Obstruent + liquid + glide (`plw`, `kʁw`, `tʁw`): the rule keeps the
   whole cluster; the only source covering it (Pallier) splits it. No
   human data.
4. Two-consonant codas before longer clusters (`ɛks.p…` vs `ɛk.sp…`):
   supported by Laporte and the speakers' `kst` result, against Dell and
   Pallier. The human evidence covers plosive + fricative + plosive only.
5. Affricates: no source; the rule splits them like other clusters.
6. Not read directly: Dell (1995), Laporte (1992), and the 2001 journal
   article (see "Not accessible" above). Reading Dell is most useful
   (points 2 and 4): which obstruent + liquid clusters he excludes, and
   his one-consonant coda limit.
7. Not modelled: vowel aperture and ambisyllabicity (6). The rule gives
   one boundary per cluster regardless of the vowels.

These are the same clusters the blind model triage marked ambiguous
(`docs/french_methods.md`), and they belong on the native-speaker sheet.
