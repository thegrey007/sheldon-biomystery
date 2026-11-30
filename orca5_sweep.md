# ORCA-Bench: a small sweep of SHELDON's search width

The question: how few hypotheses, iterations and rounds can SHELDON use on
ORCA-Bench before the root cause stops being found? Four configs, five tasks,
one config per john node.

Everything below is self-contained: the code, the data setup, the five configs
(one base and four sweep configs), the Slurm script, and how to read the
results.

## The four configs

All are the paper setting for ORCA-Bench (`configs/experiments/096_orca_published_sheldon.yaml`)
with only these changed:

| config | `n_initial` | `select_k` | `candidate_analysis_max_evals` | `rounds` (and `max_rounds`) |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 4 |
| 2 | 2 | 2 | 1 | 4 |
| 3 | 4 | 4 | 1 | 2 |
| 4 | 2 | 2 | 2 | 2 |

What each setting means:

- **`n_initial`**: hypotheses explore opens in round 1. Each one gets a candidate
  analysis, a codex loop that tests it against the task's telemetry.
- **`select_k`**: hypotheses tested in each later round. They run in parallel.
- **`candidate_analysis_max_evals`**: iterations of that loop per hypothesis per
  round. The loop also stops early when the agent says it is done, or when an
  iteration files nothing new.
- **`rounds`**: explore, candidate analyses, comparative analysis, exploit.

What stays as in 096:

- `gpt-5.6-terra`, no reasoning effort sent.
- Session mode on the tool loop, with the candidate analyses on codex.
- $5 and one hour per task, and $0.50 reserved for the closing call
  (`finalize_allowance_usd`).
- The `ranked` finalize.
- The network jail.
- Judged by `gpt-5.4` at high effort, the judge upstream ships.

Reference points on the same five tasks:

| run | hypotheses × iterations × rounds | mean reward | rca_accuracy | hallucinate_any | $/task (proxy prices) |
|---|---|---|---|---|---|
| this code, 2 hypotheses | 2 × 3 × 4 | 0.783 | 0.8 | 0.0 | 3.56 |
| `hdo2` (older code) | 5 × 3 × 4 (budget stopped most at 3) | 0.644 | 0.6 | 0.2 | 5.78 |
| `hdo1` (older code) | 5 × 3 × 4 (budget stopped all at 3) | 0.822 | 0.8 | 0.0 | 5.83 |

## The five tasks

They were picked from the 30 in 096 to spread over difficulty:

```
d6-big-productcatalogfailure-on-05-easy_ttd1440m_day_same-day
d1-i2-adfailure-on-03-easy_ttd480m_period_same-period
d2-d1dep-paymentfailure-50-univ00-universal_ttd480m_period_same-period
d3-d2dep-paymentunreachable-on-univ00-universal_ttd15m_at_off+10m
d6-big-productcatalogfailure-on-01-hard_ttd15m_at_off+10m
```

## 1. Code

`github.com/stanford-oval/sheldon-private`, branch **`observation-ablations`**,
commit `74c3f86` or later.

That commit has the corrected costing: the budget runs on the proxy's prices,
codex's cached tokens are priced, and the proxy's own charge is recorded as
`final_usd`.

```bash
git clone git@github.com:stanford-oval/sheldon-private.git && cd sheldon-private
git checkout observation-ablations
uv venv && uv pip install -e . && uv pip install tabulate   # tabulate: the verifier imports it
cp .env.example .env    # OPENAI_BASE_URL, OPENAI_API_KEY (the proxy's); key needs gpt-5.6-terra and gpt-5.4
make smoke && make test
```

Without `tabulate` in the Python that runs the method, every task scores 0 with
`verifier_failed: No module named 'tabulate'`. The reports are still written,
and `scripts/rescore_orca.py <run dir>` grades them afterwards for the cost of
the judge alone.

## 2. Data and the telemetry stacks

ORCA-Bench needs:

- `data/orca-bench/`: the split, answers, verifier and rubrics.
- The snapshot (`.src`).
- A *restored-data store*: each snapshot's OpenSearch data, restored once.
- Apptainer images for the per-task stacks: OpenSearch, Prometheus, Jaeger,
  Grafana.

The README's *ORCA-Bench in the paper's setting* builds all of it from scratch.
On the Stanford NLP cluster most of it can be borrowed read-only:

