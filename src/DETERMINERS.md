# Kadiwéu demonstrative determiners

This change implements the converter follow-up to [#188](https://github.com/leoalenc/kadiweu/issues/188) and reuses the paradigms from #186 for #180, #185 and #187. The analysis of *-tawece* remains open under #118 and #188. The converter retains the previous output for these forms.

## Behavior

The new determiner_features() function in src/kadiweu_morphology.py indexes both paradigms, including reduced forms and plural variants in -owa. It returns a fresh feature mapping. The analyzer uses exact matches after initial-letter normalization, recognizes ǥ, handles the documented spelling variants Nigijoa and nigidiwa, and removes -taGa only for DAPL. CorrectForm and StandardForm can supply spelling evidence. The surface form remains unchanged.

The DET branch of src/kadiweu_et_morphology.py fills missing features independently, including when source splits already identify the classifier. Only proximal forms receive Deixis=Prox. Explicit features win, and conflicting proposals produce diagnostics on stderr. The converter passes sentence UID and word ID for both ordinary words and multiword token components. The existing CoNLL-U enrichment utility also uses the shared analysis. That utility retains its broader pre-existing behavior for other features and parts of speech.

## Regression results

The 21 December 2026 audit used the three repository JSON exports and the corrected reference kbc_unicamp-ud-test(10).conllu. All 199 reference sentences aligned by sent_uid with the 206 draft sentences. The test fixture records 126 in-scope determiner targets and a separate baseline guard for ijotawece in ped-gramm-39.

| Feature | Result on 126 in-scope tokens |
|---|---|
| Number | 106 correct before, 126 after. All 17 missing singulars and three missing plurals recovered. |
| PronType | All 126 Dem. Five missing values recovered. |
| Gender | All 126 match the reference. |
| Deixis | All 126 match, including absence on bare forms. |
| NumClass | All 115 existing reference values match. The other 11 targets use the proposed #180 assignments, with five Sitting, three Going and three Standing. |

The fixture intentionally records the old converter output for ijotawece rather than imposing the reference analysis. Its absence of Number and PronType is expected for this test. No decision about a floating quantifier or totalitative marker is encoded. Across the 206 drafts, 27 words changed only in FEATS, including three outside the reference (hil-data-46, hil-data-47 and van-data-45). All -tawece rows were unchanged. A second enrichment pass produced identical text.

## Validation

The combined drafts passed level 3. Full validation with udtools 0.2.9 and the 21 December 2026 [UD feature registry](https://github.com/UniversalDependencies/tools/blob/master/data/feats.json) found the same seven errors before and after the patch. Warnings fell from 12 to five. The older registry bundled with this package does not recognize Kadiwéu NumClass or Deixis=Prox. Use an up-to-date UD tools data directory when reproducing the results.

The existing errors concern Ninitibigiwaji (hil-data-32), eetaGa (hil-data-65, two errors), eteyo (van-data-49), ewi (van-data-61) and metaGa (van-data-72, two errors). The remaining PronType warnings concern icawataGa, ijotawece, daGaxa twice and oko. The draft analysis of icawataGa differs from the reference tokenization in ped-gramm-28 and needs separate review.

## Source versions

The patch was verified against these GitHub main file blob IDs. They identify individual files.

| Module | Original Git blob |
|---|---|
| src/kadiweu_morphology.py | bc2a741a8df304b7422a2f8de20ca0898475da37 |
| src/kadiweu_et_morphology.py | 39b481e6725800d70242aca3c95c28ec21d62060 |
| src/kadiweu_json_to_conllu.py | d09232a5a1954296495c918faa605fd9a935a744 |
