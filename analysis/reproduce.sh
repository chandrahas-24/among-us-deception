#!/usr/bin/env bash
# Run from the repository root:  bash analysis/reproduce.sh
set -e
LOGS=${1:-human_trials/logs}          # folder holding the <date>_exp_N game folders
mkdir -p analysis/results
# per-game audit table (winner, human role, failed turns, ...)
python analysis/scripts/audit_basic.py "$(dirname "$LOGS")" analysis/results/audit_basic.csv >/dev/null
python analysis/scripts/stats.py analysis/results/audit_basic.csv      # win rates, Wilson CIs, Fisher
python analysis/scripts/make_tables.py                                 # LaTeX tables
python analysis/scripts/judge_tally.py                                 # lie rates, CIs, Fisher, bootstrap
python analysis/scripts/agreement.py                                   # human vs LLM judge
python analysis/scripts/make_figure.py                                 # mixed_results.png/pdf
