# Provenance

The Phone, Syllable, legality/result API, boundary feature templates,
constrained decoding, and training approach are adapted from Martijn Bentum's
MIT-licensed dutch_syllabifier. Its copyright and license are retained in
LICENSE. The original package is neither imported nor modified at runtime.

English and German profiles and model artifacts are derived from a
licensed copy of CELEX-2. They hold aggregate data only (cluster counts and
classifier weights); no lexicon entries are included. Source checksums,
normalization corrections, split details, and evaluation are recorded in
docs/celex_audit.md and artifact metadata. Aggregate artifacts are not a
grant of rights to the source data.

CELEX must be acknowledged in any publication or presentation of work based
on it: R. H. Baayen, R. Piepenbrock & L. Gulikers, The CELEX Lexical
Database (CD-ROM). Linguistic Data Consortium, University of Pennsylvania,
Philadelphia, PA, 1995 (CELEX2, LDC96L14).

The French profile (syllabifier/data/fr.json) applies an authored onset rule;
its legal_onsets and codas are derived from Lexique 3.83 (Boris New,
Christophe Pallier et al., http://www.lexique.org), licensed CC BY-SA 4.0.
That file is therefore distributed under CC BY-SA 4.0, with this
attribution; the code remains MIT. Cite New, Pallier, Brysbaert & Ferrand
(2004), Behavior Research Methods, Instruments, & Computers 36(3), 516-524.
Raw Lexique records are not included. syllabifier/pallier.py implements the
syllabification rules of Christophe Pallier's syllabation.awk
(openlexicon scripts/french-syllabation) for IPA phone lists; it is a
re-implementation of the documented rules, not a copy of that script.

The Italian profile (syllabifier/data/it.json) applies an authored onset
rule; its legal_onsets and codas are derived from PhonItalia 1.10
(Goslin, Galluzzi & Romani 2014, Behavior Research Methods 46, 872-886),
as distributed in phonItaliaR (Stefano Coretta) under CC BY 4.0. The
Italian count and classifier artifacts (it_counts.json, it_classifier.json)
are aggregate models trained on PhonItalia (no word entries) and carry
the same attribution.

The Dutch profile ports Martijn Bentum's MIT-licensed dutch_syllabifier
(inventory, legal onsets and codas, sonority classes). The Dutch count and
classifier artifacts are aggregate models trained on a licensed copy of
CELEX-2 Dutch; no lexicon entries are included.

The Spanish profile is an authored rule table (scripts/build_spanish_profile.py);
no corpus data is included. ESPADA (not redistributable) was used for
evaluation only and is not included in any form (docs/spanish_methods.md).
