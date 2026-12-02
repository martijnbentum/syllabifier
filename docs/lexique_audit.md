# French source audit: Lexique 3.83

The Lexique mapping is part of phone_mapper since 0.1.36
(`lexique.lexique_to_ipa['fra']`, `fra` inventory); the loader is
`syllabifier/training/lexique.py`. Profile consequences: `ɑ` is an alias
of `a`, and `x` is a French consonant.

## Source record

| item | value |
| --- | --- |
| source | Lexique 3.83 (New & Pallier), http://www.lexique.org/databases/Lexique383/Lexique383.zip |
| expected at | `data/lexique/` (zip + extracted `Lexique383/`); not included in the repository |
| zip sha256 | `8555c3b726ae74f83a1866f3690843f2b7e609b6270189cc5b1d5bac96c7d3ac` |
| `Lexique383.tsv` sha256 | `637ba37a767a66679c48371d673ece50cbf541b49a4e40e598963d4f3fbce52b` |
| rows | 142,694 (35 columns, UTF-8, tab-separated, no quoting) |
| fields used | `ortho`, `phon` (input), `syll` (target), `lemme` (grouping), `cgram` (audit only) |
| license | CC BY-SA 4.0 (`CC.BY.SA.txt` in the archive) |

French artifacts derived from Lexique (counts, classifier weights,
onset tables) are distributed under CC BY-SA 4.0 with attribution to New,
Pallier et al. (NOTICE.md); the code is MIT. Raw Lexique rows are not
included.

Cite: New, B., Pallier, C., Brysbaert, M., & Ferrand, L. (2004). Lexique 2:
A new French lexical database. *Behavior Research Methods, Instruments, &
Computers*, 36(3), 516-524.

## Structural checks

- `phon` uses one ASCII/Latin-1 character per phone (37 symbols). No
  stress, length, or separator marks, so offsets cannot shift.
- `syll` is `phon` with `-` between syllables. For all 142,694 rows,
  removing `-` gives exactly `phon`, and the syllable count equals `nbsyll`.
- Every pronunciation has exactly one `syll` (no conflicting
  syllabifications across rows).
- 44 rows have a syllable without a vowel: letter names and elided
  clitics (`l'` = `l`, `qu` = `k`) and onomatopoeia (`pst`, `brrr`).

## Phone mapping (Lexique `phon` → IPA)

The targets equal phone_mapper's `maus/fra.json` labels, so models trained
on Lexique accept Common Voice French (MAUS) input without aliases.

| Lexique | IPA | count | example | note |
| --- | --- | ---: | --- | --- |
| `a` | a | 73,840 | abandon | Lexique has no `ɑ` (pâte = patte); the profile aliases `ɑ` to `a` |
| `e` | e | 65,348 | abaisser | |
| `E` | ɛ | 44,096 | abaissa | |
| `i` | i | 63,343 | ami | |
| `o` | o | 30,617 | oiseau | |
| `O` | ɔ | 11,997 | pomme | |
| `u` | u | 11,857 | abasourdi | |
| `y` | y | 17,888 | abattu | |
| `2` | ø | 3,795 | accoucheuse | |
| `9` | œ | 4,781 | abatteur | |
| `°` | ə | 21,583 | samedi | schwa, see conventions |
| `5` | ɛ̃ | 9,912 | absinthe | |
| `1` | œ̃ | 119 | aucun | rare; many speakers merge with ɛ̃; kept distinct as Lexique writes it |
| `@` | ɑ̃ | 30,008 | abandon | |
| `§` | ɔ̃ | 17,302 | abandon | |
| `j` | j | 24,085 | lion | |
| `w` | w | 5,460 | oiseau | |
| `8` | ɥ | 2,995 | nuage | |
| `R` | ʁ | 96,399 | arbre | |
| `S` | ʃ | 8,585 | acheter | |
| `Z` | ʒ | 10,597 | abat-jour | |
| `N` | ɲ | 2,163 | agneau, pagne | |
| `G` | ŋ | 193 | parking | loans |
| `g` | ɡ (U+0261) | 11,961 | abrogation | keyboard g U+0067 in source |
| `x` | x | 5 | jerez, azulejo | Spanish loans; kept, `x` added to the French profile |
| `p b t d k f v s z m n l` | same | | | |

