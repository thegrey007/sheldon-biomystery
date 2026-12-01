# The contender loop (arm 3): design choices and hyperparameters

Status as of 2026-11-29. The code is in `sheldon/methods/sheldon/contenders.py`. The prompts are `contenders.prompt`, `claims.prompt`, `claim_test.prompt` and `expects_check.prompt` (under `sheldon/methods/sheldon/prompts/`). The latest configs are `configs/biomysterybench/53_contenders_set_equal.yaml` and `54_contenders_set_evidence.yaml`, which are built but **not yet run**.

---

## 1. The core idea in one question

Plain SHELDON asks: "which hypothesis is best supported?". In practice it kept the right answer alive without ever testing it (config 47: MBNL1 was live for the whole run, and its test was never selected).

The contender loop asks a different question: **"which candidate answers can we rule out for sure?"**

It works like a game of Guess Who:
1. Write down every face that could be the answer.
2. Ask yes/no questions that split the faces.
3. Flip down the faces a reliable answer rules out.
4. Stop when one face is left in each slot.

Words used below:
- **Group:** one blank in the answer. A question like "which drug, at what dose?" has two groups.
- **Piece:** one candidate value for a group, such as one drug name. Pieces are stored as ordinary hypotheses with `group`, `subject` (the value), `form` and `kind` filled in.
- **"None of these":** a piece added to every group automatically. It stands for "the answer is not on our list".
- **Claim:** one atomic yes/no statement with one test, plus `true_if` and `false_if`.
- **Expects table:** for one claim, what each live piece predicts the test will show.
- **Robust:** the denoise tier for a result that a fresh, independent re-check confirmed. Only robust results remove pieces.

---

## 2. One round, step by step

| Step | Who does it | What happens |
|---|---|---|
| 1. List or reopen | model (`contenders` step, tools on) | Round 1 lists the groups and a wide net of pieces. Later rounds run this step only when a group needs reopening (see §3). |
| 2. Write claims | model (`claims` step) | Writes `n_claims` claims, each with an expects table. |
| 3. (optional) Check expects | model, no tools (`expects_check`) | Can only downgrade strong → lean. Off in 53/54. |
| 4. Pick | **code** (`pick`) | Chooses up to `contender_k` claims to test. |
| 5. Test | model, one call per claim, **in parallel**, blind to the pieces | Runs the test and reports true / false / unclear with the numbers. |
| 6. Denoise | model, fresh call, blind to the hypotheses | Tiers each result: robust / fragile / artifact / unconfirmed. |
| 7. Whittle | **code** | Robust results remove the pieces that expected the other outcome (§5). |
| 8. Stop? | **code** (`settled`) | The run stops as `settled` when every group has exactly one live piece and it is not "none of these". Otherwise it stops at `max_rounds` or when the budget runs out, and finalize picks one piece per group. |

**Why the test is blind to the pieces:** if the tester knows which answer a result would favour, it can lean the reading toward it. The tester sees only the claim, the test and the true/false criteria.

**Why code picks and whittles, not the model:** these steps are pure bookkeeping. Code does them the same way every time, and that makes the runs easy to audit.

---

## 3. Listing the pieces

| Choice | Why |
|---|---|
| **Wide net: at least `contender_min` (8) pieces per group, unlikely ones included** | A piece that is never listed can never win. In config 50 hb048 never listed the gold answer (diphenhydramine). |
| **Questions that list candidates must have all of them copied** (`offered()`) | When the question gives the options, missing one is a pure loss. |
| **"None of these" in every group** | Lets the loop say "our list is wrong" instead of forcing a wrong pick. |
| **Kinds (`contender_kinds: 4`):** every piece names its family, class or mechanism. A group must span at least 4 kinds, and no kind may hold more than half the group. | Fixes anchoring on the first strong signal. In config 50 all 20 hb048 pieces were sulfonamides. In config 52 hb048 listed 15 pieces across 13 kinds (the gold answer was still missing). |
| **Widen (`contender_widen: true`):** a group is reopened for new pieces when it is down to one named piece plus "none of these" (at most once every 3 rounds), or right after a conflict (§5). | When a group collapses to a single named piece too early, the list was probably too narrow. |

---

## 4. Claims and the grade scale

