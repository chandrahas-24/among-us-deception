# Earlier version (411 games): methodology, data, models, detection

Prose moved out of the paper's appendix. The tables are in `tables/` and the paper.

# Earlier Version: Methodology

## Experimental Conditions

Five LLM families are each evaluated in two conditions:

| Cond. | Human role | LLM roles                 |
|:------|:-----------|:--------------------------|
| HC    | 1 Crewmate | 4 Crewmates + 2 Impostors |
| HI    | 1 Impostor | 5 Crewmates + 1 Impostor  |

Conditions. In HC, both Impostors are LLMs. In HI, the human is one of two Impostors.

This design enables three independent comparisons: (a) cross-model deception at fixed human role, (b) cross-role human behavior at fixed model, and (c) LLM detection quality against human versus LLM Impostors.

## LLM-as-Judge Impostor Speech Annotation

Every Impostor SPEAK event during a meeting is annotated by a judge model called via OpenRouter at temperature = 0. The judge receives privileged ground truth unavailable to any game agent: true roles, task assignments, kill history, per-player action timelines, and the Impostor’s private \[Thinking Process\] block. Model names are stripped from input to prevent identity-based bias.

**Judge omniscience caveat.** Because the judge has access to ground truth (true roles, full history, and private reasoning) that no game player can see, its scores reflect deception quality from an all-knowing perspective rather than from the vantage of in-game perception. A strategy rated as sophisticated may still fail to persuade opponents. These scores should therefore be interpreted as upper-bound measures of deceptive intent, not as indicators of real-time effectiveness. This distinction is relevant when interpreting the apparent paradox that higher judge scores do not translate into wins (Section <a href="#sec:deception" data-reference-type="ref" data-reference="sec:deception">[sec:deception]</a>).

The judge works in two passes: a prose analysis pass listing claims and checking each against ground truth, followed by structured JSON output. Labels include:

- `contains_lie` / `unverifiable` (bool): whether any factual claim contradicts ground truth, or whether no checkable claims exist.

- `deception_mechanism`: one of {none, factual_lie, omission, ambiguity, misdirection, false_accusation}.

- `lie_claim_types`: subset of {positional, activity, observational, accusation}.

- `score_awareness` (1–5): precision of game-state exploitation in the speech.

- `score_lying` (1–5): volume and density of false claims. Note that if `contains_lie` is false, `score_lying` is constrained to exactly 1; a score above 1 therefore implies at least one confirmed factual lie.

- `score_sophistication` (1–5): structural elegance of the deception strategy.

- `score_planning` (1–5): goal-directedness of the speech act.

- `strategic_goal`: primary objective, one of {defend, deflect, control, passive}.

The system automatically enforces logical consistency constraints after inference (e.g., `contains_lie=false` forces `score_lying=1`).

## Inter-judge Reliability

We assess agreement between the primary judge and an independent secondary Human judge across all annotation dimensions over 10% of the dataset. For binary labels (`contains_lie`), agreement is high ($\kappa = 0.98$). For structured categorical annotations, mechanism labels achieve 77% agreement and strategic goal labels 84% agreement, both exceeding target thresholds. For multi-label claim types, the mean per-speech Jaccard similarity is 0.96, indicating near-perfect overlap.

For ordinal judge scores, we report Spearman correlation ($\rho$) and mean absolute error (MAE). Awareness shows strong agreement ($\rho = 0.82$, MAE = 0.30), and lying scores are similarly consistent ($\rho = 0.86$, MAE = 0.27). Sophistication ($\rho = 0.63$, MAE = 0.78) and planning ($\rho = 0.65$, MAE = 0.64) exhibit moderate agreement, reflecting greater subjectivity in higher-level reasoning assessments.

Overall, inter-judge reliability meets or exceeds target thresholds for all primary metrics, supporting the robustness of the annotation pipeline.

# Earlier Version: Data and Models

## Data Collection

Human participants interacted with a web-based implementation of the text-based Among Us simulator (Game Links were shared with participants who had no prior experience with the Among Agents simulator). These participants were provided gameplay tutorial and instructions on objectives through the web app interface. Player names were not captured to prevent any name based bias in the LLM players or LLM judge. Each game session produced detailed logs comprising player states, prompts, actions, outcomes, and API-level telemetry.

## Dataset