## Conventions in the target (`syll`)

- **Glides are consonants.** `j w ɥ` are always in onsets or codas, never
  nuclei (`lion` = `lj§`, one syllable; `nuage` = `n8aZ`). This matches the
  current profile. Hiatus is split (`pays` = `pe-i`).
- **Schwa is written only where Lexique keeps it** (`samedi` = `sa-m°-di`,
  `petit` = `p°-ti`); 20,538 rows contain `°`, only 35 end in it. Final
  "mute e" is absent (`table` = `tabl`, one syllable with coda `bl`). Phone-only
  input is taken as given; no schwa is inserted or removed.
- **Codas can hold obstruent+liquid** after final schwa loss (`tabl`,
  `katR`, `aRbR`). The profile's coda list lacks most of these; codas are
  advisory, but the count model needs them.
- **Medial clusters do not follow maximal onset.** The target looks like
  Pallier's rule algorithm: obstruent+liquid and C+glide go to the onset
  (`a-pRi`, `a-ba-tje`); other two-consonant clusters split (`a-l5s-taR`
  s.t, `a-bOR-tif`); longer clusters split after the first consonant
  (`Ek-stRa`, `Ek-sba-l°-Rin`, `ap-stRE`). With the current `fr.json`
  onsets, maximal onset agrees on 96.97% of 142,364 medial boundaries. The
  main disagreement is medial `s.t`/`s.p`/`s.k` (maximal onset gives `.st`).

## Onsets missing from `fr.json`

Counted over distinct pronunciations. Word-initial, most frequent first:
`ʒ w` 57 (joie), `d ʒ` 45 (djebel), `ʃ w` 30, `t ʃ` 27,
`b ʁ ɥ` 22 (bruit),
`s n` 20, `s m` 16, `s k w` 16, `s f` 11, `ɡ z` 11, `m ɥ` 10, `ʃ l`, `ʃ ɥ`,
`t s`, `k s`, `ʃ n`, `f ʁ ɥ` (fruit), ... (52 in total). This confirms the
Common Voice report's French gaps (`ʃ w`, `ʒ w`, `b ʁ ɥ`, `f ʁ ɥ`).

Medial (138 in total): `ʒ w` 128, `ʃ w` 40, `z ɥ` 25, `s p l w` 20
(exploit, k.splw), `m ɥ` 19, plus `s` + C onsets produced by the
split-after-first rule (`s b`, `s s`, `s f`, `s m`, `s ʁ`) that are not
legal word-initially. Rebuilding the tables follows the en/de policy:
`onsets` from the training split, `legal_onsets` from all data.

## Proposed record set and exclusions

| reason | rows |
| --- | ---: |
| multiword entries (`a priori`, `action painting`) | 319 |
| syllable without a vowel (clitics, letters, onomatopoeia) | 44 |
| **kept** | **142,331** |

Hyphenated and apostrophe spellings (4,539 rows, `abat-jour`) are kept;
their `phon` is continuous. Rows repeat a pronunciation for each
part-of-speech/lemma reading: 70,997 distinct pronunciations from
46,658 lemmas.

**Grouping.** 6,775 pronunciations are shared by several lemmas
(homophones, e.g. verb and noun forms). Grouping by lemma alone would put
the same pronunciation in train and test. Proposed key: connected
components of the lemma↔pronunciation graph. That gives 39,210 groups;
the largest has 145 pronunciations (0.2%), so splits stay balanced and
strictly disjoint in pronunciation.

Training unit: one example per distinct pronunciation (as for CELEX),
not per row.

## Follow-up

Adapter, methods and evaluation: [french_methods.md](french_methods.md).

## Open items at audit time

1. Read `phon`/`syll` through `phone_mapper.lexique` (no local patches).
2. Rebuild `fr.json` onsets/legal_onsets from Lexique; extend codas.
3. Decide whether the recommended French method should reproduce Lexique
   (learned model or a direct rule implementation) or stay maximal onset
   with sC onsets. The plan says to compare both.
