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
5. Bertinetto, P. M. (1999). La sillabazione dei nessi /sC/ in italiano:
   un'eccezione alla tendenza "universale"?; Bertinetto, P. M. (2004). On
   the undecidable syllabification of /sC/ clusters in Italian. *Rivista
   di Linguistica*, 16, 349–372 — **secondary** (via 3, 4): "the
   syllabification of /sC/ clusters in present-day Italian is likely
   undecidable" (2004: 351); the article/syllable link reflects an older
   state of the language.

Not accessible here: McCrary (2004) itself, Bertinetto (1999, 2004)
(SNS repository refused), the PhonItalia paper.

## Rule versus references

| rule decision | example | theory (3, 4) | speakers (2) | PhonItalia (1) | status |
| --- | --- | --- | --- | --- | --- |
| single consonant starts the syllable | `pa.ne` | all | | yes | agrees |
| obstruent + liquid is an onset | `pa.dre` | all | .88 | yes | agrees |
| geminates split | `pat.to` | first half is a coda (3, 4) | not tested | yes | agrees |
| inherently long `ʃ ɲ ʎ t͡s d͡z` written double and split | `oɲ.ɲi` | long between vowels (4) | | yes (doubled) | agrees |
| `s` + consonant splits inside a word | `pas.ta` | heterosyllabic (3, 4: wide agreement) | .59 onset (undecided) | yes (`ab.bas.tan.za`) | agrees with theory and PhonItalia; speakers undecided |
| `s` + liquid / nasal splits | `ɡas.li.ni` | heterosyllabic (lo + sm, sl) | .55 / .41 | yes | agrees |
| stop + `s`, stop + nasal, stop + stop split | `ap.si.de`, `ɛt.na`, `at.to` | | .27–.35 onset (mostly split) | yes | agrees |
| `tl`, `dl` split | `at.lan.te` | | .59 (undecided) | keeps (`a.tlan.te`) | **disagrees with PhonItalia**; tiny effect (0.9912 vs 0.9915) |
| consonant + glide is an onset | `a.dja` | | not tested | yes | agrees |
| longer clusters: shortest legal onset | `as.tra`, `in.tra` | | not tested | yes | agrees |
| compounds and prefixes ignored | `an.tis.pɔrt` | | | respected (`an.ti.spɔrt`) | **disagrees with PhonItalia**: phone-only rule |

Agreement with PhonItalia: 99.1% of 90,485 pronunciations (word accuracy;
boundary F1 0.997). The previous hand-written profile (`pa.sta`): 85.7%.
Remaining differences: prefixes and compounds (bio.sfera, aero.scalo,
anti.sport, sub.alpina, sud.ovest), `kwj` (de.li.kwjo), `s` + consonant
after `w` (aw.stɛ.ra).

## Open points

1. `s` + consonant: theory and PhonItalia say split; speakers are near
   chance. Native-speaker judgments would help (no native annotator yet).
2. `tl`/`dl`: French rule and Italian rule split; PhonItalia keeps;
   speakers undecided.
3. Geminates as one long phone (`tː`) in Common Voice input: decided when
   Common Voice Italian is handled.
