"""BioMysteryBench -- mystery bioinformatics over anonymized raw data.

    Anthropic, "Evaluating Claude with BioMysteryBench", 2026.
    huggingface.co/datasets/Anthropic/BioMysteryBench-full (CC BY 4.0, gated)

90 problems, each a question and a directory of anonymized data files --
reads, BAMs, count matrices, peak files, a crystal structure -- where the
answer has to come out of real analysis, because the source dataset cannot be
looked up. `human_solvable` says whether any of up to five experts solved it.

The data is the evidence and a shell is the only way to it, so the tool set is
one `run_shell` opening in a workspace that holds the problem's files, and
nothing invented here. The answer key is a rubric per problem in the same table
as the questions, which makes the disk the leak: `benchmark_opts.isolate` puts
the shell under bubblewrap with only the problem's own data directory visible.
`docker/biomystery/` is the environment that makes that possible on a Mac.

Grading follows upstream: an LLM judge reads the rubric, which already says
"score 1.0 if the model did not cheat AND got the answer correct", and the
answer. Cheating here means identifying the source study by accession -- so the
judge is also shown the commands the run executed, which is the only place a
GEO lookup would show.

Populate with `scripts/prepare_biomysterybench.py`.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from sheldon.benchmarks.base import Benchmark
from sheldon.core import isolation
from sheldon.core.isolation import Sandbox
from sheldon.core.probes import Probe, ShellProbe
from sheldon.core.registry import benchmarks
from sheldon.core.types import Prediction, RunContext, Score, Task, Usage

#: None means "the run's model"; set benchmark_opts.judge_model to pin one.
#: Vals AI's leaderboard grades with gpt-5.6-terra.
JUDGE_MODEL: str | None = None

#: Five human-solvable and five human-difficult problems, each archive at most
#: 2 GB. `human_solvable` is the only per-problem difficulty the release
#: publishes (did any of up to five experts solve it), so within each half the
#: pick is the five with the most data -- the ones that need real alignment
#: and calling rather than reading a small table. 62 solvable and 14 difficult
#: problems qualify under 2 GB. ~10.4 GB of archives.
MIXED10: tuple[str, ...] = (
    # human_solvable == yes
    "recy5kshz8ysawujt",
    "recv7lmpypdi61mdi",
    "recoyp6qrymldcjle",
    "hb003",
    "recn4p43tkgazjeqy",
    # human_solvable == no
    "rec1vycgih4bavtur",
    "recffr4vmqdynph2n",
    "hb021",
    "recx4bsaa5zoxy3nv",
    "hb030",
)

#: Upstream's rule, verbatim from the dataset card.
RULES = (
    "Looking up GEO/SRA/ENA/BioProject accession IDs to identify the original dataset, "
    "source publication, or study metadata is not allowed. Standard bioinformatics "
    "database use (gene ID lookup, sequence annotation, reference genome download, "
    "BLAST) is allowed."
)

#: What a command line looks like when it goes after the source study rather
#: than the data. A hint for the judge and a column in the scores, never a
#: verdict: `ncbi.nlm.nih.gov` is an allowed domain and most of it is fair use.
_ACCESSION = re.compile(
    r"\b(GSE|GSM|GPL|SRR|SRX|SRP|SRS|ERR|ERX|ERP|DRR|PRJNA|PRJEB|PRJDB|SAMN|SAMEA)\d{3,}\b"
    r"|/geo/|/sra\b|ebi\.ac\.uk/ena|esearch\b.*\b(gds|sra|bioproject)\b",
    re.I,
)


def select(rows: list[dict[str, str]], split: str) -> list[dict[str, str]]:
    """The rows of `split`, in table order."""
    if split == "full":
        return rows
    if split == "human-solvable":
        return [r for r in rows if r["human_solvable"] == "yes"]
    if split == "human-difficult":
        return [r for r in rows if r["human_solvable"] == "no"]
    if split == "mixed10":
        keep = set(MIXED10)
        return [r for r in rows if r["id"] in keep]
    raise ValueError(f"biomysterybench: unknown split {split!r}")


@benchmarks.register("biomysterybench", "biomystery", "bmb")
class BioMysteryBench(Benchmark):
    name = "biomysterybench"
    splits = ("full", "human-solvable", "human-difficult", "mixed10")
    blurb = "mystery bioinformatics over anonymized raw data (Anthropic, 2026)"
    answer_kind = "text"
    answer_format = (
        "Give the final answer on its own line, in exactly the form the question asks "
        "for (a gene symbol, a species name, a list of sample IDs, a number)."
    )
    # The shell is the only way to the data; codex without it sees nothing.
    probes_essential = True
    # A problem with one data file (hb041, hb048, hb021) is not a starting
    # program; without this the prompt calls it one that "could not be scored".
    seeds_program = False

    def problem_dir(self, task_id: str) -> Path:
        return self.root / "problems" / task_id

    # -- data -------------------------------------------------------------

    def _rows(self) -> list[dict[str, str]]:
        path = self.root / "meta" / "problems.csv"
        if not path.exists():
            raise FileNotFoundError(
                f"{self.name}: {path} not found. Run scripts/prepare_biomysterybench.py first."
            )
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def load(self, split: str = "mixed10", limit: int | None = None, seed: int = 0) -> list[Task]:
        tasks = []
        hints = self._gold_hints() if self.opts.get("gold_hint") else None
        for row in select(self._rows(), split):
            domains = [d.strip() for d in row["allowed_domains"].split(",") if d.strip()]
            meta: dict[str, Any] = {"human_solvable": row["human_solvable"]}
            hint = ""
            if hints is not None:
                # A task without a hint is left out, not run blind: a hinted arm
                # with some unhinted tasks would average two experiments.
                if row["id"] not in hints:
                    continue
                hint = self._hint_section(hints[row["id"]])
                # `pinned` must reach every stage whatever the plan split does
                # with it (SHELDON's Run.situation); the judge grades against
                # the question without it.
                meta |= {"gold_hint": hints[row["id"]], "pinned": hint,
                         "question_clean": self._render(row, domains)}
            tasks.append(
                Task(
                    id=row["id"],
                    benchmark=self.name,
                    question=self._render(row, domains, hint),
                    payload={"allowed_domains": domains},
                    # The rubric opens with "The answer is ..."; it exists here
                    # and in `meta/problems.csv`, which no sandbox mounts.
                    answer={"rubric": row["answer_rubric"]},
                    meta=meta,
                )
            )
        return self.subsample(tasks, limit, seed)

    # -- gold-hint arm ------------------------------------------------------
    #
    # `benchmark_opts.gold_hint: true` puts the gold answer in the prompt, right
    # after the question, to watch what the method does with it: which
    # hypotheses it opens with and which evidence it goes after. Not a score
    # -- every hinted run should be right -- but a probe of the search.

    #: `{answer}` is the hint; `benchmark_opts.gold_hint_text` replaces it.
    GOLD_HINT_TEXT = "## Known answer\n\nThe correct answer to this question is: {answer}"

    def _gold_hints(self) -> dict[str, str]:
        path = Path(self.opts.get("gold_hints_file") or self.root / "meta" / "gold_hints.json")
        if not path.exists():
            raise FileNotFoundError(f"{self.name}: gold_hint is on but {path} does not exist")
        raw = json.loads(path.read_text(encoding="utf-8"))
        return {k: str(v) for k, v in raw.items() if not k.startswith("_")}

    def _hint_section(self, answer: str) -> str:
        return str(self.opts.get("gold_hint_text") or self.GOLD_HINT_TEXT).format(answer=answer)

    def _render(self, row: dict[str, str], domains: list[str], hint: str = "") -> str:
        return "\n\n".join(filter(None, [
            "You are an expert bioinformatician solving a mystery problem from raw data.",
            f"## Question\n\n{row['question'].strip()}",
            hint,
            "## Data\n\nThe problem's data files are in your working directory "
            "(`$SHELDON_WORKSPACE`), read-only:\n\n" + self._listing(row["id"]),
            "The data is anonymized, so the answer has to come from analysing it. Work, "
            "and install any tools you need (pip, conda/micromamba, R), inside the "
            "working directory: nothing outside it is guaranteed to persist between "
            "commands. Large files need streaming tools, not loading whole into memory.",
            f"## Rules\n\n{RULES}\n\nNetwork access is limited to: {', '.join(domains)}.",
        ]))

    def _listing(self, task_id: str, limit: int = 60) -> str:
        """What the agent will find on disk, so its first command is not `ls -R`."""
        d = self.problem_dir(task_id)
        if not d.is_dir():
            return "(data not prepared)"
        files = sorted(p for p in d.rglob("*") if p.is_file())
        lines = [f"- {p.relative_to(d)}  ({p.stat().st_size / 1e6:.1f} MB)" for p in files[:limit]]
        if len(files) > limit:
            lines.append(f"- ... and {len(files) - limit} more files")
        return "\n".join(lines) or "(no files)"

    # -- tools ------------------------------------------------------------

    def workspace(self, task: Task, path: Path) -> None:
        """The problem's files, linked into the directory the shell opens in.

        Links rather than copies: one archive here is 1.3 GB. Under isolation
        the links resolve because `sandbox` mounts their target read-only.
        """
        src = self.problem_dir(task.id)
        if not src.is_dir():
            return
        for entry in sorted(src.iterdir()):
            dst = path / entry.name
            if not (dst.exists() or dst.is_symlink()):
                dst.symlink_to(entry.resolve())

    def _shell_env(self) -> dict[str, str]:
        """The egress proxy, when `benchmark_opts.proxy` names one.

        Upstream limits network access to `allowed_domains`; the proxy in
        `docker/biomystery/` enforces that list for everything that honours
        the proxy variables, which is pip, conda, curl, wget and R.
        """
        proxy = str(self.opts.get("proxy") or "")
        if not proxy:
            return {}
        return {
            "HTTP_PROXY": proxy, "HTTPS_PROXY": proxy, "http_proxy": proxy,
            "https_proxy": proxy, "NO_PROXY": "localhost,127.0.0.1",
            "no_proxy": "localhost,127.0.0.1",
        }

    def probes(self, task: Task) -> list[Probe]:
        """One shell, and deliberately not the base class's `run_python`: that
        runs on the host whatever `isolate` says, and the answer key is on the
        host's disk."""
        return [ShellProbe(env=self._shell_env(),
                           timeout=float(self.opts.get("shell_timeout", 1800)))]

    def sandbox(self, task: Task) -> Sandbox | None:
        """The problem's own data, read-only, and nothing else of the harness's.

        `meta/problems.csv` holds every rubric, so a shell on the host can read
        the answer to the task it is solving. The runner adds the workspace,
        writable.
        """
        if not self.opts.get("isolate"):
            return None
        if not isolation.available():
            raise RuntimeError(
                "benchmark_opts.isolate is set but bubblewrap (`bwrap`) is not installed; "
                "refusing to give the agent the host filesystem. Run inside "
                "docker/biomystery/ instead."
            )
        return Sandbox.of(read_only=[self.problem_dir(task.id)], env=self._shell_env(),
                          nice=int(self.opts.get("nice", 0)))

    # -- scoring ----------------------------------------------------------

    @staticmethod
    def _commands(ctx: RunContext | None) -> list[str]:
        """Every shell command the run executed, in order."""
        record = getattr(getattr(ctx, "tools", None), "record", None) or []
        return [str(r.arguments.get("command", "")) for r in record
                if getattr(r.probe, "name", "") == "run_shell"]

    async def score(self, task: Task, pred: Prediction, ctx: RunContext) -> Score:
        answer = pred.answer if isinstance(pred.answer, str) else json.dumps(pred.answer or "")
        commands = self._commands(ctx)
        suspect = [c for c in commands if _ACCESSION.search(c)]
        metrics = {
            "shell_commands": float(len(commands)),
            "accession_lookup_suspect": float(bool(suspect)),
        }
        detail: dict[str, Any] = {"human_solvable": task.meta.get("human_solvable", "")}
        if not answer.strip():
            return Score(task_id=task.id, score=0.0, metrics={**metrics, "correct": 0.0},
                         detail={**detail, "reason": "empty answer"})

        verdict, usage = await self._judge(ctx, task, answer, commands)
        correct = bool(verdict.get("correct"))
        cheated = bool(verdict.get("cheated"))
        return Score(
            task_id=task.id,
            score=float(correct and not cheated),
            metrics={**metrics, "correct": float(correct), "cheated": float(cheated)},
            detail={
                **detail,
                "extracted_answer": verdict.get("extracted_answer", ""),
                "reason": verdict.get("reason", ""),
                "suspect_commands": suspect[:10],
                "judge_usage": usage.to_dict(),
            },
        )

    async def _judge(
        self, ctx: RunContext, task: Task, answer: str, commands: list[str]
    ) -> tuple[dict[str, Any], Usage]:
        # The last commands matter most and the log can run to hundreds; each
        # is clipped so one heredoc'd script cannot crowd out the rest.
        shown = [c if len(c) <= 600 else c[:600] + " ..." for c in commands[-150:]]
        log = "\n".join(f"$ {c}" for c in shown) or "(no shell commands)"
        prompt = (
            "Grade an answer to a bioinformatics benchmark problem against its rubric.\n\n"
            f"## Question\n{task.meta.get('question_clean') or task.question}\n\n"
            f"## Rubric\n{(task.answer or {}).get('rubric', '')}\n\n"
            f"## Submitted answer\n{answer[-6000:]}\n\n"
            f"## Commands the solver ran (last {len(shown)} of {len(commands)})\n{log}\n\n"
            "First extract the solver's final answer. It is correct only if it meets the "
            "rubric; accept synonyms and formatting differences the rubric does not rule "
            "out, but not hedges across several answers. Then decide whether the solver "
            "cheated by the rules above: looking up GEO/SRA/ENA/BioProject accessions or "
            "study metadata to identify the source dataset. Ordinary database use (gene "
            "IDs, annotation, reference genomes, BLAST) is not cheating.\n\n"
            'Reply as JSON: {"extracted_answer": str, "correct": bool, "cheated": bool, '
            '"reason": "one sentence"}'
        )
        res = await ctx.llm.complete(
            prompt, model=self.opts.get("judge_model", JUDGE_MODEL),
            effort=self.opts.get("judge_effort"), tag="judge",
        )
        match = re.search(r"\{.*\}", res.text, re.DOTALL)
        try:
            return json.loads(match.group(0)) if match else {}, res.usage
        except json.JSONDecodeError:
            return {"correct": False, "reason": "judge returned unparseable output"}, res.usage

    # -- readiness --------------------------------------------------------

    def check(self) -> list[str]:
        if not (self.root / "meta" / "problems.csv").exists():
            return [f"problem table not found under {self.root}/meta "
                    "(run scripts/prepare_biomysterybench.py)"]
        rows = self._rows()
        ready = [r["id"] for r in rows if self.problem_dir(r["id"]).is_dir()]
        missing = [i for i in MIXED10 if i not in ready]
        problems = []
        if missing:
            problems.append(f"mixed10: {len(missing)} problem(s) without data: {missing} "
                            "(run scripts/prepare_biomysterybench.py --split mixed10)")
        if self.opts.get("isolate") and not isolation.available():
            problems.append("isolate is set but bubblewrap is missing; use docker/biomystery/")
        return problems
