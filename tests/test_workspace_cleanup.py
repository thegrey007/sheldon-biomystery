from pathlib import Path

from sheldon.core.io import delete_rebuildable_files

REBUILDABLE = [
    "work/r1.fq",
    "work/reads.fastq.gz",
    "h13/SON.sort.bam",
    "h13/SON.sort.bam.bai",
    "h5/SON.full.mpileup",
    "run/MOTHER.pileup.txt",
    "h13/SON.part.4201.txt",
    "ref/hg38.fa",
    "ref/grch38.nsq",
    "ref/idx/index.tdct",
    "w/ch/P3_R1_00",
    ".home/.conda/pkgs/cache/88ec62ec.json",
    ".home/ibs/gt/sample1.vcf.gz.txt",
    "db/16S.tar.gz",
    "analysis/pileup.txt",
    "h3/sample9.gt.gz",
    "work/ref/viral.prot.faa",
    "work/viral.1.protein.faa.gz",
    ".home/ibs/nm/sample9.vcf.gz.tsv",
    ".home/hb031env/conda-meta/python.json",
    ".home/hb031env/lib/python3.15/shutil.py",
]

KEPT = [
    "work/scripts/hits.tsv",
    "analysis.py",
    "notes.md",
    "results/de_table.csv",
    ".home/ibs/G.npy",
    "summary.json",
    "split_results.csv",
    ".home/scripts/run_blast.py",
    "work/blast_hits.tsv",
]


def test_delete_rebuildable_files_keeps_results(tmp_path: Path) -> None:
    for name in REBUILDABLE + KEPT:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x" * 10)

    files_deleted, bytes_deleted = delete_rebuildable_files(tmp_path)

    assert files_deleted == len(REBUILDABLE)
    assert bytes_deleted == 10 * len(REBUILDABLE)
    for name in REBUILDABLE:
        assert not (tmp_path / name).exists(), name
    for name in KEPT:
        assert (tmp_path / name).exists(), name


def test_delete_rebuildable_files_accepts_missing_workspace(tmp_path: Path) -> None:
    assert delete_rebuildable_files(tmp_path / "absent") == (0, 0)
