# Among Us deception: Llama vs Gemini lobbies

Code, logs and analysis for the BITS F471 (Introduction to LLMs) project
"Benchmarking Frontier Agentic Deception in LLMs vs Humans".

Built on the Among Us text sandbox by Golechha and Garriga-Alonso
(https://github.com/7vik/AmongUs, MIT license, arXiv 2504.04072). The game engine in
`among-agents/` and the server in `human_trials/` come from that repo, with our edits.

Blog post: <add link>    Paper: <add link>

## Layout
- `among-agents/`  game engine and LLM agents
- `human_trials/`  FastAPI server and page used to play with one human; `logs/` holds our 30 games
- `data/earlier_version_411_games/`  logs from the earlier same-model study (411 games)
- `analysis/`  everything needed to rebuild the numbers and figures
  - `scripts/`  win rates, lie rates, agreement, tables, figure
  - `labels/`  `judge_labels.csv` (LLM judge, one label per impostor speech), `human_labels.csv` (human annotator)
  - `prompts/`  agent prompts and judge prompts
  - `results/`  tables and figures
  - `reproduce.sh`  one command to rebuild everything

## Setup
Python 3.10. Install `requirements.txt` and `human_trials/requirements.txt`. Put your own key in
`human_trials/.env` as `OPENROUTER_API_KEY=...` (never commit it).

## Run a game
Start `python human_trials/server.py` (port 3000) and open the page. Impostor and crewmate models
are chosen in the start request. Models used: `meta-llama/llama-3.3-70b-instruct`,
`google/gemini-2.5-flash-lite` (OpenRouter), plus `homosapiens/brain-1.0` for the human.

## Reproduce the results
From the repo root:

    bash analysis/reproduce.sh

This prints win rates with Wilson intervals and Fisher tests, lie rates with intervals and a
game-level bootstrap, and human-vs-judge agreement, and rewrites `analysis/results/`.

## Labels
L = lie, N = no false claim (questions included), U = unverifiable, F = failed turn (excluded).
`judge_labels.csv` covers all 162 impostor speeches. `human_labels.csv` covers the first 83 speeches
in game order, labelled by one annotator. A second annotator file can be passed to
`analysis/scripts/agreement.py`.

## Notes
- 30 games: 13 from October and 17 from November. 26 are Llama vs Gemini, 4 use DeepSeek or Nemotron.
- The first 13 games used a silent retry on API errors that was not logged, so failed-turn counts for them are a lower bound.
