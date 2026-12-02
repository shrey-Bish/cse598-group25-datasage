<div align="center">

<img src="docs/readme/banner.svg" alt="DataSage: an agent that checks, fixes and asks before it answers" width="100%">

<br>

<a href="https://cse598-group25-datasage.vercel.app"><img alt="Live demo" src="https://img.shields.io/badge/live_demo-open_the_app-006925?style=flat-square"></a>
<a href="https://github.com/shrey-Bish/cse598-group25-datasage/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/shrey-Bish/cse598-group25-datasage/actions/workflows/tests.yml/badge.svg"></a>
<img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-12171b?style=flat-square">
<a href="docs/final/poster/Group25_Poster.pdf"><img alt="Poster" src="https://img.shields.io/badge/poster-PDF-af2b25?style=flat-square"></a>
<img alt="CSE 598 Group 25" src="https://img.shields.io/badge/CSE_598-Group_25-4f565e?style=flat-square">

**[What it does](#what-it-does) · [How it works](#how-it-works) · [See it run](#see-it-run) · [Results](#results) · [Failures and limits](#failures-and-limitations) · [Team](#team-and-contributions) · [Get started](#get-started)**

</div>

<br>

> **DataSage** takes a messy CSV or Excel file and a plain-English question. It finds the problems in the data,
> fixes the safe ones, **asks you before any risky change**, and then answers on the cleaned table with a log of
> every change and a plain pandas script that repeats it.

<table>
<tr>
<td align="center" width="25%"><h2>95.5%</h2>right answers on 200 questions</td>
<td align="center" width="25%"><h2>46.5%</h2>for a single LLM call on the same questions</td>
<td align="center" width="25%"><h2>0</h2>valid cells damaged, in every run</td>
<td align="center" width="25%"><h2>12 / 12</h2>on the stakeholder's acceptance test</td>
</tr>
</table>

**Final version:** branch `main`; the commit graded is the one tagged `final` ([Releases](https://github.com/shrey-Bish/cse598-group25-datasage/releases)).

**Stakeholder:** Vyshanth Buddani ([@VB914](https://github.com/VB914)), who proposed the project
([original proposal and baseline](https://github.com/VB914/DataSage)). Capstone for CSE 598 Agentic AI, Arizona
State University, Fall 2026.

<details>
<summary><b>For graders: where each rubric item is</b></summary>

| Rubric item | Section | Main evidence |
|---|---|---|
| 1. Problem, stakeholder needs, deliverables | [What it does](#what-it-does) | success criteria table, [meeting notes](docs/meetings/), [acceptance test](docs/final/acceptance_test.md) |
| 2. Agentic system and technical quality | [How it works](#how-it-works), [See it run](#see-it-run) | [`datasage/`](datasage/), [recorded run](docs/final/demo/), [live app](https://cse598-group25-datasage.vercel.app) |
| 3. Evaluation and results | [Results](#results) | [`eval/results/`](eval/results/), [findings](docs/final/) |
| 4. Failure analysis and limitations | [Failures and limitations](#failures-and-limitations) | [root causes](docs/final/findings_scale_and_ablations.md), [real files](docs/final/real_files.md) |
| 5. Repository and reproducibility | [Get started](#get-started), [Reproduce the evaluation](#reproduce-the-evaluation), [External code](#external-code-models-data-and-services) | this README, [`tests/`](tests/), CI |
| 6. Poster | [docs/final/poster/](docs/final/poster/) | [Group25_Poster.pdf](docs/final/poster/Group25_Poster.pdf) |
| 8. Individual contributions | [Team and contributions](#team-and-contributions) | PR, commit and file links per student |

</details>

## What it does

**Who it is for.** People who get spreadsheets from someone else (sales, HR, operations, inventory) and need a
number they can trust, without writing pandas themselves.

**The problem.** Messy files change answers without any warning. A duplicate row, a lowercase label or a
negative quantity is enough to make a total wrong. Fixed cleaning scripts miss what they were not written for,
and a single LLM call edits data it should not touch and leaves no record.

**What we delivered.** An agent (`datasage/`), a command line, a browser app (local and
[hosted](https://cse598-group25-datasage.vercel.app)), cleaning recipes that replay on next month's file, a
benchmark with three baselines, and four studies. Each run writes `report.md` (every change and who approved
it), `cleaned.csv` (the original file is never changed), `replay.py` (the same fixes in plain pandas) and
`trace.jsonl` (every tool call).

**Success criteria** agreed with the stakeholder on October 28 ([notes](docs/meetings/2026-10-28-review.md)),
and the final result:

| Criterion | Target | Final result | |
|---|---|---|:-:|
| Answer accuracy | at least 90% | **95.5%** on 200 questions (95% range 92.0 to 98.5) | ✅ |
| Damaged valid data | zero | **0** cells | ✅ |
| Planted errors handled | at least 80% | **93.0%** | ✅ |
| Completion and tool-call success | at least 95% | **100%** of runs finish; 0 tool errors on the 80-question check | ✅ |
| Approvals per question | at most 3 | **2.2** (176 over 80 questions) | ✅ |
| Time per question, small model | at most 60 s | **18.5 s** median (27 s while other studies shared the API) | ✅ |
| Cost | reported in tokens | **61,680** tokens median per question | ✅ |
| Acceptance test | 3 files, at least 90%, no corruption | **12 / 12**, 0 cells changed | ✅ |

Sources: [findings_scale_and_ablations.md](docs/final/findings_scale_and_ablations.md),
[regression_check.md](docs/final/regression_check.md), [acceptance_test.md](docs/final/acceptance_test.md).

## How it works

<img src="docs/readme/workflow.svg" alt="Input, planner, approval gate, tools and validator, coverage check, output; the loop repeats until every needed column is checked" width="100%">

A ReAct-style loop. The planner model never edits data: it only picks the next tool, and pandas code we wrote
and tested does the work. The model sees a profile of each column, up to 12 sample rows and the results of the
checks it runs, never the whole table.

| Mechanism | When it is used | What it changes (evidence) |
|---|---|---|
| **Planner (LLM tool calls)** | every step | picks a check (duplicates, labels, numbers, ranges, dates, formulas) or a fix; Qwen3-30B by default |
| **Approval gate** | before any fix that removes rows or changes values in a way that could be wrong | with every risky fix refused, accuracy falls from 95.5% to **12.0%** |
| **Full memory** | the whole run | a compact memory drops accuracy to **86.0%** and uses 25% more tokens |
| **Coverage check** | before answering | sends the agent back if a question column was never checked; without it, accuracy is **91.5%** |
| **Validator** | after each fix | checks that no row was lost by accident; no measurable accuracy effect, kept as a safety net |
| **Report and replay** | at the end | every change, its risk and who approved it; `replay.py` repeats the fixes without the AI |

## See it run

A live run on the [hosted app](https://cse598-group25-datasage.vercel.app) (December 1, 2026): the
stakeholder's 8-row sales file and the question *"What was total revenue by category?"*. The app finds the
duplicate order and asks; merges the lowercase labels on its own (a safe fix); asks before dropping the row with
quantity −1; then answers **Accessories 830, Electronics 2,245** with every change and who approved it.

<img src="docs/readme/demo.gif" alt="Live run of DataSage in the browser: two approval cards, then the answer Accessories 830 and Electronics 2,245" width="100%">

<sub>Screen frames from the real run, not a mock-up. The run took 90 seconds because the model service was busy;
on a quiet service the same run takes about 10 seconds.</sub>

A real run in the browser app on the 1,208-row sales sample, question *"What was total revenue by category?"*.
The app pauses on each risky fix and shows the exact rows before anything changes:

<img src="docs/final/poster/figs/app_shot.png" alt="The browser app waiting for approval to drop rows with a negative quantity, showing the exact rows" width="100%">

A recorded command-line run on the stakeholder's own 8-row file (30B model, [docs/final/demo/](docs/final/demo/)), where the
duplicate removal was approved and the two other risky fixes were refused:

```text
[   2.0s] check_duplicates({}) -> ok count=1 rows=[4]
    [approval] drop_duplicates (medium risk): removed 1 exact duplicate row(s) -> APPROVED
[   3.6s] check_label_variants({"column": "Category"}) -> 'accessories'→'Accessories', 'electronics'→'Electronics'
[   5.1s] normalize_labels(...)  -> merged 2 label variants, 2 cells (low risk, no approval needed)
[   6.4s] check_out_of_range({"column": "Quantity", "minimum": 1}) -> ok count=1 rows=[6]
    [approval] exclude_rows (high risk): excluded 1 row(s): [6] -> REJECTED
[   9.3s] check_dates({"column": "Date"}) -> ok count=1 rows=[5]
    [approval] set_missing (high risk): Date: set 1 value(s) to missing -> REJECTED
[  11.1s] analyze({"agg": "sum", "group_by": ["Category"], "metric": "Revenue"})
answer: {'Accessories': 830.0, 'Electronics': 2185.0}     14 tool calls · 3 approvals · 13.1 s
```

The raw file gives four categories and counts the duplicate twice (Accessories 1,350). Here the refused row
stays in and is listed as a caveat; approving it as well gives Electronics 2,245, as in the banner above.
Outputs of this run: [report.md](docs/final/demo/report.md) · [cleaned.csv](docs/final/demo/cleaned.csv) ·
[replay.py](docs/final/demo/replay.py) · [trace.jsonl](docs/final/demo/trace.jsonl) ·
[console.txt](docs/final/demo/console.txt).

## Results

<img src="docs/readme/results.svg" alt="Right answers on 200 questions: DataSage 95.5%, fixed script 49.0%, single LLM call 46.5%, stakeholder script 6.0%" width="100%">

| System | Right answers (200 questions) | Damaged cells | Hard split (40 questions, 343 to 1,935 rows) |
|---|---:|---:|---:|
| **DataSage** (Qwen3-30B, the default) | **95.5%** (92.0 to 98.5; 4 runs 94.0 to 96.0) | **0** | 90.0%, then **100%** (80 of 80, two seeds) after the grouping fix |
| B1 · fixed cleaning script | 49.0% | 0 | 10% |
| B2 · single LLM call (235B) | 46.5% | 119 | 55% |
| B0 · stakeholder's rule-based script | 6.0% | 0 | n/a |

- **Datasets and conditions.** Two kinds of tables: synthetic sales and [Palmer Penguins](eval/sources/). The
  200 questions come from 5 generated splits (held-out, test and three new seeds), each with 10 sales and 10
  penguin tables of 41 to 72 rows and 2 questions per table. Every table has planted errors and a reference
  answer. An answer is right when it has the same groups and every value is within 0.5%; damaged cells are
  valid cells changed compared with the clean table. All systems see the same files and rules. DataSage's
  approvals come from an oracle standing in for the user: it approves a risky fix only if every change moves
  the data toward the reference table ([`eval/oracle.py`](eval/oracle.py)). The development split was used to
  build the system and is left out.
- **Where DataSage wins.** Both cleaning baselines fail on problems they were not written for; the single LLM
  call rewrites data it should not touch (119 cells).
- **Where it is only comparable.** Turning the validator or the prompt's merge rule off made no measurable
  difference (96.5% and 97.0%, inside the interval).
- **Where it underperforms.** The approval gate is also its weak point: if a person refuses every risky fix,
  it stays safe but gets only 12.0% right. *Auto* mode, which approves everything, costs about one question
  in 120.
- **Model choice.** Across 41 models on the ASU API, for the 32 with a single-call comparison, the agent
  design adds a median 19 points. Qwen3-30B ranks 4th (93.8% on 80 questions) and is among the fastest;
  Qwen3-235B got all 80 right but took about 7 times as long.

<details>
<summary><b>Charts: turning each part off, and the 41-model comparison</b></summary>

<img src="docs/final/poster/figs/fig_parts.png" alt="Accuracy with each part turned off" width="100%">

<img src="docs/final/poster/figs/fig_models.png" alt="Accuracy of each planner model with and without DataSage" width="100%">

Write-ups: [scale, variance and ablations](docs/final/findings_scale_and_ablations.md) ·
[hard benchmark](docs/final/findings_hard.md) · [Auto mode](docs/final/findings_auto_mode.md) ·
[model comparison](docs/final/findings_models.md). The browser app's **Results** page (`/results`) shows the
same numbers as charts.

</details>

## Stakeholder acceptance

- **Acceptance test:** 12 of 12 questions correct and 0 valid cells changed, on the stakeholder's two
  fictional files and one test-split table, with the default model. The agreed bar was at least 90% correct
  and no damage. See [docs/final/acceptance_test.md](docs/final/acceptance_test.md); the approval policy
  and the script that ran it are in [docs/final/checks/acceptance/](docs/final/checks/acceptance/).
- **Ratings:** the stakeholder confirmed scores for 10 DataSage reports (proposed by the team, each with a
  reason): correctness 5.0, clarity 4.4, trust 4.6 out of 5. See [docs/final/ratings.md](docs/final/ratings.md).
- **Known limitation:** a report's summary can misdescribe a rejected fix even when the answer is right;
  the change log itself is accurate.

## Failures and limitations

**The main failure, with evidence.** Over 4 runs of the 200 questions there are 39 wrong answers, and 36 of
them have one cause ([root-cause table](docs/final/findings_scale_and_ablations.md)).

- *Observed:* all 36 are penguin tables where `body_mass_g` was planted 1,000 times too large, and the
  question does not use body mass (for example "How many penguins were measured on each island?"). The
  reference removes those rows, so the counts are off. On the 23 questions with such a row DataSage is right
  in 56 of 92 runs (61%); on the other 177 it is right in 705 of 708 (99.6%).
- *One run, step by step:* question `penguinsh_06_q0`, "How many penguins were measured on each island?"
  ([result](eval/results/datasage-m3/penguins-heldout/penguinsh_06_q0.json),
  [trace](eval/results/datasage-m3/penguins-heldout/traces/penguinsh_06_q0.jsonl)). One Torgersen penguin has
  `body_mass_g` = 3,500,000 (planted; the clean value is 3,500), which the rules' range says to exclude. The
  agent removed a duplicate, fixed two species labels and dropped three rows with impossible flipper lengths, then
  counted. It never ran a range check on `body_mass_g`, so the bad row stayed in: Torgersen 5 instead of 4
  (Biscoe and Dream right). It got this question wrong the same way in all 4 runs, with 0 cells damaged.

  ```text
  check_duplicates → drop_duplicates · check_label_variants(species) → normalize_labels
  check_out_of_range(flipper_length_mm) → exclude_rows [0, 30, 39] · check_missing(sex) · check_label_variants(island)
  analyze(count by island) → {Biscoe: 30, Dream: 13, Torgersen: 5}      reference: Torgersen 4
  ```
- *Where it happens:* the coverage check only covers the columns the question uses, so it never asks for the
  body-mass range check, and the planner usually does not run it on its own.
- *Suspected cause, not proven:* the planner treats rules on other columns as out of scope, which matches the
  question-columns-only scope the stakeholder chose. Negative flipper lengths, the same kind of problem, are
  handled far more often (338 of 360 runs), perhaps because they look wrong in the sample rows.
- *Next step:* run the range check on every column with a `min` or `max` rule before answering. This targets
  36 of the 39 misses (about 4.5 points), but it is a code change that needs a fresh evaluation.

**Other limits we found.**

- **No "count distinct".** On a real New York inspection file, one inspection is one row per violation, so
  DataSage counted rows, not inspections. It got 3 of 6 real-file questions right
  ([real_files.md](docs/final/real_files.md)).
- **The written summary can be wrong when the change log is right.** In one rated report it called a refused
  fix "necessary" although that fix matched no rows ([ratings.md](docs/final/ratings.md), report S5).
- **One kind of question.** Totals, counts and averages grouped by columns. No joins, charts or forecasts.
- **Weak planners fail on tool calls, not on data:** the weakest models could not produce valid tool calls.

## Team and contributions

Each row lists what that person built or ran, with links to the merged pull requests, commits and files that
show it. Each member also keeps a worklog in [docs/team/](docs/team/).

| Student | GitHub | Specific contributions | Supporting evidence |
|---|---|---|---|
| Shrey Bishnoi | [@shrey-Bish](https://github.com/shrey-Bish) | Built the DataSage agent: the agent loop, check and fix tools, approval gate, validator, analysis, report and replay script. Built the evaluation: benchmark generator, scoring, approval oracle and baselines B1 and B2. Milestone 3 changes: small model as default, coverage check before answering, spelling merges. Browser app, Vercel hosting, CI and Docker. The four studies (scale and ablations, hard split, Auto mode, model comparison) and the no-regression check after M1 and M2. Assembled the Milestone 1 and 2 reports and made the poster. Set up the repo and reviewed and merged the team's PRs. | Agent [0246a25](https://github.com/shrey-Bish/cse598-group25-datasage/commit/0246a25e), evaluation [e54a845](https://github.com/shrey-Bish/cse598-group25-datasage/commit/e54a845c), M2 results [0b06910](https://github.com/shrey-Bish/cse598-group25-datasage/commit/0b069107); Milestone 3: [#7](https://github.com/shrey-Bish/cse598-group25-datasage/pull/7); app: [#10](https://github.com/shrey-Bish/cse598-group25-datasage/pull/10), [#11](https://github.com/shrey-Bish/cse598-group25-datasage/pull/11), [#12](https://github.com/shrey-Bish/cse598-group25-datasage/pull/12), [#13](https://github.com/shrey-Bish/cse598-group25-datasage/pull/13), [#14](https://github.com/shrey-Bish/cse598-group25-datasage/pull/14), [#15](https://github.com/shrey-Bish/cse598-group25-datasage/pull/15), [#16](https://github.com/shrey-Bish/cse598-group25-datasage/pull/16), [#17](https://github.com/shrey-Bish/cse598-group25-datasage/pull/17), [#18](https://github.com/shrey-Bish/cse598-group25-datasage/pull/18), [#19](https://github.com/shrey-Bish/cse598-group25-datasage/pull/19), [#30](https://github.com/shrey-Bish/cse598-group25-datasage/pull/30); studies: [#21](https://github.com/shrey-Bish/cse598-group25-datasage/pull/21), [#23](https://github.com/shrey-Bish/cse598-group25-datasage/pull/23), [#25](https://github.com/shrey-Bish/cse598-group25-datasage/pull/25), [#26](https://github.com/shrey-Bish/cse598-group25-datasage/pull/26), [#31](https://github.com/shrey-Bish/cse598-group25-datasage/pull/31); fixes: [#22](https://github.com/shrey-Bish/cse598-group25-datasage/pull/22), [#32](https://github.com/shrey-Bish/cse598-group25-datasage/pull/32), [#42](https://github.com/shrey-Bish/cse598-group25-datasage/pull/42); poster: [#27](https://github.com/shrey-Bish/cse598-group25-datasage/pull/27), [#28](https://github.com/shrey-Bish/cse598-group25-datasage/pull/28), [#33](https://github.com/shrey-Bish/cse598-group25-datasage/pull/33), [#34](https://github.com/shrey-Bish/cse598-group25-datasage/pull/34), [#49](https://github.com/shrey-Bish/cse598-group25-datasage/pull/49); reports: [docs/milestone1/](docs/milestone1/), [docs/milestone2/](docs/milestone2/); [docs/final/regression_check.md](docs/final/regression_check.md) |
| Arsha Jindal | [@Arshajindal](https://github.com/Arshajindal) | Ran the stakeholder acceptance test (12 of 12 correct, no valid cell changed) and published the approval policy and approver so it can be rerun, with 60 offline policy tests. Collected the stakeholder's ratings of 10 DataSage reports. Checked every number on the final poster against its source and found two errors, fixed before submission. Added tests that the frozen results, demo replay and report view still match their code. Built a loader and view for DataSage run folders, and the Milestone 2 folder README. | Acceptance test: [#51](https://github.com/shrey-Bish/cse598-group25-datasage/pull/51), [#53](https://github.com/shrey-Bish/cse598-group25-datasage/pull/53), [docs/final/acceptance_test.md](docs/final/acceptance_test.md), [tests/test_acceptance_policy.py](tests/test_acceptance_policy.py); ratings: [#54](https://github.com/shrey-Bish/cse598-group25-datasage/pull/54), [docs/final/ratings.md](docs/final/ratings.md); poster check: [#47](https://github.com/shrey-Bish/cse598-group25-datasage/pull/47), [docs/final/checks/poster_verification.md](docs/final/checks/poster_verification.md); frozen-result tests: [#48](https://github.com/shrey-Bish/cse598-group25-datasage/pull/48), [tests/test_frozen_artifacts.py](tests/test_frozen_artifacts.py); report view: [#2](https://github.com/shrey-Bish/cse598-group25-datasage/pull/2); M2 README: [#1](https://github.com/shrey-Bish/cse598-group25-datasage/pull/1); [worklog](docs/team/arsha/WORKLOG.md) |
| Ritik Agarwal | [@ritwiz06](https://github.com/ritwiz06) | Led communication with the stakeholder and wrote up the October 19 meeting, his October 28 written review and the November 20 review. Built cleaning recipes: a versioned recipe format with a column-schema fingerprint that saves a finished run's approved fixes and replays the ones that are still low risk on a new file with the same columns, without the model (`python -m datasage.recipes save` / `apply`; 29 tests). Wrote the item 7 design note, which planned the demo UI and the recipes, and set up the first app scaffold. Reviewed Arsha's report view. | Meeting notes: [#4](https://github.com/shrey-Bish/cse598-group25-datasage/pull/4), [#43](https://github.com/shrey-Bish/cse598-group25-datasage/pull/43), [#46](https://github.com/shrey-Bish/cse598-group25-datasage/pull/46), [docs/meetings/](docs/meetings/); recipes: [#5](https://github.com/shrey-Bish/cse598-group25-datasage/pull/5), [#44](https://github.com/shrey-Bish/cse598-group25-datasage/pull/44), [datasage/recipes.py](datasage/recipes.py), [tests/test_recipes.py](tests/test_recipes.py); design: [#3](https://github.com/shrey-Bish/cse598-group25-datasage/pull/3), [docs/design/item7_recipes_ui.md](docs/design/item7_recipes_ui.md); review: [#2](https://github.com/shrey-Bish/cse598-group25-datasage/pull/2); [worklog](docs/team/ritik/WORKLOG.md) |
| Maulik Jadav | [@maulik-jadav](https://github.com/maulik-jadav) | Date handling (M1): clear dates and ISO timestamps are converted automatically, unreadable dates are blanked, and ambiguous ones such as 03/04/2026 wait for approval; every changed cell is logged and replayed. Refund rule (M2): the `allow_negative_quantities` rule, applied the same way in checks, range fixes, coverage, validation and replay. Checked the Milestone 2 results and the held-out failure traces. | Dates: [#38](https://github.com/shrey-Bish/cse598-group25-datasage/pull/38), [tests/test_dates.py](tests/test_dates.py); refunds: [#39](https://github.com/shrey-Bish/cse598-group25-datasage/pull/39), [tests/test_refunds.py](tests/test_refunds.py); M2 check: [#6](https://github.com/shrey-Bish/cse598-group25-datasage/pull/6), [docs/milestone2/results_check.md](docs/milestone2/results_check.md); [worklog](docs/team/maulik/WORKLOG.md) |
| Vatsal Nirmal | [@vatsal-prog](https://github.com/vatsal-prog) | Ran the final system again on the hard split (V1): two more full runs, 40 of 40 both times, which confirmed the grouping fix. Tested DataSage on two real public files, Chicago food inspections and New York restaurant inspections (V2), with hand-checked answers; this found the "one inspection, several rows" limitation. | Repeated runs: [#35](https://github.com/shrey-Bish/cse598-group25-datasage/pull/35), [docs/final/repeated_runs.md](docs/final/repeated_runs.md), `eval/results/hard_rep3/`, `eval/results/hard_rep4/`; real files: [#36](https://github.com/shrey-Bish/cse598-group25-datasage/pull/36), [docs/final/real_files.md](docs/final/real_files.md), [eval/real/](eval/real/); [worklog](docs/team/vatsal/WORKLOG.md) |

## Get started

Python 3.11 or newer is required (pandas 3 does not support older versions).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then put your ASU RC LLM key in .env
python -m pytest -q tests
```

An end-to-end check with the real model (needs the `.env` key, a few minutes): `python scripts/smoke_e2e.py`
drives the browser app through every sample in Auto and Ask mode, uploads (CSV dialects, Excel sheets,
several files), Stop, downloads, the file viewer and profile, replay.py and the command line.

The tests also run on GitHub for every pull request (`.github/workflows/tests.yml`); they need no API key.

The agent calls an OpenAI-compatible endpoint. We use ASU Research Computing
(`RC_LLM_BASE_URL=https://openai.rc.asu.edu/v1`) with `qwen3-30b-a3b-instruct-2507` (the default since
Milestone 3, about 15 s per question) and `qwen3-235b-a22b-instruct-2507` (pass `--model` to use it).
`.env` is ignored by git.

**Ask a question from the command line:**

```bash
python -m datasage --input baseline/examples/messy_sales.csv \
  --rules examples/messy_sales_rules.json \
  --request "What was total revenue by category?"
```

Several files with the same columns (for example monthly exports) can be given together:
`--input jan.csv feb.csv mar.csv`. They are stacked into one table with a `source_file` column, so a
question can be answered across all of them or per file ("What was total revenue in each monthly file?").
Columns are matched by name (order and case can differ); files with different columns are refused with a
list of what is missing or extra.

Input files: CSV (the separator `,` `;` tab or `|` and the encoding UTF-8, Windows-1252 or Latin-1 are
detected) or Excel `.xlsx` (`--sheet NAME` picks a sheet; default the first). The replay script reads the
file the same way.

By default each medium or high risk fix is shown at the terminal and needs `y` to be applied. Other
modes: `--approve auto`, `--approve reject`, and `--approve tools --allow drop_duplicates,parse_dates`
(approve only those fix types, used for the recorded demo). Outputs go to `outputs/run/`:
`report.md`, `cleaned.csv` (the original file is never changed), `replay.py` (plain pandas), and
`trace.jsonl` (every tool call).

**Or use the browser app:**

```bash
python -m app.web.server          # then open http://127.0.0.1:8501
```

Pick a sample (sales with 8 or 1,208 rows, three monthly files, HR, inventory) or drop your own CSV or Excel
file, type a question and press Run. With Docker: `docker build -t datasage .` then
`docker run --rm -p 8501:8501 --env-file .env datasage`.

<details>
<summary><b>Cleaning recipes: replay a run's fixes on a new file</b></summary>

A recipe is a versioned JSON file that holds the fixes a finished run applied, the columns and their types in
the file it cleaned, and the name and hash of its rules file. Applying it to a new file with the same columns
replays those fixes without the model: each step is dry-run on the new file and applied only if it is still
low risk and the validator accepts it. The new file is only read; `cleaned.csv` and `recipe_run.md` go to the
`--out` folder.

```bash
python -m datasage.recipes save --run RUN --input INPUT [--rules RULES | --no-rules] --out OUT
python -m datasage.recipes apply --recipe RECIPE --input INPUT --out OUT
```

`--run` is a run folder such as `outputs/run/`. Fixes that remove rows, use row ids from the original file or
fill in missing values are never replayed; they are listed under "Needs review" in `recipe_run.md`, as is any
step that is no longer low risk on the new file.

</details>

<details>
<summary><b>Rules files: how to describe valid data</b></summary>

Rules JSON maps column names to constraints such as `min`, `max`, `allowed`, `format` and `formula`.
For a quantity column, opt in to refunds with a JSON boolean:

```json
{
  "Quantity": {"min": 1, "max": 100, "allow_negative_quantities": true},
  "Price": {"min": 0}
}
```

Negative quantities are then valid refunds: numeric checks and coverage do not flag them, and
`exclude_where` preserves them instead of applying the quantity minimum. Keeping refunds requires
no approval. Zero and positive values below `min`, values above `max`, and other columns' constraints
are still checked. A bulk range fix that would change nothing returns immediately without approval.
A refund row can still have other genuine problems; the setting does not disable other checks.

The top-level shorthand `"allow_negative_quantities": true` applies only to columns named `Quantity`
or `Qty` (case insensitive). A per-column setting overrides it, and can also mark a differently named
quantity column. Omitting the key or setting it to `false` retains the original behavior. Only JSON
`true` enables refunds; strings and numbers do not. Rules, not model-provided arguments, control this
policy, and range-fix audit/replay records preserve the effective setting.

</details>

<details>
<summary><b>Date handling</b></summary>

`parse_dates` automatically converts clear dates and ISO timestamps (for example
`2024-06-03T00:00:00.000` or `2024-06-03 14:05`) to `YYYY-MM-DD`, preserving the written calendar
day without changing timezones. Year-first slash/dot dates and numeric day/month dates with only
one valid interpretation are also clear. Unreadable or impossible dates become missing; rows are
kept. These changes are low risk and each changed cell is recorded in the report and change log.

Ambiguous numeric dates such as `03/04/2026` stay unchanged by default. A `parse_dates` call with
`date_order: "dmy"` or `"mdy"` proposes an interpretation and requires approval (Auto mode also
pauses for a person). DataSage does not infer the order from nearby dates or silently guess a locale.

</details>

<details>
<summary><b>Everything the browser app does</b></summary>

Drop a CSV or Excel file (and optionally a JSON rules file), type a question and press Run, or pick one
of the samples: Vyshanth's 8-row `messy_sales.csv`; `examples/large_sales.csv` (1,208 rows, about 50 planted
problems; `python examples/make_large_sales.py`); the same orders as three monthly files
(`examples/demo/monthly/`, stacked into one table); an HR table (407 rows, average salary by department) and
an inventory table (606 rows, stock value by warehouse, with 18 rule-breaking rows), both made by
`python examples/make_demo_files.py`, which also prints the right answers. You can also pick or drop
several files with the same columns at once.

- **Ask me or Auto.** Chosen on the start screen: *Ask me* (default) stops at every risky fix; *Auto*
  applies every fix without asking, shows each one briefly, and still logs it as approved automatically.
  During a run the mode is locked and shown in the header; *New run* goes back to change it.
- **Three tabs.** *Table* is the live run on one screen; *Answer* opens by itself when the run ends; *Data
  health* shows what the run found and did.
- **Live table.** The first 40 rows show at once; any row with a problem, anywhere in the file, slides in
  as the agent finds it. Problem cells are amber, fixed cells green, removed rows fold away, and rejected
  fixes stay marked as caveats.
- **Approvals on the row.** Each risky fix opens a card under the affected row, saying what it will do and
  showing the exact rows: removed rows in full, or each changed cell as old → new. Click a row number to
  jump to it. Keep or Apply decides it.
- **Answer.** The result counts up, with every change and who approved it, the agent's summary as short
  bullets, and the four output files, each with a line on what it is for. **View** opens any of them in a
  new tab (the table, the report rendered, the replay script, the step log as a timeline) with its own
  Download button; earlier runs stay viewable after a server restart.
- **Data health.** After the run: rows before and after, every problem found by column (fixed, kept as a
  caveat, or not needed for the question), and the answer before cleaning next to the answer after.

With Docker instead: `docker build -t datasage .` then `docker run --rm -p 8501:8501 --env-file .env datasage`.

Two more pages: **Results** (`/results`, linked in the header) is the evaluation dashboard: accuracy per
system and split, accuracy against speed, detection, damage, the Milestone 2 to 3 progression, ablations
and the remaining failure causes, all read from `eval/results/`. **Column profile** (`/profile?run=<id>`,
linked under "Your files" after a run) compares every column before and after cleaning.

It needs the same `.env` key as the command line and nothing else (standard library only). Uploads and
outputs go to `outputs/web/<run id>/`. Options: `--port`, `--model`, `--host` (default 127.0.0.1, so only
your machine can open it). An approval left unanswered for 10 minutes, or a run replaced by a new one,
counts as rejected.

</details>

<details>
<summary><b>The hosted version (Vercel)</b></summary>

https://cse598-group25-datasage.vercel.app runs the same pages and agent from `app/web/hosted.py` (FastAPI).
A serverless host keeps nothing between requests and may send each one to a different machine, so the
hosted app carries each run over **one WebSocket**: the upload, every step, each approval and Stop, and at
the end the output files and column profile. The page keeps those in the browser, so View, Download and
the profile tab work from that browser. Differences from the local app: a run stops after 4 minutes
(the free plan ends a connection at 5), an approval waits 2 minutes, and uploads should stay under about
10 MB. To try it locally: `uvicorn app.web.hosted:app --port 8600`.

Deploys: the Vercel project is connected to this repository, so a merge to `main` redeploys production
and other branches get preview deployments. Settings live in the Vercel project, not in the repo:
`RC_LLM_API_KEY` and `RC_LLM_BASE_URL` (required), and optionally `DATASAGE_MODEL`, `DATASAGE_RUN_LIMIT`,
`DATASAGE_APPROVAL_TIMEOUT`. `pyproject.toml` names the entry point and `.vercelignore` keeps `.env`,
traces and other large folders out of the deployment.

</details>

<details>
<summary><b>Run the stakeholder baseline on its own</b></summary>

```bash
cd baseline
python run_baseline.py --input examples/messy_sales.csv --analysis revenue_by_category
python smoke_test.py
```

</details>

## Reproduce the evaluation

<details>
<summary><b>Commands for every split, system, study and table</b></summary>

```bash
python -m eval.generate --tables 10 --seed 7          # dev split: 20 sales + 20 penguin tasks
python -m eval.generate --tables 10 --seed 101 --split heldout   # held-out split (sales-heldout, penguins-heldout)
python -m eval.generate --tables 10 --seed 202 --split test      # test split made for Milestone 3 (sales-test, penguins-test)
python -m eval.generate_hard --tables 10 --seed 303   # hard split: sales-hard, penguins-hard (300-2,000 rows, see docs/final/findings_hard.md)
python -m eval.generate_hard --tables 10 --seed 404 --split hard2   # second hard seed: sales-hard2, penguins-hard2
python -m eval.analyze_hard                           # hard split aggregates -> eval/results/hard_analysis.json
python -m eval.run_eval --system b0 --dataset sales   # repeat for each system and dataset
python -m eval.run_eval --system datasage --dataset penguins --workers 4
python -m eval.run_eval --system datasage-reject --dataset sales --limit 10   # Table 8 ablations: first 10 tasks;
python -m eval.run_eval --system datasage-novalidator --dataset sales --limit 10   # repeat both for penguins
python -m eval.summarize                              # writes eval/results/summary.md
python -m eval.failures --system datasage             # likely cause of each wrong task, from its trace
```

Scale and ablation study of the final system (`docs/final/findings_scale_and_ablations.md`):

```bash
python -m eval.generate --tables 10 --seed 303 --split s303      # also 404 and 505: sales-s303, penguins-s303, ...
python -m eval.run_eval --system datasage-m3 --dataset sales-s303 --workers 6
python -m eval.run_eval --system datasage-m3 --dataset sales-test --results eval/results/repeats/rep1   # repeat runs
python -m eval.run_eval --system datasage-m3-nocoverage --dataset sales-s303   # ablations, see below
python -m eval.study      # CIs, paired tests, root causes -> eval/results/study_scale_ablations.json
```

Ablations of `datasage-m3`: `datasage-m3-nocoverage` (no coverage check), `datasage-m3-novalidator`,
`datasage-m3-nomerge` (prompt without the merge rule), `datasage-m3-compact` (compact memory) and
`datasage-m3-reject` (every risky fix rejected).

Table 3 (rows, tasks and planted errors) is counted from the generated files: rows in each table's
`messy.csv`, tasks in `tasks.json`, and planted errors in the `errors` list of `planted.json`, under
`eval/datasets/<dataset>/`. Table 8's ordinary 235B rows are the same first 10 task files from
`eval/results/datasage/`, not the 20-task averages in `summary.md`.

Systems: `b0`, `b1`, `b2`, `datasage`, `datasage-small`, `datasage-reject`, `datasage-novalidator`, and the
Milestone 2 fix variants `datasage-fix`, `datasage-small-fix`, `datasage-small-fix-strict` (exclusion rule in the
prompt; `-strict` also uses a stricter approval oracle). Milestone 3: `datasage-m3` is the default agent (30B,
coverage check before `analyze`, spelling merges into the rules' allowed labels); `datasage-m3-compact` is the
same with compact memory, and `datasage-m3-large` uses the 235B model. Later studies added `datasage-m3-auto`
(every risky fix approved, like the app's Auto mode), `datasage-m3-gptoss` (gpt-oss-120b as the planner) and
the ablations above; the model comparison adds `datasage-m3-<model>` and `b2-<model>` for 44 models. Datasets: `sales`, `penguins`, `sales-heldout`, `penguins-heldout`, `sales-test`,
`penguins-test`, `sales-s303` / `-s404` / `-s505` and the penguin twins, `sales-hard`, `penguins-hard`,
`sales-hard2`, `penguins-hard2`. Results are cached per task, so an
interrupted run can be restarted.

Model comparison (`docs/final/findings_models.md`): the final system and the B2 baseline with each chat model on
the ASU API as the planner, on the 80 held-out and test questions.

```bash
python -m eval.model_study probe                   # which models return valid tool calls -> eval/results/model_probe.json
python -m eval.model_study_driver agent 48 6       # all unfinished datasage-m3-<model> pairs from one process
python -m eval.model_study_driver b2 4 6           # the same for b2-<model>
python -m eval.model_study aggregate               # -> eval/results/study_models.json
python -m eval.model_study_doc                     # fills docs/final/findings_models.md from the results
```

</details>

## External code, models, data and services

| What | Used for |
|---|---|
| Stakeholder baseline, [VB914/DataSage](https://github.com/VB914/DataSage) at commit 4b1df80 | Baseline B0; copied unchanged into `baseline/` |
| `qwen3-30b-a3b-instruct-2507` (default) and `qwen3-235b-a22b-instruct-2507` on ASU Research Computing's OpenAI-compatible API | The planner model; B2 uses the 235B model. The model comparison also used the other chat models on the same API |
| Palmer Penguins (CC0), `eval/sources/` | Clean base for the penguin benchmark tables |
| City of Chicago Food Inspections; NYC DOHMH Restaurant Inspection Results | The two real-file tests (`eval/real/`, sources and terms in each `SOURCE.md`) |
| pandas, openpyxl, openai, pydantic, python-dotenv, FastAPI, uvicorn (`requirements.txt`); Streamlit for the optional report view (`requirements-ui.txt`) | Libraries |
| Vercel; GitHub Actions | Hosting the browser app; running the tests on every pull request |
| ReAct (Yao et al., 2023) | The reason-and-act loop the agent follows |

The sales tables, the demo tables (`examples/`) and the stakeholder's two acceptance-test files are synthetic.

## Repository layout and documents

<details>
<summary><b>Folder layout</b></summary>

```text
app/web/      the browser app (python -m app.web.server)
datasage/     the agent: session state, profiler, checks, fixes, approval gate, validator,
              analysis, tool schemas and dispatcher, agent loop, report and replay script
baselines/    B0 (stakeholder baseline wrapper), B1 (fixed cleaning script), B2 (single model call),
              and the DataSage runner used by the evaluation
baseline/     the stakeholder's rule-based baseline, copied unchanged from VB914/DataSage (commit 4b1df80)
eval/         benchmark generator, scoring, approval oracle, evaluation runner, results
  sources/    public source data (Palmer Penguins, CC0) and its license note
  datasets/   generated tables: messy.csv, clean.csv, reference.csv, planted.json, rules.json, tasks.json
  results/    one JSON per task per system, traces, and summary.md / summary.csv
examples/     rules file for the stakeholder's messy_sales.csv, and a 1,208-row demo table with its generator
scripts/      smoke_e2e.py, an end-to-end check of the browser app with the real model
tests/        unit tests for the deterministic parts (no model calls)
docs/         reports, findings, meeting notes and team worklogs (see Documents below)
```

</details>

| What | Where |
|---|---|
| Milestone 1 (discovery) and Milestone 2 (working system) reports | [docs/milestone1/](docs/milestone1/), [docs/milestone2/](docs/milestone2/) |
| Final poster (PDF and source) | [docs/final/poster/](docs/final/poster/) |
| Acceptance test and stakeholder ratings | [docs/final/acceptance_test.md](docs/final/acceptance_test.md), [docs/final/ratings.md](docs/final/ratings.md) |
| Studies: scale and ablations, hard split, Auto mode, model comparison | [docs/final/](docs/final/) (`findings_*.md`) |
| Team checks: repeated runs, real messy files, regression run, poster check | [docs/final/](docs/final/) (`repeated_runs.md`, `real_files.md`, `regression_check.md`, `checks/`) |
| Recorded demo run (30B model) | [docs/final/demo/](docs/final/demo/) |
| Stakeholder meeting notes | [docs/meetings/](docs/meetings/) |
| Each member's worklog | [docs/team/](docs/team/) |

## Team workflow

- Commit under your own GitHub account. Individual grades use commit and pull request authorship.
- Work on a branch and open a pull request into `main`. Ask one teammate to review before merging.
- Never commit API keys. Put them in a local `.env` file, which git already ignores.
- Keep any stakeholder data that is not public out of this repository. The two fictional files in
  `docs/final/checks/acceptance/` are published as synthetic examples with the stakeholder's permission.

