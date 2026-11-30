#!/usr/bin/env python
"""Download BioMysteryBench into sheldon's data root.

    Anthropic/BioMysteryBench-full on the Hugging Face Hub. Gated: accept the
    terms on the dataset page, then `hf auth login` (or set HF_TOKEN).

The full set is 155 GB, and seven problems hold ~115 GB of it, so this fetches
the problem table always and the data archives only for the problems asked for:

    ./scripts/prepare_biomysterybench.py --split mixed10     # 5 solvable + 5 difficult, `MIXED10`
    ./scripts/prepare_biomysterybench.py --ids hb021,hb030
    ./scripts/prepare_biomysterybench.py --split full       # everything, 155 GB
    ./scripts/prepare_biomysterybench.py --list             # sizes, nothing fetched

Layout under `data/biomysterybench/`:

    meta/problems.csv      the table, answer rubrics included -- never mounted
                           into an isolated agent's sandbox
    problems/<id>/         one problem's extracted data files, which is all the
                           sandbox shows the agent
    allowed_domains.txt    the union of every problem's `allowed_domains`, for
                           the egress proxy in docker/biomystery/

Archives are untrusted: a member that would land outside its problem directory,
or is a symlink, is refused rather than extracted. Each archive is deleted
once extracted unless `--keep-zips`.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import stat
import sys
import zipfile
from pathlib import Path

REPO = "Anthropic/BioMysteryBench-full"
META_FILES = ("problems.csv", "problems.parquet", "README.md", "CHANGELOG.md", "LICENSE")


def _rows(meta: Path) -> list[dict[str, str]]:
    with open(meta / "problems.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _sizes() -> dict[str, int]:
    """Archive size per problem id, from the Hub listing."""
    from huggingface_hub import HfApi

    files = HfApi().list_repo_tree(REPO, repo_type="dataset", path_in_repo="data")
    return {Path(f.path).stem: int(getattr(f, "size", 0) or 0) for f in files
            if f.path.endswith(".zip")}


def _extract(archive: Path, dest: Path) -> int:
    """Unpack `archive` into `dest`, refusing anything that escapes it."""
    root = dest.resolve()
    tmp = dest.with_name(dest.name + ".partial")
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    n = 0
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise SystemExit(f"{archive.name}: refusing symlink member {info.filename!r}")
            target = (tmp / info.filename).resolve()
            if not target.is_relative_to(tmp.resolve()):
                raise SystemExit(f"{archive.name}: refusing member outside the archive root "
                                 f"{info.filename!r}")
            z.extract(info, tmp)
            n += 1
    # Read-only for the same reason skydiscover's seed is: an agent told to
    # work in place must not be able to rewrite the evidence for later stages.
    for p in tmp.rglob("*"):
        if p.is_file():
            p.chmod(0o444)
    if dest.exists():
        shutil.rmtree(dest)
    tmp.rename(root)
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    pick = ap.add_mutually_exclusive_group()
    pick.add_argument("--split", default="", help="a split of the benchmark: full, "
                      "human-solvable, human-difficult, mixed10")
    pick.add_argument("--ids", default="", help="comma-separated problem ids")
    ap.add_argument("--dest", default="", help="default: sheldon's data root / biomysterybench")
    ap.add_argument("--max-gb", type=float, default=None,
                    help="skip any problem whose archive is larger than this")
    ap.add_argument("--keep-zips", action="store_true")
    ap.add_argument("--list", action="store_true", help="print ids and sizes and stop")
    a = ap.parse_args()

    from huggingface_hub import hf_hub_download

    from sheldon.benchmarks.biomystery import select
    from sheldon.core.io import data_root

    dest = Path(a.dest) if a.dest else data_root() / "biomysterybench"
    meta = dest / "meta"
    meta.mkdir(parents=True, exist_ok=True)
    for name in META_FILES:
        hf_hub_download(REPO, name, repo_type="dataset", local_dir=meta)
    rows = _rows(meta)
    sizes = _sizes()

    domains = sorted({d.strip() for r in rows for d in r["allowed_domains"].split(",")
                      if d.strip()})
    (dest / "allowed_domains.txt").write_text("\n".join(domains) + "\n", encoding="utf-8")

    if a.ids:
        wanted = [i.strip() for i in a.ids.split(",") if i.strip()]
        unknown = sorted(set(wanted) - {r["id"] for r in rows})
        if unknown:
            raise SystemExit(f"unknown problem ids: {unknown}")
    else:
        wanted = [r["id"] for r in select(rows, a.split or "mixed10")]
    if a.max_gb is not None:
        wanted = [i for i in wanted if sizes.get(i, 0) <= a.max_gb * 1e9]

    total = sum(sizes.get(i, 0) for i in wanted)
    solvable = {r["id"]: r["human_solvable"] for r in rows}
    for i in wanted:
        print(f"  {i:<20} {sizes.get(i, 0) / 1e6:>10.1f} MB  human_solvable={solvable[i]}")
    print(f"  {len(wanted)} problems, {total / 1e9:.2f} GB of archives")
    if a.list:
        return

    zips = dest / "zips"
    for i in wanted:
        out = dest / "problems" / i
        if out.is_dir() and any(out.iterdir()):
            print(f"  {i:<20} already extracted")
            continue
        archive = Path(hf_hub_download(REPO, f"data/{i}.zip", repo_type="dataset",
                                       local_dir=zips))
        n = _extract(archive, out)
        print(f"  {i:<20} {n} files -> {out}")
        if not a.keep_zips:
            archive.unlink()
    print(f"\n  ready: {dest}")


if __name__ == "__main__":
    sys.exit(main())
