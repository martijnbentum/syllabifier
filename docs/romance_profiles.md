# Experimental Romance maximal-onset profiles

These profiles were written as small, independent baselines. They are not
trained models, corpus-derived phonotactic inventories, or reproductions of
the proposed lexical resources. No held-out evaluation has been performed.
Every coda list is advisory and unvetted; it intentionally tolerates single
consonants, including some with restricted distributions. Profile metadata
describes convention and source coverage without imposing dialect matching.

## French

Superseded: French now uses an explicit onset rule and a Pallier method;
see [french_methods.md](french_methods.md). The notes below are the
original background.

The [Lexique manual](https://lexique.org/_documentation/Manuel_Lexique.3.2.pdf)
distinguishes phonological `syll` from spelling-based `orthosyll`.
[Pallier's description](https://pallier.org/extra/syllabif/syllabation.html)
distinguishes glides from vowels and liquids, splits adjacent vowels, and uses
specific policies for larger consonant sequences. Its decisions do not always
follow maximal onset. Therefore this context-free whitelist is intentionally
a different baseline: for example its common word-initial /sp st sk/ onsets
may also be maximized medially. Exact Lexique agreement requires the later
source adapter and either a learned model or source-specific rule method.

Nasal vowels are atomic IPA tokens. The spelling `r` is accepted as an alias
for the profile's broad French rhotic `ʁ`; this does not modify caller objects.
No liaison, schwa changes, or unprovided phones are inferred.

## Italian

Superseded: Italian now uses an explicit onset rule built by
`scripts/build_italian_profile.py` (`pas.ta`); see
[italian_rule_references.md](italian_rule_references.md) and
[phonitalia_audit.md](phonitalia_audit.md). The notes below are the
original background.

[McCrary's original study](https://tls.ling.utexas.edu/2002/Kristie_McCrary.pdf)
reviews the contrast between obstruent-liquid and geminate clusters and
reports experimental evidence challenging some conventional syllable claims.
[Hermes, Muecke, and Grice's original study](https://ifl.phil-fak.uni-koeln.de/sites/linguistik/Phonetik/pdf-publications/2013/Hermes_Muecke_Grice-Gestural_coordination_of_italien_word-initial_clusters_2013.pdf)
discusses the unresolved status of sibilant clusters in contemporary Italian.
The present baseline allows common /sC sCL/ onsets under maximal onset; it
does not claim this uniquely settles their phonological syllabification.

[phonItaliaR's field documentation](https://stefanocoretta.github.io/phonItaliaR/reference/phonitalia.html)
provides both doubled and length-marked geminate representations, as well as
syllabified and tokenized IPA. This baseline provisionally uses doubled
tokens, so `['t', 't']` can be split. A single `tː` is unsupported: it is not
silently collapsed or expanded. Affricates remain single tokens. Explicit
falling-diphthong tokens such as `ai̯` count as one nucleus; separate adjacent
vowel tokens count as separate nuclei.

## Spanish

Superseded: Spanish now uses an explicit onset rule built by
`scripts/build_spanish_profile.py` (`tl` kept together); see
[spanish_methods.md](spanish_methods.md). The notes below are the original
background.

The [RAE/ASALE account](https://temporalweb.asale.org/ortograf%C3%ADa/principios-por-los-que-se-rige-el-sistema-de-acentuaci%C3%B3n-gr%C3%A1fica-del-espa%C3%B1ol)
recognizes geographic variation in /tl/ segmentation. This baseline chooses
the split /t.l/ convention rather than enforcing a single correct variety.
The [ELiEs analysis](https://infoling.ucm.es/elies/elies4/Fon2.htm)
describes the obstruent-liquid onset exception and consonant-plus-/s/ codas.
Tap and trill remain distinct IPA phones. Glides are explicit, and separate
adjacent vowels count as separate nuclei. The profile accepts both /θ/ and
/s/, and both /ʎ/ and /ʝ/, without a dialect gate.

[TIP's own description](https://tulengua.iatext.ulpgc.es/en/syllabification)
uses orthographic and morphological information, which this phone-only
baseline cannot infer. No alignment of EsPal's spelling boundaries with
pronunciation has been performed, and no reproduction of TIP is claimed.

## Hand-reviewed examples for tests

These examples exercise the chosen baseline conventions; they are not a
gold-standard corpus or a claim of unique linguistic analysis.

| Language | Input phones | Expected groups |
| --- | --- | --- |
| fr | `['m', 'ɛ', 'z', 'ɔ̃']` | `[['m', 'ɛ'], ['z', 'ɔ̃']]` |
| fr | `['t', 'a', 'b', 'l', 'o']` | `[['t', 'a'], ['b', 'l', 'o']]` |
| fr | `['a', 't', 'l', 'a', 's']` | `[['a', 't'], ['l', 'a', 's']]` |
| fr | `['p', 'o', 'ɛ', 't']` | `[['p', 'o'], ['ɛ', 't']]` |
| it | `['p', 'a', 't', 't', 'o']` | `[['p', 'a', 't'], ['t', 'o']]` |
| it | `['p', 'a', 'd', 'r', 'e']` | `[['p', 'a'], ['d', 'r', 'e']]` |
| it | `['k', 'w', 'a', 'n', 't', 'o']` | `[['k', 'w', 'a', 'n'], ['t', 'o']]` |
| it | `['p', 'a', 's', 't', 'a']` | `[['p', 'a'], ['s', 't', 'a']]` |
| es | `['k', 'a', 's', 'a']` | `[['k', 'a'], ['s', 'a']]` |
| es | `['a', 'b', 'l', 'a', 'ɾ']` | `[['a'], ['b', 'l', 'a', 'ɾ']]` |
| es | `['a', 't', 'l', 'e', 't', 'a']` | `[['a', 't'], ['l', 'e'], ['t', 'a']]` |
| es | `['t', 'j', 'e', 'r', 'a']` | `[['t', 'j', 'e'], ['r', 'a']]` |
| es | `['p', 'a', 'i', 's']` | `[['p', 'a'], ['i', 's']]` |

Italian /pasta/ here uses the explicit maximal-onset convention; it is a
useful regression case to keep that policy visible rather than treating it
as an undisputed phonological boundary.