```bash
D=data/orca-bench; P=/nlp/scr/pshethia/grill/data/orca-bench
mkdir -p $D/faketime $D/restored
for f in published.jsonl answers.published.json hub-verifier upstream .src; do ln -sfn $P/$f $D/$f; done
ln -sfn /nlp/scr/pshethia/grill/lib/libfaketime.so.1 $D/faketime/libfaketime.so.1
```

**Images.** Use `/nlp/scr/harshitj/orca-images`: pshethia's `.sif` files, plus a
Grafana seed database and an OpenSearch config tree rebuilt so that they are
readable. Or build your own:
`scripts/orca_stage_apptainer.sh <your images dir>`, with the `.sif` files copied
or linked in first so nothing is pulled.

**Restored data.** It must be your own, because Sheldon refuses a store whose
OpenSearch still has a snapshot repository registered. Fill it once, on any
node, before the runs. It takes about 7 minutes for these five snapshots:

```bash
export PATH=/nlp/scr/pshethia/grill/bin:$PATH        # codex 0.128 and bwrap
python scripts/orca_stack_check.py -c configs/orca5_sweep/orca5_cfg1.yaml --restore
python scripts/orca_stack_check.py -c configs/orca5_sweep/orca5_cfg1.yaml --task d1-i2-adfailure-on-03-easy_ttd480m_period_same-period
# the second brings one stack up (~1 min) and must end with
# "opensearch snapshot repositories (must be none): {}" and "down"
```

Each stack copies about 4.5 GB of restored data into `stack_workroot` (local
`/tmp`), and needs a few GB of RAM. The OpenSearch heap is capped at 400 MB.

## 3. The configs

They are in the repo under `configs/orca5_sweep/`, with the Slurm script beside
them. They are reproduced here so this page stands alone.

**`configs/orca5_sweep/orca5_base.yaml`**: the base. It is 096 on the five
tasks with apptainer stacks. Change the two marked paths if you built your own
images, or use another codex.

```yaml
extends: ../experiments/096_orca_published_sheldon.yaml

tag: orca5-two-hyps
concurrency: 2

tasks: >-
  d6-big-productcatalogfailure-on-05-easy_ttd1440m_day_same-day,
  d1-i2-adfailure-on-03-easy_ttd480m_period_same-period,
  d2-d1dep-paymentfailure-50-univ00-universal_ttd480m_period_same-period,
  d3-d2dep-paymentunreachable-on-univ00-universal_ttd15m_at_off+10m,
  d6-big-productcatalogfailure-on-01-hard_ttd15m_at_off+10m

params:
  network_jail: true
  web_tools: false
  finalize: ranked
  n_initial: 2
  select_k: 2
  candidate_analysis_max_evals: 3
  benchmark_opts:
    stack_backend: apptainer
    apptainer_images: /nlp/scr/harshitj/orca-images        # <- your images dir
    stack_workroot: /tmp/harshitj/sheldon-orca-stacks       # <- node-local, yours
    max_stacks: 2
    port_base: 30000
  candidate_analysis_engine_params:
    binary: /nlp/scr/pshethia/grill/bin/codex               # <- codex 0.128, as the earlier ORCA runs
```

**`configs/orca5_sweep/orca5_cfg{1,2,3,4}.yaml`**: one per sweep config. This is config 1;
the others differ only in the numbers from the table and in their tag, port
range and stack folder.

```yaml
extends: ./orca5_base.yaml

tag: orca5-cfg1-h1-e1-r4          # cfg2: orca5-cfg2-h2-e1-r4, cfg3: orca5-cfg3-h4-e1-r2, cfg4: orca5-cfg4-h2-e2-r2
concurrency: 5                    # all five tasks at once
max_rounds: 4                     # cfg3, cfg4: 2

params:
  network_jail: true
  web_tools: false
  finalize: ranked
  n_initial: 1                    # cfg2: 2, cfg3: 4, cfg4: 2
  select_k: 1                     # cfg2: 2, cfg3: 4, cfg4: 2
  candidate_analysis_max_evals: 1 # cfg4: 2
  rounds: 4                       # cfg3, cfg4: 2
  benchmark_opts:
    max_stacks: 5
    port_base: 30100              # cfg2: 30200, cfg3: 30300, cfg4: 30400 (ten ports per stack)
    stack_workroot: /tmp/harshitj/sheldon-orca-stacks-cfg1
```

