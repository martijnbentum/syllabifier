# Italian onset rule: references and check

The Italian rule (`scripts/build_italian_profile.py`,
method `rules`, the default) against published descriptions of Italian
syllabification, the one experiment with speakers we could read, and
PhonItalia. "Read" means the source text itself was read; "secondary"
means only another text's description of it was available.

## References

1. Goslin, J., Galluzzi, C., & Romani, C. (2014). PhonItalia: a
   phonological lexicon for Italian. *Behavior Research Methods*, 46,
   872–886. https://doi.org/10.3758/s13428-013-0400-8 — data **read**
   (`docs/phonitalia_audit.md`); the paper's description of how boundaries
   were assigned **not read** (open copy not found).
2. McCrary, K. M. (2004). *Reassessing the role of the syllable in Italian
   phonology: An experimental study of consonant cluster syllabification,
   definite article allomorphy and segment duration*. PhD dissertation,
   UCLA (book: McCrary Kambourakis 2006, Routledge) — **secondary**: Task 1
   results table as reproduced in MIT OCW 24.961 (Fall 2014), Lecture 20:
   Italian speakers divided disyllables; proportion of tautosyllabic
   (onset) responses: stop + liquid .88; s + stop .59; tl .59; s + liquid
   .55; s + nasal .41; stop + s .35; stop + nasal .35; stop + stop .33;
   ts .31; ft .29; bn .28; GM .27; fn .27; nasal + C .08; liquid + C .05.
3. Hermes, A., Mücke, D., & Grice, M. (2013). Gestural coordination of
   Italian word-initial clusters: the case of 'impure s'. *Phonology*,
   30, 1–25. https://doi.org/10.1017/S095267571300002X — **read**
   (abstract, introduction): in *spina* the /p/ patterns like single /p/
   in *Pina*, unlike /p r/; "evidence against [/s/] being part of a
   syllable onset". Summarises the evidence for heterosyllabic /sC/:
   article *lo* (lo sport, lo stipendio), no syntactic doubling of /s/
   (città sporca), Old Italian vowel epenthesis.
4. Repetti, L. (2020). The masculine singular definite article in
   Italian: the role of the syllable. *Italian Journal of Linguistics*,
   https://doi.org/10.26346/1120-2726-164 — **read** (sections 2–3):
   "widespread agreement that Italian tends toward heterosyllabicity of
   /sC/ (Hermes et al. 2013, Krämer 2009, Loporcaro 1999, Marotta 1995,
   Morelli 1999, Nespor 1993, etc.)"; short stressed vowel before /sC/ as
   before sonorant + obstruent, long before obstruent + approximant; /s/
   not lengthened in syntactic doubling. 'Inherently long' consonants
   /ʃ ɲ ʎ t͡s d͡z/ are long between vowels.
5. Bertinetto, P. M. (2004). On the undecidable syllabification of /sC/
   clusters in Italian: converging experimental evidence. *Rivista di
   Linguistica*, 16, 349–372 — **read in full** (local copy). Reviews his
   own experiments with Italian speakers:
   - preferred division (1977): university students near random for
     /sC/; children follow spelling (pa-sta); /tl/ tautosyllabic
     (`a.tlɛ.ta`), /tm/ heterosyllabic (`at.mo…`) (p. 352–353);
   - language game (1987): /sC/ significantly tautosyllabic, unlike
     sonorant + obstruent; /tl/ favours the tautosyllabic answer (p. 355,
     fn. 10);
   - repetition/substitution (1995): /sC/ between obstruent + liquid and
     liquid + obstruent, closer to the latter in experiment I and to the
     former in experiment II (Tables 1–2);
   - /ul/ substitution (1998): /sC/ like obstruent + liquid (82.5% kept
     together vs 90% OL, 26% nasal + obstruent; Table 3);
   - vowel duration: most speakers shorten the stressed vowel before /sC/
     (as before heterosyllabic clusters), not all; /s/ does not lengthen
     like a coda consonant (p. 362–363);
   - triconsonantal clusters favour /sC/ as onset (`per.spi.ka.t͡ʃe`) and
     prefix boundaries are respected (`an.ti.spa.sti.ko`) (fn. 7);
   - geminates: heterosyllabic, "generally agreed upon" (fn. 11).
   Conclusion: /sC/ syllabification is "undecidable even by native
   speakers themselves" (fn. 5); speakers follow different strategies.
   Bertinetto (1999), the theoretical companion, is cited via 3, 4.

