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
   https://doi.org/10.1177/00238309010440040101 — **not read** (restricted);
   journal version of 1.
3. Laporte, É. (1992). Phonetic syllables in French: combinatorics,
   structure and formal definitions. *Acta Linguistica Hungarica*, 41
   (1–4), 175–189 (year and title as on Laporte's publication list,
   http://igm.univ-mlv.fr/~laporte/publi_en.html; 1 cites it as 1993) —
   **secondary** (via 1): "divides consonant clusters just before
   last consonant in clusters, disallowing segmentation of OBLI [obstruent +
   liquid] clusters"; extase `ɛks.taz`, admettre `ad.mɛtʁ`.
4. Dell, F. (1995). Consonant clusters and phonological syllables in French.
   *Lingua*, 95, 5–26. https://doi.org/10.1016/0024-3841(95)90099-3 —
   **read in full** (local copy). Points used below:
   - OBLI is "the set /pl, pr, bl, br, fl, fr, vl, vr, tr, dr, kl, kr, gl,
     gr/, i.e. any sequence of an obstruent and a liquid except those
     sequences in which both segments are coronal and those where the first
     segment is a coronal fricative" (p. 7). Glides are not counted as
     consonants.
   - Syllabification (p. 14): "(3a) a prevocalic consonant is tautosyllabic
     with the following vowel; (3b) in an OBLI cluster the two consonants
     are tautosyllabic; (3c) a postvocalic consonant is tautosyllabic with
     the preceding vowel, provided no conflict arises with a and b above."
     Examples: `a.vril`, `ins.truc.teur`, `at.las`.
   - "(4) In French a coda contains at most one consonant" (p. 16), giving
     `ɔp.sti.ne` (obstiné), `ɛk.stʁa` (extra), `ɛk.spʁɛ` (exprès). Medial
     clusters of three or more consonants are one coda consonant plus a
     word-initial-type onset (OBLI, s + stop, s + OBLI).
   - Rare word-initial clusters (vl, ts, tʃ, dz, dʒ, ps, pn, …) are
     "deviant" onsets (p. 11).
   - Generalizations hold for 'words': outer prefixes (post-, ex-, trans-,
     re-, anti-) and compound members are separate 'words' (porte-bagages
     has medial `rtb`, not a coda + legal onset) (p. 9).
   - Mentions Plénat's proposal that obstruent + obstruent may also be
     parsed V.OOV (`a.ksɛ`), and rejects it (p. 16).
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

Not accessible to automated retrieval: Goslin & Frauenfelder
(2001) (UNIGE file is "Restricted"; SAGE refused), Laporte (1992) (no
online copy found), Côté, "French" (handbook chapter, UNIL repository
behind a CAPTCHA).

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
| one consonant between vowels starts the next syllable | `ka.do` | 1 (>99% of speakers), 3, 4 (3a), 5 | agrees |
| obstruent + liquid is an onset | `ta.bl…`, `a.pʁi` | 1, 3, 4 (3b), 5, 6 | agrees |
| `tl`, `dl` are not onsets | `at.las` | 4 (both coronal; `at.las`), 5 | agrees |
| `vʁ` is an onset | `a.vʁil` | 3, 4 (`a.vril`), 5; 1: speakers split `/vr/` | agrees with the theories; **disagrees** with the speakers in 1 |
| `vl` is not an onset | `dev.lɔ.pe` | 4 lists `vl` in OBLI; 5 keeps `vl` | **disagrees** with 4 and 5 |
| sibilant + liquid (`sl zl ʃl ʒl sʁ`) is not an onset | `le.ʒis.la.tif` | 4 (coronal fricative first: not OBLI) | agrees with 4; disagrees with 5 |
| other two-consonant clusters split | `kos.tym`, `aʁ.dɑ̃` | 1, 3, 4 (3c), 5, 6 | agrees |
| medial `s` + consonant splits | `ɛs.pʁi`, `kas.tɔʁ` | 3, 4 (3c), 5 | agrees |
| three or more consonants: longest legal onset, so the coda may hold two consonants | `ɛks.taz`, `ɛks.plwa` | 3 (`ɛks.taz`); speakers in 1 side with 3 against 4 on `kst` | agrees with 3 and the speakers; **disagrees** with 4 (4) and 5 (one coda consonant: `ɛk.stʁa`, `ɛk.splwa`) |
| consonant + glide is an onset | `mu.ʃwaʁ`, `ta.twe` | 5 | agrees with 5; 4 does not count glides as consonants |
| obstruent + liquid + glide: boundary before the obstruent | `ɑ̃.plwa`, `ɛ̃.kʁwa.jabl` | 4 (3b: OBLI is never split); 5 splits it (`ɑ̃p.lwa`) | agrees with 4; disagrees with 5 |
| word-initial-only clusters (`st ps pn`) never split a two-consonant cluster | `ɛ̃s.tɑ̃` | 4 (3c); 1: maximal onset over word-initial onsets matches speakers worst | agrees |
| affricates `tʃ dʒ ts dz` split | `byd.ʒɛ` | 4 (rare word-initial clusters, not OBLI, so 3c applies) | agrees with 4 |
| compounds and outer prefixes are not treated separately | `ʃɛ.fljø` (chef-lieu) | 4 (separate 'words') | **disagrees** with 4; the rule sees phones only |

Overall: on two-consonant clusters the rule is Dell's (3a–c); on longer
clusters it follows Laporte and the speakers in 1 rather than Dell's
one-consonant coda.

## What Dell settles

1. `vl`: **settled against the rule.** Dell lists `vl` in OBLI (as does
   Pallier), so `de.vlɔ.pe`. The rule's exclusion of `vl` has no support;
   it should become an onset.
2. Sibilant + liquid: **settled for the rule.** Dell excludes clusters
   whose first segment is a coronal fricative, so `le.ʒis.la.tif`; Pallier
   is the outlier.
3. `tl`, `dl`: **settled for the rule** (`at.las`).
4. Obstruent + liquid + glide: **supports the rule.** By (3b) an OBLI
   cluster is never split, so `ɑ̃p.lwa` (Pallier) is excluded; Dell does
   not discuss where the glide belongs, but the boundary falls before the
   obstruent either way.
5. Affricates: **supports the rule** (split, as any non-OBLI cluster).
6. Coda size: **not settled; Dell disagrees with the rule.** Dell's (4)
   allows one coda consonant (`ɛk.stʁa`, `ɔp.sti.ne`); Laporte and the
   speakers in 1 (`kst`) put two consonants in the coda (`ɛks.taz`). Theory
   and the only human data point differ; this is the `ks` + consonant
   question on the annotation sheet.
7. `vʁ`: **not settled.** Dell, Laporte and Pallier keep it as an onset
   (`a.vril`), the speakers in 1 split it. The rule follows the theories.
8. Morphology: Dell's generalizations hold per 'word', with compounds and
   outer prefixes as separate 'words'. The rule, working on phones only,
   cannot do this (`chef-lieu`, `post-scolaire`); out of scope unless
   word-internal boundaries are passed in.

Not modelled: vowel aperture and ambisyllabicity (6).
