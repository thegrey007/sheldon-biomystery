# New finalize prompt (61), rendered from 60d's recx4 state

## System

```
You give the final answer to a task, at the end of an investigation that worked through a list of candidate answers.

## What you are given
- The task: the question, the data and the rules.
- The candidates, most likely first after all the analysis from the tests listed below, each with its chance of being the answer.
- The tests, in the order they were run: what each asked, what it found, how it was checked, what the judge said, and how it changed the chances. Each test's answer moved the chances by how much each candidate expected that answer, weighted by how reliably the test reproduced: an independent check re-ran it and recorded what held and what it does not establish, and a judge corrected any rule that read the answer wrongly.
- The raw outputs of the commands, by retrieval id.

## How to answer
- Use the candidates' chances together with the tests. The chances summarise the evidence; the tests show what each candidate's chance rests on.
- A robust test counts as evidence. A fragile, artifact or unconfirmed test does not; neither does a test the judge turned off.
- Pick the candidate the evidence supports best. When candidates are close, decide between them on the tests that tell them apart. If none does, say so.
- Give your reason in `reason`: name the robust tests (by id) that support your answer and say what each showed, then any further reasoning, including why you chose this candidate over the next most likely ones. The reason can be several lines.
- Give your confidence, from 0 to 1, in `confidence`.
- Call submit_final once.

## Format

Give the final answer on its own line, in exactly the form the question asks for (a gene symbol, a species name, a list of sample IDs, a number).
```

## User