Not accessible here: McCrary (2004) itself (paywalled), Bertinetto (1999),
the PhonItalia paper.

## Rule versus references

| rule decision | example | theory (3, 4) | speakers (2) | PhonItalia (1) | status |
| --- | --- | --- | --- | --- | --- |
| single consonant starts the syllable | `pa.ne` | all | | yes | agrees |
| obstruent + liquid is an onset | `pa.dre` | all | .88 | yes | agrees |
| geminates split | `pat.to` | first half is a coda (3, 4) | not tested | yes | agrees |
| inherently long `ʃ ɲ ʎ t͡s d͡z` written double and split | `oɲ.ɲi` | long between vowels (4) | | yes (doubled) | agrees |
| `s` + consonant splits after a vowel | `pas.ta` | heterosyllabic (3, 4: wide agreement) | .59 onset (2); undecidable, varies by task and speaker (5) | yes (`ab.bas.tan.za`) | agrees with theory and PhonItalia; speakers undecided |
| `s` + consonant starts the syllable after a consonant (max_coda 1) | `in.stra.da.re`, `aw.stɛ.ra` | Dell-style one-consonant coda | triconsonantal clusters favour `per.spi…` (5) | yes (`in.stra…`, `su.per.sti.te`) except `ks` + C (`ɛks.tra`) | agrees with speakers and PhonItalia; `ɛk.stra` differs from PhonItalia (93 words) |
| `s` + liquid / nasal splits | `ɡas.li.ni` | heterosyllabic (lo + sm, sl) | .55 / .41 | yes | agrees |
| stop + `s`, stop + nasal, stop + stop split | `ap.si.de`, `ɛt.na`, `at.to` | | .27–.35 onset (mostly split) | yes | agrees |
| `tl`, `dl` are onsets | `a.tlɛ.ta` | | .59 onset (2); tautosyllabic in division task and language game (5) | keeps (34/34) | agrees (French splits tl) |
| consonant + glide is an onset | `a.dja` | | not tested | yes | agrees |
| other longer clusters: shortest rule onset | `as.tra`, `in.tra`, `ak.kwjɛ.ta` | | not tested | yes | agrees |
| compounds and prefixes ignored | `an.tis.pɔrt` | | | respected (`an.ti.spɔrt`) | **disagrees with PhonItalia**: phone-only rule |

Agreement with PhonItalia: 99.3% of 90,485 pronunciations (word accuracy;
boundary F1 0.998; 99.4% on the held-out test split). The previous
hand-written profile (`pa.sta`): 85.7%; the rule without `tl` and without
the coda limit: 99.1%. Remaining differences: prefixes and compounds
(bio.sfera, aero.scalo, anti.sport, sub.alpina, sud.ovest) and `ks` + C
(`ɛks.tra` in PhonItalia).

Decisions: `tl`/`dl` are Italian onsets; Italian
uses at most one coda consonant (profile `max_coda: 1`).

## Open points

1. `s` + consonant after a vowel: theory and PhonItalia say split;
   speakers are undecided (5). A probabilistic treatment would fit
   Bertinetto's conclusion; the rule gives one answer.
2. `ks` + consonant: the coda limit gives `ɛk.stra`, PhonItalia `ɛks.tra`;
   no Italian speaker data.
3. Geminates as one long phone (`tː`) in Common Voice input: marked
   ambisyllabic (shared by both syllables), following the standard
   analysis of geminates as one consonant linked to two syllables (Hayes
   1989; Payne 2005: "usually considered ambisyllabic"). Experimental;
   needs review in practice.