Before launching, check that a config resolves:

```bash
python -m sheldon.cli run -c configs/orca5_sweep/orca5_cfg1.yaml --dry-run
```

## 4. One config per node

**`configs/orca5_sweep/orca5_sweep.sbatch`**:

```bash
#!/bin/bash
#SBATCH -p john
#SBATCH --account=nlp
#SBATCH -c 8
#SBATCH --mem=24G
#SBATCH -t 0-06:00:00
#SBATCH -o runs/logs/%x-%j.out
# One ORCA sweep config on its own john node:  sbatch --export=ALL,CFG=N -J orca5-cfgN configs/orca5_sweep/orca5_sweep.sbatch
cd "$SLURM_SUBMIT_DIR"
export PATH=/nlp/scr/pshethia/grill/bin:$HOME/.local/bin:$PATH   # codex 0.128; bwrap for the sandbox
echo "config $CFG on $(hostname) since $(date)"
.venv/bin/python -m sheldon.cli run -c configs/orca5_sweep/orca5_cfg$CFG.yaml
echo "done $(date)"
```

Run it from the repo root, after `mkdir -p runs/logs`:

```bash
for i in 1 2 3 4; do sbatch --export=ALL,CFG=$i -J orca5-cfg$i configs/orca5_sweep/orca5_sweep.sbatch; done
```

What a job takes:

- **Resources.** 8 cores and 24 GB is enough for five stacks plus the codex
  processes.
- **Ports.** Each config has its own port range and stack folder, so two jobs on
  one node do not collide.
- **Time.** Tasks have taken 13 to 15 minutes each, well under their one-hour
  cap, so a config with all five tasks at once is about 15 to 25 minutes.
- **Cost.** At most $25 a config, since the budget caps at $5 a task. The
  2-hypothesis run spent $3.56 a task.

## 5. Results

Each run writes `runs/orca-bench__sheldon__published__<tag>__<hash>/`, holding:

- `scores.jsonl`: per task, `score` (= reward) and `metrics.rca_accuracy` and
  `metrics.hallucinate_any`.
- `predictions.jsonl`: per task, `usage.cost_usd` (the price table, what the
  budget ran on), `usage.final_usd` (the proxy's own charge where it reported
  one), and `rounds`.
- `summary.json`: the means, with `cost_usd` and `final_usd`.
- `reports/`: the RCA reports themselves.
- `traces/`: every call, plus codex's own logs.

The metrics:

- **reward**: the judge's 0 to 3 per rubric, averaged, divided by 3.
- **rca_accuracy**: the report names every listed root-cause flag.
- **hallucinate_any**: the report names none of the listed flags. It is not a
  fabrication measure; fabrication is penalised inside reward.

A table across the four:

```bash
python - <<'EOF'
import json, glob
for d in sorted(glob.glob("runs/orca-bench__sheldon__published__orca5-cfg*")):
    sc = [json.loads(l) for l in open(f"{d}/scores.jsonl")]
    pr = {json.loads(l)["task_id"]: json.loads(l) for l in open(f"{d}/predictions.jsonl")}
    n = len(sc)
    m = lambda k: sum((r["metrics"].get(k) or 0) for r in sc) / n
    cost = sum((p.get("usage") or {}).get("cost_usd", 0) for p in pr.values()) / n
    final = sum((p.get("usage") or {}).get("final_usd", (p.get("usage") or {}).get("cost_usd", 0)) for p in pr.values()) / n
    failed = sum(1 for r in sc if (r.get("detail") or {}).get("verifier_failed"))
    print(f"{d.split('__')[3]:24s} n={n} reward={sum(r['score'] for r in sc)/n:.3f} "
          f"rca_accuracy={m('rca_accuracy'):.2f} hallucinate_any={m('hallucinate_any'):.2f} "
          f"$/task budget={cost:.2f} final={final:.2f} verifier_failed={failed}")
EOF
```

Before trusting a mean, check that `verifier_failed` is 0. If it is not, see
`tabulate` above.

## Things to know

- **What `final_usd` covers.** It is the proxy's own charge for the harness's
  calls. Codex bills outside our client, so its share is the price-table
  estimate: cached input at 0.1x, uncached at the 1.25x cache-write rate.
