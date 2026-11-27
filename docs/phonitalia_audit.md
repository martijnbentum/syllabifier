# Italian source audit: PhonItalia 1.10

Mapping accepted; for now it lives in the
syllabifier loader (`syllabifier/training/phonitalia.py`) and moves to
phone_mapper after its Italian review. Apostrophe forms are excluded.
Geminate input as one long phone (`tː`) is decided when Common Voice
Italian is handled.

## Source record

| item | value |
| --- | --- |
| source | PhonItalia 1.10 (Goslin, Galluzzi & Romani 2014), raw tables as shipped in phonItaliaR (Stefano Coretta), https://github.com/stefanocoretta/phonItaliaR, commit in `data/phonitalia/COMMIT` |
| local copy | `data/phonitalia/` (gitignored via `/data/`): word forms, syllables, onsets, codas, phones, documentation PDF, Coretta's `phonitalia.R` |
| word forms sha256 | `22d22409c1fc3ad2844f47543f3017c50ef9d3f95f5196093ff2203d7f071b17` |
| rows | 120,000 word forms (Colfis corpus), 48,716 lemmas |
| fields used | `word`, `lemma`, `Phones` (input), `PhoneSyll` (target, `.` boundaries), `StressedSyllable` (metadata) |
| license | phonItaliaR is CC BY 4.0 (`LICENSE.md`); the original PhonItalia terms (phonitalia.org) are not yet checked |

Cite: Goslin, J., Galluzzi, C., & Romani, C. (2014). PhonItalia: a
phonological lexicon for Italian. *Behavior Research Methods*, 46,
872–886. https://doi.org/10.3758/s13428-013-0400-8

## Structural checks

- `Phones` uses one ASCII character per phone (29 symbols); geminates
  are doubled characters (`abbatta`), including affricates (`cc` = two
  `tʃ`).
- For all 120,000 rows, removing `.` from `PhoneSyll` gives `Phones`.
- No syllable lacks a vowel.
- 93,862 distinct pronunciations; 4 have two syllabifications
  (`kon.sta.to` / `kons.ta.to`, `mak.si.ma` / `ma.ksi.ma`, and two forms of
  `sottoscritto`).
- 4,170 word forms contain an apostrophe (elided clitics such as `dell'`).

## Phone mapping (PhonItalia `Phones` → IPA)

Labels follow the agreed phone_mapper notation (IPA g U+0261, tie bars on
affricates). The current Italian profile writes affricates without tie
bars; it should change to the tied labels and keep the untied ones as
aliases, as for French.

| PhonItalia | IPA | example (doc) | note |
| --- | --- | --- | --- |
| `a e i o u` | same | rata, rete, mite, dove, muto | |
| `E` | ɛ | meta `mEta` | |
| `O` | ɔ | moto `mOto` | |
| `p b t d k f v m n l r` | same | | |
| `G` | ɡ (U+0261) | gatto `Gatto` | |
| `s` | s | sano | PhonItalia does not distinguish s/z (no voicing) |
| `c` | t͡ʃ | cena `cena` | |
| `g` | d͡ʒ | gamba `gamba` | not the velar: that is `G` |
| `z` | t͡s | zitto `zitto` | |
| `Z` | d͡z | zona `ZOna` | |
| `S` | ʃ | scendo `Sendo` | |
| `L` | ʎ | gli `Li` | |
| `N` | ɲ | ogni `oNNi` | |
| `j` | j | ieri `jEri` | glide, also in falling diphthongs (`maj`) |
| `w` | w | uomo `wOmo` | glide |

Geminates: doubled letters become two phones (`t t`, `t͡ʃ t͡ʃ`), so a
boundary can fall between them. This is the representation the Italian
profile already uses. Common Voice Italian (MAUS) writes long geminates as
one phone (`tː`); how to handle that input is an open question (see
below).

## Conventions in the target (`PhoneSyll`)

Top medial splits: `n.t`, `t.t` (geminate), `n.d`, `s.t`, `s.s`, `l.l`,
`r.t`, `.tr`, `.pr`, `.rj`, `.dj`, `s.tr`, `s.p`, `s.k`.

- Geminates are split (`ab.bat.ta`, `ab.bor.dag.go`).
- Obstruent + liquid and consonant + glide are onsets (`a.bi.ta.tri.ce`,
  `a.ba.dja`, `ab.be.ce.da.rjo`).
- `s` + consonant is split medially (`ab.bas.tan.za`, `ad.des.tra…`,
  `a.E.ros.paz.zja.le`); the current profile maximises the onset
  (`pa.sta`). The current profile agrees with PhonItalia on 85.7% of
  90,485 pronunciations (boundary F1 0.947).

## Open questions

1. `s` + consonant: PhonItalia `pas.ta`, current profile `pa.sta`. A
   literature check (as for French) should precede a decision.
2. Geminates in input from Common Voice / MAUS (`tː` as one phone):
   `tː` is decided as `t` and marked
   ambisyllabic, shared by both syllables (`syllabifier/boundaries.py`).
   Experimental; needs review in practice.
3. Original PhonItalia license terms.