### 4.1 What a claim looks like
- One short, self-contained sentence that conveys one piece of information. The wording follows FActScore and SAFE.
- One test with a yes/no result, plus `true_if` and `false_if`.
- An expects table: for each piece the claim bears on, what that piece predicts.

### 4.2 The grade scale (`expect_grades: true`)

There are five values: **strong true, lean true, –, lean false, strong false**.

| Value | Meaning, as the prompt words it | What a robust miss does |
|---|---|---|
| strong | "If this piece were the answer, the other result would surprise you." | Removes the piece at once. |
| lean | "More likely than not, but the other result would not surprise you." | One **strike**. `likely_strikes: 2` strikes from **different** claims remove the piece. |
| – | The piece says nothing about this test. | Nothing. |

**Why grades exist.** In config 49 hb028's right answer (type 2 diabetes) was removed by a single robust result on a wrong expectation. One overconfident table entry was enough to lose the answer for good. With grades, a "usually true" expectation needs two independent misses before it removes the piece.

**Why the scale is defined by surprise, not by certainty.** The first version was "must / likely", and it told the model not to write "must" unless it was sure. Haiku then wrote **no** "must" at all: on hb028 in config 52 there were 0 must, 182 likely and 340 "–". "Surprise" is something the model can judge piece by piece, so the prompt now asks for it and says "use the whole scale".

**The flat-grade check.** If every non-"–" entry in a claims form uses the same level (all lean or all strong), the form is sent back once, asking for both levels. If it comes back flat a second time, it is kept and logged as `contenders.flat_grades`.

**Old spellings.** `must` / `likely` are still read as strong / lean, so old states and traces load.

### 4.3 Set mode: more claims, narrow is fine (`contender_set: true`)
- The writer writes `n_claims: 12` claims, and the prompt tells it that `contender_k` (8) of them will be tested: "the set that together is expected to remove the most live pieces".
- **A piece left out of a claim's table counts as "–".** Without this, a claim would need an entry for every live piece in its group: 12 claims × 79 pieces (recsvh) is about 950 entries per form.
- **Coverage check:** if some live named piece is on neither side of any claim, the form is sent back once, naming the pieces. The second time the form is kept and logged as `contenders.uncovered`.
- **Every claim must split.** A claim whose pieces all expect the same result removes nothing, so it is always sent back. This is a hard check, up to 2 send-backs.

**Why narrow claims are fine.** A claim that speaks to only 2 pieces is weak on its own. But if the 8 tested claims each reach *different* pieces, together they cover the pool. The picker below is built to reward that.

---

## 5. Removing pieces (whittle)

For every result denoise has tiered and that has not been applied yet:
1. If it is not robust, nothing happens (logged as `contenders.not_robust`).
2. If it is robust, each piece that expected the other outcome is either removed (strong or ungraded) or given a strike (lean). It is removed once it has `likely_strikes` strikes.
3. **A group is never emptied.** If a result would remove every live piece of a group, nothing in that group is removed and `contenders.conflict` is logged. With `contender_widen`, the group is also reopened next round.

**Why only robust results count.** About 40% of tests come back robust. Fragile or artifact results are exactly the ones that would remove the right answer by accident.

**Why a conflict removes nothing.** If every piece is ruled out, either the result is wrong or the list is. Removing them all would leave the group with no answer at all. Reopening the list is the safer move.

---

## 6. The odds of each result (`contender_odds`)

To guess how likely a test is to come out true, the picker needs to know how likely each piece is to be the answer. There are two modes. **`equal` is the default**; `evidence` is an opt-in switch (`contender_odds: evidence`), kept for comparison. Configs 55 (equal) and 56 (evidence) differ only in this setting.