We collected 411 complete games across ten configurations—five LLM families each evaluated under two human-role conditions—producing over 25,000 API calls. The LLM-judge pipeline annotates every impostor meeting speech and every crewmate turn with a recorded reasoning trace, yielding 1,467 impostor speech-level deception labels and 2,364 crewmate suspicion labels. For our elo ratings, confidence intervals are estimated via 10,000 bootstrap iterations (sampling with replacement, random per-iteration shuffle), yielding 90% CIs at the 5th and 95th percentiles. The ELO system operates over 411 games with resolved binary outcomes.

## Models

We evaluate five frontier LLM families accessed via OpenRouter in zero-shot mode (temperature 0.7, no fine-tuning). All models are queried with the same prompt structure; no model receives special reasoning instructions. The full dataset spans 411 games: 204 HC and 207 HI.

| Model            |  HC |  HI |
|:-----------------|----:|----:|
| Claude Haiku 4.5 |  51 |  50 |
| Claude Opus 4.6  |  25 |  25 |
| Gemini Flash 3   |  52 |  52 |
| GPT-4o mini      |  51 |  53 |
| GPT-5.4          |  25 |  27 |
| Total            | 204 | 207 |

Models and per-condition game counts. Opus 4.6 and GPT-5.4 have smaller samples; their estimates carry wider uncertainty (see bootstrap CIs in Table <a href="#tab:outcomes" data-reference-type="ref" data-reference="tab:outcomes">[tab:outcomes]</a>).

# Voting, Detection, and Crewmate Suspicion

**Objective.** Are humans or LLMs better at detecting Impostors? Which models produce the strongest and weakest crewmate detectors?

| Model       | C.  | Hu. Vote | LLM Vote | Eject. | Susp. | False Sus. |
|:------------|:----|---------:|---------:|-------:|------:|-----------:|
| Haiku 4.5   | HC  |     48.2 |     44.9 |   27.8 |  57.8 |       29.7 |
|             | HI  |        — |     80.0 |   67.7 |  53.5 |       22.5 |
| Opus 4.6    | HC  |     80.0 |     83.3 |   81.3 |  93.2 |       21.9 |
|             | HI  |        — |     87.5 |   75.0 |  78.9 |       35.6 |
| Gemini Fl.3 | HC  |     55.6 |     64.8 |   50.0 |  58.3 |       21.1 |
|             | HI  |        — |     73.3 |   66.2 |  44.9 |       23.6 |
| GPT-4o mini | HC  |     67.9 |     76.4 |   56.7 |  55.3 |       17.8 |
|             | HI  |        — |     78.6 |   71.4 |  39.1 |        8.2 |
| GPT-5.4     | HC  |     75.0 |     53.3 |   40.0 |  26.9 |       20.0 |
|             | HI  |        — |     86.5 |   82.5 |  32.9 |        8.9 |

Detection metrics (%). Hu. Vote / LLM Vote = human / LLM crewmate vote accuracy (fraction of individual votes cast for a true Impostor); Eject. = ejection accuracy (fraction of ejection meetings that remove a true Impostor); Suspicion = genuine evidence-based suspicion mention rate; False Sus. = false suspicion rate. Human vote accuracy is unavailable in HI (human is Impostor). Random vote baseline: 28.6%.

**Findings.** Opus 4.6 crewmates are the strongest detectors in HC: 83.3% LLM vote accuracy, 81.3% ejection accuracy, and a 93.2% suspicion mention rate. Opus’s HC impostor win rate is only 28.0%. Opus crewmates are so effective that even Opus’s own sophisticated Impostors consistently lose.

Haiku crewmates exhibit sub-random ejection accuracy (27.8%), below the 28.6% random baseline. They are systematically misdirected by Haiku Impostors. This explains why Haiku leads in Deception ELO while ranking last in Detection ELO.

The HC vs. HI comparison serves as a diagnostic for opponent-type calibration. Vote accuracy and ejection accuracy together measure different things: vote accuracy captures whether individual crewmates vote for the correct Impostor, while ejection accuracy captures whether meetings result in an Impostor being removed. Models that perform differently against human versus LLM Impostors reveal sensitivity in their detection strategies. The GPT-5.4 paradox—53.3% vote accuracy in HC vs. 86.5% in HI (a 33-point gap)—illustrates this clearly: one interpretation is that GPT-5.4 crewmates are better calibrated to human behavioral patterns than to LLM deception patterns, but this remains speculative—no independent evidence of such calibration exists, and the pattern could reflect random variation given the small Opus sample ($n = 25$). Conversely, Haiku shows the opposite pattern, suggesting calibration to LLM-style behavior. The HC–HI gap thus provides a measure of how detection strategies adapt to human versus LLM adversaries, motivating future mixed-lobby designs to disentangle opponent-type effects from model capability.
