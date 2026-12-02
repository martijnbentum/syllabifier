# Common Voice onset report

Source: WebMAUS TextGrids of Common Voice (one per clip). Three views per language: word-initial onsets of
the canonical pronunciation (KAS-MAU), word-internal onsets in MAUS's own
syllabification (KAS-MAU), and word-initial onsets of realized phones
(MAU). Nothing is merged into any profile. Reproduce with
`scripts/common_voice/extract_cv.py` (on a host with the TextGrids)
and `scripts/common_voice/analyse_cv.py`.

## Findings

1. **Realized onsets (MAU) are connected speech, not phonotactics.** French
   `p t` (p'tit), `s ʁ` (s'ra), German `ɡ ʃ` (g'schichte), English `ɡ s`
   (MAUS alignment noise). Keep them out of the legality tables.
2. **Word-initial canonical onsets are the useful source.** After a
   word-type threshold most absent onsets disappear; the rest are mostly
   names and foreign words (McCartney, Schwarzenegger). Real gaps:
   - French: `ʃ w`, `ʒ w`, `b ʁ ɥ`, `f ʁ ɥ` (choix, joie, bruit, fruit).
   - Italian: `s k j`, `p s`, `z ɡ w`, `z b j`, `s f j`, `dʒ w`, `k w j`
     (schiena, psicologia, sguardo, sbiancato, sfiorò, giuoco, quieto).
   - Spanish: `ʎ w` (llueve).
   - English: none at ≥3 word types (CELEX coverage is good).
   - German: only convention mismatches (see 4).
3. **MAUS syllabification uses its own convention.** Agreement with our
   maximal onset on word types: es 0.957, fr 0.864, en 0.858, it 0.669,
   de 0.546. MAUS medial onsets (French `ʁ m`, Spanish `k s`) are weak
   evidence for legality and not a gold standard.
4. **Input conventions differ from CELEX; this matters more than onsets.**
   - German MAUS writes affricates as two phones (`t s`, `p f`, `t ʃ`,
     `d ʒ`; 4,078 word types contain `t s`), CELEX as one (`ts`, `pf`).
     MAUS vowels `ɐ`, `ɐ̯` (vocalized r), short tense `o i e u`, and `ɔʏ`
     are unknown to the German profile: 11,569 of 26,863 word types
     cannot be syllabified by the current profile (ValueError).
   - English MAUS uses accent-specific vowels (US `ɚ ɝ`, AU/NZ `æɪ ɑe əʉ`,
     plus `e`, `ɔ`, `ɐ`, flap `ɾ`); 12,831 of 34,676 word types contain a
     label unknown to the RP-based CELEX profile.
   - Spanish canonical forms use the voiced allophone `z` (mismo); the
     profile has `β ð ɣ` but no `z`.
5. **CELEX German split onsets include schwa-elision artefacts** (`l n`,
   `m l`, `ŋ n`, `x n`, `s r` from forms like ausgefallner `f a . l n ə r`);
   maximal onset can use them in normal words. Related to the deferred
   German `s . t` item.

## Phone labels: phraser Common Voice files vs syllabifier profiles

phraser stores Common Voice phones as phone_mapper MAUS IPA, declared in
`phraser/phonology/data/ipa_features_<iso>.json`. Labels each side lacks:

| lang | phraser labels unknown to the syllabifier | syllabifier labels phraser never uses |
| --- | --- | --- |
| en | a d͡ʒ e eə eː i o oɪ oː t͡ʃ u æɔ æɪ ɐ ɐː ɑe ɔ əʉ ə̃ ɚ ɛ̃ ɝ ɦ ɾ ʉː ʔ | dʒ tʃ x æ̃ æ̃ː ŋ̩ ɑ̃ː ɒ̃ː ɛə |
| de | d͡ʒ e i o t͡s t͡ʃ u y ã ç ɐ ɐ̯ ɔʏ ʁ ʔ θ | au dʒ eɪ l̩ m̩ n̩ pf r ts tʃ w æ æ̃ æ̃ː œ̃ː ɑ ɑɪ ɑː ɑ̃ː ɒ̃ː ɔy ɔɪ ɔː ɜː ʌ |
| fr | ʔ | — |
| it | bː dː d͡zː d͡ʒː fː kː lː mː nː pː rː sː tː t͡sː t͡ʃː vː ŋ ə ɡː ɲː ʃː ʎː ʒ ʔ | ai̯ au̯ ei̯ eu̯ oi̯ ui̯ ɔi̯ ɛi̯ ɛu̯ |
| es | z ŋ ɱ ʃ | ai̯ au̯ ei̯ eu̯ oi̯ ou̯ ui̯ |

Share of Common Voice phone tokens (KAS and MAU tiers, phone_mapper
labels) that the profiles reject: de 15.4% (`ʔ` 3.8%, `ʁ` 3.0%, `ɐ̯` 3.0%,
`ç` 1.8%, `ɐ` 1.5%), en 5.2% (`ɚ` 1.2%, `ʔ` 0.6%, `ɝ`, tie-barred
affricates), it 5.3% (long geminates), es 1.1% (`z`, `ŋ`, `ɱ`), fr 0.2% (`ʔ`).

Part of the mismatch comes from phone_mapper itself. `disc_to_ipa` (used
by celex, hence by the CELEX profiles) writes `tʃ ts dʒ`, ASCII `g`, the
Dutch `ʋ` for every language, and German `ai au ɔy`; `maus_sampa_to_ipa`
writes `t͡ʃ t͡s d͡ʒ` (but `pf`), `ɡ`, `w`, and `aɪ aʊ ɔʏ`. Syllabifier
training patches `g`, `ʋ`, and `r` itself. Remaining differences are
analyses, not spellings: German affricates as two phones and `ɐ̯`/`ɐ`
for r, Italian long geminates, inserted `ʔ`, English accent vowels and
flap, Spanish allophones.

## Suggested approach for the English and German classifiers

Common Voice has no gold syllable boundaries, so it cannot train the
classifiers directly. It shows the input the classifiers will receive from
phraser's CV import, which differs from CELEX conventions (finding 4):

- **One-to-one label differences → profile aliases** (no retraining):
  German `ɔʏ`→`ɔy`, English accent vowels to the nearest CELEX vowel.
  Aliases never rewrite caller phones; mapping vowels only affects the
  nucleus identity features.
- **Structural differences → synthetic training copies**, as done for
  German syllabic consonants: copies with affricates split (`ts`→`t s`,
  `pf`→`p f`, `tʃ`→`t ʃ`) and post-vocalic `r` written `ɐ̯`, keeping CELEX
  boundaries (never splitting inside a former affricate). Measure on dev.
- **Evaluation:** hand-check a sample of ~200 CV words per language as a
  small target-domain test set, since CELEX scores do not cover MAUS input.

## en

490,379 clips; 34,676 word/pronunciation types; 4,286,408 word tokens used; 2 types skipped for unmapped symbols.

Mapping notes: {'glottal stop dropped': 6816, 'unmapped Ei': 2}

Onset phones not in the profile inventory (tokens): {'ɾ': 523}

### Word-initial canonical onsets (KAS)

Distinct onsets by profile status: {'split': 82, 'absent': 32, 'legal only': 1}. Absent onsets by word-type threshold: {'types>=1': 32, 'types>=2': 10, 'types>=3': 2, 'types>=5': 0, 'types>=10': 0}.

Absent from the profile, most word types first (top 25):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `k s ɹ` | 4 | 72 | x-ray |  |
| `v l` | 3 | 28 | vladimir |  |
| `t p` | 2 | 71 | t-pose |  |
| `dʒ k w` | 2 | 17 | jquery |  |
| `m p θ ɹ` | 2 | 46 | mp-three-standard |  |
| `s s` | 2 | 15 | c-sections |  |
| `ɡ p` | 2 | 24 | gpus |  |
| `t b` | 2 | 6 | t-bone, tebow's |  |
| `ɡ k w` | 2 | 2 | jquery |  |
| `s k l ɡ` | 2 | 2 | schoolgirls, schoolgirl |  |
| `b ɹ k` | 1 | 5 | brkan |  |
| `t ɡ` | 1 | 6 | tgif |  |
| `k s` | 1 | 6 | czech |  |
| `s k f` | 1 | 1 | sche-phoksundo-nationalpark |  |
| `m k l` | 1 | 1 | mclaurin |  |
| `z v` | 1 | 10 | zvooq |  |
| `n v` | 1 | 1 | nvenient |  |
| `m d` | 1 | 6 | medaling |  |
| `s n k` | 1 | 1 | snocone |  |
| `ʃ f` | 1 | 2 | sche-phoksundo-nationalpark |  |
| `z s p l` | 1 | 3 | xplorer |  |
| `d m` | 1 | 6 | dmitry |  |
| `p ɹ v` | 1 | 2 | prvi |  |
| `d l` | 1 | 5 | d-loc |  |
| `h ɹ` | 1 | 1 | hridaynath |  |

### Word-internal onsets in MAUS syllabification (KAS)

Distinct onsets by profile status: {'split': 103, 'absent': 96, 'legal only': 1}. Absent onsets by word-type threshold: {'types>=1': 96, 'types>=2': 65, 'types>=3': 52, 'types>=5': 39, 'types>=10': 28}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ɾ` | 276 | 523 | little, better, water | ɾ |
| `k s` | 204 | 6,251 | excited, exciting, accident |  |
| `t l` | 185 | 7,449 | immediately, exactly, completely |  |
| `k ʃ` | 146 | 4,404 | direction, function, connection |  |
| `d l` | 76 | 2,680 | hardly, wildly, sadly |  |
| `n l` | 60 | 8,819 | only, suddenly, certainly |  |
| `ɹ m` | 56 | 2,153 | armies, army, normal |  |
| `t m` | 41 | 1,506 | atmosphere, statement, department |  |
| `ɹ l` | 41 | 1,915 | nearly, starlight, darling |  |
| `d v` | 37 | 1,045 | advantage, advice, advertise |  |
| `d m` | 37 | 729 | admit, badminton, administration |  |
| `t f` | 36 | 662 | grateful, nightfall, outfit |  |

### Word-initial realized onsets (MAU)

Distinct onsets by profile status: {'split': 85, 'absent': 137, 'legal only': 1}. Absent onsets by word-type threshold: {'types>=1': 137, 'types>=2': 80, 'types>=3': 56, 'types>=5': 35, 'types>=10': 19}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ɦ` | 819 | 48,397 | had, have, him | ɦ |
| `ɡ s` | 161 | 367 | said, same, sun |  |
| `ʃ t ɹ` | 85 | 521 | street, strange, strong |  |
| `k t l` | 71 | 272 | clear, clean, cloud |  |
| `k n s` | 31 | 162 | concerned, consider, consulted |  |
| `ɡ s t` | 25 | 37 | story, still, stones |  |
| `ɦ j` | 24 | 169 | huge, human, humanity | ɦ |
| `k n t` | 23 | 226 | continued, continue, contained |  |
| `ɹ m` | 21 | 269 | remember, remembered, remained |  |
| `ɾ` | 19 | 10,524 | to, two, too | ɾ |
| `k n v` | 19 | 78 | convention, convince, convenient |  |
| `ɡ s p` | 18 | 21 | spoke, speak, spite |  |

### Profile onsets never seen in Common Voice

43: `b d`, `d j w`, `dʒ j`, `dʒ w`, `f l w`, `f ɹ w`, `j w`, `k j w`, `k l j`, `k l w`, `k v`, `k w j`, `m w`, `n j w`, `n w`, `p h`, `p s j`, `s j w`, `s k j w`, `s k l`, `s l j`, `s t j w`, `s t ɹ w`, `t j w`, `t s j`, `t s w`, `t ɹ w`, `tʃ n`, `tʃ w`, `v w`, `z j w`, `ð j`, `ð w`, `ð ɹ`, `ɡ j w`, `ɡ ɹ w`, `ɹ j`, `ɹ w`, `ʃ p`, `ʒ j`, `ʒ j w`, `ʒ n`, `ʒ w`

### Agreement with MAUS syllabification (word types)

{'compared': 16824, 'unknown phone': 12831, 'nucleus count differs': 44}; agreement: maximal_onset 0.858, counts 0.850, classifier 0.840

## de

277,568 clips; 26,863 word/pronunciation types; 2,130,680 word tokens used; 0 types skipped for unmapped symbols.

Mapping notes: {'glottal stop dropped': 18780}

Onset phones not in the profile inventory (tokens): none

### Word-initial canonical onsets (KAS)

Distinct onsets by profile status: {'split': 64, 'absent': 71}. Absent onsets by word-type threshold: {'types>=1': 71, 'types>=2': 23, 'types>=3': 12, 'types>=5': 9, 'types>=10': 6}.

Absent from the profile, most word types first (top 25):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `t s` | 639 | 50,377 | zu, zum, zur |  |
| `t s v` | 105 | 8,056 | zwei, zwischen, zwar |  |
| `p f` | 53 | 1,379 | pfeife, pfeift, pfand |  |
| `t ʃ` | 24 | 605 | check-in, chile, t-shirt |  |
| `d ʒ` | 24 | 682 | job, jessica, jim |  |
| `p f l` | 23 | 590 | pflanzen, pflaumenernte, pflegekraft |  |
| `s t s` | 6 | 90 | szene, szenario, szenenwechsel |  |
| `t h` | 6 | 161 | dhabi, dhaka, thermoskanne |  |
| `n j` | 5 | 79 | new, gnocchi-auflauf, news-seiten |  |
| `d ʃ` | 3 | 95 | dschibuti, dschungeltier, dschungelcamp |  |
| `s b` | 3 | 88 | s-bahn-ring, s-bahn, s-bahnlinien |  |
| `ʃ t r k` | 3 | 78 | schurke, schurkenstaat, schurken |  |
| `k b` | 2 | 42 | cpu-auslastung, cpu-kerne |  |
| `k h` | 2 | 69 | khartum, khalifa |  |
| `d j` | 2 | 35 | diercke, diabetes |  |
| `t j` | 2 | 84 | tja, tiernahrung |  |
| `b j` | 2 | 58 | björn, bionik |  |
| `v t r t s` | 2 | 17 | wurzelgemüse, wurzeln |  |
| `ʃ t j` | 2 | 24 | stewardess, steward |  |
| `ɡ t r ɡ` | 2 | 9 | gurgeln, gurgel |  |
| `b t r m` | 2 | 11 | burmeisters, burmeister |  |
| `v l` | 2 | 12 | w-lan-router, w-lan |  |
| `s s j` | 2 | 28 | science-fiction, science |  |
| `h t m` | 1 | 24 | hdmi |  |
| `t f` | 1 | 24 | dvi |  |

### Word-internal onsets in MAUS syllabification (KAS)

Distinct onsets by profile status: {'split': 65, 'absent': 142, 'legal only': 1}. Absent onsets by word-type threshold: {'types>=1': 142, 'types>=2': 69, 'types>=3': 42, 'types>=5': 30, 'types>=10': 17}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `t s` | 1,407 | 39,198 | ganze, ganzen, anzeigen |  |
| `t s j` | 390 | 9,545 | funktioniert, situation, aktion |  |
| `t ʃ` | 128 | 3,239 | deutsche, deutschen, botschaft |  |
| `p f` | 87 | 2,458 | empfang, empfehlen, kämpfen |  |
| `z j` | 82 | 1,379 | malaysia, version, asien |  |
| `d j` | 77 | 1,829 | britisch-indien, wikipedia, radio |  |
| `t s v` | 54 | 1,138 | botswana, neunzehnhundertzweiundzwanzig, siebenundzwanzig |  |
| `s j` | 33 | 493 | patienten, station, kompressionsstrümpfe |  |
| `p f l` | 29 | 464 | topflappen, verpflichtet, schweigepflicht |  |
| `ɡ j` | 20 | 631 | belgien, religion, region |  |
| `k m` | 18 | 261 | sigmund, alleinstellungsmerkmal, turkmenistan |  |
| `t j` | 17 | 543 | sebastian, christian, christiane |  |

### Word-initial realized onsets (MAU)

Distinct onsets by profile status: {'split': 81, 'absent': 227}. Absent onsets by word-type threshold: {'types>=1': 227, 'types>=2': 132, 'types>=3': 89, 'types>=5': 55, 'types>=10': 27}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `n t` | 89 | 201 | unter, unterziehen, unterscheiden |  |
| `p f` | 51 | 199 | pfui, pfeifen, pfirsich-maracuja |  |
| `t s` | 51 | 484 | zuletzt, zeitschriften, zurücksetzen |  |
| `ɡ ʃ` | 41 | 116 | geschichte, geschäftsführung, geschenk |  |
| `n ɡ` | 40 | 85 | ngerulmud, eingeben, eingenäht |  |
| `t s v` | 36 | 66 | zweiundzwanzig, zweiundzwanzigsten, zweiundsiebzig |  |
| `n f` | 33 | 112 | einfach, informationen, unfallfahrzeug |  |
| `ɡ ʃ t` | 24 | 48 | gestellt, gestapelt, gestand |  |
| `n z` | 24 | 49 | insel, insekten, unsere |  |
| `ɡ k` | 23 | 67 | gekommen, gekauft, gekidnappt |  |
| `n ts` | 19 | 32 | einzige, einzigen, einzelnen |  |
| `h h` | 18 | 23 | hh-ab-einhundertdreiundzwanzig |  |

### Profile onsets never seen in Common Voice

36: `dʒ`, `dʒ m`, `f n`, `f t`, `k s l`, `l n`, `m l`, `m n`, `n l`, `n r`, `p t`, `pf`, `pf l`, `pf r`, `s k v`, `s r`, `s t j`, `s ts`, `s ɡ`, `t l`, `t n`, `ts`, `ts l`, `ts r`, `ts v`, `tʃ`, `tʃ l`, `w`, `x n`, `x r`, `z l`, `z r`, `z v`, `ŋ l`, `ŋ n`, `ŋ r`

### Agreement with MAUS syllabification (word types)

{'unknown phone': 11569, 'compared': 13428, 'nucleus count differs': 39}; agreement: maximal_onset 0.546, counts 0.623, classifier 0.658

## fr

152,362 clips; 38,400 word/pronunciation types; 1,211,588 word tokens used; 30 types skipped for unmapped symbols.

Mapping notes: {'glottal stop dropped': 1219}

Onset phones not in the profile inventory (tokens): none

### Word-initial canonical onsets (KAS)

Distinct onsets by profile status: {'split': 99, 'absent': 138}. Absent onsets by word-type threshold: {'types>=1': 138, 'types>=2': 38, 'types>=3': 24, 'types>=5': 15, 'types>=10': 5}.

Absent from the profile, most word types first (top 25):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ʃ w` | 20 | 309 | choix, choisi, choisir |  |
| `ʒ w` | 17 | 218 | joie, joyeuse, joyeux |  |
| `k s` | 13 | 116 | xavier, cso, xviième |  |
| `d ʒ` | 11 | 116 | john, geoffroy, joachim |  |
| `b ʁ ɥ` | 11 | 234 | bruit, bruits, bruyante |  |
| `ʒ t` | 7 | 97 | j’entends, j’entendis, j’entendais |  |
| `k n` | 7 | 22 | cnil, cnav, knutange |  |
| `t ʃ` | 7 | 20 | t’habituer, t’habilleras, t’habilles |  |
| `s m` | 6 | 67 | smith, smic, smalkalde |  |
| `ʒ ʃ` | 6 | 30 | j’habite, j'habite, j’hésite |  |
| `t s` | 6 | 24 | thiebaut, tsars, thun-saint-martin |  |
| `p f` | 6 | 30 | pfaffenhoffen, pfastatt, pfeffers |  |
| `s n` | 5 | 24 | sniffer, snobinet, snowboard |  |
| `ɡ z` | 5 | 35 | n’existe, s’exécuter, xiième |  |
| `k t` | 5 | 17 | qu'es-tu, c't'heure, qu'est-il |  |
| `m ʃ` | 4 | 14 | m’honore, m’habituer, m’habille |  |
| `m n ɥ` | 4 | 36 | m’ennuies, m’ennuie, m’ennuyez |  |
| `f ʁ ɥ` | 3 | 92 | fruits, fruit, fruiterie |  |
| `ʒ z` | 3 | 16 | j’essaie, j’essaierai, janet |  |
| `s f` | 3 | 11 | sforza, sphères, sphère |  |
| `m b` | 3 | 6 | m'bouyoujou, mbaye, mbouanatsa |  |
| `ɡ ʁ d ʃ` | 3 | 15 | grand'chose, grandchavin, grandchamp |  |
| `ʃ ʁ` | 3 | 6 | schramm, shrek, schröder |  |
| `z v` | 3 | 6 | svelte, sveltes, svetlana |  |
| `k s t` | 2 | 34 | c’est-à-dire, c’est-y |  |

### Word-internal onsets in MAUS syllabification (KAS)

Distinct onsets by profile status: {'split': 98, 'absent': 181}. Absent onsets by word-type threshold: {'types>=1': 181, 'types>=2': 109, 'types>=3': 86, 'types>=5': 67, 'types>=10': 47}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ʁ m` | 533 | 4,765 | armée, particulièrement, désormais |  |
| `ʁ n` | 387 | 3,996 | gouvernement, journal, arnaud |  |
| `k s` | 270 | 2,217 | succès, maxime, excellent |  |
| `ʁ l` | 215 | 2,292 | parler, parlez, parlé |  |
| `k s j` | 125 | 1,544 | rédaction, rédactionnel, ajaccio |  |
| `ɡ z` | 104 | 1,282 | exemple, existe, exemples |  |
| `s m` | 96 | 1,217 | lotissement, applaudissements, doucement |  |
| `t m` | 73 | 840 | parfaitement, complètement, lentement |  |
| `d m` | 71 | 7,511 | amendement, amendements, sous-amendement |  |
| `t s` | 59 | 4,236 | qu’est-ce, cinquante-cinq, trente-cinq |  |
| `n m` | 54 | 622 | certainement, ennemi, événement |  |
| `t l` | 48 | 166 | attelée, dites-le, sainte-livrade-sur-lot |  |

### Word-initial realized onsets (MAU)

Distinct onsets by profile status: {'split': 104, 'absent': 175}. Absent onsets by word-type threshold: {'types>=1': 175, 'types>=2': 73, 'types>=3': 49, 'types>=5': 33, 'types>=10': 14}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ʁ m` | 75 | 507 | remercie, remercier, remettre |  |
| `s ʁ` | 59 | 1,420 | sera, serait, serai |  |
| `d m` | 50 | 394 | demande, demandé, demain |  |
| `d v` | 33 | 135 | devant, devons, devait |  |
| `v n` | 30 | 573 | venu, venir, venait |  |
| `ʃ w` | 28 | 309 | choix, choisi, choisir |  |
| `ʒ w` | 24 | 218 | joie, joyeuse, joyeux |  |
| `p t` | 21 | 303 | petit, petite, petits |  |
| `t n` | 21 | 130 | tenir, tenu, tenait |  |
| `k s` | 16 | 115 | xavier, cso, xviième |  |
| `d v ʁ` | 15 | 36 | devrait, devront, devra |  |
| `d ʒ` | 14 | 116 | john, geoffroy, joachim |  |

### Profile onsets never seen in Common Voice

6: `f ʁ j`, `k ʁ j`, `p l j`, `s k l`, `s p ʁ`, `ɡ l j`

### Agreement with MAUS syllabification (word types)

{'compared': 34155, 'nucleus count differs': 118}; agreement: maximal_onset 0.864

## it

84,358 clips; 55,386 word/pronunciation types; 824,100 word tokens used; 8 types skipped for unmapped symbols.

Mapping notes: {'italian geminate split': 56911, 'glottal stop dropped': 4550, 'unmapped <>': 1, 'unmapped <#tangodown_quando_tirano_giù_qualche_sito.>': 1}

Onset phones not in the profile inventory (tokens): none

### Word-initial canonical onsets (KAS)

Distinct onsets by profile status: {'split': 99, 'absent': 143}. Absent onsets by word-type threshold: {'types>=1': 143, 'types>=2': 43, 'types>=3': 20, 'types>=5': 10, 'types>=10': 4}.

Absent from the profile, most word types first (top 25):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `s k j` | 51 | 192 | schiena, schiavi, schierato |  |
| `p s` | 46 | 116 | psicologia, pseudonimo, psichiatra |  |
| `k s` | 20 | 35 | xiv, xavier, xilofono |  |
| `k n` | 10 | 29 | cnipa, know, knight |  |
| `s f j` | 6 | 9 | sfiorò, sfiancato, sfiora |  |
| `s tʃ` | 6 | 18 | schumacher, schulz, schulze |  |
| `s k v` | 6 | 12 | schwarzenegger, schwartz, schwab |  |
| `s dʒ b` | 5 | 9 | cyber-sorelle, cyber-terrorismo, cyber |  |
| `s k n` | 5 | 12 | schneider, schnitzler, schnabel |  |
| `m tʃ k` | 5 | 6 | mckinley, mckenzie, mckee |  |
| `p f` | 4 | 6 | pfeiffer, pfeffer, p-funk |  |
| `z b j` | 3 | 12 | sbiancato, sbiaditi, sbieco |  |
| `z ɡ w` | 3 | 71 | sguardo, sguardi, sguattero |  |
| `dʒ w` | 3 | 8 | giuochi, giuocando, giuocano |  |
| `p t` | 3 | 6 | pterodattili, ptuj, pterosauro |  |
| `k w j` | 3 | 6 | quietanza, quieto, quiero |  |
| `m n k` | 3 | 3 | monkey's, monkey, monkees |  |
| `d m` | 3 | 4 | dmitrij, dmytro, dmitri |  |
| `d v` | 3 | 3 | dwan, dwayne, dvořák |  |
| `ɡ s` | 3 | 3 | hsin-chu, hsu, hsi |  |
| `t n k` | 2 | 8 | tonkean, tonkeani |  |
| `k m` | 2 | 3 | kiwi, chmel'nyc'kyj |  |
| `t k` | 2 | 6 | tco, tōkei-ji |  |
| `k f` | 2 | 2 | kōfuku-ji, k-feldspato |  |
| `m k` | 2 | 2 | m'coy, mcauley |  |

### Word-internal onsets in MAUS syllabification (KAS)

Distinct onsets by profile status: {'split': 106, 'absent': 218}. Absent onsets by word-type threshold: {'types>=1': 218, 'types>=2': 86, 'types>=3': 57, 'types>=5': 33, 'types>=10': 15}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ts j` | 280 | 1,777 | attenzione, funzione, funzioni |  |
| `t l` | 77 | 282 | atleti, hitler, little |  |
| `t n` | 44 | 121 | partner, vietnam, courtney |  |
| `s k j` | 38 | 187 | rischio, maschio, rischia |  |
| `t v` | 34 | 586 | software, password, galway |  |
| `d v` | 31 | 97 | hardware, broadway, adventure |  |
| `d l` | 30 | 58 | bradley, medley, chandler |  |
| `d m` | 25 | 41 | roadmap, feldmaresciallo, edmund |  |
| `t m` | 19 | 35 | montmartre, department, frontman |  |
| `k w j` | 18 | 54 | colloquio, reliquie, soliloquio |  |
| `d n` | 14 | 31 | sidney, gardner, sydney |  |
| `k t` | 13 | 27 | plankton, zooplancton, plancton |  |

### Word-initial realized onsets (MAU)

Distinct onsets by profile status: {'split': 99, 'absent': 180}. Absent onsets by word-type threshold: {'types>=1': 180, 'types>=2': 77, 'types>=3': 54, 'types>=5': 38, 'types>=10': 28}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `n t` | 301 | 1,126 | internazionale, interno, interesse |  |
| `n d` | 175 | 443 | indicato, industriale, industriali |  |
| `m p` | 143 | 586 | importante, importanti, importanza |  |
| `n k` | 139 | 274 | incontri, incontro, incarichi |  |
| `ʒ` | 125 | 291 | già, girato, girl | ʒ |
| `n s` | 124 | 342 | insegnato, insetti, insegnante |  |
| `n v` | 116 | 388 | invece, invenzione, invertebrati |  |
| `n f` | 115 | 451 | infatti, informazioni, inferiore |  |
| `t tʃ` | 66 | 138 | città, cinque, circa |  |
| `s k j` | 65 | 192 | schiena, schiavi, schierato |  |
| `p s` | 52 | 116 | psicologia, pseudonimo, psichiatra |  |
| `n t r` | 51 | 81 | introduzione, introdotto, introdurre |  |

### Profile onsets never seen in Common Voice

15: `f r w`, `k l j`, `k r w`, `p l j`, `s d r`, `s m j`, `s v r`, `s v w`, `s ɡ l`, `s ɡ r`, `t r w`, `z v r`, `z ɡ l`, `ɡ r j`, `ɡ r w`

### Agreement with MAUS syllabification (word types)

{'compared': 53400, 'nucleus count differs': 89}; agreement: maximal_onset 0.669

## es

112,119 clips; 59,044 word/pronunciation types; 1,043,362 word tokens used; 215 types skipped for unmapped symbols.

Mapping notes: {'unmapped ts': 188}

Onset phones not in the profile inventory (tokens): {'z': 4979, 'ʃ': 814, 'ŋ': 7}

### Word-initial canonical onsets (KAS)

Distinct onsets by profile status: {'split': 83, 'absent': 237}. Absent onsets by word-type threshold: {'types>=1': 237, 'types>=2': 75, 'types>=3': 35, 'types>=5': 13, 'types>=10': 7}.

Absent from the profile, most word types first (top 25):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ʃ` | 180 | 387 | show, shows, shakespeare | ʃ |
| `tʃ ɾ` | 22 | 116 | chris, christopher, christian |  |
| `m k k` | 20 | 31 | mccartney, mckinnon, mckay |  |
| `k n` | 19 | 34 | knight, know, königsberg |  |
| `w ɾ` | 11 | 27 | wrestling, wright, wren |  |
| `tʃ j` | 10 | 18 | chiapas, chiang, chií |  |
| `p t` | 10 | 15 | ptolomeo, pterosaurio, pte |  |
| `t l` | 9 | 11 | tlacotalpan, tlaxcala, tlapacoyan |  |
| `r ʝ` | 9 | 31 | ryan, ryota, ryukyu |  |
| `ʃ j` | 7 | 8 | xiao, xiongnu, shiori | ʃ |
| `m ʝ s t` | 6 | 7 | mystic, mysterio, mysterious |  |
| `m k ð` | 6 | 10 | mcdonald's, mcdonnell, mcdonald |  |
| `ʃ ɾ` | 5 | 5 | xros, shropshire, shrapnel | ʃ |
| `m k l` | 4 | 7 | mclaren, mcloughlin, mclean |  |
| `d β` | 4 | 5 | dvořák, dvin, dvina |  |
| `w j` | 4 | 4 | wieland, wiesbaden, wiener |  |
| `ʎ w` | 3 | 25 | llueve, llueva, lluís |  |
| `k β` | 3 | 4 | quba, kōbe, kvothe |  |
| `k m` | 3 | 5 | khmer, kmart, câmara |  |
| `l ʝ` | 3 | 13 | lyon, lyon-saint-paul, lyell |  |
| `t ʝ s` | 3 | 7 | tyson, thyssen-bornemisza, thyssen |  |
| `d ʝ n` | 3 | 5 | dynamo, dynasty, dynamics |  |
| `k ʝ k l` | 3 | 5 | cycling, cyclone, cyclo-cross |  |
| `t ʝ ɾ` | 3 | 4 | tyrannosaurus, tyrant, tyrone |  |
| `tʃ w` | 3 | 4 | chuan, chueca, chua |  |

### Word-internal onsets in MAUS syllabification (KAS)

Distinct onsets by profile status: {'split': 92, 'absent': 196}. Absent onsets by word-type threshold: {'types>=1': 196, 'types>=2': 137, 'types>=3': 121, 'types>=5': 87, 'types>=10': 54}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `z m` | 466 | 3,252 | mismo, misma, asimismo | z |
| `k s` | 419 | 2,430 | existen, existe, aproximadamente |  |
| `k θ j` | 221 | 2,631 | producción, selección, construcción |  |
| `ɣ n` | 197 | 917 | significa, significado, ignacio |  |
| `z l` | 176 | 1,249 | isla, islas, trasladó | z |
| `ʃ` | 148 | 333 | washington, deshizo, deshacerse | ʃ |
| `t l` | 97 | 384 | atletismo, athletic, atlántico |  |
| `n r` | 88 | 422 | enrique, sonrisa, henry |  |
| `ð m` | 80 | 466 | administración, administrativo, administrativamente |  |
| `n l` | 56 | 184 | finlandia, enlace, enlaces |  |
| `z n` | 55 | 216 | desnudos, disney, desnudo | z |
| `p s` | 55 | 166 | cápsula, simpson, thompson |  |

### Word-initial realized onsets (MAU)

Distinct onsets by profile status: {'split': 89, 'absent': 248}. Absent onsets by word-type threshold: {'types>=1': 248, 'types>=2': 95, 'types>=3': 49, 'types>=5': 23, 'types>=10': 12}.

Absent from the profile, most word types first (top 12):

| onset | word types | tokens | examples | not in inventory |
| --- | ---: | ---: | --- | --- |
| `ʃ` | 193 | 395 | show, shows, shakespeare | ʃ |
| `ɱ w` | 46 | 426 | muerte, muestra, muerto | ɱ |
| `tʃ ɾ` | 32 | 116 | chris, christopher, christian |  |
| `m k k` | 21 | 31 | mccartney, mckinnon, mckay |  |
| `k n` | 19 | 34 | knight, know, königsberg |  |
| `ɣ ɾ j` | 15 | 112 | griega, griego, griegos |  |
| `t s` | 12 | 21 | tsunami, tsongkhapa, tsai |  |
| `tʃ j` | 11 | 18 | chiapas, chiang, chií |  |
| `p t` | 11 | 15 | ptolomeo, pterosaurio, pte |  |
| `r ʝ` | 11 | 31 | ryan, ryota, ryukyu |  |
| `β ɾ j` | 10 | 26 | brian, brión, brie |  |
| `w ɾ` | 10 | 15 | wright, wrestling, wren |  |

### Profile onsets never seen in Common Voice

4: `b l j`, `f ɾ w`, `p l w`, `ɡ l w`

### Agreement with MAUS syllabification (word types)

{'compared': 52365, 'unknown phone': 4093, 'nucleus count differs': 136}; agreement: maximal_onset 0.957
