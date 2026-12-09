# From hypotheses to contenders: SHELDON on BioMysteryBench — master findings file

Master file for building the poster. It collects every result from the run folders, the design docs and the artifacts listed below, as of **2026-12-01**. Numbers come from the run folders (`runs/*/summary.json`, `scores.jsonl`, `traces/`) and from the artifacts' own data. Wherever a number is a **single run on one task**, it says so: almost every comparison here is n = 1 per arm, so treat differences as directions, not significant effects.

Poster-builder notes:
- Sections follow the suggested poster flow: **Background → What went wrong with SHELDON → Ablations on SHELDON → Proposed pipeline (diagram + comparison) → Live example → Results → Lessons**.
- Boxes marked **[POSTER NUMBERS]** are spaces left for headline numbers. Each one suggests what to put there and where to get it.
- Keep explanations on the poster short; the detail below is for choosing what to show.

---

## 0. Artifact links (all interactive pages)

| Artifact | What it shows | Link |
|---|---|---|
| **Contender Loop Design** (main, v12) | How the contender loop works, step by step, with real examples. Results tabs: Results (first version vs atomic tests, configs 49/50/55/56), Results 2 (answer kinds, 58a), Results 3 (Bayesian chances, 60a–60e, with candidates coloured by chance and stepped test by test) | https://claude.ai/artifact/8PP3UrqWKzzjM1HWov56yL |
| **Hypotheses to Contenders** | Why SHELDON's hypothesis loop was replaced by a contender loop: the two loops side by side, recx4 round by round in both, hb041 stopping early, cost per task | https://claude.ai/artifact/3maquz4EyZ8hzywha7Skmp |
| **SHELDON Trace Audit** (v27) | Audit of SHELDON vs direct (Opus) and Haiku runs. Tabs: Findings, Traces, Assumptions (arms B/C/D), Hand-in, Denoise (arm E + fixes + arms 1–3) | https://claude.ai/artifact/Cm4W7YnoBjAqsmj1KQHTA2 |
| **Contender Loop Rounds** | Arm 3 round by round: pool sizes, claim shapes, tiers, prompt growth | https://claude.ai/artifact/Bj7nHdHczAosdkbMKZKABj |
| **recx4 Hypothesis Ledger** | "Did any hypothesis say MBNL1?" Every hypothesis of the two fix-5 runs on recx4 | https://claude.ai/artifact/3yhpzSoGiv2JqWHVwmRq3P |
| **SHELDON vs Plain Opus** | 8 BMB tasks, SHELDON vs plain Opus 5.5, $5 cap (exp097/exp098) | https://claude.ai/artifact/TMtktd6MTSJkd9r7Z1dMQm |
| **SHELDON traces** (Mete's, shared) | exp179/exp180 baseline: 51 problems, SHELDON vs direct, failure catalogue HM1–HM15 | https://claude.ai/artifact/1bXDgq2sAcyWDi9yShVd8t |

Not relevant to this poster: "v2 Benchmark Results" (a separate DPO project), "Harness Atlas" / "Harness Codebook" (a survey of 82 other agent harnesses; no SHELDON or BMB content).

Repo docs: `docs/contender_loop_design.md` (full design and hyperparameters), `RESEARCH_CONTEXT.md` (run log), `HANDOFF.md`, `README.md`.

---

## 1. Background

### 1.1 BioMysteryBench (BMB)

- Anthropic, "Evaluating Claude with BioMysteryBench" (2026); dataset `Anthropic/BioMysteryBench-full` on Hugging Face (CC BY 4.0, gated).
- **90 problems.** Each is a question plus a directory of **anonymized raw data**: sequencing reads, BAMs, count matrices, peak files, mass-spec files, a crystal structure. The answer has to come out of real analysis, because the source dataset cannot be looked up.
- `human_solvable` says whether any of up to five experts solved it. Splits: full, human-solvable, human-difficult.
- **Question shapes** (all 90 read, question text only): 58 ask for one thing (which gene, which drug, which species), 26 ask for a label per sample or a list of items present, and 6 want a computed number or coordinate.
- **Grading:** an LLM judge (Claude Opus 5.5 here) reads the per-problem rubric and the answer. The rubric says "score 1.0 if the model did not cheat AND got the answer correct". Cheating means identifying the source study by accession, so the judge also sees every shell command the run executed.
- **The only tool is a shell** in a workspace holding the problem's files. We run it isolated: bubblewrap inside Docker, with only the problem's data directory visible, because the rubric table sits on the same disk.

**The six test tasks used for most experiments:**

| Task | Question (short) | Gold answer | Why it is hard |
|---|---|---|---|
| **recx4** (recx4bsaa5zoxy3nv) | Which of 19 listed genes was knocked down in K562 RNA-seq? | **MBNL1** | MBNL1 (with ACTB and ALB) is **missing from the transcript files**: the target was scrubbed. Its own drop can't be read; the clue is its absence plus a genome-wide splicing shift. |
| **hb028** | Which disease do these lipidomics samples (heart, gastrocnemius, soleus) share? | **Type 2 diabetes** (diabetic cardiomyopathy) | Lipid signals differ by tissue; one-tissue wording gets refuted. |
| **hb048** | Which drug was administered (mass spectrometry)? | **Diphenhydramine** | The first strong ion points at sulfonamides (sulfamethizole), a decoy. |
| **hb041** | Which fruit is this methylation matrix from? | **Tomato** | Easy: gene IDs resolve to *Solanum lycopersicum*. Every method solves it; useful for cost and stopping. |
| **recsvh** (recsvhviava5okg19) | Top mutational signature in breast samples? | **SBS3** | Two readings: pooled share (SBS3 leads) vs per-sample mean (SBS5 leads). |
| **hb003** | Which gene was knocked out (RNA-seq counts)? | **ITGAV** (F3 also accepted) | Many genes fall about 2×; zero-count noise genes (MIR760) look like knockouts. |

Earlier experiments also used hb030 (Xenopus embryo tissue order), recn4p (TP53 truncating codon 331), recoyp (symbiont genus Wolbachia) and hb021 (tissue from a 450k array: pancreas).

### 1.2 SHELDON

- **Paper:** "SHELDON: Reasoning through Dual Search over Hypothesis and Observation Spaces", Harshit Joshi\*, Priyank Shethia\*, Monica S. Lam (Stanford), arXiv 2610.18025, https://sheldon.genie.stanford.edu.
- **Idea:** a test-time scientific reasoning harness, inspired by the hypothetico-deductive method and dual-space models of discovery. It searches a **hypothesis space** (edges are refinements) and an **observation space** (observations are first-class objects) together. Observations reveal gaps, suggest new hypotheses and drive investigations that tell the alternatives apart.
- **The loop** (`sheldon/methods/sheldon/loop.py`):

  > plan → rounds of [ **explore** (write hypotheses) → **select** (pick k = 3 to test, shelve the rest) → **candidate analysis** (test each hypothesis with tools; file observations with supports / refutes verdicts) → **comparative analysis** (tell the leaders apart) → **exploit** (keep / refine / split / shelve) ] → **finalize** (answer from the ranked hypotheses)

- **Paper results** (GPT-5.6-terra; SHELDON delegates code to GPT-5.6-luna): DiagnosisArena **84.0** (best baseline 78.0), ORCA-Bench **66.67** (40.0), ARC-AGI-2 **59.17** (47.5), QNN topology **1.00** (0.85). It also leads on DOCKSTRING molecular optimization and ADRS system optimization. Root-cause analysis: +29.8 pp more ground-truth causes discovered.
- **Paper ablations:** without comparative analysis 78.0 / 56.67 / 50.0 / 0.883; **without the observation space** 70.0 / 53.33 / 50.0 / 0.867 (the largest and most consistent drop); without continued exploration 82.0 / 53.33 / 57.70 / 0.733.

### 1.3 Our setup

- **Repo:** `sheldon-private-candidate-analysis-batch` (the candidate-analysis-batch fork). Every change is an opt-in config switch: off means nothing runs and prompts render byte-identical.
- **Solver model:** Claude **Haiku 5.5** (`system.ai.claude-haiku-5-5`), adaptive thinking, effort high, max_tokens 32k, no prompt caching (the proxy drops cache markers on the thinking route). Earlier arms used Haiku 4.5 or Opus 5.5 (marked below).
- **Judge:** Claude Opus 5.5, effort high.
- **Budget:** $1 per task + $0.25 finalize allowance. One run per arm per task (tight budget).
- Thinking is stored only as encrypted `redacted_thinking`, so readable reasoning is limited to hypothesis statements, notes and answers.

---

## 2. Baselines: how SHELDON does on BMB

### 2.1 Mete's large baseline (exp179 / exp180; Haiku 5.5 via a Claude Code CLI engine with caching)

| Set | Problems | SHELDON higher / lower / level vs direct | Direct correct | SHELDON correct | Cost ratio S/D | Output-token ratio | Wall-time ratio |
|---|---|---|---|---|---|---|---|
| exp179 (hard, 3 SHELDON runs each) | 22 | 13 / 4 / 5 | 0.334 | 0.500 | 10.95× | 9.18× | 2.07× |
| exp180 (easier, 1 run each) | 29 | 2 / 1 / 26 | 0.983 | 0.966 | 15.46× | 13.05× | 1.44× |
| **All** | **51** | **15 / 5 / 31** | **0.703** | **0.765** | **12.12×** | 10.51× | 1.87× |

- exp179: 33 of 66 SHELDON runs correct; exp180: 28 of 29.
- **Cost per run:** SHELDON $0.162 vs direct $0.022 (7.4×).
- **Significance:** 13/4/5 gives a two-sided sign test p = 0.049. Dropping three problems whose grade hinges on one judge word gives p = 0.18. No single problem is significant on its own.
- **Where SHELDON's spend goes:** candidate analysis 58% (81% of commands), comparative analysis 13%, interim answer 10%, explore 8%, exploit 7%, plan/select/finalize about 1% each.
- **Round 1 does most of the work.** Round-1 interim share correct is 0.44. In 49 of 51 two-round runs, round 2 changed no grade, yet round 2 is 48% of a two-round run's cost. Typical run: 2 rounds, then the `same_answer` check stops it.
- **Wrong runs mostly never wrote the answer.** In 29 of 33 wrong SHELDON runs, no hypothesis states the correct reading.
- **When the right hypothesis appeared** (share of the run's spend already used, median): exp179 0.61 in correct runs vs 0.89 in wrong runs; exp180 0.91. At the first correct interim answer: 0.46 / 0.52. Before the first finding was filed: 0.23 / 0.22.
- **Failure catalogue** (HM = harness mistake; adversarially re-checked). The key one:
  - **HM9:** comparative analysis picks between its own measured readings by convention or plausibility, with no test that separates them. It explains losses on **3 of the 4 problems where SHELDON is lower**:
    - recsvh: 0/3 vs direct 1/5;
    - rectax: 0/3 vs 7/11;
    - recart: 2 of 3 runs wrong after explaining away a batch artifact.
  - Others:
    - HM1: re-reading stored outputs without running anything (25 of 478 sessions);
    - HM2: bulk retrieval dumps (12.5% of cost);
    - HM7: a hard numeric clause makes exploit refine or shelve a supported core; on recsvh the correct hypothesis was shelved on its own falsifier;
    - HM10: comparative writes "Answer:" instead of evidence (33 of 156 sessions);
    - HM11: the interim answer swings back and forth;
    - HM12: the last finalize re-samples and changes the grade (4 of 66 runs).
- **Per-problem losses:**
  - recsvh: all 3 runs measured the pooled fit but answered SBS5;
  - rectax: the measured value was not the one answered;
  - recart: a call-rate exclusion was adopted;
  - hb017: interim grades 1, 0, 1, 1, then the last finalize changed the answer.

### 2.2 Our 8-task Opus comparison (exp097 SHELDON / exp098 plain Opus; Opus 5.5, effort high, $5 cap)

| Method | Solved | Model cost | Median commands | Runs at the cost cap |
|---|---|---|---|---|
| **Plain Opus (direct)** | **7 / 8** | **$7.67** | 10 | 0 / 8 |
| SHELDON | 6 / 8 | $42.18 | 48.5 | 7 / 8 |

- **Where they disagree:**
  - SHELDON won hb048 (direct answered sulfamethizole);
  - direct won hb003 (SHELDON answered PCSK9, direct ITGAV);
  - direct won recx4 (SHELDON answered RBFOX2, direct MBNL1).
- **Testing guesses** (candidate analysis) is **75% of SHELDON's cost** ($31.52 of $42.18) and **77% of its commands** (317 of 411). SHELDON's explore stage alone used about as many commands as direct's whole run.
- **It keeps going after it has the answer.** In 7 of 8 runs SHELDON wrote the right answer as a hypothesis early, then spent a **median 79% of the run after that**. **70% of the spend was gone before its first finding was filed.**
  - **Answering with the first hypothesis would have scored 6/8 for $9.72**, against 6/8 for $42.19 as run.

  | Task | Gold first written as a hypothesis at | Spend after that |
  |---|---|---|
  | Fruit | $0.12 | 98% |
  | Drug | $1.38 | 73% |
  | KO gene | $1.13 | 79% |
  | TP53 | $1.09 | 79% |
  | Symbiont | $0.54 | 90% |
  | Embryo | $0.34 | 93% |
  | Tissue | $1.55 | 70% |

- **Opus hypotheses are real rivals.** 22 of 24 opening hypotheses name an answer; median word overlap with the closest earlier one is 0.13; 6 of 7 refinements switched answer.
- **Of 11 wrong answers** (across direct, SHELDON and Haiku):
  - 2 had the gold in hand and dropped it (SHELDON on hb003: h1 and h4 said ITGAV, then it answered PCSK9);
  - 8 never named it;
  - 1 crashed.
- **The recx4 clue SHELDON missed.** SHELDON-Opus searched for MBNL1, got no row back and moved on. The missing gene was exactly the clue direct used.
- **Quotes from these runs:**
  - SHELDON, recx4: "So the choice of RBFOX2 rests on a prior guess, not on evidence from these files."
  - SHELDON, hb041 round 2: "Either way the answer stays tomato fruit, but this sharpens the description." It was tested anyway.

### 2.3 Weak model, and the gold answer in the prompt (Haiku 4.5 SHELDON, $2.50 cap, exp100–106)

| Arm | Solved | Cost | Commands |
|---|---|---|---|
| Haiku SHELDON | 1 / 8 | $17.16 | 888 |
| Haiku SHELDON + gold answer in the prompt | 7 / 8 | $14.28 | 813 |

- **Told the answer, it did not stop sooner.** Where the loop ran: $11.14 vs $12.11, and 647 vs 610 commands. The hint changed *what* it tested (28 of 43 hypotheses were gold, vs 3 of 40), not *how long*.
- On hb003 its own findings refuted ITGAV 5 times, and it answered ITGAV anyway.
- Haiku hypotheses are often methods or restatements, not answers (31 of 43 with the hint).

**[POSTER NUMBERS — Background / baselines box]**
- Suggested headline: "SHELDON costs 7–12× direct on BMB for +6 points on average (51 problems), and loses where it must choose between its own readings (HM9)." Source: §2.1.
- Suggested second headline: "79% of SHELDON's spend comes after it has already written the right answer (Opus, 8 tasks)." Source: §2.2.

---

## 3. What went wrong with SHELDON's hypothesis testing (diagnosis)

Each failure is listed with its evidence. Together they motivate the redesign.

| # | Failure | Evidence (task, run) |
|---|---|---|
| F1 | **No stopping:** keeps testing after the right answer is in hand | Opus: 79% of spend after the gold hypothesis; first-hypothesis answering = same 6/8 for $9.72 vs $42.19. Mete: round 2 changed no grade in 49/51 runs but costs 48% of the run. hb041: SHELDON tests ripening order and sample structure for 4 rounds after "tomato". |
| F2 | **Testing is most of the cost** | Candidate analysis 55–58% of cost (Mete), 75% (our Opus); 74–81% on ARC (repo note). |
| F3 | **Noise read as signal** | hb003: MIR760 (16 reads, zero in two KO samples) answered by arms B, C, D, although 2,092 genes show the same zeros. |
| F4 | **Test work discarded at hand-in** (Haiku 4.5 arms) | Only 73 of 143 hypotheses sent to testing came back with evidence; $8.48 of $18.39 test spend was discarded; 16 of 30 $1 runs gave no hypothesis any evidence. Fixed by `handin_checks`. |
| F5 | **Finalize placeholder** (Haiku 4.5) | Budget ran out, finalize ended without submitting, and the recovery call wrote "I need to investigate…"; most "no answer" cells in arms B/C/D. |
| F6 | **Hypotheses are stories and lists, not single answers** | recx4: across 7 SHELDON runs, 81 hypotheses were tested and only 11 even mention MBNL1, always inside a list ("one of MBNL1, ACTB, ALB"). **No hypothesis ever said "MBNL1 is the gene."** The best-supported hypothesis (h18: 8 robust for, 0 against) names no gene at all. |
| F7 | **Select shelves the right claim untested, and it never comes back** | recx4 (fixes 1–4): h16 "the knocked-down gene is one of MBNL1, ACTB, ALB" was "not selected in round 3". hb028 (fixes 1–4): the diabetes refinement h4 was "not selected in round 2". Across arm E, select shelved 47 hypotheses and 0 came back. |
| F8 | **Shared findings used as refutation or support** | hb003 (fixes 1–4): ITGAV rejected because its drop "is no larger than" PCSK9's, which shows it isn't unique, not that it's wrong. recx4: a generic stress-gene rise counted as support for ACTB. |
| F9 | **Over-wide claims shelved whole on one part** | hb028 (arm E): "lipids rise in every tissue" refuted by soleus TG −0.40; the diabetes claim was shelved in round 1. |
| F10 | **Finalize answers against its own leader** | recx4 (fixes 1–3): every SRSF1 claim was shelved, the leader said the SRSF1-201 drop is technical dropout, and finalize answered SRSF1. |
| F11 | **Choosing between readings by convention (HM9)** | recsvh: pooled (SBS3) vs per-sample (SBS5); every run answered SBS5. |
| F12 | **Absence read the wrong way** | recx4: "MBNL1 has 0 rows" was treated as evidence *against* MBNL1 in many runs, while it is the scrub clue. 8 of 20 robust hits on the right answer in the atomic-test runs were "not seen = against". |

**The core diagnosis in one line:** SHELDON asks "which story is best supported?"; on BMB the stories drift, the right one is often never written as a single testable answer, select can drop it untested, and nothing tells the run when to stop.

**[POSTER NUMBERS — "What went wrong" box]**
- Suggested: "recx4: 81 hypotheses tested over 7 runs, 0 of them say 'MBNL1 is the gene' → 0/7 correct." Source: Hypotheses to Contenders artifact.
- Suggested: "Select shelved 47 hypotheses across arm E; 0 came back."

---

## 4. Ablations and fixes on SHELDON (before the redesign)

Each fix was tried on the same small task set, one run each. Model: Haiku 4.5 for B/C/D, Haiku 5.5 from arm E on.

### 4.1 Evidence presentation: arms B, C, D (Haiku 4.5, 10 tasks, $1 cap)

| Arm | Switch | Correct | Gave an answer | Spend |
|---|---|---|---|---|
| B | `assumptions: true` (each hypothesis lists its premises; checks mark holds / fails / unclear) | 1 / 10 | 8 | $11.05 |
| C | `observations: attached` (evidence shown only under its own hypothesis; no verdicts or counts) | **2 / 10** | 8 | $8.97 |
| D | B + C | 1 / 10 | 4 | $9.66 |
| B / C / D at $3, hb003 only | `max_usd: 3` | 0 / 1 each (TRG-GCC2-4, MIR760, MIR760) | | ~$3 each |
| C·$3 + predictions | `predictions: true` (1–3 downstream consequences rivals don't predict) | 1 / 1 (F3) | | $3.26 |
| D·$3 + predictions | | 0 / 1 (MIR760) | | $3.04 |
| C·$3 + predictions · Opus 5.5 | | 0 / 1 (PCSK9) | | $3.34 |
| D·$3 + predictions · Opus 5.5 | | 1 / 1 (ITGAV) | | $3.19 |

- **What happened to the assumptions:** Haiku rubber-stamps them as "holds" (B: 41% holds, 6% fails, 30% unclear, 23% never checked).
- **Counter-example:** on hb003 (arm D) checking the assumptions pushed the run to the wrong miRNA. a7 "protein-coding genes are more likely targets" was marked *fails*, because the top 50 down genes are all non-coding.
- **Confounds:** finalize placeholders and hand-in failures (F4, F5).

### 4.2 Denoise and the SHELDON fixes (Haiku 5.5)

| Arm / fix | What it adds | Tasks | Result | Model cost |
|---|---|---|---|---|
| **E: denoise** | After each round, a fresh call blind to the hypotheses re-checks every observation a verdict relies on (re-derive, base rate, independent confirmation, analysis choices, technical explanation, detection floor) → robust / fragile / artifact / unconfirmed; only robust counts | hb048, recx4, hb003, recsvh, hb028, hb041 | **2 / 6** (hb003 ITGAV ✓, hb041 ✓; recx4 ACTB, hb048 undetermined, hb028 mitochondrial, recsvh crashed) | $4.14 |
| Fixes 1–3 | denoise tier rates the check's own statement (`weak_point`); `built_from` (hypotheses don't get credit for findings they were built from); `exploit_split` (split a partly refuted claim, shelve only the refuted part) | recx4, hb028 | 1 / 2 (**hb028 type 2 diabetes ✓**, recx4 SRSF1) | $1.95 |
| Fix 4: reject | exploit can reject a claim on the robust findings that refute it; rejected claims can't come back; finalize reads live / untested / shelved / rejected separately | 6 tasks | 1 / 6 (hb041 ✓; recx4 ACTB, hb028 Barth, hb048 sulfamethizole, recsvh SBS5, hb003 EED) | $5.47 |
| Fix 5: select decay | caps new hypotheses per round so later rounds build on what was tested | recx4 | 0 / 1 (SRSF1) | $1.07 |
| Fix 5: select support | pick the best-supported candidates, no novelty rule | recx4 | 0 / 1 (QKI) | $1.03 |
| Arm 1: prover / disprover | every hypothesis carries a prover and a disprover test, both must be run | recx4, hb028 | 0 / 2 (ACTB, Barth); recx4 had "MBNL1 is the knocked-down gene" live all run but never tested well | $1.79 |
| Arm 2: atomic hypotheses | every hypothesis is one atomic claim (FActScore/SAFE style) | recx4, hb028 | 0 / 2 (SRSF1, Barth); claims drifted to single facts naming no answer | $1.08 |

- **Denoise tiers, over 730 checked observations:** 46% robust (338 robust, 324 fragile, 63 artifact, 5 unconfirmed).
- **Across all 30 runs on the Denoise tab:** 6 correct, 24 wrong. In 12 of the 24 wrong runs a hypothesis naming the right answer was written and then lost; in the other 12 it was never written.
- **3 tasks were solved where B/C/D all failed:** hb003 (denoise), hb028 (fixes 1–3), recx4 (arm 3 contenders, 8 rounds).
- **What each fix showed:**
  - Denoise works as a filter: hb003's PCSK9 drop was shown not to be unique, and ITGAV won 12 robust findings to 1.
  - `exploit_split` saved hb028 once: diabetes was narrowed to heart + gastrocnemius instead of being shelved.
  - Reject cost hb003: "not unique" was used as "refuted".
  - The recx4 failure is upstream of all of them: **no hypothesis ever singles out MBNL1.**

### 4.3 What the ablations taught (bridge to the redesign)

1. **Separate the answers from the tests.** The two designs that kept MBNL1 alive (arm 1, arm 3) separated "what could the answer be" from "what fact do we check". Atomic hypotheses alone (arm 2) turned answers into facts and lost the answer.
2. **Enumerate, don't propose.** If the right answer isn't written down as its own candidate, no amount of testing finds it. recx4's question lists 19 genes, so list them all.
3. **Stop when it's decided.** The cost is in testing, and much of it happens after the answer is known.
4. **Only trust re-checked evidence** (denoise). But "not unique" ≠ "wrong", and "not seen" ≠ "against".

**[POSTER NUMBERS — Ablations box]** The user wants a section on "ablations we ran on SHELDON, e.g. early stopping helped". Candidate rows:

| Ablation | Effect | Source |
|---|---|---|
| Early stopping (answer with the first hypothesis) | Same 6/8 for $9.72 instead of $42.19 (−77% cost) | Opus exp097, Trace Audit Findings tab |
| Mete's `same_answer` stop (two agreeing interim answers) | Most runs stop after 2 rounds; round 2 changed no grade in 49/51 runs | §2.1 |
| Denoise (only robust evidence counts) | 2/6; solved hb003 where B/C/D all said MIR760 | §4.2 |
| exploit_split (fix 3) | hb028 solved once (diabetes narrowed, not shelved) | §4.2 |
| Reject (fix 4) | cost hb003 ("not unique" used as "refuted") | §4.2 |
| Gold answer in the prompt | 1/8 → 7/8 but no shorter runs (stopping is the bottleneck, not ideas) | §2.3 |
| `observations: attached` (C) | 2/10 vs 1/10 (n = 1 each) | §4.1 |

---

## 5. The proposed pipeline: the contender loop

### 5.1 The core idea in one question

- SHELDON asks: **"which hypothesis is best supported?"**
- The contender loop asks: **"which candidate answers can we rule out?"**
- Like the game Guess Who:
  1. write down every face that could be the answer;
  2. ask questions that split the faces;
  3. flip down the faces a reliable answer rules out;
  4. stop when one face is left.

### 5.2 Diagram: SHELDON vs the contender loop

```mermaid
flowchart LR
  subgraph S["SHELDON: hypotheses are stories"]
    direction LR
    P0[Plan] --> E[Explore: write hypotheses] --> SE[Select: keep 3, shelve rest] --> CA[Candidate analysis: test each story] --> CO[Comparative analysis] --> EX[Exploit: refine / split / shelve]
    EX -->|next round| E
    EX -->|max rounds or budget| F1[Finalize: answer from ranked stories]
  end
```

```mermaid
flowchart LR
  subgraph C["Contender loop: answers are a list, tests cross them off"]
    direction LR
    L[List every candidate answer per blank] --> W[Write tests: yes/no or category, a row of 1 / 0.7 / 0.05 per answer] --> PK[Code picks up to 5: most expected information] --> T[Run each test blind to candidates] --> D[Denoise: re-check; 10 reruns give reliability r] --> J[Judge: keep or edit the row that came up] --> U[Update: chance × r·row + 1 − r, rescale; prune 20× behind]
    U -->|not settled| W
    U -->|leader ≥ 90% or 5 rounds| F2[Finalize: follow the chances, leader first, reason + confidence]
  end
```

Plain-text fallback:

```
SHELDON:     Plan → [Explore → Select(3) → Test stories → Compare → Exploit] × rounds → Finalize
Contenders:  List all answers → [Write tests → Pick (code) → Test (blind) → Denoise (+reruns)
             → Rule judge → Update chances / cross off] × rounds → stop when settled → Finalize
```

### 5.3 Side-by-side comparison

| | SHELDON | Contender loop (final version, 60a–60e) |
|---|---|---|
| Unit of reasoning | A hypothesis: a story about the answer, often naming several things | A **candidate**: one value for one blank (e.g. one gene) |
| Where candidates come from | Proposed round by round by explore | **Listed once, up front**: a wide net, every option the question lists copied, at least 8 per blank spanning 4 kinds |
| What gets tested | The story, by a free-form analysis session | An **atomic test**: one question about the data with decision rules ("if yes, rule out X, weaken Y; if no, …") |
| Who picks what to test | The model (select) | **Code**: the tests with the largest expected information gain |
| Bias control | The tester knows the hypothesis | The tester **never sees the candidates**, only the question and the conditions |
| Evidence filter | Verdicts on raw readings (denoise added in arm E) | **Denoise on every answer + 10 reruns → computed reliability r**; artifact = 0 |
| How evidence acts | Supports / refutes counts; exploit refines or shelves | **Bayesian update**: each candidate's chance × likelihood of the answer, blended with a coin flip by r |
| Removal | Shelve (can be lost silently by select) | Code prunes at 20× below the leader; a blank is never emptied |
| Stopping | Max rounds or budget | **Settled**: leader ≥ 90% in every blank (or one left), else 5 rounds |
| Cost per task | ~$0.6–1.07 (Haiku 5.5, 4 rounds, often at the $1 cap) | ~$0.07–0.53 (hb041 settled in 2 rounds for $0.07) |

### 5.4 How the loop evolved (each step fixed a failure seen in runs)

| Config | Change | Failure it fixed | Result |
|---|---|---|---|
| 49 | **Arm 3, first version:** list candidates; yes/no claims with an expects table per candidate; code picks the 3 claims with the most guaranteed removal; denoise; robust results remove candidates | Stories that never name the answer | recx4 + hb028, 4 rounds: 0/2, but MBNL1 still live |
| 49 resumed | Same run continued to 8 rounds | | **recx4 MBNL1 ✓**, the first correct SHELDON-family answer on recx4 ($0.69 for 8 rounds) |
| 50 | 8 rounds on the other 5 tasks | | 1/5 (hb041 ✓) → **2/6 overall** |
| 51 / 52 | Kinds (each blank spans 4 kinds), widen (reopen a collapsed list), must / likely grades with 2 strikes, expects check | hb048 list all sulfonamides; hb028 diabetes removed by one wrong expectation | 52: 0/2, **tested nothing** (the model wrote 0 "must"; picker bug) |
| 53 / 54 | Strong / lean grades, set picker (greedy set of 8 of 12 claims), equal vs evidence odds | Picker bug; claims touching few candidates | superseded, not run |
| **55 / 56** | **Atomic tests** replace claims: a question whose answer can be a name, number, share or count, with rules per outcome; which-tests; widen on evidence; equal (55) vs evidence (56) odds | One test split into many one-vs-rest claims | 55: 1/6 ($2.24); 56: 2/6 ($2.28; **hb048 diphenhydramine ✓**, first ever) |
| 57 | Half-cut pick score (`survive`): favour tests that cut the pool about in half; writer guidance ("not seen ≠ against", no narrow tests early, no near-copies); 9 written / 5 run per round | Which-tests settled tasks in one answer (recsvh 31→1, SBS3 lost) | built; folded into 58a |
| **58a** | Only **yes/no and category** answers (no which-tests, no names, no bare numbers) | Per-kind record: which-tests hurt every time they were robust | 1/6 completed (hb041 ✓); 3 tasks crashed on a proxy drop |
| 59a | **Net strikes:** a candidate goes only when strikes − support ≥ 2; one strike per measurement; widen off | Two weak strikes removed the right answer despite robust support (58a hb041 tomato: 2 strikes, 3.5 support) | hb028 + hb003: 0/2, **right answer kept in both**, but the pool barely shrank (12/13, 20/27 left) |
| **60a** | **Bayesian chances** instead of strikes; reliability r from 10 reruns; info-gain picker; prune at 20× behind the leader; no "none of these" | Strikes can't rank; 1 strike + ½ support looks the same as untouched | recx4: ✗ SRSF1 (MBNL1 2nd, 11.5%) |
| 60b | 60a with nothing removed (rank only) | Ablation | recx4: ✗ SRSF1 (MBNL1 5.2%) |
| 60c | 60a + "none of these" + widen at 50% (bring back or add up to 5, restart at equal chances) | Ablation | recx4: ✗ SRSF1; never widened (none ≈ 5%) |
| 60d | 60a + **rule judge (rewrite)**: after denoise, a judge sees each test's rules and denoise notes (not the chances) and may rewrite the rule table, including flips; every change must quote the notes | Robust answers read by wrong rules decided 60a/60b | recx4: ✗ SRSF1, **but the chances were right**: MBNL1 tied first (9.6%, with ALB and ACTB), SRSF1 6th (4.9%); finalize overrode them |
| 60e | 60a + **rule judge (dials)**: rules fixed; the judge turns the for / against side to full / half / none; none / none when the rules misread the answer | Ablation of 60d | recx4: ✗ QKI (the leader, 7.0%); the judge turned 8 of 14 tests down, including both absence tests, so the chances stayed nearly flat (top 7%, MBNL1 6.0%) |

---

### 5.5 The final pipeline (config 61), step by step

Config 61 = 60d's loop + row scoring + the row judge + the contender finalize (`configs/biomysterybench/61_finalize_contenders.yaml`). Every stage runs on Haiku 5.5; the benchmark's grader is Opus 5.5. Interactive walkthrough with one made-up example: Contender Loop Design → How it works (v15).

| # | Step | Who | What happens |
|---|---|---|---|
| 1 | **List candidates** | model, round 1 only | Every possible answer per **blank** (one slot the answer must fill): at least 8 per blank, spanning 4 kinds, none over half; every option the question lists is copied. No "none of these", no widening. Chances start equal. |
| 2 | **Write tests** | model | 9 per round. Each is one question about the data with a **yes/no** or **category** answer, the method that answers it, and **one row per possible answer**. In a row, every candidate is either not named = fits well, stays as it is (**1**), weakened = fits only partly (**0.7**), or ruled out = this answer would surprise you (**0.05**). Weakening some automatically strengthens the rest (rescaling). An answer that fits all equally names no one (neutral). |
| 3 | **Pick** | code | Up to 5 of the 9 with the largest **expected information gain** under the current chances; repeats and same-measurement tests skipped. |
| 4 | **Test** | model, blind | Each test runs in its own call with the shell; the tester sees the question, method and answer conditions, never the candidates. It reports the answer and which condition it meets. |
| 5 | **Denoise** | model, blind | Six checks (re-derive, base rate, independent confirmation, analysis choices, technical explanation, detection floor) → tier (robust / fragile / artifact / unconfirmed), what held, what it does not establish; **10 reruns** (bootstrap + other analysis choices) → reliability **r = (share agreeing − 1/K) ÷ (1 − 1/K)**; artifact → r = 0. |
| 6 | **Judge** | model | Sees the candidates, the test, the answer, the check notes and reruns, and **only the row of the answer that came up** (not the chances). Keeps it or edits it on the same scale: candidates at 1 should fit the result well; pushed-down ones should be surprising (0.7 partly, 0.05 not at all); signs of an unreliable row (common pattern, true only in part, means something else) → make the test **neutral (all 1)** or edit; favour a candidate by pushing the others down; every edit must **quote** the check notes; writes `because` and `reasoning`. |
| 7 | **Update chances** | code | Each candidate's chance × **(r · its number in the row used + (1 − r))**, then rescale to 100%. Only the row of the answer that came up is used. Same-measurement tests count once. |
| 8 | **Prune & stop** | code | A candidate below **1/20 of its blank's leader** is removed (never the leader). Stop when every leader is at **≥ 90%**, or after **5 rounds**. |
| 9 | **Finalize** | model | Sees the task (question, data, rules), the candidates by chance, the tests in order (rules, row used, check, reruns, judge verdict + reasoning, chance changes) and raw outputs. Told to **adhere to the chances**: start with the leader, reason over it, move down only if it does not hold up; the judge is the final authority on what a test implies; for ties, compare which tests supported each and run new commands if needed. Returns answer, a multi-line reason down the list, confidence. |

**Worked example (made up), "Which fruit?", 5 candidates, right answer tomato:**
- t1 "nightshade family?" → yes (robust, r 1.0). Row: tomato 1, pepper 1, apple / grape / banana 0.05 → tomato 46.5%, pepper 46.5%, others 2.3% each (exactly 1/20 of the leader, so not removed yet).
- t2 "capsaicin genes high / low / absent?" → absent, fragile (detection floor), r 0.4. The judge edits the row to neutral (all 1), quoting "most of them sit at the detection floor in every sample" → nothing moves.
- t3 "ripening-marker change high / medium / low?" → high (robust, r 1.0). Row: tomato 1, pepper 0.05, apple / grape / banana 0.7 → apple / grape / banana fall below 1/20 and are removed; tomato **95.2%** ≥ 90% → settled. Finalize answers tomato, citing t1 and t3 and noting t2 was turned off.

**What each piece fixes (from the runs):**
| Piece | Failure it answers |
|---|---|
| Candidate list | SHELDON never wrote "MBNL1 is the gene" in 7 recx4 runs |
| Yes/no + category tests only | which-tests hurt every time they were robust (55/56) |
| Info-gain pick | which-tests settled a task in one answer (recsvh 31 → 1) |
| Denoise + reruns | fragile results removed right answers; reliability is now a computed number |
| Row judge | robust readings with wrong rules decided 60a / 60b (SRSF1-201, MBNL1 absent); the 60d rewrite judge's table could not reach the neutral it intended |
| Row scoring | under the old all-rows scoring, rows that did not come up still pushed candidates (t1 kept favouring SRSF1 ×1.61) |
| Contender finalize | finalize answered SRSF1 at 4.9% over a 9.6% leader (60d) and counted a fragile test as evidence |

**61 on recx4 (one run, $0.29 model): ✗ SRSF1**, settled in round 3 at 93%.

| After round | Leader | MBNL1 | Live |
|---|---|---|---|
| 1 | ADD3 27.9% (SRSF1 19.5%, QKI 19.5%, PTBP1 13.7%) | 1.4% | 18 |
| 2 | SRSF1 89.2% | removed | 3 |
| 3 | SRSF1 93.3% (ADD3 6.7%) | removed | 2 |

- **Round 1, t4** ("ADD3-209 isoform: strong drop?" → yes, robust): the writer's row for "strong drop" ruled out MBNL1 (0.05) and weakened SRSF1 (0.7). The judge kept it, so MBNL1 fell ×0.27.
  - An isoform drop in ADD3 says nothing against MBNL1. If anything, isoform changes are what a splicing-regulator knockdown causes.
  - The direct-read rule ("weaken or rule out every candidate this answer fits less well") made the writer push unrelated candidates down hard.
- **Round 2, t10** ("SRSF1-201 ratio?" → strong loss, robust): this time the judge edited the row the other way. It quoted that the collapse "occurs for only about 0.2% of transcripts", kept SRSF1 at 1 and set everyone else to 0.05. SRSF1 went ×4.25 and MBNL1 ×0.22. MBNL1 was then pruned (below 1/20 of the leader).
- **Judge overall:** it edited 5 of 12 verdicts, sensibly in places (t3: "a knocked-down target's own mRNA should fall, so a 2.2-fold rise in EGR1 argues against EGR1"; t5: "the threshold is common (9.8% of expressed transcripts)").
- **Finalize** followed the chances exactly, as instructed: "Leader SRSF1 (93.3%) versus ADD3 (6.7%) … I chose SRSF1 because its canonical isoform collapse is the strongest, most specific knockdown-like signal in the data, and it is the top-ranked candidate after all tests." Confidence 0.72.
- **Lesson:** the new finalize and judge work as designed, and the ranking now decides the answer. On recx4 the ranking itself went wrong:
  - the writer's direct-read rows hit candidates the test said nothing about (0.05 for MBNL1 on an ADD3 test);
  - the judge read a single-isoform collapse as evidence for SRSF1 rather than as a splicing effect.
  - Settling at 90% in round 3 left no rounds to recover.

### 5.6 The latest arms: 62a and 62b (built on 61)

**Why.** In 61 (one recx4 run, ✗ SRSF1, settled at 93% in round 3), the right answer was pushed out by large, unjustified pushes:
- the writer's direct-read rule ("weaken or rule out every candidate this answer fits less well") made it set MBNL1 to 0.05 on a test about ADD3;
- the judge set every candidate but SRSF1 to 0.05 on the SRSF1-201 test.

A replay of 61's judge on 60d's state also showed the judge using its freedom heavily (6 of 18 tests edited). Both arms rein this in, in two different ways. Everything else is 61:
- the listing;
- 9 yes/no or category tests a round, up to 5 picked by information gain;
- the blind runner;
- denoise with 10 reruns and the computed reliability r;
- prune at 1/20 of the leader, stop at 90% or 5 rounds;
- judge reasoning;
- the contender finalize (adhere to the chances, leader first, the judge is the final authority);
- Haiku 5.5 for every stage.

**Arm A, 62a: direct read, conservative, capped** (`configs/biomysterybench/62a_row_conservative_capped.yaml`)
| Piece | Setting |
|---|---|
| Scoring | As 61: only the row of the answer that came up; chance × (r · number + 1 − r), rescaled. |
| Writer | The "weaken or rule out every candidate this answer fits less well" bullet is replaced by: *"Update conservatively. In each rule, name a piece only where this answer clearly bears on it. Leave every piece the test says nothing about as it is (not named)."* Rule out (0.05) stays, but *"use it sparingly: only where this answer would be impossible for the piece, not merely unusual"* (`writer_conservative: true`). |
| Judge values | Only **1 and 0.7**; a written 0.05 is read as 0.7 (`judge_values: [1, 0.7]`). |
| Judge cap | Each number the judge writes stays within **±25%** of the number in the row it was given; code cuts back anything beyond (`judge_cap: 0.25`). Candidates it does not list keep their number. |
| Neutral | Its own verdict (`verdict: neutral`, every candidate 1); **never capped**; needs a quote like any change. |
| Flips | Allowed only cautiously, with a clear quoted reason, and inside the cap ("raise the candidates it pushed down and lower the ones it left at 1"). |

**Arm B, 62b: back to the whole table, judge edits the computed row, capped** (`configs/biomysterybench/62b_share_row_capped.yaml`)
| Piece | Setting |
|---|---|
| Writer | Back to 60d's instructions: each row marks who that answer contradicts (rule out / weaken). |
| Scoring | `bayes_score: share_row`. From the whole table, each candidate's share for the answer that came up, L(p) = weight for that answer ÷ sum of its weights over all answers (keep 1, weaken 0.7, rule out 0.05). This is shown to the judge as **one row scaled so the best-fitting candidate is 1**: w(p) = L(p) / max L. The update is chance × (r · w(p) · max L + (1 − r)/K), rescaled. A kept row scores exactly as 60d did (tested). |
| Example | t6 "Do MBNL1, ALB, ACTB have rows?" → no. The writer's "yes" row ruled the three out, so their share for "no" is 1 ÷ 1.05 = 0.95 against 0.5 for everyone else. The judge sees MBNL1 / ALB / ACTB at 1 and the rest at 0.53. |
| Judge | Sees the computed row and the table it came from; keeps it, edits it (any value between 0.05 and 1) or makes it neutral. |
| Judge cap | ±25% per number against the computed row; neutral uncapped; unlisted candidates keep their number. |

**What each arm tests:**
- **62a:** does the direct read work once the writer and judge stop over-pushing?
- **62b:** is the old whole-table scoring (which gives credit to a candidate whose bet paid off, without anyone writing it into the row) better, as long as the judge can only nudge it?

**Run plan:** one run per arm on all six tasks (recx4, hb028, hb048, hb041, recsvh, hb003): 62a first, then 62b. Results on the Contender Loop Design page → Results 3.

**Results, 62a (all six tasks, one run, run folder `runs/biomysterybench__sheldon__full__bmb-e-atests-final-a__1e1e37bff6`): 3 / 6, $2.86 model.**

| Task | Answer | Leader at the end | Right answer at the end | Finalize confidence | Cost |
|---|---|---|---|---|---|
| recx4 | **✓ MBNL1** | MBNL1 10.1% (tied with ADD3, VEGFA, RBFOX2, ACTB) | MBNL1 10.1%, 1st of 13 | 0.25 | $0.53 |
| hb041 | **✓ tomato** | tomato (ripening) 38.0% | tomato pieces 1st–3rd of 5 | 0.9 | $0.48 |
| recsvh | **✓ SBS3** | SBS2 7.1% | SBS3 3.5%, 12th of 25 | 0.5 | $0.36 |
| hb028 | ✗ muscular dystrophy | muscular dystrophy 8.0% | diabetes 5.5%, 10th of 19 | 0.2 | $0.32 |
| hb048 | ✗ edetate disodium | edetate disodium 19.4% | never listed (all 11 candidates were chelators) | 0.5 | $0.53 |
| hb003 | ✗ ATP12A | CSRP2 3.8% | F3 / ITGAV 1.4%, 37th–38th of 48 | 0.15 | $0.64 |

- **First time MBNL1 led on recx4 in a Bayesian arm.** It was tied first, and finalize picked it by its own check: MBNL1 has no rows in the quantification tables, and it is the only absent candidate that is not a housekeeping gene. (An earlier single 62a run on recx4 alone answered wrong, $0.43, so this is one draw, not a fix.)
- **The judge mostly kept or neutralised:** 53 keep, 4 edits, 40 neutral out of 97 verdicts (41% neutral). The over-pushing from 61 is gone, but so is most movement. No task settled; all six ran 5 rounds, and the chances stayed flat (leaders at 4–38%).
- **recsvh was right against the chances.** SBS3 sat 12th at 3.5%. Finalize saw the judge had made most tests neutral, ran its own fit of the spectra to the COSMIC signatures (SBS3 35% pooled, SBS5 29%) and answered SBS3. Right answer, but not from the loop's ranking.
- **hb003 and hb028:** the right answer was live but low (1.4%, 5.5%); finalize followed the leader or near-leader.

**Results, 62b (all six tasks, one run, run folder `runs/biomysterybench__sheldon__full__bmb-e-atests-final-b__e865daa2e5`): 1 / 6, $3.00 model.**

| Task | Answer | Leader at the end | Right answer at the end | Finalize confidence | Cost |
|---|---|---|---|---|---|
| hb041 | **✓ tomato** | tomato 83.5% | tomato 83.5%, 1st of 2 | 0.8 | $0.25 |
| recx4 | ✗ QKI | RBM39 16.7% | MBNL1 7.1%, 2nd of 19 | 0.2 | $0.43 |
| recsvh | ✗ SBS5 | SBS2 5.3% | SBS3 2.9%, 8th of 37 | 0.45 | $0.42 |
| hb003 | ✗ EED | SUZ12 19.8% | F3 5.2% 5th, ITGAV 3.2% 8th of 20 | 0.4 | $0.41 |
| hb028 | ✗ Friedreich ataxia | Friedreich ataxia 12.9% | diabetes 3.4%, 12th of 15 | 0.25 | $0.31 |
| hb048 | ✗ morphine | carbamazepine 3.2% | never listed (53 common drugs) | 0.5 | $1.18 (hit the $1 cap) |

- **The judge again leaned on neutral:** 47 keep, 10 edits, 45 neutral out of 102 verdicts (44%). No task settled. hb041 reached 83.5%, still below 90%.
- **recx4: MBNL1 was 2nd.** Finalize passed over the leader RBM39, because its gene-level reading rose 27% (the wrong way for a knockdown). It answered QKI, which has the largest drop among the candidates present (0.76). It did not treat MBNL1's absence from the tables as a sign, as 62a's finalize did.
- **hb048:** none of the 53 candidates matched the strongest ions. Finalize identified the top ion as EDTA, a contaminant, and still had to pick a drug.

**Side by side (one run each, same six tasks):**

| | 62a: direct read, conservative writer, judge 1 / 0.7, ±25% | 62b: whole-table share, judge edits the computed row, ±25% |
|---|---|---|
| Right | **3 / 6** (recx4, hb041, recsvh) | 1 / 6 (hb041) |
| Right answer ranked 1st at the end | recx4, hb041 | hb041 |
| Judge neutral | 41% | 44% |
| Settled early | 0 | 0 |
| Model cost | $2.86 | $3.00 |

- recsvh in 62a was right through finalize's own signature fit, not the ranking. Without it, the ranking-based tally is 2 vs 1.
- One run per arm: the gap is two tasks (recx4, recsvh), within run-to-run noise. The earlier recx4-only 62a run was wrong.

**[POSTER NUMBERS — 62a / 62b]** Headline: 62a 3/6 ($2.86) vs 62b 1/6 ($3.00); recx4 ✓ MBNL1 in 62a (tied 1st at 10.1%).

## 6. Live example: SHELDON vs the contender loop on the same task

### 6.1 recx4 — "Which of these 19 genes was knocked down?" (gold MBNL1)

**SHELDON** (fixes 1–4 run, `bmb-e-reject__73e9c8b2e1`, Haiku 5.5): **24 hypotheses, ACTB ✗, $1.05, stopped on the $1 cap.**

| Round | What SHELDON did |
|---|---|
| 1 | h1 **QKI** (gene TPM −25%) → split; h2 **SRSF1** (SRSF1-201 → ~0) → shelved as artifact; h3 "the knocked-down gene is not expressed (NOVA1, RBFOX1, … MBNL1, ALB/ACTB absent)" → refined into h6 "no candidate decreases" |
| 2 | h7 **HNRNPA1** isoform loss → split, refuted (gene total flat); h8 **RBM39** isoform switch → split, refuted; h9 **PTBP1** → "not selected"; h10 "no candidate falls under median-of-ratios" (6 robust for) |
| 3 | h15 **ADD3** → refuted; **h16 "the knocked-down gene is one of MBNL1, ACTB or ALB (absent from the index)" → "not selected in round 3", never tested**; h17 **SF3B1** isoform switch → split; h18 "no candidate shows a gene-level decrease" (**8 robust for, 0 against, names no gene**) |
| 4 | h23 **ACTB** "absent from the index; its loss shows as SRF-target activation" (1 robust for) and h24 SF3B1 splicing stress (3 for, 4 against). Finalize answered **ACTB**. |

- 7 of 24 hypotheses were shelved "not selected" without a test, including h16, the only one naming MBNL1.
- MBNL1's real signature, a genome-wide splicing shift, was in the data (robust o20: retained-intron transcripts +0.11 to +0.21 vs protein-coding ~0) but was credited to SF3B1.
- **Across all 7 SHELDON runs on recx4:** 0/7 (ACTB ×3, SRSF1 ×3, QKI); 81 hypotheses tested, 11 mention MBNL1, none alone.

**Contender loop** (arm 3, configs 49 + resume, `bmb-e-contenders` → `-resume`): **20 candidates (the 19 listed genes + "none of these"), MBNL1 ✓, $0.53 for 8 rounds.**

| Round | Live candidates | What happened |
|---|---|---|
| listed | 20 | All 19 genes from the question, MBNL1 included from the start, + "none of these" |
| 1 | 15 | 3 tests; e.g. "SRSF1-201 falls to near zero" (fragile, removes nothing) |
| 2–4 | 13 → 9 → 8 | Robust results remove expressed candidates whose gene totals don't fall |
| 5 | 7 | **SRSF1 removed** (robust: its gene-level TPM is not ≥10% lower in both knockdowns) |
| 6 | 7 | Fragile / artifact results remove nothing |
| 7 | 4 | PTBP1, HNRNPA1, SF3B1 removed (no transcript falls below 30% of control; no present candidate falls to ≤60%) |
| 8 | 4 | MBNL1, ALB, ACTB, "none of these" left, each 5 robust for, 0 against |
| finalize | | **MBNL1** chosen from the 4-way tie |

- **Honest caveat:** the last step was finalize's choice between equally supported survivors. No test singled out MBNL1 (every test treated the three missing genes alike), and its reasoning is redacted.

**Key contrast for the poster:** SHELDON never wrote MBNL1 as a candidate and spent $0.67–1.07 per run. The contender loop had MBNL1 on the list from round 1, crossed off the 16 expressed genes with re-checked tests, and got there for about half the cost.

### 6.2 hb041 — "Which fruit?" (gold tomato): stopping early

- **SHELDON** (arm E): ✓ tomato, **$0.58, 4 rounds**. After h1 "tomato fruit", it spent rounds on ripening order, sample blocks and tissue compartments (15 hypotheses, 4 of 15 about the species).
- **Contender loop** (config 50): ✓ tomato, **$0.07, settled in round 2**. Listed 9 candidates (tomato, apple, grape, strawberry, pepper, melon, banana, orange, none of these).
  - Round 1 (robust): "All 5,332 GeneIDs are *Solanum lycopersicum* genes in NCBI Gene" → 9 → 2.
  - Round 2 (robust): ripening genes present → 1 left → **settled**.
- **8× cheaper for the same answer.**

### 6.3 The newest version on recx4 (60a): what the Bayesian chances show

From the Results 3 tab. Chances at the end of each round; MBNL1 is the right answer.

| Round | 60a leader | 60a MBNL1 | 60b leader | 60b MBNL1 | 60c leader | 60c MBNL1 |
|---|---|---|---|---|---|---|
| 1 | SRSF1 12% | 10.2% | SRSF1 47% | 7.6% | RBFOX1 9% | 4.5% |
| 2 | SRSF1 28% | 10.4% | SRSF1 45% | 7.1% | RBFOX1 10% | 5.2% |
| 3 | SRSF1 34% | 11.6% | SRSF1 56% | 5.5% | RBFOX1 10% | 5.1% |
| 4 | SRSF1 35% | 12.2% | SRSF1 34% | 5.3% | RBFOX1 9% | 4.8% |
| 5 | SRSF1 33% | 11.5% | SRSF1 36% | 5.2% | RBFOX1 9% | 5.0% |

- **Live candidates:** 60a 19 → 9 (removes candidates); 60b 19 → 19; 60c 20 → 19.
- **All three answered SRSF1** (60c even though RBFOX1 led narrowly).
- **Why SRSF1 led: one test with a misread rule.**
  - 60a t10: "Is SRSF1-201 below 1 TPM in both knockdowns?" → yes (0.0000017 and 0.0013 vs controls 18.5 and 10.7). Robust; 10/10 reruns agree, r = 1.0.
  - The writer's rule said "yes → weaken all 16 others", so SRSF1 ×2.0 vs everyone.
  - But denoise itself noted: "Only this isoform collapses: the SRSF1 gene total is 121–150 TPM in kd versus 159–164 in ctrl … 11 of 11,022 transcripts … also fall below 1 TPM … does not show SRSF1 is the knocked-down gene."
  - One transcript vanishing while the gene total holds is a **splicing change**, which is what knocking down the splicing regulator MBNL1 causes. The rule read it backwards.
- **The absence clue read backwards.** 60b t1: "Do the files contain rows for MBNL1, ALB or ACTB?" → no. The rule ruled them out; robust, r = 0.8; ×3.6 toward SRSF1. In 60a, the similar t39 was called an artifact (r = 0) and moved nothing.
- **Weighting does not fix it.** Replaying 60a's 22 tests under rerun r, tier weights (robust 1, fragile ½), both, or all equal leaves MBNL1 2nd in every case (9.3–11.0%). Fragile tests were not the problem: robust tests helped MBNL1 5 times and hurt it once (t10); fragile tests helped 4 times and hurt 0 times.
- **The rule judge targets this.** Replaying with one hand-written verdict:
  - 60a with t10 neutral: SRSF1 31.7% → 16.7%, MBNL1 10.9% → 13.3%.
  - 60b with t1 flipped to favour MBNL1: SRSF1 35.6% → 28.0%, MBNL1 5.2% → **25.4%**.
- **The live 60d run (rule judge, rewrite):** the judge changed 6 of 18 tests it saw. In round 1 it neutralised the SRSF1-201 test: "About 38 to 41 non-candidate transcripts show the same >99% loss, so an absent canonical SRSF1 transcript does not favour SRSF1 …".
  - Chances at the end of each round: round 1 PTBP1 12% / SRSF1 7% / MBNL1 6%; round 4 **MBNL1 = ALB = ACTB 9.7%** (the three genes missing from the files), PTBP1 9%, SRSF1 4.9%.
  - **Finalize still answered SRSF1** (confidence 0.3), against the chances. So the rule judge fixed the ranking; the last failure is finalize, plus no test separating the three missing genes.
- **The live 60e run (rule judge, dials):** the judge turned 8 of 14 tests down. Examples:
  - t19 (SRSF1-201 at the floor): for none, against half — "one SRSF1 isoform at floor level while the gene-level SRSF1 ratio is 0.839";
  - t28 (MBNL1 absent): against none — "MBNL1 is broadly expressed … its complete absence is anomalous";
  - t34 (ACTB absent): the same.
  - With so much damped, the chances stayed nearly flat: the top was QKI 7.0%, ACTB 6.8%, then MBNL1 6.0%.
  - Finalize followed the leader: **QKI ✗** (confidence 0.35).
  - Turning sides down can only remove wrong signals, never add the right one; rewriting (60d) moved MBNL1 to the top.

**[POSTER NUMBERS — Live example box]** Suggested: a two-lane figure (SHELDON vs contenders, recx4) with the round counts above, plus the hb041 cost bar ($0.58 vs $0.07). The Hypotheses to Contenders artifact already draws both; screenshot or redraw. Add the 60d result here when it finishes.

---

## 7. Results tables (contender loop)

All Haiku 5.5, one run per arm per task, judge Opus 5.5. "Live" = candidates left at the end. Model cost per run.

### 7.1 Results (Contender Loop Design → Results tab): first version vs atomic tests

| Task | First version (claims, configs 49/50, 8 rounds) | Atomic tests, equal odds (55) | Atomic tests, evidence odds (56) |
|---|---|---|---|
| hb048 | ✗ sulfamethizole, $0.19, settled r2 (21→1; gold never listed) | ✗ piperine, $0.57 (gold never listed) | **✓ diphenhydramine, $0.33, settled r3** |
| hb028 | ✗ hypertrophic cardiomyopathy, $0.29 (diabetes removed by single robust results on guessed expectations) | ✗ hypertension-induced hypertrophy, $0.33 | ✗ dilated cardiomyopathy, $0.28 |
| recx4 | **✓ MBNL1, $0.53** (20→4) | ✗ SRSF1, $0.42 (20→1) | ✗ SRSF1, $0.47 (MBNL1 still live) |
| hb041 | ✓ tomato, $0.07, settled r2 | ✓ tomato, $0.47 | ✓ tomato, $0.48 |
| recsvh | ✗ SBS5, $0.41 (79→63, SBS3 live) | ✗ SBS5, $0.08, settled r1 (a which-test removed SBS3) | ✗ SBS5, $0.36 (SBS3 live) |
| hb003 | ✗ CD28, $0.47 (40→39) | ✗ PCSK9, $0.38 (ITGAV live) | ✗ INSL4, $0.35 |
| **Total** | **2 / 6, $1.96** | **1 / 6, $2.24** | **2 / 6, $2.28** |

**Where the right answer went (55/56):**
- never listed: hb048 in 55;
- live at the end but not answered: hb003 in 55, recsvh and recx4 in 56;
- removed by a which-test: recsvh in 55;
- removed by two lean strikes: hb028 in both arms, recx4 in 55, hb003 in 56.

**Per answer kind** (12 runs of 55/56, 378 tests run):

| Kind | Run | Robust | Robust, hit only wrong candidates | Robust, hit the right answer |
|---|---|---|---|---|
| yes/no | 35 | 21 | 14 | 2 |
| category | 33 | 19 | 15 | 4 |
| number | 265 | 107 | 57 | 8 (42 robust answers marked no one) |
| which (names one candidate) | 39 | 6 | 0 | **6** (every robust which-test hit the right answer) |

**The 20 robust hits on the right answer, by pattern:**
- "not seen = against": 8;
- a one-name which-test on a stand-in ranking: 6;
- a rival's own clue used against everyone: 2;
- a single textbook direction: 2;
- naming counts: 2.

### 7.2 Results 2: answer kinds (config 58a: yes/no + category only)

| Task | Answer | Cost | Live |
|---|---|---|---|
| hb028 | ✗ systemic carnitine deficiency | $0.27 | 29 → 3 |
| hb041 | ✓ tomato | $0.26 | 27 → 9 |
| hb003 | ✗ PCSK9 | $0.39 | 31 → 13 |
| recsvh, recx4, hb048 | crashed (proxy connection drop) | | |

**Total:** 1/3 completed ($1.74 model for the run). 58b (with number tests) was never run.

### 7.3 Net strikes (config 59a, hb028 + hb003)

- **0/2:** Barth syndrome, PCSK9. $0.68 model.
- **The right answer was never crossed off:** diabetic cardiomyopathy (1 strike, ½ support) and ITGAV (0 strikes) were live at the end.
- **But the pool barely shrank:** 12 of 13 and 20 of 27 left. Support fired 16 times; the one-strike-per-measurement limit never fired.
- **Offline replay of 15 recorded runs through the real code:** right answer lost in 9 → 5 runs; wrong candidates crossed off 251 → 205 of 371.
- 59b (with number tests): hb028 ✗ Barth; stopped before hb003.

### 7.4 Results 3: Bayesian chances (60a–60e, recx4 only)

| Config | What differs | Answer | MBNL1 final chance (rank) | Live at end | Model cost |
|---|---|---|---|---|---|
| 60a | Bayes + reruns + info gain + prune at 20× | ✗ SRSF1 | 11.5% (2nd) | 9 / 19 | $0.45 |
| 60b | 60a, rank only | ✗ SRSF1 | 5.2% (2nd, tied) | 19 / 19 | $0.45 |
| 60c | 60a + "none of these" + widen at 50% | ✗ SRSF1 | 5.0% | 19 / 20 | $0.39 |
| 60d | 60a + rule judge, rewrite | ✗ SRSF1 (finalize override, confidence 0.3) | **9.6% (tied 1st** with ALB, ACTB; SRSF1 6th at 4.9%) | 19 / 19 | $0.37 |
| 60e | 60a + rule judge, dials | ✗ QKI (followed the leader, confidence 0.35) | 6.0% (4th; QKI 7.0%, ACTB 6.8%) | 20 / 20 | $0.37 |

**Weight tuning** (offline, no spend): replayed 18 recorded runs; trained on hb048, recx4, hb041, recsvh (8 runs where the right answer was listed); held out hb028, hb003 (9 runs).

| weaken / rule_out weight | Train: right answer lost | Train mean log-chance | Held out: lost | Held-out mean log-chance |
|---|---|---|---|---|
| 0.35 / 0.05 (default) | 1 | −2.68 | 3 | −4.98 |
| **0.7 / 0.05 (chosen)** | **0** | **−2.11** | **1** | **−3.37** |

**Reliability in practice** (60a + 60b): robust tests average r = 0.98 (12 of 13 at 1.0); fragile average r = 0.67 (4 of 13 at 1.0); artifact = 0 by veto.

### 7.5 Cost summary (contender loop vs SHELDON, Haiku 5.5, $1 cap)

| | Typical model cost per task | Rounds |
|---|---|---|
| SHELDON arm E / fixes, recx4 | $0.67–1.07 (3 of 7 hit the cap) | 3–4 |
| Contender loop, recx4 | $0.39–0.53 | 5–8 |
| SHELDON, hb041 | $0.58–0.80 | 4 |
| Contender loop, hb041 (settled) | $0.07 | 2 |
| Contender loop, all 6 tasks (55 / 56) | $2.24 / $2.28 total (~$0.37 per task) | ≤ 5 |

**[POSTER NUMBERS — Results box]** Suggested headline row:

| | SHELDON (arm E family) | Contender loop (best config per task) |
|---|---|---|
| Tasks solved (of 6) | hb003, hb028, hb041 (each in a different config) | recx4, hb048, hb041 (each in a different config) |
| recx4 | 0 / 7 runs | MBNL1 ✓ (config 49, 8 rounds) |
| hb048 | 0 runs correct | diphenhydramine ✓ (config 56) |
| Cost per task | ~$0.8 | ~$0.4 |

60d: the right answer tied first in the chances, but finalize answered SRSF1. 60e: the judge damped 8 of 14 tests (including "MBNL1 is absent" → against none), the chances stayed nearly flat, and finalize answered the leader QKI.

---

### 7.6 Finalize-only replays with the new contender finalize (config 61's closing call on the 60a–60e states)

The new finalize sees the task, the candidates by chance, the tests in order (check, reruns, judge, chance changes) and the raw outputs, and must give a reason. Prompt size: 37k–50k input tokens, against 49k–66k before.

| State | Old finalize | New finalize | New confidence |
|---|---|---|---|
| 60a (SRSF1 led, 33%) | SRSF1 | SRSF1 | 0.5 |
| 60b (SRSF1 led, 36%) | SRSF1 | SRSF1 | 0.6 |
| 60c (RBFOX1 9.5%, SRSF1 9.4%) | SRSF1 | SRSF1 | 0.3 |
| 60d (MBNL1 / ALB / ACTB tied at 9.6%, SRSF1 4.9%) | SRSF1 | SRSF1 | 0.33 |
| 60e (QKI 7.0% led) | QKI | **SRSF1** | 0.33 |

**0/5 either way.** The reasons are now visible:
- Each picks SRSF1 because SRSF1-201's collapse (18.5 / 10.7 TPM → ~0) is "the most specific signal".
- On 60d, it discounts the absence clue explicitly: "GAPDH and EEF1A1 are also absent from the files, so absence reflects annotation/data preparation rather than a knockdown target."

So finalize now overrides the chances on a stated argument, not by accident. Nothing in the tests weighed that argument: no test asked what knocking down each candidate would do to the rest of the transcriptome. In fact a single-isoform collapse shared by about 40 transcripts is what an MBNL1 (splicing regulator) knockdown produces.

## 8. Remaining failure patterns (honest limits)

1. **The answer is never listed** (hb048 in 50 and 55): all 20 candidates were sulfonamides. Kinds and widen help the listing (52: 13 kinds) but don't guarantee the gold is on it.
2. **Rules misread a robust answer.** "Not seen = against" (absence) and a rival's own clue (SRSF1-201) decided recx4 in 55, 56, 60a, 60b and 60c. The rule judge (60d / 60e) is the current attempt.
3. **The pool shrinks slowly** when tests touch few candidates (recsvh 79 → 63; hb003 40 → 39), and net strikes made shrinking slower (59a).
4. **Which-tests / one-name tests** settle a task in one answer and hurt every time they were robust → removed in 58a.
5. **Finalize breaks ties, and overrides the chances** (recx4 config 49: a 4-way tie; 60c: answered SRSF1 although RBFOX1 led; **60d: MBNL1 tied first at 9.6%, SRSF1 6th at 4.9%, finalize answered SRSF1**). Forcing finalize to answer the leader, plus a test that separates the tied leaders, is the obvious next step.
6. **Choosing the reading** (recsvh: pooled vs per-sample) is still decided by the writer's framing.
7. **Single runs.** Every cell is n = 1, so arm differences are within noise. Mete's 51-problem study is the only one large enough for a sign test.

## 9. Lessons (for the conclusion box)

1. **On BMB, a harness that writes stories loses the answer before testing starts.** Enumerating candidates up front put MBNL1 on the list from round 1 in every recx4 contender run (in 55 it was later crossed off by two weak strikes), against 0 of 7 SHELDON runs that ever wrote it as a single answer.
2. **Stopping is where the money is.** SHELDON spends ~79% after it has the answer. The contender loop settles when one candidate is left (hb041: $0.07 vs $0.58).
3. **Re-check before trusting** (denoise): about half of observations are not robust, and fragile results are the ones that remove right answers.
4. **Reliability of a measurement ≠ correctness of its reading.** Reruns and tiers rate the number; the decisive errors were rules that read a correct number the wrong way (absence, isoform collapse). That motivates the rule judge.
5. **Small n everywhere.** The design is promising on cost and on keeping the answer alive; accuracy gains are not established.

## 10. Suggested poster layout (one option)

1. **Title:** "From Hypotheses to Contenders: Rule Out, Don't Story-Tell — Making SHELDON Work on BioMysteryBench".
2. **Background** (left column): BMB in 3 bullets plus one example question (recx4); SHELDON's loop in one line and its paper headline; our setup (Haiku 5.5, $1 cap, Opus judge, Docker isolation).
3. **What went wrong** (left / middle): F1 no stopping (79%); F6 stories never name the answer (recx4 81 → 0); F7 select drops it; F12 absence read backwards. One mini-figure: the recx4 SHELDON hypothesis list with h16 "not selected".
4. **Ablations on SHELDON** (middle): the table in §4.3 [POSTER NUMBERS].
5. **Proposed pipeline** (centre, large): the two-lane diagram (§5.2) plus the comparison table (§5.3).
6. **Live example** (centre-right): recx4 both loops round by round (§6.1); hb041 cost bars (§6.2).
7. **Results** (right): §7.1 table, the Bayesian per-round chances (§6.3 / §7.4), [POSTER NUMBERS] for 60d / 60e.
8. **Limits and next steps** (bottom right): §8 items 1–3; rule judge; more runs per arm.
9. **QR codes** to the Contender Loop Design and Hypotheses to Contenders artifacts.

## 11. Glossary

- **Blank / group:** one slot in the answer (e.g. "the knocked-down gene").
- **Candidate / piece / contender:** one possible value for a blank.
- **Atomic test:** one question about the data with one answer, plus rules saying what each outcome does to each candidate.
- **Rule out / weaken:** a strong or weak count against a candidate when that outcome comes up.
- **Denoise:** an independent re-check, blind to the candidates, that files each answer robust / fragile / artifact / unconfirmed.
- **Reliability r:** the share of 10 reruns (resampled data + other defensible analysis choices) that give the same outcome, rescaled so a coin flip is 0.
- **Bayesian chance:** each candidate's probability of being the answer; every checked answer multiplies it by how expected that answer was if the candidate were true, then all chances are rescaled.
- **Information gain:** how much a test is expected to shrink the uncertainty over candidates; highest for tests that split the likely candidates in half.
- **Rule judge:** a no-tools step after denoise that checks whether each answer really means what its rule assumed, and rewrites the rules (60d) or turns their strength down (60e).
- **Settled:** every blank has one candidate left, or a leader at ≥ 90%.

## 12. Data provenance

- **Run folders:** `runs/biomysterybench__sheldon__full__<tag>__<hash>/`; tags `bmb-e-*` are this project's arms. Key tags:
  - `bmb-e-denoise`, `-denoise-next`, `-denoise-fixed`, `-reject`, `-reject-rest`, `-decay`, `-support`, `-prove`, `-atomic` (SHELDON);
  - `bmb-e-contenders`, `-contenders-resume`, `-contenders-rest`, `-contenders-fixed-lost` (first contender version);
  - `bmb-e-atests-equal`, `-atests-evidence`, `-atests-two-kinds`, `-atests-net-two-kinds`, `-atests-bayes-prune`, `-bayes-rank`, `-bayes-widen`, `-bayes-judge-rewrite`.
- **Old repo** (`../sheldon/runs`): exp097 (SHELDON-Opus), exp098 (direct-Opus), exp100–106 (Haiku 4.5).
- **Builders:** `analysis/contender_explainer/build.py` (Contender Loop Design data, incl. the Bayes replay), `analysis/paradigm_page/` (Hypotheses to Contenders), `analysis/trace_viewer/` (Trace Audit), `analysis/contenders_rounds/` (Contender Loop Rounds), `analysis/contender_explainer/tune_bayes.py` (weight tuning).
- **Spend since 2026-11-29:** 16 runs, $14.49 model / $18.45 billed (plus the stopped 59b and the running 60d).
