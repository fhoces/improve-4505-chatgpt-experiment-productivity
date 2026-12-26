# Improvement of "Experimenting with Generative AI: Does ChatGPT Really Increase Everyone's Productivity?" (Nakavachara, Potipiti and Chaiwat)

arXiv 2403.01770, version 1, 29 February 2024. A later version is PIER Discussion Paper 229, January 2025 (not read).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: a Python translation of the
authors' Stata code for Tables 1 to 5 of the paper, run on the authors' posted data file. It gives the main number: 41 of 121 students
(about 34 percent) did not score higher in the writing tasks with ChatGPT than without it. Everything is in `improved/`. It holds none of the
authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2403.01770.
- **The authors' data and Stata code** (public, free, downloaded in a browser): Mendeley Data, "ChatGPT Experiment Thailand", DOI
  10.17632/svv3gs5yfv.1, https://data.mendeley.com/datasets/svv3gs5yfv/1. The one file used here is `ALL Data for Analysis ID Anonymous.dta`.
  The do-file `ChatGPTCode.do` is the source of the translation and is not needed to run it. Both sha256 are in `improved/inputs/SOURCES.tsv`.
- **The students' written answers, the task texts and the marking guide**: not public. The data file holds the experts' scores, not the answers.

## Running

Python 3 with pandas, numpy and scipy. From `improved/`, with the data file in `inputs/`:

    python3 code/run_all.py inputs
    python3 test/test_planted.py inputs

The first takes a few seconds, writes the results to `out/`, and stops with an error when a check fails. The second plants errors in copies
of the data and confirms that the checks catch them.
