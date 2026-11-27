# French onset rule: references and check

The explicit French rule (`scripts/build_french_profile.py`,
method `rules`, the default) against published descriptions of French
syllabification and the one study with native speakers. "Read" means the
source text itself was read; "secondary" means only another paper's
description of it was available.

## References

1. Goslin, J., & Frauenfelder, U. H. (2001). A comparison of theoretical and
   human syllabification. *Language and Speech*, 44(4), 409–436.
   https://doi.org/10.1177/00238309010440040101 — **read in full** (local
   copy). Five French procedures (Dell, Laporte, Coursil, Peereman,
   maximal onset) compared on BDLex and with 22 native speakers repeating
   the first (condition 1) or second (condition 2) syllable of nonwords
   (57 clusters and singletons, 13% of BDLex's 431 types). Condition 2 is
   the more consistent and is used as the reference.
   - Speakers: "single consonant onsets, apart from the case of
     obstruent-liquid clusters, which are considered as a single
     indivisible unit" (abstract). Laporte matches every reference
     segmentation; Dell differs only on plosive + fricative + plosive
     (p. 428). The authors propose this as a "Minimum Allowable Onset
     Principle" (p. 432).
   - Clusters used below (Appendix B–C, condition 2 / condition 1):
     `vr` `.vr` 75% / `v.r` 55% (reference `.vr`, p. 428); `zl` `z.l`
     85% / 97%; `st` `s.t` 86% / 90%; `sf` `s.f` 92%; `ks` `k.s` 64%
     (condition 1 not significant); `ps` `p.s` 57%; `gz` `g.z` 70%; `ksp`
     `ks.p` 94% / 73%; `kst` `ks.t` 82% / 63%; `rbl`, `rdr`, `ngl`, `ngr`
     `C.CL` ≥98%.
   - Glides were not tested ("association with the syllable nucleus",
     p. 422); `tl`, `dl` were not tested (p. 428). Plosive + fricative
     clusters are the least consistent (63.6%, p. 427).
2. Goslin, J., Content, A., Goldman, J.-P., & Frauenfelder, U. H. (1999).
   Human and machine syllabification in French: A comparison. *Proceedings
   of the 2nd Linguistic Studies Workshop*, Nantes.
   https://archive-ouverte.unige.ch/unige:83127 — **read**; preliminary
   version of 1 (reports `/vr/` as Laporte's miss; 1 resolves it as `.vr`).
3. Dell, F. (1995). Consonant clusters and phonological syllables in French.
   *Lingua*, 95, 5–26. https://doi.org/10.1016/0024-3841(95)90099-3 —
   **read in full** (local copy).
   - OBLI is "the set /pl, pr, bl, br, fl, fr, vl, vr, tr, dr, kl, kr, gl,
     gr/, i.e. any sequence of an obstruent and a liquid except those
     sequences in which both segments are coronal and those where the first
     segment is a coronal fricative" (p. 7). Glides are not counted as
     consonants.
   - "(3a) a prevocalic consonant is tautosyllabic with the following
     vowel; (3b) in an OBLI cluster the two consonants are tautosyllabic;
     (3c) a postvocalic consonant is tautosyllabic with the preceding vowel,
     provided no conflict arises with a and b above" (p. 14): `a.vril`,
     `ins.truc.teur`, `at.las`.
   - "(4) In French a coda contains at most one consonant" (p. 16):
     `ɔp.sti.ne`, `ɛk.stʁa`, `ɛk.spʁɛ`.
   - Rare word-initial clusters (vl, ts, tʃ, dz, dʒ, ps, pn, …) are
     "deviant" onsets (p. 11). Compound members and outer prefixes (post-,
     ex-, trans-, re-, anti-) are separate 'words' (p. 9).
   - 1 (p. 415–416) restates Dell as a procedure: split after the
     postvocalic consonant, except before an OBLI cluster, a single
     consonant, or a consonant followed by a glide.
4. Laporte, É. (1992). Phonetic syllables in French: combinatorics,
   structure and formal definitions. *Acta Linguistica Hungarica*, 41
   (1–4), 175–189 (year and title as on Laporte's publication list; 1 and
   2 cite it as 1993) — **secondary** (via 1, p. 416): "(i) If a medial
   consonant cluster contains /p/, /t/, /k/, /b/, /d/, /g/, /f/, or /v/
   followed by /l/ or /r/ it is treated as a single inseparable symbol.
   (ii) Divide the cluster before the last symbol that is not a glide."
   Unlike Dell, `tl` and `dl` are tautosyllabic.
5. Pallier, C. (1999, updated 2004). Syllabation des représentations
   phonétiques de Brulex et de Lexique.
   https://pallier.org/extra/syllabif/syllabation.html and
   `syllabation.awk` — **read**. Based "essentiellement sur nos intuitions
   personnelles", follows Pulgram, at most one coda consonant; obstruent +
   liquid with C1 = `p k b ɡ f s ʃ v z ʒ`, plus `tʁ`, `dʁ`.
7. Goslin, J., & Floccia, C. (2007). Comparing French syllabification in
   preliterate children and adults. *Applied Psycholinguistics*, 28(2),
   341–367. https://doi.org/10.1017/S0142716407070178 — **read** (local
   copy). Pause insertion on 128 real words with 49 two-consonant clusters,
   147 adults and 136 preliterate 4–5-year-olds (Appendix A).
   - Both groups: "/VC-CV/ segmentation for non-OBLI clusters, and /V-CCV/
     for OBLI clusters" (p. 361), so the pattern is not learned from
     spelling. Includes `vr` as OBLI in real words (avril, couvrir,
     ouvrir, livret), `s` + stop (espace, castor, rester), `rʒ`, `rl`.
   - Exceptions only in adults: `gz`, `ks`, `tʃ` get many `.CC` and `CC.`
     responses, attributed to spelling (x in taxi, exact) and the foreign
     origin of `tʃ`; children split them (p. 351, 355).
   - Consistency: obstruent + liquid 99.3%, liquid-first 96%, clusters
     without a liquid 88.2% (adults, p. 361). No effect of morphological
     boundaries or word frequency.
   - Not tested: clusters of three or more, glides, `tl`/`dl`/`vl`.
6. Goslin, J. (2002). *A comparison of theoretical and human
   syllabification*. PhD thesis, University of Sheffield.
   https://tecfa.unige.ch/perso/goslin/publications/thesis_goslin.html —
   **abstract read**: minimal legal onsets except obstruent + liquid; open
   vowels favour closed syllables; ambisyllabicity.

Not accessible: Laporte (1992) itself; Côté, "French" (CAPTCHA).

## Rule versus references

| rule decision | example | theories (3 Dell, 4 Laporte, 5 Pallier) | speakers (1) | status |
| --- | --- | --- | --- | --- |
| single consonant starts the next syllable | `ka.do` | 3, 4, 5 | >99% | agrees |
| obstruent + liquid is an onset | `a.pʁi` | 3, 4, 5 | `gr br gl` ≥91% | agrees |
| `vʁ` is an onset | `a.vʁil` | 3 (`a.vril`), 4, 5 | `.vr` 75% (reference); 7: OBLI in real words (avril, ouvrir) | agrees |
| `vl` is an onset (changed after this check) | `de.vlɔ.pe` | 3, 4, 5 | not tested | agrees |
| `tl`, `dl` are not onsets | `at.las` | 3, 5 split; 4 keeps them | not tested | agrees with 3, 5; disagrees with 4 |
| sibilant + liquid is not an onset | `le.ʒis.la.tif` | 3 splits; 5 keeps | `zl` → `z.l` 85% | agrees with 3 and speakers |
| other two-consonant clusters split | `aʁ.dɑ̃`, `ad.mi` | 3, 4, 5 | ≥83% for most | agrees |
| medial `s` + consonant splits | `ɛs.pʁi` | 3, 4, 5 | `st` 86%, `sf` 92%; 7: `sk sp st` split | agrees |
| plosive + fricative splits | `tak.se`, `ɔp.se` | 3, 4, 5 | `ks` 64%, `ps` 57%, `gz` 70%; 7: children split `ks gz`, adults inconsistent (spelling) | agrees |
| three or more consonants: longest legal onset, coda may hold two | `ɛks.taz`, `ɛks.plwa` | 4; 3 and 5 allow one coda consonant (`ɛk.staz`) | `ksp` 94%, `kst` 82% two-consonant coda | agrees with 4 and speakers; disagrees with 3, 5 |
| liquid/nasal + obstruent + liquid | `aʁ.bʁ…`, `ɑ̃.ɡl…` | 3, 4, 5 | ≥98% | agrees |
| consonant + glide is an onset | `mu.ʃwaʁ` | 3 (via 1), 4 (glides skipped), 5 | not tested | agrees |
| obstruent + liquid + glide: boundary before the obstruent | `ɑ̃.plwa` | 3 (OBLI never split), 4 (glides skipped); 5 splits (`ɑ̃p.lwa`) | not tested | agrees with 3, 4 |
| affricates `tʃ dʒ ts dz` split | `byd.ʒɛ` | 3 (not OBLI); 4 implied | 7: children split `tʃ` (atchoum, scotcher); adults inconsistent | agrees |
| word-initial-only clusters never split | `ɛ̃s.tɑ̃` | 3, 4; maximal onset is the worst match with speakers in 1 | | agrees |
| compounds and prefixes ignored | `ʃɛ.fljø` | 3 treats them as separate 'words' | | **disagrees with 3** |

The rule is in effect Laporte's procedure (minimum onset, obstruent + liquid
kept together, glides attached to the onset), except for `tl`, `dl` (split, with Dell and Pallier).