- **Five tasks, one run each.** The ± on a mean reward is about 0.07. Two runs of
  the same config (`hdo1`, `hdo2`) differed by 0.18 on these five tasks. Read
  differences between configs with that in mind.
- **Where flags first appear.** In the 2-hypothesis run, the easy tasks had their
  root-cause flag among the hypotheses by round 1, the multi-fault ones by
  round 2, and the hard productcatalog task only in round 3. Configs with 2
  rounds may therefore miss it.

## 6. Later configs: batching, the cache fix, the codex round

On branch `candidate-analysis-batch`. Each extends the one above it; every
run from here has the scenario clock working (commit `5cf6155`), which the
runs above did not. `dry-run` reproduces each run id below.

| config (`configs/orca5_sweep/`) | adds | run id |
|---|---|---|
| `orca5_batch.yaml` | `candidate_analysis_batch`: one codex call per iteration for the round's 2 hypotheses (3 iterations) | `orca5-batch-two-hyps__554548ac42` |
| `orca5_batch_cfg2.yaml` | 1 iteration (config 2), `spend_urge: false` | `orca5-batch-cfg2-h2-e1-r4__407acdcffd` |
| `orca5_batch_cfg2_alltools.yaml` | `session_all_tools` (cache fix at stage switches) | `orca5-batch-cfg2-alltools__03ed31d859` |
| `orca5_codexround.yaml` | `round_in_codex` (base for the two below; not run itself) | -- |
| `orca5hard_codexround.yaml` | the codex round on 5 hard tasks | `orca5hard-codexround__53ba87a24d` |
| `orca30_batch_cfg2_alltools.yaml` | batched config 2 + all tools on the 30 tasks of 095 | `orca30-batch-cfg2-alltools__e544156166` |
| `orca30_codexround.yaml` | the codex round on the 30 tasks | `orca30-codexround__cc165f8747` |
| `orca30_codexround_schema_message.yaml` | `session_schema: message` on the codex round (cache fix at the resume; not run yet) | -- |

The two 30-task runs need all 24 snapshots restored first:
`scripts/orca_stack_check.py -c configs/orca5_sweep/orca30_batch_cfg2_alltools.yaml --restore`.

Results on the 30 tasks (terra, $/task as the proxy charged it):

| run | rca | hallucinate_any | reward | flags named | rca easy / medium / hard | $/task |
|---|---|---|---|---|---|---|
| batched config 2 + all tools | 0.57 | 0.00 | 0.762 | 82% | 0.88 / 0.40 / 0.50 | 1.89 |
| codex round | 0.63 | 0.03 | 0.779 | 84% | 0.75 / 0.70 / 0.50 | 2.42 |

The two differ on 6 tasks (4 to the codex round, 2 to batched), which is
within noise. Neither stopped early: both ran 4 rounds on every task with
about 80 codex commands each. Where batched missed a flag, the flag was in
codex's own query output and never became an observation or a hypothesis.

### The codex round's resume misses the cache

In `orca30-codexround` the first request of every comparative-analysis call
sent the round's whole session uncached: 49k input tokens, 0 cached, on all
120 calls, against 50k of 60k cached on the exploit call after it. That is
about $0.39 of the run's $2.42 a task.

The cause is the answer schema. The opening call of the round's session passes
`--output-schema`; `codex exec resume` in 0.128 cannot, so the resumed calls
say the shape in the message. The schema goes out ahead of the rest of the
request, and nothing else in the request differs (instructions, tools, cache
key and every carried-over item are identical), so the resume shares no cached
prefix with the session it continues.

`session_schema: message` (a codex engine param, default `flag`) states the
shape in the message on the opening call too. On a three-call session against
the endpoint, twice each way:

| opening call's schema | comparative call, first request | cost of that call |
|---|---|---|
| `flag` (as run) | 0 of 17.2k tokens cached | $0.043 |
| `message` | 17.2k of 17.3k cached | $0.004 |

The opening call costs the same either way and all 12 answers parsed. The
opening call's shape is then no longer enforced by the API; the 240 resumed
calls of `orca30-codexround`, which already work this way, returned no
unparseable answer. Expected on the 30 tasks: about $0.35 a task less, with
nothing else changed. `orca30_codexround_schema_message.yaml` is that run.
