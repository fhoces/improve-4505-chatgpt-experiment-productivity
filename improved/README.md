# Experimenting with Generative AI (Nakavachara, Potipiti and Chaiwat, 2024): Tables 1 to 5 in Python

The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: the one command. It translates the authors' do-file for Tables 1 to 5, writes `out/results.tsv`, then calls the checks.
  It never reads the printed numbers.
- `test/targets.tsv`: the printed numbers compared, with their place in the paper. `test/check_targets.py` compares them with
  `out/results.tsv` and writes `out/checks.txt`.
- `test/test_planted.py`: planted errors that the checks must catch.
- `inputs/SOURCES.tsv`: address and sha256 of the authors' files. Put the data file in this folder.
- `out/`: our numbers, the checks and the choices.
- `log/frozen.txt`: the rule and the choices, written before the data file was opened, with one addition made after the first run.