## Outcome per point

1. `vl`: **was against the rule.** Dell, Laporte and Pallier all count
   `vl` as an onset (`de.vlɔ.pe`); the rule now does too.
2. `vʁ`: **for the rule.** All three theories, and the speakers' reference
   segmentation (75%). The 1999 report of a split was condition 1 only.
3. Sibilant + liquid: **for the rule.** Dell and the speakers (`z.l` 85%);
   Pallier is the outlier.
4. `tl`, `dl`: **mostly for the rule.** Dell (with an argument from L + tl
   clusters, p. 16–17) and Pallier split; Laporte does not; no speaker
   data.
5. Coda size: **for the rule.** Speakers put two consonants in the coda
   (`ks.p` 94%, `ks.t` 82%), with Laporte and against Dell's (4) and
   Pallier. Evidence covers `ksp` and `kst` only.
6. Obstruent + liquid + glide: **for the rule** (Dell's 3b, Laporte's
   glide clause); Pallier is the outlier; no speaker data.
7. Affricates: **for the rule** (Dell); no speaker data.
8. Plosive + fricative (`ks ps gz`) and `tʃ`: the rule agrees with the
   speakers' majority and with preliterate children (7); adult
   inconsistency is attributed to spelling. Keep on the annotation sheet.
9. Morphology: out of scope for a phone-only rule (Dell's 'words').

Not modelled: vowel aperture (1, p. 432; 6) and ambisyllabicity.