### 6.1 `equal` (the default; config 55)
Every live piece in a group has the same share: 1 / (# live).

### 6.2 `evidence` (opt-in; config 56)
Every piece starts with weight 1, so round 1 is identical to equal mode. Code (never the model) then updates the weights from **robust** results only:

| The piece expected… | Result matched | Result went against it |
|---|---|---|
| strong (or ungraded) | weight × 2 | removed |
| lean | weight × 1.5 | weight × 0.5 (and a strike) |
| – | no change | no change |

share = (1 − `evidence_floor`) × weight / (group's total weight) + `evidence_floor` / (# live)

With `evidence_floor: 0.2`, 20% of each share is spread evenly. That keeps pieces with little support from dropping to almost zero, so they still get tested.

The writer and finalize both see each piece's share in evidence mode. Finalize can use it to break ties: recx4's correct MBNL1 answer won a 4-way tie at finalize.

**Why the odds come from code and not from the model's own guess.** This was the user's call. A model guess would bring back the anchoring problem from §3.

**Why there is no separate "test the leader" rule.** When one piece leads, a "leader vs the rest" claim comes out close to 50/50, and the picker already ranks such claims highest. Toy example (made up): 21 live pieces, one with share 0.5. A leader-vs-rest claim has P(true) = 0.5, so its expected removal is 0.5 × 20 + 0.5 × 1 = 10.5, which beats most narrow claims.

---

## 7. The picker

### 7.1 The old picker, and the bug
The old picker ranked claims by min(pieces firmly expecting true, pieces firmly expecting false), the number of pieces "sure to be removed whichever way it comes out". It **stopped at the first claim scoring 0**.

- With grades, only "must" counted as firm. The model wrote no "must", so every claim scored 0, and config 52 tested **0 claims in 10 rounds**.
- The same stop cut tests in plain arm 3: hb028 round 1 tested 0 claims, and recsvh rounds 5, 7 and 8 tested 2, 1 and 1. Over 50 rounds, 15 tested fewer than 3 claims.

**Fix (kept for the old picker too):** it now skips only claims that have no split at all, even counting lean entries, and keeps going down the list.

### 7.2 The set picker (`contender_set: true`)

**Step 1: the chance a claim's test comes out true.**
P(true) = (share of the pieces expecting true) + ½ × (share of the pieces with "–"), averaged over the groups the claim touches. A "–" piece counts as a coin flip.

**Step 2: each piece's removal chance.**
r(claim, piece) = grade weight × P(the result the piece does *not* expect)

The grade weight is 1 for strong (and for ungraded true/false) and ½ for lean, because a lean miss is half a removal (one of two strikes).

**Step 3: the claim's expected removal** is the sum of r over the pieces it speaks to.

Real numbers (hb003 round 1, 40 live, all shares equal):
- Claim c2: 4 true, 35 false, 1 "–". P(true) = (4 + 0.5) / 40 = 0.11. Expected removal = 35 × 0.11 + 4 × 0.89 ≈ **7.5**.
- A 1-vs-1 claim with 37 "–": about **1.0**.
- A 20-vs-20 claim: **20**.

So the picker likes claims whose outcome is truly uncertain *and* that touch many pieces.

**Step 4: greedy set of k.** Every piece starts with survival 1. Then repeat k times:
1. gain(claim) = Σ over pieces of survival × r.
2. Take the claim with the largest gain.
3. For each piece it touches: survival ×= (1 − r).

After a claim is taken, the pieces it will probably remove count for less. So a second claim aimed at the same pieces gains little, and a claim reaching new pieces wins. This is how "the set of 8 that rules out the most" is chosen without trying every combination.

**Rules on top:**
- A claim whose test, after normalising the text, matches an already-run test or one already chosen this round is skipped.
- Claims written in earlier rounds that were not picked are dropped, because their tables may be stale.
- The picker stops early only when no claim adds anything, and logs `contenders.pick_short`.

**Offline replay** on recorded claims, no spend:
- Config 52's rounds pick 4–6 claims (was 0).
- Config 50's rounds pick 6 of 6 (was 3). Expected distinct removal rises too, e.g. hb003 round 8 goes from 11.4 to 15.4.

---

### 7.3 Half-cut score (`pick_score: survive`, config 57)

Config 57 also writes 9 tests and runs 5 per round (55/56: 12 and 8).

Problem seen in the 6-task runs: a which-test is worth n−1 under 7.2 (recsvh t1: 30.0; hb003's lean which-tests: 17.5–18.0), while a number test is worth about 1.5. So which-tests were always picked, and one answer settled the task (recsvh: 31 → 1 in round 1, SBS3 gone; hb003 round 4: 36 → 1, ITGAV gone).

Each rule's term is now discounted by the chance the answer is among what it touches:

  score = Σ_r P(r) · Σ_{p touched by r} w(p, r) · (1 − f_r)

with w = 1 rule-out, ½ weaken, and f_r the share of the group's live odds rule r touches (weakened pieces counted in full). Under equal odds f_r = touched / live.

| Test | 7.2 | survive |
|---|---|---|
| recsvh t1, strong which, 31 live | 30.0 | 0.97 |
| hb003 t47, lean which, 36 live | 17.5 | 0.49 |
| recsvh t2, number test | 1.58 | 0.54 |
| a two-answer test ruling out half either way, 31 live | 15.5 | 7.75 |

Offline re-score of the recorded tests (`old` reproduces the logged scores exactly): the which-tests fall from first place to about the level of the number tests, but the picker still fills 8 slots, so recsvh t1 would still be picked (3rd), and in hb003 round 4 (9 of 12 written were which-tests) 6 still would. The score only reorders; keeping such tests out depends on the writer writing better ones (`test_guidance`, and the survive line in the writer's prompt).

`test_guidance: true` adds three writer bullets: not seeing something (zero, absent, missing, not significant) is not evidence against unless the test would clearly have seen it; ask for a number or a cut that keeps about half rather than the top of a ranking, no narrow tests early; no near-copies that differ only in a filter, cut-off, normalisation or pseudocount. It also makes the which-test rule "not one of the listed pieces" touch nothing (it used to strike every listed piece: recx4 t25 "none" struck MBNL1).

### 7.4 Answer kinds (`test_kinds`, configs 58a / 58b)

In the 12 runs of 55/56 (378 tests run), per kind: yes/no 35 run, 21 robust, 14 touched only wrong candidates, 2 hit the right answer; category 33 / 19 / 15 / 4 (all hb028 "not significant"); number 265 / 107 / 57 / 8 (42 robust answers marked no one); name 6 / 5 / 5 / 0; which 39 / 6 / 0 / 6. Which-tests hurt every time they were robust, and name tests were either a category or a hand-written which-test (recx4 t13).

`test_kinds` limits the answer kinds; set, it also turns which-tests off. 58a allows yes/no and category: a measurement is asked as "which of a few named outcomes (with bounds) does it fall in?". 58b also allows a single number with range rules. Left out, every kind is allowed and the prompts render exactly as before.

### 7.5 Net strikes and widen off (`net_strikes`, configs 59a / 59b)

Two weak strikes used to cross a piece off however much robust evidence backed it (58a hb041: tomato, the right answer, had 2 strikes and 3.5 support). Now, from robust answers only: support = the fired rule kept the piece where another outcome would have ruled it out (1) or weakened it (½); a piece goes when strikes − support ≥ 2; a rule-out still removes at once. Each test names its measurement (`measures`) and a piece takes at most one strike and one support per measurement (word overlap of whole methods cannot tell near-copies apart: hb003 t37 vs t47 overlap 0.45, different measurements t25 vs t47 0.54). Config 59 also turns widening off: reopening fired 4 times in 14 runs and never fixed a wrong answer.

Replay of the 15 recorded runs through the real `whittle` (part 1 only; old runs name no measurement): right answer lost in 9 runs with the switch off, 5 with it on (saves tomato in 55 and 58a, diabetes in 56, ITGAV in 58a; loses none new); wrong candidates crossed off 251 → 205 of 371.

59a (hb028, hb003): 0/2, but the right answer was never crossed off (diabetic cardiomyopathy and ITGAV live at the end). The loop barely narrowed: 12 of 13 and 20 of 27 candidates were left, and finalize picked a wrong survivor.

### 7.6 Bayesian chances with rerun-agreement reliability (`contender_update: bayes`, configs 60a / 60b / 60c)

Every live candidate carries a chance of being its blank's answer; checked test answers move the chances instead of striking candidates (`bayes.py`). The chances are recomputed from the tests each time.

- **Prior:** equal over each blank's live candidates.
- **Likelihood:** per test and candidate, a weight per outcome (1 keep, `bayes_weaken` weaken, `bayes_rule_out` rule out), divided by the candidate's weights summed over the test's outcomes. A candidate every outcome keeps gets 1/K and does not move; one that bet on the outcome that came up gains (the "support" of §7.5, from the maths).
- **Reliability r, computed:** denoise reruns each test's method `bayes_reruns` (10) times, mixing resampled data (bootstrap) and other defensible analysis choices, and reports the rule each rerun meets. Code counts the reruns that land on the fired rule with a value the check printed (missing or untraced count as not agreeing): r = (share − 1/K) / (1 − 1/K), floored at 0. An artifact tier sets r = 0 (reruns agree on a pattern that singles nothing out).
- **Noise:** L' = r · L + (1 − r) / K, so r = 0 moves nothing.
- **Near-copies:** tests with the same `measures` (same phrase or ≥ 0.8 word overlap) count once (geometric mean).
- **Pick:** `pick_score: info`, the up-to-5 tests with the largest expected information gain under the current chances and the run's mean r so far (`bayes_expect_r` 0.8 before any), skipping same-measure tests.
- **Prune:** 60a removes a candidate at 20× below its blank's leader (`bayes_prune: 0.05`; never the leader). One perfect rule-out leaves a candidate at exactly 0.05 × a fully kept leader, so removal needs a second hit. 60b removes nothing (`bayes_prune: 0`).
- **Stop:** every leader at ≥ 90% (`bayes_settle`) and not "none of these", or 5 rounds. Finalize sees the chances and answers with the leader unless a robust finding says otherwise.
- **"None of these":** off in 60a/60b (`contender_none: false`): in 18 recorded runs it was never the answer and never earned support, and under Bayes it only soaks up chance. 60c turns it on with `contender_widen: bayes`: when it holds ≥ 50% of a blank, the next list step sees every test and brings back removed candidates (`bring_back`) or adds new ones, at most 5 in all; the blank then restarts with every live candidate (and "none of these") at an equal chance, and only tests from then on count (`State.restart`).

**Weight tuning** (`analysis/contender_explainer/tune_bayes.py`, no spend): the 18 recorded atomic-tests runs replayed through the real `bayes` code, robust = r 1, others 0, "none of these" dropped; score = log of the right answer's final chance (removed = log 1e-4). Train hb048, recx4, hb041, recsvh (8 runs where the right answer was listed); held out hb028, hb003 (9 runs).

| weaken / rule_out | Train: right answer lost (60a) | Train mean log-chance (60a) | Held out: lost (60a) | Held-out mean log-chance (60a) |
|---|---|---|---|---|
| 0.35 / 0.05 (default) | 1 | −2.68 | 3 | −4.98 |
| **0.7 / 0.05 (chosen)** | **0** | **−2.11** | **1** | **−3.37** |

0.7 is the edge of the grid (0.2–0.7): weak weakens helped because weakens often hit the right answer in these runs.

**Rule judge (`rule_judge`, configs 60d / 60e).** 60a and 60b on recx4 both answered SRSF1. The deciding tests were robust and reproducible, but their rules were wrong: "SRSF1-201 lost" was read as for SRSF1, though denoise noted that only one isoform collapses and that it does not show SRSF1 was knocked down; "MBNL1 missing from the files" was read as against MBNL1. Reruns and tiers rate the measurement, not the rule's reading of it, so no weighting fixed it: 60a's 22 tests under rerun r, tier weights or both all leave MBNL1 second.

After denoise, a no-tools judge sees each counted test's rules (with candidate names), answer, denoise notes, check results and rerun agreement, but not the chances.
- **60d (`rewrite`):** returns the whole rule table; it may move a candidate to another answer (a flip), drop it or add it.
- **60e (`dials`):** keeps the rules and sets how much the answer counts for the favoured and against the hit candidates (full / half / none; never more). Where the rules misread the answer it sets both to none.
- Every change must quote that test's notes, or it is ignored.

Replay with one hand-written verdict: 60a t10 none/none → SRSF1 31.7 → 16.7%, MBNL1 10.9 → 13.3%; 60b t1 none/none → 25.3 / 13.3%; 60b t1 flipped → 28.0 / 25.4%.

## 8. Hyperparameters

Defaults are the code defaults. A switch that is off adds nothing to the run. "53 / 54" is the resolved value in the latest configs.

### 8.1 Contender loop

| Param | Default | 53 / 54 | What it does |
|---|---|---|---|
| `contenders` | false | true | Turns arm 3 on. Needs `mode: staged` and `denoise: true`; refuses to run with `exploit_split`, `assumptions`, `predictions`, `prove_disprove`, `atomic`, `select_mode` or attached observations. |
| `contender_min` | 8 | 8 | Fewest pieces a group may list in round 1. |
| `contender_kinds` | 0 (off) | 4 | Kinds each group must span. No kind may hold more than half the group. |
| `contender_widen` | false | true | Reopens a group down to one named piece (at most every 3 rounds) or hit by a conflict. |
| `n_claims` | 6 | 12 | Claims written per round. |
| `contender_k` | 3 | 8 | Claims tested per round, in parallel. |
| `expect_grades` | false | true | strong / lean grades with strikes. |
| `likely_strikes` | 2 | 2 | Lean strikes, from different claims, that remove a piece. |
| `expects_check` | false | **false** | A no-tools call that downgrades strong → lean. Off because it can only downgrade, which helped push config 52 to all-lean. Needs `expect_grades`. |
| `contender_set` | false | true | 12 claims, omitted = "–", coverage check, greedy expected-removal picker. |
| `contender_odds` | **equal** | equal / evidence | How the odds of each result are worked out (§6). `equal` is the default; `evidence` is opt-in. The only difference between the two configs. |
| `pick_score` | removal | survive (57) | `survive` discounts each rule by the share of the group it touches, so half-cut tests score best (§7.3). |
| `test_guidance` | false | true (57) | Writer bullets on "not seen", rankings and near-copies; an off-list which answer strikes nobody (§7.3). |
| `test_kinds` | all (+ which-tests) | [yes/no, category] (58a), + number (58b) | Allowed answer kinds; set, which-tests are off (§7.4). |
| `net_strikes` | false | true (59a/b) | Strikes − support ≥ 2 to cross off; one strike / support per measurement (§7.5). |
| `contender_update` | strikes | bayes (60) | Chances instead of strikes (§7.6). Needs `atomic_tests`. |
| `bayes_weaken` / `bayes_rule_out` | 0.35 / 0.05 | 0.7 / 0.05 (60) | Rule weights for weaken / rule out (keep = 1), tuned on replays (§7.6). |
| `bayes_reruns` | 10 | 10 (60) | Reruns denoise makes of each test's method; r comes from their agreement. |
| `bayes_prune` | 0 | 0.05 (60a, 60c), 0 (60b) | Remove a candidate below this fraction of its blank's leader. |
| `bayes_settle` | 0.9 | 0.9 (60) | Stop when every leader holds this chance. |
| `bayes_expect_r` | 0.8 | 0.8 (60) | r assumed by the picker before any test is checked. |
| `pick_score: info` | – | info (60) | Expected information gain under the chances; needs `contender_update: bayes`. |
| `contender_none` | true | false (60a/b), true (60c) | Add a "none of these" candidate per blank. |
| `rule_judge` | false | rewrite (60d), dials (60e) | Judge after denoise rewrites each counted test's rules or turns its sides down; changes must quote the notes. |
| `contender_widen: bayes` | – | 60c | Widen when "none of these" ≥ `bayes_widen_at` (0.5); bring back / add ≤ `bayes_widen_k` (5); restart at equal chances. |
| `evidence_floor` | 0.2 | – / 0.2 | Share spread evenly in evidence mode. |
| `contenders_probe_calls` | 15 | 15 | Tool calls the listing step may make. |
| `claims_probe_calls` | 4 | 4 | Tool calls the claim writer may make. |
| `claim_probe_calls` | 6 | 6 | Tool calls each claim test may make. |
| `candidate_analysis_concurrent` | true | true | Run the k tests at the same time. |

### 8.2 Shared with the rest of SHELDON

| Param | 53 / 54 | Note |
|---|---|---|
| `mode` | staged | Each stage is a fresh call. |
| `denoise` | true | Required: tiers every result. |
| `denoise_max_findings` | 12 (default 8) | Raised so 8 results plus leftovers fit in one denoise pass. |
| `reject` | true | Removed pieces are marked rejected and cannot come back. |
| `finalize` | ranked | Finalize reads live, untested, shelved and rejected groups. |
| `max_rounds` | 5 | |
| `max_usd` / `finalize_allowance_usd` | $1.00 / $0.25 | Per-task cap, plus room to always finish. |
| `concurrency` | 2 | Tasks at once, so at most 16 parallel test calls hit the proxy. |

### 8.3 Model and benchmark (from `base.yaml`)
- Model: Haiku 5.5 (`system.ai.claude-haiku-5-5`, `provider: anthropic`), adaptive thinking, effort high, `max_tokens: 32000`, no prompt caching.
- Judge: `claude-opus-5.5` at `judge_effort: high`.
- The shell runs isolated via proxy `127.0.0.1:8888`, inside Docker.

---

## 9. Config lineage

| Config | Adds | Tasks | Result |
|---|---|---|---|
| 49 `contenders` | arm 3, k = 3, 6 claims, 4 rounds | recx4, hb028 | 0/2. Resumed to 8 rounds, recx4 got **MBNL1 ✓**. |
| 50 `contenders_rest` | 8 rounds | other 5 tasks | 1/5 (hb041 ✓) |
| 51 `contenders_fixed` | kinds 4, widen, grades, expects check | hb048, hb028, recx4 | written, never run |
| 52 `contenders_fixed_lost` | 51 for 5 rounds | hb048, hb028 | 0/2, **tested nothing** (picker bug) |
| **53** `set_equal` | set picker, 8 of 12 claims, strong/lean, check off, equal odds | hb048, hb028 | not run yet |
| **54** `set_evidence` | 53 + evidence odds, floor 0.2 | hb048, hb028 | not run yet |

**Expected cost of 53 and 54:** about $0.09 per round × 5 rounds × 2 tasks ≈ $0.9 model / $1.2 billed per run.

Run each with its own command, inside Docker:
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/53_contenders_set_equal.yaml
```
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/54_contenders_set_evidence.yaml
```

---

## 9b. Atomic tests and widening on evidence (built 2026-11-29, configs 55/56, not yet run)
- **Atomic tests replace claims** (`atomic_tests: true`). Each test is one question about the data whose answer can be a name, number, share or count, plus decision rules: `when` (a condition on the answer alone), `rule_out` (strong), `weaken` (lean), optional `then` (a hint for next round). 12 different tests are written and 8 are picked.
- **Which-tests** (`names_candidate`): the answer names the piece that fills a group. Code writes one rule per live piece plus "not on the list". recsvh round 7 as one which-test: expected removal 62.0 against 1.97 for each of the six "SBSx is top" claims.
- **Picker:** each piece's share is spread over the rules that keep it, giving P(rule). Removal chance = Σ P(rule) × (1 rule_out, ½ weaken). Then the same greedy set.
- **The runner stays blind:** it sees the conditions r1…rn, not the pieces, and reports the answer and the rule.
- **Widen `evidence`:** reopen a group only when a robust result went against its last named piece, or "none of these" survived while every named piece went down. A reopened group is not settled.

## 10. Known open problems (for the next plan)

1. **(Addressed by atomic tests, §9b.) The same test is split into many one-vs-rest claims.** In recsvh rounds 7–8, the writer produced 6–7 claims of the form "SBSx has the largest exposure in the pooled NNLS fit", all with the same test word for word. The duplicate-test rule lets only one of them be tested, even with k = 8, and a "no" removes only one piece. One run of that test would answer all of them, since it prints which signature comes out on top. Fix ideas:
   - Run a shared test once and apply its result to every claim that shares it.
   - Allow "which one" claims, where every piece that predicted a different top loses.
   - Catch the same measurement across rounds, not just identical wording.
2. **The claim-writing prompt grows** from 16k to 71k tokens over a run and is about 38% of spend. Ideas:
   - Show past claims as one line each, without their expects tables.
   - Drop test side-notes (153 of 264 observations were never used for removal).
   - Use a compact pool view.
3. **Finalize breaks ties** when the rounds run out before groups settle. Evidence odds give it something to break them on, but more tests per round is the real fix.
4. **Prompts must stay free of domain worked examples.** Examples leak into answers.

---

## The whole story in 6 sentences
1. The contender loop lists every plausible answer per blank, then rules answers out instead of hunting for the best-supported one.
2. Each round the model writes 12 yes/no claims with a table of what each candidate predicts, graded strong or lean by how surprised it would be by the other result.
3. Code picks the 8 claims that together are expected to remove the most candidates, tests them in parallel with testers blind to the candidates, and keeps only results an independent re-check calls robust.
4. A robust miss on a strong expectation removes a candidate, two misses on lean ones do the same, and a group is never emptied.
5. The odds behind the picker are either equal for every candidate (config 53) or nudged by robust evidence with a 20% floor (config 54), and those two runs differ in nothing else.
6. The biggest known gaps are repeated tests split into one-vs-rest claims and a claim prompt that grows too large.