```
**Task**

You are an expert bioinformatician solving a mystery problem from raw data.

## Question

Identify the gene that was knocked down in the K562 cell line based on the provided transcript level quantification. The candidate list is: MBNL1, ADD3, VEGFA, RBFOX1, RBFOX2, PTBP1, QKI, SRSF1, SRSF2, HNRNPA1, NOVA1, SF3B1, HSP90AB1, EGR1, HBB, ALB, ACTB, RBM39, GADD45A.

## Data

The problem's data files are in your working directory (`$SHELDON_WORKSPACE`), read-only:

- ctrl1.tsv  (28.9 MB)
- ctrl2.tsv  (28.8 MB)
- kd1.tsv  (28.8 MB)
- kd2.tsv  (28.7 MB)

The data is anonymized, so the answer has to come from analysing it. Work, and install any tools you need (pip, conda/micromamba, R), inside the working directory: nothing outside it is guaranteed to persist between commands. Large files need streaming tools, not loading whole into memory.

## Rules

Looking up GEO/SRA/ENA/BioProject accession IDs to identify the original dataset, source publication, or study metadata is not allowed. Standard bioinformatics database use (gene ID lookup, sequence annotation, reference genome download, BLAST) is allowed.

Network access is limited to: conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk.

**Candidates, most likely first**

Blank `knocked-down gene`: The gene whose transcript levels show the knockdown in K562
1. [h14] MBNL1 — 9.6% — MBNL1 is the knocked-down gene: MBNL1 is not detected in the quantification. (kind: not detected)
2. [h18] ALB — 9.6% — ALB is the knocked-down gene: ALB is not detected in the quantification. (kind: not detected)
3. [h19] ACTB — 9.6% — ACTB is the knocked-down gene: ACTB is not detected in the quantification. (kind: not detected)
4. [h8] PTBP1 — 9.0% — PTBP1 is the knocked-down gene: PTBP1 total level is unchanged between control and knockdown. (kind: unchanged)
5. [h2] QKI — 6.2% — QKI is the knocked-down gene: gene-level QKI falls about 25% in knockdowns, with several isoforms reduced. (kind: gene-level decrease)
6. [h1] SRSF1 — 4.9% — SRSF1 is the knocked-down gene: its canonical transcript ENST00000258962 drops from about 15 TPM in controls to 0 in both knockdowns, and gene-level SRSF1 falls about 20%. (kind: isoform fully lost)
7. [h17] HBB — 4.8% — HBB is the knocked-down gene: HBB is barely expressed (below 1 TPM). (kind: not detected)
8. [h3] ADD3 — 4.4% — ADD3 is the knocked-down gene: gene-level ADD3 falls about 20% in knockdowns, with several isoforms reduced. (kind: gene-level decrease)
9. [h7] EGR1 — 4.3% — EGR1 is the knocked-down gene: EGR1 roughly doubles in knockdowns, the opposite of a knockdown signature. (kind: gene-level increase)
10. [h4] RBM39 — 4.1% — RBM39 is the knocked-down gene: RBM39 rises about 30% in knockdowns, the opposite of a knockdown signature. (kind: gene-level increase)
11. [h15] RBFOX1 — 4.0% — RBFOX1 is the knocked-down gene: RBFOX1 is essentially not expressed (below 0.2 TPM). (kind: not detected)
12. [h5] GADD45A — 3.7% — GADD45A is the knocked-down gene: GADD45A rises in knockdowns, the opposite of a knockdown signature. (kind: gene-level increase)
13. [h6] HSP90AB1 — 3.7% — HSP90AB1 is the knocked-down gene: HSP90AB1 rises about 20% in knockdowns, the opposite of a knockdown signature. (kind: gene-level increase)
14. [h9] HNRNPA1 — 3.7% — HNRNPA1 is the knocked-down gene: HNRNPA1 total level is unchanged between control and knockdown. (kind: unchanged)
15. [h10] SF3B1 — 3.7% — SF3B1 is the knocked-down gene: SF3B1 total level is unchanged between control and knockdown. (kind: unchanged)
16. [h11] SRSF2 — 3.7% — SRSF2 is the knocked-down gene: SRSF2 total level is unchanged between control and knockdown. (kind: unchanged)
17. [h12] VEGFA — 3.7% — VEGFA is the knocked-down gene: VEGFA total level is unchanged between control and knockdown. (kind: unchanged)
18. [h13] RBFOX2 — 3.7% — RBFOX2 is the knocked-down gene: RBFOX2 total level is unchanged between control and knockdown. (kind: unchanged)
19. [h16] NOVA1 — 3.7% — NOVA1 is the knocked-down gene: NOVA1 is essentially not expressed (below 0.05 TPM). (kind: not detected)
Removed: (none)

**Tests, in the order they were run**

### Round 1
[t1] Is the canonical SRSF1 transcript ENST00000258962 TPM in the knockdowns absent (below 0.5), reduced (0.5 to under 0.8 of the control mean), or maintained (0.8 or more of the control mean)?
  Method: Read the TPM of ENST00000258962 (SRSF1 canonical, column 5) in ctrl1, ctrl2, kd1, kd2 with awk; compare the mean of the two knockdowns against the mean of the two controls.
  Answer: Absent. ENST00000258962 (SRSF1-201, canonical) TPM: ctrl1 18.4786, ctrl2 10.7468 (control mean 14.61); kd1 1.696e-06, kd2 0.00130 (knockdown mean 0.00065). Knockdown mean is about 0.00004 of control mean, and both knockdown values are below 0.5 TPM.
  Rules as written (r1 fired): r1 (absent (below 0.5 TPM in the knockdowns)): weakens QKI, ADD3, RBM39, GADD45A, HSP90AB1, EGR1, PTBP1, HNRNPA1, SF3B1, SRSF2, VEGFA, RBFOX2, MBNL1, RBFOX1, NOVA1, HBB, ALB, ACTB; r2 (reduced (0.5 to under 0.8 of control)): weakens SRSF1; r3 (maintained (0.8 or more of control)): rules out SRSF1
  Check: fragile; reruns: 9 of 10 agree (reliability 0.85)
    What held: The canonical SRSF1-201 transcript (ENST00000258962.4) is absent in both knockdowns: TPM ctrl1 18.4786, ctrl2 10.7468 (control mean 14.61); kd1 1.6957e-06, kd2 0.00130187 (kd mean 0.000652, ratio 4.46e-05 of control). This loss is confined to this isoform: gene-level SRSF1 summed over 9 transcripts is 161.5 TPM in controls vs 135.4 in knockdowns (ratio 0.839), and the other isoforms (e.g. ENST00000582730 53.9/48.5 vs 57.5/45.9) are unchanged. Among ~19,700 transcripts with control TPM >= 5, 38 (both knockdown replicates <1% of control mean) to 41 (knockdown mean <1% of control mean) drop this far, so the drop is not specific to SRSF1.
    Does not establish: Why the canonical isoform switches off while the gene total and other isoforms persist (an isoform-specific biological effect or a quantification/annotation artifact) is not established. The test does not show SRSF1 is the knocked-down gene. The two-replicate bootstrap is degenerate (2 samples per group), so resampling adds little. No batch information beyond the depth pairs was available.
    Weak point: analysis choices (transcript-level vs gene-level) and base rate - At gene level SRSF1 is 0.839 of control, which falls in the 'maintained' bin (>=0.8), not 'absent'. The canonical-transcript 'absent' call therefore depends on reading the transcript, not the gene. Base rate: 38-41 transcripts out of ~19,700 with control TPM>=5 show the same >99% loss (e.g. DDX39B, NUP188, KHSRP, SYVN1, LARS, ILF3, CTNNB1); SRSF1 is the only candidate-list gene among them.
  Judge: rewrote the rules; this answer now: r1 (absent (below 0.5 TPM in the knockdowns)): removes and weakens nothing
    Judge's transcript: quote "so the drop is not specific to SRSF1"; because: About 38 to 41 non-candidate transcripts show the same >99% loss, so an absent canonical SRSF1 transcript does not favour SRSF1 over any other candidate and should not weaken the rest.; reasoning: none
    Rules it returned: r1 (absent (below 0.5 TPM in the knockdowns)): removes and weakens nothing; r2 (reduced (0.5 to under 0.8 of control)): weakens SRSF1; r3 (maintained (0.8 or more of control)): rules out SRSF1
  Chances: SRSF1 ×1.56 (others rescaled)

[t3] Is the gene-level PTBP1 ratio (mean knockdown TPM over mean control TPM) below 0.8, between 0.8 and 1.25, or above 1.25?
  Method: Sum TPM over transcripts for gene symbol PTBP1 in each file; divide the knockdown mean by the control mean.
  Answer: Between 0.8 and 1.25 (ratio ≈ 1.06). Summed PTBP1 TPM across 21 transcripts per file: ctrl1 302.00, ctrl2 340.82, kd1 349.62, kd2 332.21. Control mean 321.41, knockdown mean 340.92, ratio 1.061.
  Rules as written (r2 fired): r1 (below 0.8): rules out PTBP1; r2 (0.8 to 1.25): removes and weakens nothing; r3 (above 1.25): rules out PTBP1
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: PTBP1 gene-level TPM is essentially unchanged: summed over 21 transcripts, control mean 321.41 (ctrl1 302.00, ctrl2 340.82) vs knockdown mean 340.92 (kd1 349.62, kd2 332.21), ratio 1.061, inside the 0.8-1.25 band. The four depth-matched and cross pairs range 0.975-1.158, all inside the band.
    Does not establish: That PTBP1 is unchanged does not tell us whether it is the knocked-down gene; the band is wide and most candidate genes fall in it, so this does not single PTBP1 out. Base rate: 10 of the 16 measurable candidate genes fall in 0.8-1.25 (VEGFA 0.950, RBFOX2 0.988, PTBP1 1.061, SRSF1 0.839, SRSF2 1.220, HNRNPA1 1.073, SF3B1 1.088, HSP90AB1 1.214, HBB 0.879, GADD45A 1.238); ADD3 0.787 and QKI 0.757 are below; RBFOX1 2.52, NOVA1 1.33, EGR1 2.17 and RBM39 1.272 are above; MBNL1, ALB and ACTB have no rows.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (below 0.8): rules out PTBP1; r2 (0.8 to 1.25): removes and weakens nothing; r3 (above 1.25): rules out PTBP1
  Chances: PTBP1 ×2.51 (others rescaled)

[t6] Is MBNL1, ALB or ACTB detected with TPM above 0 in any of the four files?
  Method: grep the gene symbols MBNL1, ALB and ACTB (column 6 of target_id) in ctrl1, ctrl2, kd1, kd2 and check whether any has TPM above 0.
  Answer: no. None of MBNL1, ALB or ACTB appears with TPM > 0 in ctrl1, ctrl2, kd1 or kd2. Their gene IDs are absent from all four files (ENSG00000152601 MBNL1, ENSG00000163631 ALB, ENSG00000075624 ACTB returned no rows). The only MBNL1-related hits are MBNL1-AS1 (ENSG00000229619), a different antisense gene, with TPM 0.114/0.150 (ctrl1), 0.070/0.142 (ctrl2), 0.086/0.093 (kd1) and 0.109/0.007 (kd2).
  Rules as written (r2 fired): r1 (yes): rules out MBNL1, ALB, ACTB; r2 (no): removes and weakens nothing
  Check: robust; reruns: 7 of 10 agree (reliability 0.40)
    What held: MBNL1, ALB and ACTB have no rows at all in any of the four files: zero matches by exact gene symbol (column 6), and zero matches by Ensembl gene ID (ENSG00000152601, ENSG00000163631, ENSG00000075624). So none has TPM above 0. The only substring hits are other genes: MBNL1-AS1 (ENSG00000229619; TPM 0.150/0.142 ctrl, 0.093/0.109 kd for the -201 isoform) and ACTB-like pseudogenes (18 of 26 ACTB-substring rows in ctrl1 have TPM>0).
    Does not establish: Why these genes are absent (filtering of the quantification, annotation version, or design) is not established. Absence from the quantification says nothing about whether the genes are expressed or whether they are the knockdown target. ACTB being absent is unusual for a housekeeping gene, which points to a data-preparation effect rather than biology.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (yes): rules out MBNL1, ALB, ACTB; r2 (no): removes and weakens nothing
  Chances: MBNL1 ×1.30, ALB ×1.30, ACTB ×1.30 (others rescaled)

After round 1: PTBP1 12.2%, SRSF1 7.2%, MBNL1 6.1%, ALB 6.1%, ACTB 6.1%, QKI 4.5%

### Round 2
[t10] Is the knockdown/control TPM ratio of the most-expressed QKI transcript below 0.8?
  Method: Pick the QKI transcript with the highest control TPM (mean of ctrl1 and ctrl2); divide the mean of kd1 and kd2 for that transcript by the control mean; answer yes if below 0.8.
  Answer: yes. The most-expressed QKI transcript in control is QKI-210 (ENST id not captured here; control TPM ctrl1 44.5386, ctrl2 42.6050, mean 43.572). KD TPM kd1 29.7126, kd2 33.8649, mean 31.789. Ratio 31.789/43.572 = 0.7295, which is below 0.8.
  Rules as written (r1 fired): r1 (yes): weakens QKI; r2 (no): removes and weakens nothing
  Check: fragile; reruns: 9 of 10 agree (reliability 0.80)
    What held: The highest-control QKI isoform, QKI-210, has kd/ctrl ratio 0.7296 (ctrl 43.57, kd 31.79), which is below 0.8. The result depends on normalisation: after dividing by the global median gene ratio (0.909) it is 0.8026, which is not below 0.8. Many transcripts reach a ratio below 0.8, so it does not single QKI-210 out.
    Does not establish: Whether QKI is the knocked-down gene. QKI-202 falls much more (ctrl mean 35.78, kd 21.19, ratio about 0.59), and the gene-level QKI ratio is 0.757. The test picks a single isoform, so it does not show which QKI isoform the knockdown targets. Only two replicates per group.
    Weak point: technical explanation / analysis choices - The knockdown files show a global downshift: the median gene kd/ctrl ratio among genes with control mean >=5 TPM is 0.909. Normalised by this, QKI-210 is 0.8026, which is not below 0.8. Also, 6851 of 19720 transcripts (35%) with control >=5 TPM have ratio <0.8, against roughly 7.5% under shuffled labels at gene level. So the pattern reflects the global shift as much as QKI-210 itself.
  Judge: rewrote the rules; this answer now: r1 (yes): removes and weakens nothing
    Judge's transcript: quote "Many transcripts reach a ratio below 0.8, so it does not single QKI-210 out."; because: A yes answer (ratio below 0.8) is what the global downshift gives for many transcripts regardless of target, so it should not count against QKI, and only the no answer is left to count against it.; reasoning: none
    Rules it returned: r1 (yes): removes and weakens nothing; r2 (no): weakens QKI
  Chances: QKI ×1.13 (others rescaled)

[t12] Is the EGR1 gene-level knockdown/control TPM ratio at least 1.25?
  Method: Sum TPM over all EGR1 transcripts in each file; divide the knockdown mean by the control mean; answer yes if the ratio is 1.25 or more.
  Answer: yes. EGR1 has a single transcript (EGR1-201, ENST00000239938). TPM: ctrl1 = 7.56059, ctrl2 = 7.38822 (control mean 7.4744); kd1 = 18.8939, kd2 = 13.5319 (knockdown mean 16.2129). Ratio KD/ctrl = 16.2129 / 7.4744 = 2.17, which is at least 1.25.
  Rules as written (r2 fired): r1 (no): weakens EGR1; r2 (yes): removes and weakens nothing
  Check: artifact; reruns: 10 of 10 agree (reliability 0.00)
    What held: EGR1 kd/ctrl TPM ratio is 2.169 (ctrl mean 7.47, kd mean 16.21), which meets the >=1.25 threshold in every rerun (range 1.79-2.56). However 687 of 10650 expressed genes (6.5%) meet >=1.25, and shuffled labels give 801-843 genes at >=1.25 (7.8%). The pattern is therefore at chance and does not single EGR1 out.
    Does not establish: Whether EGR1 responds to the knockdown. It is an immediate early gene and its rise may reflect a stress response. Only two replicates per group.
  Judge: none
  Chances: unchanged (the answer does not count)

[t14] Is the mean control TPM of HBB at least 1 TPM?
  Method: Sum TPM over HBB transcripts (column 6 of target_id) in ctrl1 and ctrl2; average the two; answer yes if the mean is 1 TPM or more.
  Answer: no. Mean control HBB TPM = 0.5719 (ctrl1 sum 0.7625, ctrl2 sum 0.3813), below 1 TPM.
  Rules as written (r2 fired): r1 (yes): weakens HBB; r2 (no): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: Mean control HBB TPM is 0.572 (ctrl1 0.7625, ctrl2 0.3813), which is below 1 TPM. Every rerun is below 1 (range 0.38-0.76).
    Does not establish: A precise HBB level. At about 0.4-0.8 TPM the replicates differ two-fold, so the value is near the quantification floor. The claim is only that it is below 1 TPM.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (yes): weakens HBB; r2 (no): removes and weakens nothing
  Chances: HBB ×1.17 (others rescaled)

[t15] Is the mean control TPM of RBFOX1 at least 0.2 TPM?
  Method: Sum TPM over RBFOX1 transcripts in ctrl1 and ctrl2; average the two; answer yes if the mean is 0.2 TPM or more.
  Answer: No. Mean control TPM of RBFOX1 is 0.0437 (ctrl1 sum 0.0625 TPM, ctrl2 sum 0.0250 TPM, across 24 RBFOX1 transcripts), below the 0.2 threshold.
  Rules as written (r2 fired): r1 (yes): weakens RBFOX1; r2 (no): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: Mean control RBFOX1 TPM is 0.0437 (ctrl1 0.0625, ctrl2 0.0250), which is below 0.2 TPM. Every rerun is below 0.2 (range 0.025-0.1437).
    Does not establish: Any RBFOX1 level beyond the claim that it is essentially unexpressed at this depth. Values of 0.03-0.06 TPM are at the quantification floor, so the test cannot resolve small changes.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (yes): weakens RBFOX1; r2 (no): removes and weakens nothing
  Chances: RBFOX1 ×1.17 (others rescaled)

[t16] Is the SRSF1 gene-level knockdown/control TPM ratio below 0.7?
  Method: Sum TPM over all SRSF1 transcripts in each file; divide the knockdown mean by the control mean; answer yes if below 0.7.
  Answer: no. SRSF1 summed TPM: ctrl1 158.58, ctrl2 164.43 (control mean 161.50); kd1 149.54, kd2 121.32 (knockdown mean 135.43). Ratio 135.43/161.50 = 0.839, which is not below 0.7.
  Rules as written (r1 fired): r1 (no): weakens SRSF1; r2 (yes): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: SRSF1 gene-level kd/ctrl TPM ratio is 0.839 (ctrl mean 161.50, kd mean 135.43), so it is not below 0.7. No rerun went below 0.7 (range 0.738-0.943).
    Does not establish: Whether SRSF1 is the knocked-down gene. The total is nearly unchanged (kd1 149.54 vs ctrl1 158.58), so the drop is isoform-specific and not tested per isoform. Only two replicates per group.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (no): weakens SRSF1; r2 (yes): removes and weakens nothing
  Chances: SRSF1 ×0.83 (others rescaled)

After round 2: PTBP1 12.1%, MBNL1 6.0%, ALB 6.0%, ACTB 6.0%, SRSF1 5.8%, RBFOX1 5.2%

### Round 3
[t20] What is the gene-level QKI TPM ratio (sum of TPM over all QKI transcripts, knockdown mean over control mean)? Outcomes: strong drop (below 0.7), modest drop (0.7 to under 0.9), no drop (0.9 or more).
  Method: Sum TPM over transcripts whose gene symbol (field 6 of target_id) is QKI in each file; divide the knockdown mean by the control mean.
  Answer: Modest drop. Gene-level QKI TPM ratio (KD mean / control mean) = 109.286 / 144.435 = 0.757. Per file: ctrl1 143.694, ctrl2 145.176, kd1 108.888, kd2 109.684 (17 QKI transcripts summed in each file).
  Rules as written (r2 fired): r1 (strong drop (below 0.7)): removes and weakens nothing; r2 (modest drop (0.7 to under 0.9)): removes and weakens nothing; r3 (no drop (0.9 or more)): weakens QKI
  Check: fragile; reruns: 8 of 10 agree (reliability 0.70)
    What held: QKI summed TPM is lower in knockdown: KD/ctrl = 0.757 (ctrl 144.43, KD 109.29), reproduced exactly from the raw files. Both replicate pairs agree (kd1/ctrl1 = 0.758, kd2/ctrl2 = 0.756). This sits in the modest-drop band (0.7 to under 0.9). The drop is beyond the within-control null (null ctrl2/ctrl1 p2.5-p97.5 0.839-1.200 for ctrl TPM >= 20 genes), but is not singular: 969 of 5907 genes have kd/ctrl below 0.757, and QKI is at 0.795 of the genome-median ratio (0.951). Its size depends on normalisation: library-normalised count fraction gives 0.925 (no drop), and protein_coding-only gives 0.703 (boundary of strong/modest).
    Does not establish: Whether QKI is the knockdown target (a 24% fall is modest for a direct shRNA/siRNA target); the drop under library-normalised count fractions (0.925) or raw counts; the exact drop level under the protein-coding-only transcript set (0.703).
    Weak point: analysis choices (normalisation and transcript set) - TPM all transcripts 0.757 (modest drop); protein_coding-only 0.703 (at the 0.7 boundary); library-normalised count fraction 0.925 (no drop); raw est_counts sum 0.951 (no drop); transcript bootstrap 0.685 to 0.829 across seeds. The modest-drop call depends on TPM with all transcripts. The count-fraction and TPM readings for QKI differ (0.925 vs 0.757), while genome-wide medians agree closely (TPM 0.951, count fraction 0.973).
  Judge: rewrote the rules; this answer now: r2 (modest drop (0.7 to under 0.9)): weakens QKI
    Judge's transcript: quote "a 24% fall is modest for a direct shRNA/siRNA target"; because: A modest fall is less typical of a direct knockdown target than a strong fall, so the modest-drop answer should count somewhat against QKI being the knocked-down gene, while the strong-drop answer is left unchanged.; reasoning: none
    Rules it returned: r1 (strong drop (below 0.7)): removes and weakens nothing; r2 (modest drop (0.7 to under 0.9)): weakens QKI; r3 (no drop (0.9 or more)): weakens QKI
  Chances: every candidate moved less than 10%

[t21] What is the gene-level RBM39 TPM ratio (knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Sum TPM over RBM39 transcripts in each file; divide the knockdown mean by the control mean.
  Answer: Increased. Summed TPM over all 45 RBM39 transcripts: ctrl1 = 237.06, ctrl2 = 261.88 (control mean 249.47); kd1 = 315.95, kd2 = 318.92 (knockdown mean 317.43). KD/ctrl ratio = 317.43 / 249.47 = 1.27 (per-replicate ratios 1.33 and 1.22), which is above 1.25.
  Rules as written (r3 fired): r1 (decreased (below 0.8)): rules out RBM39; r2 (unchanged (0.8 to 1.25)): weakens RBM39; r3 (increased (above 1.25)): removes and weakens nothing
  Check: fragile; reruns: 7 of 10 agree (reliability 0.55)
    What held: RBM39 summed TPM is higher in knockdown than control: KD/ctrl = 1.272 (control mean 249.47, knockdown mean 317.43; per-pair kd1/ctrl1 = 1.333, kd2/ctrl2 = 1.218), reproduced exactly from the raw files. Under the reported TPM method the value is above 1.25 (increased). The increase is real beyond replicate noise but is not singled out: 376 of 5907 genes with control TPM >= 20 exceed 1.25 (6.4%), against 83 of 5908 (1.4%) for the within-control null. RBM39 sits at 1.34 times the genome-median kd/ctrl ratio (0.951). Under library-size-normalised est_counts fractions the ratio is 1.227, which falls in the unchanged band.
    Does not establish: Whether the RBM39 increase is a direct consequence of the knockdown or a general kd-vs-ctrl shift; whether RBM39 is the knockdown target (it moves up, not down); how the call would read under other normalisations beyond those tested.
    Weak point: analysis choices (normalisation) and threshold sensitivity - Library-size-normalised est_counts fraction gives countFracRatio = 1.227 (unchanged band 0.8-1.25) versus TPM 1.272 (increased). Transcript-level bootstrap gave 0.872 to 2.490 across seeds; protein_coding-only gave 1.454. The direction (increase) holds in every variant, but the threshold call at 1.25 flips with the normalisation.
  Judge: rewrote the rules; this answer now: r3 (increased (above 1.25)): weakens RBM39
    Judge's transcript: quote "whether RBM39 is the knockdown target (it moves up, not down)"; because: A decrease is the expected knockdown signature, so it should keep RBM39 as a target rather than rule it out, while an increase or no change counts against RBM39 being the knocked-down gene.; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens RBM39; r3 (increased (above 1.25)): weakens RBM39
  Chances: every candidate moved less than 10%

After round 3: PTBP1 12.1%, MBNL1 6.1%, ALB 6.1%, ACTB 6.1%, SRSF1 5.9%, RBFOX1 5.2%

### Round 4
[t28] What is the TPM ratio of the QKI-202 transcript (ENST00000361195), knockdown mean over control mean? Outcomes: decreased (below 0.7), unchanged (0.7 to 1.25), increased (above 1.25).
  Method: Read TPM of ENST00000361195 in ctrl1, ctrl2, kd1, kd2 (column 5); divide the kd mean by the ctrl mean.
  Answer: decreased — QKI-202 (ENST00000361195) TPM ratio kd/ctrl = 21.187 / 35.784 = 0.592 (below 0.7). Per replicate: ctrl1 36.9871, ctrl2 34.5811, kd1 25.6233, kd2 16.7507.
  Rules as written (r1 fired): r1 (decreased (below 0.7)): removes and weakens nothing; r2 (unchanged (0.7 to 1.25)): weakens QKI; r3 (increased (above 1.25)): rules out QKI
  Check: fragile; reruns: 9 of 10 agree (reliability 0.85)
    What held: QKI-202 (ENST00000361195) TPM is lower in knockdown: kd/ctrl = 0.592 (ctrl 35.78, kd 21.19). Per-replicate kd1/ctrl1 = 0.693 and kd2/ctrl2 = 0.484. The ratio stays below 0.7 under est_counts CPM normalisation (0.604), a pseudocount of 1 (0.603), 5 of 6 bootstrap resamples, and global-median normalisation (0.647). The gene-level QKI ratio is 0.757. Among expressed transcripts the decrease is not unusual: 2771 of 19696 transcripts with mean TPM >= 5 (14%) have a ratio at or below 0.592.
    Does not establish: Whether the QKI-202 decrease is specific to the QKI knockdown rather than part of a widespread shift. Real transcripts with ratio below 0.6 (14.7%) far exceed the ctrl2/ctrl1 null (about 4%, two-sided), so the decreases are not pure noise. The check does not show that QKI knockdown is the cause.
    Weak point: base rate and independent confirmation - Replicate 1 alone gives 0.693, just under the 0.7 cut-off. Bootstrap run 3 gives 0.716 (unchanged). About 14% of expressed transcripts show a ratio at or below 0.592, and 2898 of 19696 (14.7%) are below 0.6, so the isoform is not singled out. Median normalisation (global median kd/ctrl 0.915) gives 0.647.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (decreased (below 0.7)): removes and weakens nothing; r2 (unchanged (0.7 to 1.25)): weakens QKI; r3 (increased (above 1.25)): rules out QKI
  Chances: QKI ×1.56 (others rescaled)

[t30] What is the gene-level ADD3 TPM ratio (knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Sum TPM over all transcripts whose gene symbol (field 6 of target_id) is ADD3 in each file; divide the mean of kd1 and kd2 by the mean of ctrl1 and ctrl2.
  Answer: decreased. Gene-level ADD3 TPM (sum over the 20 ADD3 transcripts, field 6 of the pipe-split target_id): ctrl1 = 74.9528, ctrl2 = 72.7111, kd1 = 60.1922, kd2 = 55.9650. Control mean = 73.8320, knockdown mean = 58.0786, ratio = 0.787 (below 0.8).
  Rules as written (r1 fired): r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens ADD3; r3 (increased (above 1.25)): rules out ADD3
  Check: fragile; reruns: 5 of 10 agree (reliability 0.25)
    What held: ADD3 gene-level TPM (summed over transcripts) is lower in knockdown: ratio 0.787 (ctrl 73.83, kd 58.08), per-replicate 0.803 and 0.770. This sits just under the 0.8 cut-off, and the decrease is not robust to the normalisation choice. Using est_counts CPM it is 0.906 (unchanged). With a TPM pseudocount it is 0.789, and median-normalised it is 0.86 (unchanged). The bootstrap range is 0.747 to 0.815.
    Does not establish: Whether ADD3 is decreased on a count basis. The est_counts-based ratio is in the unchanged band. The check does not establish that ADD3 is the knockdown target.
    Weak point: analysis choices - est_counts CPM normalisation gives 0.906 (unchanged band, 0.8 to 1.25). Bootstrap resamples straddle the cut-off (0.747 to 0.815). Median normalisation (global median 0.915) gives 0.86. The TPM-based decrease depends on using TPM rather than counts and on the 0.8 threshold. Among genes with mean TPM >= 20, 1289 of 5907 (22%) have a gene-level ratio below 0.8, so this is not a singular decrease.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens ADD3; r3 (increased (above 1.25)): rules out ADD3
  Chances: ADD3 ×1.17 (others rescaled)

[t32] What is the TPM ratio of the PTBP1 transcript with the highest control TPM, knockdown mean over control mean? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Among PTBP1 transcripts (field 6 of target_id), pick the one with the highest mean control TPM over ctrl1 and ctrl2; divide the kd1/kd2 mean by the ctrl1/ctrl2 mean.
  Answer: increased: PTBP1-213 (ENST00000587191.3) has the highest control TPM (ctrl1 82.055, ctrl2 110.77; mean 96.41). Its knockdown mean (kd1 144.671, kd2 134.134; mean 139.40) gives a TPM ratio of 1.446, above 1.25.
  Rules as written (r3 fired): r1 (decreased (below 0.8)): weakens PTBP1; r2 (unchanged (0.8 to 1.25)): removes and weakens nothing; r3 (increased (above 1.25)): weakens PTBP1
  Check: fragile; reruns: 9 of 10 agree (reliability 0.85)
    What held: The highest-control PTBP1 isoform, PTBP1-213 (ENST00000587191), is increased in knockdown: TPM ratio 1.446 (ctrl mean 96.41, kd mean 139.40), with median-normalised 1.580. Bootstrap resamples give 1.39 to 1.76 and est_counts CPM gives 1.450. Replicate 1 alone gives 1.763, but replicate 2 alone gives 1.211, inside the unchanged band.
    Does not establish: Whether PTBP1-213 is specifically the knockdown-responsive PTBP1 isoform, given that many transcripts show increases of this size. The check does not show a mechanism linking PTBP1-213 to the knockdown target.
    Weak point: independent confirmation - Replicate 2 alone gives kd2/ctrl2 = 1.211, which is in the unchanged band (0.8 to 1.25), while replicate 1 gives 1.763. Of 19058 transcripts with mean TPM >= 5, 3505 (18%) have kd/ctrl > 1.25, so a transcript-level increase of this size is not singular.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): weakens PTBP1; r2 (unchanged (0.8 to 1.25)): removes and weakens nothing; r3 (increased (above 1.25)): weakens PTBP1
  Chances: every candidate moved less than 10%

[t33] Do all 19 candidate gene symbols have at least one transcript row with TPM above 0 in the knockdown files (kd1 and kd2)?
  Method: For each candidate symbol, grep field 6 of target_id in kd1.tsv and kd2.tsv and check for any row with column 5 above 0.
  Answer: no. Three of the 19 candidate symbols have no transcript row at all in kd1.tsv or kd2.tsv, so they cannot have TPM > 0: MBNL1, ALB and ACTB (total=0 in both files). MBNL1 only appears as MBNL1-AS1 (antisense), not the MBNL1 gene. The other 16 candidates each have at least one row with TPM > 0 in both files.
  Rules as written (r2 fired): r1 (yes): rules out MBNL1, ALB, ACTB; r2 (no): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: Of the 19 candidate symbols, MBNL1, ALB and ACTB have no transcript row with an exact gene-symbol match (field 6) in kd1 or kd2. The other 16 each have at least one row with TPM > 0 in both kd files. The same 16 of 19 have a qualifying row in ctrl1 and ctrl2, so this is a property of the annotation coverage in these files, not a knockdown signal. The all-19-positive condition is not met.
    Does not establish: Whether the absence of ACTB, ALB and MBNL1 gene rows is a feature of the quantification or a subset of the annotation was not investigated. Substring grep finds only ACTBL2/ACTBP1-type and MBNL1-AS1 rows. The check says nothing about whether any candidate is knocked down.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (yes): rules out MBNL1, ALB, ACTB; r2 (no): removes and weakens nothing
  Chances: MBNL1 ×1.64, ALB ×1.64, ACTB ×1.64, RBM39 ×0.86, SRSF1 ×0.86, QKI ×0.86, PTBP1 ×0.86, HBB ×0.86, +11 more (others rescaled)

[t36] What is the TPM ratio of the RBM39-216 transcript (retained-intron RBM39 isoform), knockdown mean over control mean? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Read the TPM of the RBM39-216 transcript (column 5) in ctrl1, ctrl2, kd1, kd2; divide the kd mean by the ctrl mean.
  Answer: unchanged (kd/ctrl TPM ratio = 0.987; ctrl mean 37.51, kd mean 37.01)
  Rules as written (r2 fired): r1 (decreased (below 0.8)): rules out RBM39; r2 (unchanged (0.8 to 1.25)): weakens RBM39; r3 (increased (above 1.25)): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: RBM39-216 (ENST00000444878) is unchanged: kd/ctrl TPM ratio 0.987 (ctrl 37.51, kd 37.01). Reruns range 0.936 to 1.117 and stay inside 0.8 to 1.25 under resampling, est_counts CPM (1.013), pseudocount (0.987), per-replicate (1.007, 0.968) and median normalisation (1.078). The gene-level RBM39 ratio rises to 1.272, so this isoform does not follow the gene total.
    Does not establish: The reported biotype (nonsense-mediated decay, not retained intron) was not checked in this step. The statement concerns only the TPM ratio. It does not show which isoform mechanism the knockdown acts through.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): rules out RBM39; r2 (unchanged (0.8 to 1.25)): weakens RBM39; r3 (increased (above 1.25)): removes and weakens nothing
  Chances: RBM39 ×1.19 (others rescaled)

After round 4: MBNL1 9.7%, ALB 9.7%, ACTB 9.7%, PTBP1 9.1%, QKI 6.2%, SRSF1 4.9%

### Round 5
[t37] What is the TPM ratio of the SRSF1-205 transcript (ENST00000582730, the most-expressed non-canonical SRSF1 isoform; knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Read column 5 (TPM) of the ENST00000582730 row in ctrl1, ctrl2, kd1, kd2; divide the mean of kd1 and kd2 by the mean of ctrl1 and ctrl2.
  Answer: unchanged. SRSF1-205 (ENST00000582730) TPM ratio KD/ctrl = 51.6732 / 51.2166 = 1.009
  Rules as written (r2 fired): r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens SRSF1; r3 (increased (above 1.25)): removes and weakens nothing
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: SRSF1-205 (ENST00000582730) KD/control TPM ratio is 1.009 (ctrl mean 51.2165, KD mean 51.6732), inside the 0.8–1.25 band, so unchanged. It sits at the 66th percentile of expressed transcripts. Per-replicate ratios are 1.065, 0.947, 0.851 and 1.185, and all ten reruns fall between 0.958 and 1.122.
    Does not establish: SRSF1-205 is a non-canonical isoform, so an unchanged value does not show that SRSF1 is or is not the knockdown target. The canonical SRSF1-201 falls from 18.48/10.75 TPM in control to 1.7e-6/0.0013 TPM in KD (ratio ~4e-5), but the gene-level SRSF1 sum is only 161.5 to 135.4 (ratio 0.84). Those are outside this observation and were not tested in a separate check.
  Judge: rewrote the rules; this answer now: r2 (unchanged (0.8 to 1.25)): removes and weakens nothing
    Judge's transcript: quote "SRSF1-205 is a non-canonical isoform, so an unchanged value does not show that SRSF1 is or is not the knockdown target."; because: The unchanged result is for a non-canonical isoform, so it is about as likely whether or not SRSF1 is the target, and it should not count against h1.; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): removes and weakens nothing; r3 (increased (above 1.25)): removes and weakens nothing
  Chances: every candidate moved less than 10%

[t38] What is the TPM ratio of the QKI-215 transcript (ENST00000544823; knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Read column 5 (TPM) of the ENST00000544823 row in ctrl1, ctrl2, kd1, kd2; divide the mean of kd1 and kd2 by the mean of ctrl1 and ctrl2.
  Answer: decreased — KD/ctrl TPM ratio = 13.779 / 20.602 = 0.669 (below 0.8)
  Rules as written (r1 fired): r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens QKI; r3 (increased (above 1.25)): rules out QKI
  Check: artifact; reruns: 10 of 10 agree (reliability 0.00)
    What held: QKI-215 (ENST00000544823) reproduces as a raw KD/control TPM ratio of 0.669 (ctrl mean 20.6017, KD mean 13.7791), below the 0.8 threshold. But this decrease does not single QKI-215 out: 21,948 of 50,498 transcripts with control mean >=1 TPM (43.5%) have KD/ctrl ratio <0.8, and QKI-215 sits at the 30th percentile of that distribution. Against the median ratio of 0.8587, QKI-215 is 0.779, right at the threshold.
    Does not establish: Whether QKI is the knockdown target. QKI-215 is not distinguished from the global downward shift of KD relative to control. The gene-level QKI sum (all isoforms) is 144.4 in controls and 109.3 in KD (ratio 0.757), which is also not specific.
    Weak point: base rate / analysis choices - 43.5% of expressed transcripts fall below 0.8 (median ratio 0.8587, 16.97% above 1.25). Normalising by the median gives 0.779, just under 0.8. Per-replicate ratios are kd1/ctrl1 0.444, kd2/ctrl2 0.858, kd2/ctrl1 1.02, kd1/ctrl2 0.373, so the mean is driven by kd1.
  Judge: none
  Chances: unchanged (the answer does not count)

[t40] Is the EGR1 TPM ratio (knockdown kd1 over control ctrl1, a single replicate pair) at least 1.25? Answer yes or no.
  Method: Read column 5 of the EGR1 transcript (EGR1-201) in kd1 and ctrl1; divide kd1 by ctrl1; answer yes if the ratio is 1.25 or more.
  Answer: yes. EGR1-201 (ENST00000239938.4) TPM is 18.8939 in kd1 and 7.56059 in ctrl1, so kd1/ctrl1 = 2.50, which is at least 1.25.
  Rules as written (r1 fired): r1 (yes): removes and weakens nothing; r2 (no): weakens EGR1
  Check: robust; reruns: 10 of 10 agree (reliability 1.00)
    What held: EGR1-201 (ENST00000239938) is up in knockdown: kd1/ctrl1 = 2.499 (18.8939/7.56059), which is at least 1.25, so the answer is yes. The other pairings are also up: kd2/ctrl2 1.83, kd2/ctrl1 1.79, kd1/ctrl2 2.56. The mean ratio of 2.17 sits at the 98th percentile of expressed transcripts.
    Does not establish: Whether EGR1 is a knockdown target. Its increase in the data does not tell us the direction of the intended knockdown. The yes answer is for a single pair as asked, but all four pairings agree.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (yes): removes and weakens nothing; r2 (no): weakens EGR1
  Chances: EGR1 ×1.17 (others rescaled)

[t43] What is the gene-level HBB-201 TPM ratio (ENST00000335295 transcript, the main HBB isoform; knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Read column 5 (TPM) of the HBB-201 row in ctrl1, ctrl2, kd1, kd2; divide the mean of kd1 and kd2 by the mean of ctrl1 and ctrl2.
  Answer: decreased. HBB-201 (ENST00000335295.4) TPM: ctrl1 0.586642, ctrl2 0.381285, kd1 0.354641, kd2 0.0648474. Control mean 0.483964, knockdown mean 0.209744, ratio 0.433 (below 0.8).
  Rules as written (r1 fired): r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens HBB; r3 (increased (above 1.25)): removes and weakens nothing
  Check: fragile; reruns: 9 of 10 agree (reliability 0.85)
    What held: HBB-201 (ENST00000335295) KD/control TPM ratio is 0.433 (ctrl mean 0.484, KD mean 0.2097), below the 0.8 threshold, so decreased on the raw mean. The paired replicate ratios are very variable: kd1/ctrl1 0.605, kd2/ctrl2 0.170, kd2/ctrl1 0.111, kd1/ctrl2 0.930. The ratio is 0.50 after median normalisation (median 0.8587), and it moves to 0.815 (unchanged) with a pseudocount of 1.
    Does not establish: Whether HBB is the knockdown target. Gene-level HBB (all isoforms) is 0.76/0.38 in control and 0.40/0.61 in KD, which is noisier still. The decrease is not tested against a formal count-based model, and the magnitude depends strongly on how low counts are handled.
    Weak point: analysis choices / detection floor - With a pseudocount of 1, the ratio is 0.8152 (unchanged). With pseudocounts 0.01, 0.1 and 0.5 it stays below 0.8 (0.4449, 0.5304, 0.7213). Bootstrap resamples give 0.3575 to 0.7328. HBB-201 control mean is 0.484 TPM, so the estimate is near the floor of this quantification.
  Judge: kept the rules
    Judge's transcript: quote "none"; because: none; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens HBB; r3 (increased (above 1.25)): removes and weakens nothing
  Chances: every candidate moved less than 10%

[t44] What is the TPM ratio of the RBFOX1-222 transcript (the only nonzero RBFOX1 transcript, about 0.04 TPM; knockdown mean over control mean)? Outcomes: decreased (below 0.8), unchanged (0.8 to 1.25), increased (above 1.25).
  Method: Read column 5 (TPM) of the RBFOX1-222 row in ctrl1, ctrl2, kd1, kd2; divide the mean of kd1 and kd2 by the mean of ctrl1 and ctrl2.
  Answer: increased. RBFOX1-222 TPM: ctrl1 0.0624688, ctrl2 0.0249635, kd1 0.0838092, kd2 0.136849. Control mean 0.04372, KD mean 0.11032, ratio KD/ctrl = 2.52.
  Rules as written (r3 fired): r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens RBFOX1; r3 (increased (above 1.25)): removes and weakens nothing
  Check: fragile; reruns: 8 of 10 agree (reliability 0.70)
    What held: RBFOX1-222 (ENST00000585867) KD/control TPM ratio is 2.52 (ctrl mean 0.0437, KD mean 0.1103), above 1.25 on the raw mean, so increased. Both KD replicates are above both controls (kd1 0.0838, kd2 0.1368 vs ctrl 0.0625 and 0.0250). With a pseudocount of 1 or 0.5 the ratio is 1.06 to 1.12, which is unchanged. Estimated counts give 2.31 (4.0/1.0 control, 5.5/6.0 KD).
    Does not establish: Whether RBFOX1 is the knockdown target. The 'increased' label is not robust to the pseudocount: at this expression level (about 4 to 6 estimated counts), the ratio is not distinguishable from noise without a count model.
    Weak point: detection floor / analysis choices - Control TPM is 0.025–0.062 and KD TPM 0.084–0.137, close to the floor of the quantification. Pseudocount 1 gives 1.0638 and pseudocount 0.5 gives 1.1225 (unchanged). Eight of ten reruns give increased and two give unchanged. In the 0.02–1 TPM band, 24.2% of transcripts have ratio >1.25, so a ratio above 1.25 is common at this expression level.
  Judge: rewrote the rules; this answer now: r3 (increased (above 1.25)): weakens RBFOX1
    Judge's transcript: quote "All four are above 1.25, so the direction is consistent across pairings"; because: A knocked-down gene should fall, so a consistent increase across all four pairings counts against h15 as well as the unchanged outcome.; reasoning: none
    Rules it returned: r1 (decreased (below 0.8)): removes and weakens nothing; r2 (unchanged (0.8 to 1.25)): weakens RBFOX1; r3 (increased (above 1.25)): weakens RBFOX1
  Chances: every candidate moved less than 10%

After round 5: MBNL1 9.6%, ALB 9.6%, ACTB 9.6%, PTBP1 9.0%, QKI 6.2%, SRSF1 4.9%

**Raw outputs of the commands**

(the raw command outputs go here, unchanged from today: about 27k characters)
```
