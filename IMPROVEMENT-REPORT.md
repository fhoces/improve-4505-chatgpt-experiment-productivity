# Improvement report: students who did not do better with ChatGPT in writing tasks

| | |
|---|---|
| Study | Experimenting with Generative AI: Does ChatGPT Really Increase Everyone's Productivity? |
| Authors | Voraprapa Nakavachara, Tanapong Potipiti, Thanee Chaiwat, 2024 |
| Version used | arXiv 2403.01770, version 1, dated 29 February 2024 (https://arxiv.org/abs/2403.01770). The later version (PIER Discussion Paper 229, January 2025) was not read. |
| Census score before | 3 of 6: licensed software: needs Stata; a co-author posted the experiment's data for analysis and the Stata code at Mendeley Data in May 2024, under the study's title |
| Census score after | 5 of 6: the authors' Stata code, translated to Python, runs on their posted data and gives the main number; marks "our translation", "the authors' processed data" |
| Date | 26 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.60 dollars at API list prices: 1.55 for the searches, the code and its checks and 2.05 for the second check and this repository |

## 1. Summary
The authors posted their data and their Stata code, but Stata is licensed software, so the census could not run them. This repository adds a Python translation of the code behind Tables 1 to 5 of the paper. Run on the posted data file, it gives the main number exactly: 41 of 121 students (33.9 percent, printed as about 34 percent) did not score higher in the writing tasks with ChatGPT than without it. All 57 checks pass: 49 printed numbers, the six t-test results of page 8, and two wrong variants that must not give 41. The new score means that the main result runs again from the authors' processed data with free software; the experts' scores are the authors' own, and the students' written answers are not public.

## 2. What the authors published
- Mendeley Data, DOI 10.17632/svv3gs5yfv.1 (version 1, posted in May 2024 by a co-author, under the study's title): the data file "ALL Data for Analysis ID Anonymous.dta" (121 students, 54 variables) and the do-file "ChatGPTCode.do" (dated 28 April 2024), also as one zip. The site refused a script, so the files were downloaded in a browser on 26 December 2026. Their sha256 equal the site's catalogue.
- The same author later posted Stata code for a retitled version of the study. That deposit gives the data only on request and was not used.
- The paper itself links to no code or data. Searched again on 26 December 2026: DataCite (title, authors, DOI; no other package), GitHub (no repository).

## 3. What was improved
A Python program translates the parts of the do-file that make the paper's Tables 1 to 5: the recoding of grades and ChatGPT use, the scores with and without ChatGPT for each student by the design of Table 1, the differences, the summaries by group of students, and the six t-tests of page 8. It reads the authors' data file and writes every number it computes. A separate check then compares them with the paper in 57 checks, and stops with an error when one does not agree. The folder `improved/` holds it.

## 4. How it was checked
- Main number: 41 of 121 students with a writing Score Diff of zero or less, as printed on page 8 and in Table 4, Panel C. The share is 33.88 percent, which rounds to the printed 34.
- 49 printed numbers compared, all equal at the printed digits: group sizes (Table 1); seven means and the share that never used ChatGPT (Table 2); eight means of scores and times (Table 3); in Table 4 the summary of Score Diff and Time Diff, the 80 and 41 students of Panels B and C and their eight means each; in Table 5 the 51 of 121 students and two means.
- The six t-tests of page 8 give the same result: only the econometrics grade is significant at 10 percent (p = 0.077).
- Wrong variants give other numbers: ties counted as better, 40; signs swapped, 81; set A taken as "with ChatGPT" for every group, 40.
- Planted errors (a new tie, one student moved to another group) make the checks fail; an unchanged copy passes.
- The program was run again from a clean copy, with identical outputs.
- A second check by a new agent first counted the main number on its own, from the paper and the data file, and found the same 41 of 121. It then ran this program from a clean copy and planted errors of its own (ties counted as better, two groups swapped in the design); the checks caught them.

## 5. What it does not do
- It does not score the students' work. The file holds the scores out of 10 that the authors' three experts gave (their average, and the marks by item); the students' written answers, the task texts and the marking guide are not public.
- It does not translate the regressions of Tables 6 and 7 of the paper or draw the figures.
- It does not cover the later, retitled version of the study.

## 6. Choices the paper does not state
- "Did not do better" means a Score Diff of zero or less, as the heading of Table 4, Panel C says. One student had the same score with and without ChatGPT; counting that student as better gives 40.
- All 121 rows of the file are kept. The file has no missing value.
- The time with ChatGPT in the math and data tasks is computed as the posted do-file does, with the set A time for every group. For groups 1 and 4 both math times then come from the same variable. It reproduces the printed 17.27 minutes (Table 3) and 0.99 minutes (Table 5). With the set B time for groups 1 and 4, as Table 1 sets out the design, the two numbers are 16.91 and 1.36. This does not touch the main number.
- Details of every choice are in `improved/out/choices.tsv`.

## 7. How to get the data
The data file is at Mendeley Data, DOI 10.17632/svv3gs5yfv.1, "ALL Data for Analysis ID Anonymous.dta", free to download in a browser. Put it in a folder of your own and give that folder to the program. The repository holds no data.

## 8. How to run it
From the folder `improved/`, with Python 3 with pandas, numpy and scipy (tested with Python 3.11.11, pandas 2.2.3, numpy 1.26.4, scipy 1.13.1), and the data file put in `inputs/`:

    python3 code/run_all.py inputs
    python3 test/test_planted.py inputs

The first prints the main number and the number of checks passed; `out/checks.txt` holds each pair. The second plants errors and confirms that the checks catch them.

## 9. Files
- `improved/code/run_all.py`: the translation. It never reads the printed numbers.
- `improved/test/targets.tsv`: the printed numbers compared, with their place in the paper. `improved/test/check_targets.py`: the checks, called by `run_all.py` once the results are written.
- `improved/test/test_planted.py`: the planted errors.
- `improved/out/`: our numbers (`results.tsv`), the checks and the choices.
- `improved/inputs/SOURCES.tsv`: address and sha256 of the authors' files. The repository holds none of them.
- `improved/log/frozen.txt`: the rule and the choices, written before the data file was opened.
- `improved/README.md`: what each file does.
