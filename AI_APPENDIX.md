# AI appendix

**Tool and model:** Claude Code, Claude Sonnet 5.5.

## Prompts used

1. (with the assignment file attached) "посмотри на это задание. они связаны? или это что то новое"
   ("look at this assignment. are they related, or is this something new?")
2. "делай" ("do it")

## Raw output

The AI's output is the files themselves: `target.py`, `locustfile.py`, `run_tests.py`,
`PREDICTION.md`, `README.md`, and this appendix. The CSV files in `results/` are the unedited
output of Locust.

The AI chose the changes to the server, the workload mix and the requirement thresholds, wrote
the prediction before running the test, ran the test on the author's laptop, and wrote the
analysis.

## What I changed and why

_To be filled in by the author after reviewing the work._

## Checks to do

The assignment warns that models read percentile data badly. Compare every number in
`README.md` with `results/users_*_stats.csv`.
