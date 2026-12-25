# Leptospirosis in Sri Lanka: which febrile patients had it?

A Fieldwork worked example, for teaching. It uses the largest field study of leptospirosis in Sri Lanka: 1,734 febrile
patients in eight hospitals, 2016 to 2019, one row per patient. Each patient was tested several ways: qPCR on up to five
specimens, culture, and the microscopic agglutination test (MAT) on an acute and a follow-up sample. The study's own
final diagnosis is in the file. The example applies the study's definition of a confirmed case across a patient's
test columns, and checks it against that diagnosis.

| File | What it holds |
| --- | --- |
| `data/leptospirosis_clinical_data.csv` | The study's data as published, unchanged: 1,734 rows, 806 columns |
| `data/leptospirosis_dictionary.csv` | Each of the 806 columns with the study's label for it and the labels of its codes, read from the study's SPSS file |
| `source/Leptospirosis clinical data.sav` | The study's SPSS file, as published: the same data, with the labels |
| `source/Code book for csv data.xls` | The study's code book, as published |
| `scripts/dictionary.py` | Writes the dictionary from the SPSS file, in plain Python |
| `fieldwork-project.json.gz` | The Fieldwork project, one workflow: *Which febrile patients had leptospirosis, by the study's own definition?* |
| `manual.json` | The steps that build the project from an empty canvas, as the Manual tab shows them |
| `NOTICE.txt`, `provenance.json` | Where the data come from, their terms, and what was done |

**Terms.** The data are CC BY 4.0, as the study published them. `LICENSE` (CC0) covers this repository's own files
(the script, the dictionary and the documentation), not the data.

**The codes.** qPCR: 1 Confirmed, 2 Probable, 3 Not detected. Culture (`Isolate`): 1 Isolated, 2 No growth, 98 No
samples. Final diagnosis (`Final`): 1 Confirmed, 2 Not detected. A qPCR result of 99 has no label in the SPSS file; it
is read here as not done. A blank MAT titre was not measured.

**The workflow.** It reads the patients with their tests and the 76 MAT titres: 38 serovars, each with an acute and a
follow-up titre, in two panels. Query tables then applies the definition the paper states: a case is confirmed by qPCR
confirmed in any specimen, by culture, or by a positive MAT. MAT is positive with one titre of 1/400 or more, or, in
paired samples, with seroconversion or a four-fold rise. A second query counts the patients by the study's final
diagnosis and by the definition:

| Study's final diagnosis | Confirmed by the definition | Not confirmed | Total |
| --- | --- | --- | --- |
| Confirmed | 586 | 5 | 591 |
| Not detected | 3 | 1,140 | 1,143 |

The two agree for 1,726 of the 1,734 patients.
- **The 5:** confirmed by the study, with no positive test or titre in the file.
- **The 3:** not confirmed by the study. Each has a follow-up titre of 1/50 where the acute titre was blank or 0, which
  the definition as written counts as seroconversion. The paper's Table 1 holds the exact rule; it was not read for
  this example.

A third query counts the confirmed cases by the first test that confirms them, in the order the query lists them.
Whole-blood qPCR confirms 322, as the paper reports.

**Writing the definition.** The definition needs 38 terms for seroconversion or a four-fold rise, one per serovar, and
76 for a single titre of 1/400. The query writes each one out. Python's `sqlite3` gives the same counts for the same
rows.

**Limits.**
- The rule reproduces the study's diagnosis but is not the study's code: the 8 disagreements are reported, not
  explained.
- The test columns are wide, one row per patient. The other shape, one row per specimen, which needs a rollup within
  each patient, is not covered here.

Sources:
- Agampodi S. Demographic, exposure, clinical, biochemical and diagnostic data of febrile patients recruited for the
  largest field study on leptospirosis in Sri Lanka. Mendeley Data, version 4, 31 May 2022.
  doi:10.17632/zmxmp42g9p.4. CC BY 4.0.
- Warnasekara J, Srimantha S, Kappagoda C, Jayasundara D, Senevirathna I, Matthias M, Agampodi S, Vinetz JM.
  Diagnostic method-based underestimation of leptospirosis in clinical and research settings; an experience from a
  large prospective study in a high endemic setting. PLoS Neglected Tropical Diseases 2022;16(4):e0010331.
  doi:10.1371/journal.pntd.0010331. CC BY 4.0.
