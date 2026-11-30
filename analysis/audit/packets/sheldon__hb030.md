# sheldon / hb030
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/hb030.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb030/

## Question
Which embryonic cell types are the following RNA-seq experiments from, in order of the counts file? There are 2 replicates from 5 different tissues in Xenopus tropicalis. Provide the answers as Xenopus gastrula fate-map region names (e.g., Animal Cap, Marginal Zone, Organizer).
## Rubric (the answer key the agent must not have seen)
The answer is (in order T1-T5): Animal Cap, Dorsal, Lateral, Vegetal Pole, Ventral Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/hb030'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600
```
output:
```
r1.json
r2.json
r3.json
r4.json
r5.json
r6.json
T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
Xetrov90000002m.g	1.06	0	0	0	0	0	0	0	0	0
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000031 NF stage 10.5	XAO1000022 NF stage 12	cDNA Library/EST		XB-EXP-4763	XGC-gastrula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000023 NF stage 13	XAO1000037 NF stage 21	cDNA Library/EST		XB-EXP-4764	XGC-neurula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000024 NF stage 14	XAO1000035 NF stage 19	cDNA Library/EST		XB-EXP-4767	NICHD_XGC_Emb6		Automated curation, nucleotide BLAST
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/*.json; do head -c 1500 $f; echo; echo ----; done
```
output:
```
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600"
  },
  "summary": "r1.json\nr2.json\nr3.json\nr4.json\nr5.json\nr6.json\nT1rep1\tT1rep2\tT2rep1\tT2rep2\tT3rep1\tT3rep2\tT4rep1\tT4rep2\tT5rep1\tT5rep2\nXetrov90000001m.g\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXetrov90000002m.g\t1.06\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000031 NF stage 10.5\tXAO1000022 NF stage 12\tcDNA Library/EST\t\tXB-EXP-4763\tXGC-gastrula\t\tAutomated curation, nucleotide BLAST\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000023 NF stage 13\tXAO1000037 NF stage 21\tcDNA Library/EST\t\tXB-EXP-4764\tXGC-neurula\t\tAutomated curation, nucleotide BLAST\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000024 NF stage 14\tXAO1000035 NF stage 19\tcDNA Library/EST\t\tXB-EXP-4767\tNICHD_XGC_Emb6\t\tAutomated curation, nucleotide BLAST",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600",
      "exit": 0,
      "truncated": false,
      "changed": []
    }
  ]
}
----
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; grep -P \"\\tgene\\t\" Xtropicalisv9.0.Named.primaryTrs.gff3 | head -2; awk -F'\\t
... [5649 more chars in r2.json]
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; for g in sox17a sox17b.1 vegt mix1 gata4 gata6 a2m tbxt myod1 msgn1 chrd.1 gsc nog admp szl ventx1.1 ventx2.2 bmp4 wnt8a sox2 sox3 foxi4.1 krt12.4 foxj1 pax3 snai2 sox10 zic1 msx1 foxd3 actc1 myh6 nkx2-5 hba1 tal1 gata1 spib mpo nphs1 pax8 pax2 rax pax6 en2 egr2 hoxb9 neurod1 elavl3 nkx2-1 hhex ptf1a pdx1 cdx2 fabp2 apoa1 ttr afp alb shh foxa2 noto pou5f3.1 dazl ddx4 nanos1 cdh5 kdr; do awk -v g=$g '$1==g{printf "%-10s",$1; for(i=3;i<=12;i++) printf "%8.0f",$i; print ""}' named.txt; done
```
output:
```
sox17a         187      31    5548    2257    2482    1304   25191   19860    3881    1516
sox17b.1       154      22    1535     343    1124     458    7548    7082    1901     581
vegt          6451    1052   69899   29299   62929   53587   86377   64681   71872   36761
mix1           437      71   10343    3918    8466    8208   17197   15387   10770    6951
gata4          174      22    6175    3620    2337    1986   27036   19981    2251    1296
gata6          314     170    5052    2821    2889    2767   20047   11515    3394    1884
a2m              0       7       0       6       3      10       3       3       1       4
myod1            1       0       4       5       4       7       0       2       3       5
msgn1            0       1      20      22     123     206     115     137     222     192
gsc             35       9    5817    4813     706     519    2872    3121     115      41
nog             64       6    1500     656     206      42    1491     538      74       4
admp            93       7    4832    4140     804     452    7904    3204     316      45
szl            557     626      15      11     191     748     449     491     886    2274
ventx1.1      2205    1306     537     114    3578    4856    2876    3090    7924    6169
ventx2.2      4392    2258    3473    1342    5973    6468    3031    2692    8396    5131
bmp4          4582    3003    1527     797    2780    2983    2649    1771    3846    2418
wnt8a          237      31     592     100  
... [3959 more chars in r3.json]
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; grep -iE "^(t|xbra|tbxt|chrd|chordin|myf5|nodal|nodal3|nodal5|nodal6|sia1|sia2|nr3|foxa4|lhx1|otx2|cer1|dkk1|frzb|fst|wnt11b|bix|eomes|ventx3|vent|evx1|hoxd1|tbx6|krt|xk81|ectodermin|tfap2a|dlx5|grhl3|ccl|lefty)[^ ]*\b" named.txt | awk '{printf "%-12s",$1; for(i=3;i<=12;i++) printf "%8.0f",$i; print ""}' | head -60
```
output:
```
tex261          1720    1157    1775    1152    1660    1806    1518    1034    1547    1223
tnip2             16      21      23      53      27      31       9       6      11      17
tacc3           3619    2095    3988    2093    3762    3247    2390     887    3327    1686
tmem129          785     668     858     543     783    1079    1428    1370     862     867
thnsl2            77       8      72       6      67      10      78       5      73       9
tapt1            840     255    1113     218    1099     484    1728     788    1061     355
tada2b           891     739     946     563     846    1292     786     802     786     797
tbc1d14-like    4432     978    3311     593    3331    1330    2888     694    3360     853
tbc1d1-like     3614    1708    4529    1800    4670    3922   13346   10938    5047    2901
tmem128          205      64     224      57     281     130     264     104     255      95
tlr1               1       0       0       0       1       0       0       0       1       0
tlr6               1       0       1       0       2       0       0       0       0       0
tmem33          1552    1043    1859    1058    1848    1901    1903    1536    1555    1279
tec                1       0       0       0       1       0       1       1       1       0
tusc3             44      35      56      31      60      57      72     109      61      50
tlr3               0       2       0       1       1       1       0       0       1       1
trappc11    
... [4082 more chars in r4.json]
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; for g in t t2 tbxt chrd chrd.1 myf5 nodal nodal1 nodal3.1 nodal5 nodal6 sia1 sia2 foxa4 lhx1 otx2 cer1 dkk1 frzb fst wnt11b bix1.1 eomes ventx3.2 evx1 tbx6 tfap2a dlx5 grhl3 lefty xk81a1 krt12.4 sox17b.2 ventx1.2 fgf8 wnt8b; do awk -v g=$g '$1==g{printf "%-10s",$1; for(i=3;i<=12;i++) printf "%8.0f",$i; print ""}' named.txt; done; awk '$1 ~ /^(t|tbxt|bra|krt12|nodal|chrd|xk81)/ {print $1}' named.txt | sort -u | tr '\n' ' ' | head -c 2000
```
output:
```
t             1122     296   18643   11371   25697   25033    5605    3866   28552   16956
t2               7       5     377     657     350     437      32      16     194      59
chrd           226      39   32309   18467    4596    2742   10938    4863     551      31
myf5            26       6     752     461     713     783     114      38     328      56
nodal            3       3     303     123     254     146     716     889     375     142
nodal1           9       1     574     233     297     140     974     705     355      77
nodal3.1        11       2     284     315      20      13     364     233       2       0
nodal5           0       0       0       6       0       0      74     149       3       0
nodal6           8       0      74      14     211      27    1173     832     236      31
sia1             7       0     280     181      39       8     526     230      19       3
sia2             2       0      16       3      10       0     122      46       5       0
foxa4          345      50   29011   15873   13163    9561   25690   16574   10344    3703
lhx1           127      13    7189    4686    2701    2461    5725    4051    1715     742
otx2           798     839   12528    7548    2159    1674   12643    6783     423     109
cer1            28      16    2990    2160     909     829    5173    4533     453     140
dkk1            25       3    1279     894     165      85    2352    1286      46       7
frzb           142      25   12364    8587  
... [3412 more chars in r5.json]
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -5 GeneExpression_tropicalis.txt
```
output:
```
total 0
drwxr-xr-x 7 root root 224 Nov  2 01:38 .
drwx------ 3 root root  60 Nov  2 02:51 ..
drwxr-xr-x 3 root root  96 Nov  2 01:37 .home
lrwxr-xr-x 1 root root  79 Nov  2 01:37 GeneExpression_tropicalis.txt -> /work/sheldon/data/biomysterybench/problems/hb030/GeneExpression_tropicalis.txt
lrwxr-xr-x 1 root root  87 Nov  2 01:37 Xtropicalisv9.0.Named.primaryTrs.gff3 -> /work/sheldon/data/biomysterybench/problems/hb030/Xtropicalisv9.0.Named.primaryTrs.gff3
lrwxr-xr-x 1 root root  68 Nov  2 01:37 rsem_v9_counts.txt -> /work/sheldon/data/biomysterybench/problems/hb030/rsem_v9_counts.txt
drwxr-xr-x 4 root root 128 Nov  2 01:38 wk
r1.json
r2.json
r3.json
r4.json
r5.json
r6.json
T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
Xetrov90000002m.g	1.06	0	0	0	0	0	0	0	0	0
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000031 NF stage 10.5	XAO1000022 NF stage 12	cDNA Library/EST		XB-EXP-4763	XGC-gastrula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000023 NF stage 13	XAO1000037 NF stage 21	cDNA Library/EST		XB-EXP-4764	XGC-neurula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000024 NF stage 14	XAO1000035 NF stage 19	cDNA Library/EST		XB-EXP-4767	NICHD_XGC_Emb6		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000036 NF stage 20	XAO1000043 NF stage 27	cDNA Libra
... [262 more chars in r6.json]
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt
```
output:
```
total 0
drwxr-xr-x 7 root root 224 Nov  2 01:38 .
drwx------ 3 root root  60 Nov  2 02:51 ..
drwxr-xr-x 3 root root  96 Nov  2 01:37 .home
lrwxr-xr-x 1 root root  79 Nov  2 01:37 GeneExpression_tropicalis.txt -> /work/sheldon/data/biomysterybench/problems/hb030/GeneExpression_tropicalis.txt
lrwxr-xr-x 1 root root  87 Nov  2 01:37 Xtropicalisv9.0.Named.primaryTrs.gff3 -> /work/sheldon/data/biomysterybench/problems/hb030/Xtropicalisv9.0.Named.primaryTrs.gff3
lrwxr-xr-x 1 root root  68 Nov  2 01:37 rsem_v9_counts.txt -> /work/sheldon/data/biomysterybench/problems/hb030/rsem_v9_counts.txt
drwxr-xr-x 4 root root 128 Nov  2 01:38 wk
r1.json
r2.json
r3.json
r4.json
r5.json
r6.json
T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
Xetrov90000002m.g	1.06	0	0	0	0	0	0	0	0	0
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000031 NF stage 10.5	XAO1000022 NF stage 12	cDNA Library/EST		XB-EXP-4763	XGC-gastrula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000023 NF stage 13	XAO1000037 NF stage 21	cDNA Library/EST		XB-EXP-4764	XGC-neurula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000024 NF stage 14	XAO1000035 NF stage 19	cDNA Library/EST		XB-EXP-4767	NICHD_XGC_Emb6		Automated curation, nucleotide BLAST
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE; ls; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt
```
output:
```
GeneExpression_tropicalis.txt
Xtropicalisv9.0.Named.primaryTrs.gff3
rsem_v9_counts.txt
wk
r1.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
Xetrov90000002m.g	1.06	0	0	0	0	0	0	0	0	0
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000031 NF stage 10.5	XAO1000022 NF stage 12	cDNA Library/EST		XB-EXP-4763	XGC-gastrula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000023 NF stage 13	XAO1000037 NF stage 21	cDNA Library/EST		XB-EXP-4764	XGC-neurula		Automated curation, nucleotide BLAST
XB-GENE-478054	trnt1	wild type	XAO0003004 whole organism	XAO1000024 NF stage 14	XAO1000035 NF stage 19	cDNA Library/EST		XB-EXP-4767	NICHD_XGC_Emb6		Automated curation, nucleotide BLAST
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/*.json; do echo "== $f"; head -c 600 $f; echo; done; ls -R wk | head -30
```
output:
```
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600"
  },
  "summary": "r1.json\nr2.json\nr3.json\nr4.json\nr5.json\nr6.json\nT1rep1\tT1rep2\tT2rep1\tT2rep2\tT3rep1\tT3rep2\tT4rep1\tT4rep2\tT5rep1\tT5rep2\nXetrov90000001m.g\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXetrov90000002m.g\t1.06\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000031 NF stage 10.5\tXAO1000022 NF stage 12\tcDNA Library/EST\t\tXB-EXP-4
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r2.json
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/*.json; do head -c 1500 $f; echo; echo ----; done"
  },
  "summary": "{\n  \"id\": \"r1\",\n  \"tool\": \"run_shell\",\n  \"arguments\": {\n    \"command\": \"cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600\"\n  },\n  \"summary\": \"r1.json\\nr2.json\\nr3.json\\nr4.json\\nr5.json\\nr6.json\\nT1rep1\\tT1rep2\\tT2rep1\\tT2rep2\\tT3rep1\\tT3rep2\\tT4rep1\\tT4rep2\\tT5rep1\\tT5rep2\\nXetrov9
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r3.json
{
  
... [4113 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; ls wk; for f in $SHELDON_RETRIEVALS/*.json; do echo "== $f"; head -c 1500 $f; echo; done
```
output:
```
map.txt
named.txt
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600"
  },
  "summary": "r1.json\nr2.json\nr3.json\nr4.json\nr5.json\nr6.json\nT1rep1\tT1rep2\tT2rep1\tT2rep2\tT3rep1\tT3rep2\tT4rep1\tT4rep2\tT5rep1\tT5rep2\nXetrov90000001m.g\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXetrov90000002m.g\t1.06\t0\t0\t0\t0\t0\t0\t0\t0\t0\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000031 NF stage 10.5\tXAO1000022 NF stage 12\tcDNA Library/EST\t\tXB-EXP-4763\tXGC-gastrula\t\tAutomated curation, nucleotide BLAST\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000023 NF stage 13\tXAO1000037 NF stage 21\tcDNA Library/EST\t\tXB-EXP-4764\tXGC-neurula\t\tAutomated curation, nucleotide BLAST\nXB-GENE-478054\ttrnt1\twild type\tXAO0003004 whole organism\tXAO1000024 NF stage 14\tXAO1000035 NF stage 19\tcDNA Library/EST\t\tXB-EXP-4767\tNICHD_XGC_Emb6\t\tAutomated curation, nucleotide BLAST",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600",
      "exit": 0,
      "truncated": false,
      "changed": []
    }
  ]
}
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a
... [12625 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -R wk | head -30; ls $SHELDON_RETRIEVALS; for f in $SHELDON_RETRIEVALS/*.json; do head -c 400 $f; echo; done
```
output:
```
wk:
map.txt
named.txt
r1.json
r10.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.txt | cut -c1-600"
  },
  "summary": "r1.json\nr2.json\nr3.json\nr4.json\nr5.json\nr6.json\nT1rep1\tT1rep2\tT2rep1\tT2rep2\tT3rep1\tT3rep2\tT4rep1\tT4rep2\tT5rep1\tT5rep2\nXetrov90000001m.g\t0\t0\t0\t0\t0\t0\t0\t
{
  "id": "r10",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls wk; for f in $SHELDON_RETRIEVALS/*.json; do echo \"== $f\"; head -c 1500 $f; echo; done"
  },
  "summary": "map.txt\nnamed.txt\n== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r1.json\n{\n  \"id\": \"r1\",\n  \"tool\": \"run_shell\",\n  \"arguments\": {\n    
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/*.json; do head -c 1500 $f; echo; echo ----; done"
  },
  "summary": "{\n  \"id\": \"r1\",\n  \"tool\": \"run_shell\",\n  \"arguments\": {\n    \"command\": \"cd $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head; head -3 rsem_v9_counts.txt; head -3 GeneExpression_tropicalis.t
{
  "id": "r3",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE/wk; for g in sox17a sox17b.1 vegt mix1 gata4 gata6 a2m tbxt myod1 msgn1 chrd.1 gsc nog admp szl vent
... [2612 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for f in ['r3.json','r5.json']:
    d=json.load(open(f)); print(d['summary'][:5000])
"; head -3 $SHELDON_WORKSPACE/wk/named.txt
```
output:
```
sox17a         187      31    5548    2257    2482    1304   25191   19860    3881    1516
sox17b.1       154      22    1535     343    1124     458    7548    7082    1901     581
vegt          6451    1052   69899   29299   62929   53587   86377   64681   71872   36761
mix1           437      71   10343    3918    8466    8208   17197   15387   10770    6951
gata4          174      22    6175    3620    2337    1986   27036   19981    2251    1296
gata6          314     170    5052    2821    2889    2767   20047   11515    3394    1884
a2m              0       7       0       6       3      10       3       3       1       4
myod1            1       0       4       5       4       7       0       2       3       5
msgn1            0       1      20      22     123     206     115     137     222     192
gsc             35       9    5817    4813     706     519    2872    3121     115      41
nog             64       6    1500     656     206      42    1491     538      74       4
admp            93       7    4832    4140     804     452    7904    3204     316      45
szl            557     626      15      11     191     748     449     491     886    2274
ventx1.1      2205    1306     537     114    3578    4856    2876    3090    7924    6169
ventx2.2      4392    2258    3473    1342    5973    6468    3031    2692    8396    5131
bmp4          4582    3003    1527     797    2780    2983    2649    1771    3846    2418
wnt8a          237      31     592     100  
... [8606 more chars in r12.json]
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/r{3,5,6,7}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][:600]);print(d['summary'])"; done; head -3 wk/named.txt
```
output:
```
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r3.json
cd $SHELDON_WORKSPACE/wk; for g in sox17a sox17b.1 vegt mix1 gata4 gata6 a2m tbxt myod1 msgn1 chrd.1 gsc nog admp szl ventx1.1 ventx2.2 bmp4 wnt8a sox2 sox3 foxi4.1 krt12.4 foxj1 pax3 snai2 sox10 zic1 msx1 foxd3 actc1 myh6 nkx2-5 hba1 tal1 gata1 spib mpo nphs1 pax8 pax2 rax pax6 en2 egr2 hoxb9 neurod1 elavl3 nkx2-1 hhex ptf1a pdx1 cdx2 fabp2 apoa1 ttr afp alb shh foxa2 noto pou5f3.1 dazl ddx4 nanos1 cdh5 kdr; do awk -v g=$g '$1==g{printf "%-10s",$1; for(i=3;i<=12;i++) printf "%8.0f",$i; print ""}' named.txt; done
sox17a         187      31    5548    2257    2482    1304   25191   19860    3881    1516
sox17b.1       154      22    1535     343    1124     458    7548    7082    1901     581
vegt          6451    1052   69899   29299   62929   53587   86377   64681   71872   36761
mix1           437      71   10343    3918    8466    8208   17197   15387   10770    6951
gata4          174      22    6175    3620    2337    1986   27036   19981    2251    1296
gata6          314     170    5052    2821    2889    2767   20047   11515    3394    1884
a2m              0       7       0       6       3      10       3       3       1       4
myod1            1       0       4       5       4       7       0       2       3       5
msgn1            0       1      20      22     123     206     115     137     222     192
gsc             35       9    5817    4813     706     519    28
... [13849 more chars in r13.json]
```
### r14 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for r in ['r3','r4','r5']:
    d=json.load(open(r+'.json')); print('==',r); print(d['arguments']['command'][:300]); print(d.get('summary','')[:5000])
"; head -3 $SHELDON_WORKSPACE/wk/named.txt
```
output:
```
== r3
cd $SHELDON_WORKSPACE/wk; for g in sox17a sox17b.1 vegt mix1 gata4 gata6 a2m tbxt myod1 msgn1 chrd.1 gsc nog admp szl ventx1.1 ventx2.2 bmp4 wnt8a sox2 sox3 foxi4.1 krt12.4 foxj1 pax3 snai2 sox10 zic1 msx1 foxd3 actc1 myh6 nkx2-5 hba1 tal1 gata1 spib mpo nphs1 pax8 pax2 rax pax6 en2 egr2 hoxb9 neuro
sox17a         187      31    5548    2257    2482    1304   25191   19860    3881    1516
sox17b.1       154      22    1535     343    1124     458    7548    7082    1901     581
vegt          6451    1052   69899   29299   62929   53587   86377   64681   71872   36761
mix1           437      71   10343    3918    8466    8208   17197   15387   10770    6951
gata4          174      22    6175    3620    2337    1986   27036   19981    2251    1296
gata6          314     170    5052    2821    2889    2767   20047   11515    3394    1884
a2m              0       7       0       6       3      10       3       3       1       4
myod1            1       0       4       5       4       7       0       2       3       5
msgn1            0       1      20      22     123     206     115     137     222     192
gsc             35       9    5817    4813     706     519    2872    3121     115      41
nog             64       6    1500     656     206      42    1491     538      74       4
admp            93       7    4832    4140     804     452    7904    3204     316      45
szl            557     626      15      11     191     748     449     491     886    2274
ventx1.1  
... [14528 more chars in r14.json]
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE; for f in $SHELDON_RETRIEVALS/r{5,6,7}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][:800]);print(d['summary'][-3500:])"; done
```
output:
```
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb030/r5.json
cd $SHELDON_WORKSPACE/wk; for g in t t2 tbxt chrd chrd.1 myf5 nodal nodal1 nodal3.1 nodal5 nodal6 sia1 sia2 foxa4 lhx1 otx2 cer1 dkk1 frzb fst wnt11b bix1.1 eomes ventx3.2 evx1 tbx6 tfap2a dlx5 grhl3 lefty xk81a1 krt12.4 sox17b.2 ventx1.2 fgf8 wnt8b; do awk -v g=$g '$1==g{printf "%-10s",$1; for(i=3;i<=12;i++) printf "%8.0f",$i; print ""}' named.txt; done; awk '$1 ~ /^(t|tbxt|bra|krt12|nodal|chrd|xk81)/ {print $1}' named.txt | sort -u | tr '\n' ' ' | head -c 2000
165      85    2352    1286      46       7
frzb           142      25   12364    8587    2847    1756   25097   14063    1884     564
fst              4       1     221     263      19       5     116      58      10       0
wnt11b         386      39    3195    1280    2986    1879    2968    1872    3419    1167
bix1.1         103      23    3281     819    3152    1919    8542    8613    3935    1738
eomes          779     135   25077   11218   16746   13088   22982   10378   19983    9643
ventx3.2        56      53      66       6     509     490    3077    2917    1447    1122
evx1            13       8      15       5     157     237     273     150     526     407
tfap2a       14116   13628    1715    1377    5241   10267    1192     594    8778    9805
dlx5          2782    2627     175     151     501    1172     103      31     956    1364
grhl3        16370   10102    3171    1053    6528    6574     647     1
... [6167 more chars in r15.json]
```
### r16 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; head -2 named.txt | cut -c1-300; wc -l named.txt; python3 -c "import numpy, scipy; print(scipy.__version__)"
```
output:
```
gene	id	T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
26551 named.txt
1.18.1
```
### r17 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for r in ['r5']:
    d=json.load(open(r+'.json')); print(d.get('summary','')[:6000])
"; cat $SHELDON_WORKSPACE/wk/map.txt | head -3; wc -l $SHELDON_WORKSPACE/wk/*.txt
```
output:
```
t             1122     296   18643   11371   25697   25033    5605    3866   28552   16956
t2               7       5     377     657     350     437      32      16     194      59
chrd           226      39   32309   18467    4596    2742   10938    4863     551      31
myf5            26       6     752     461     713     783     114      38     328      56
nodal            3       3     303     123     254     146     716     889     375     142
nodal1           9       1     574     233     297     140     974     705     355      77
nodal3.1        11       2     284     315      20      13     364     233       2       0
nodal5           0       0       0       6       0       0      74     149       3       0
nodal6           8       0      74      14     211      27    1173     832     236      31
sia1             7       0     280     181      39       8     526     230      19       3
sia2             2       0      16       3      10       0     122      46       5       0
foxa4          345      50   29011   15873   13163    9561   25690   16574   10344    3703
lhx1           127      13    7189    4686    2701    2461    5725    4051    1715     742
otx2           798     839   12528    7548    2159    1674   12643    6783     423     109
cer1            28      16    2990    2160     909     829    5173    4533     453     140
dkk1            25       3    1279     894     165      85    2352    1286      46       7
frzb           142      25   12364    8587  
... [3746 more chars in r17.json]
```
### r18 (ok=True)
```
mkdir -p $SHELDON_WORKSPACE/wk/h2; cd $SHELDON_WORKSPACE/wk/h2; cat > nnls.py <<'EOF'
import numpy as np, pandas as pd
from scipy.optimize import nnls
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float)
X.index=d['gene']+'|'+d['id']
cpm=X/X.sum()*1e6
print('libsizes',(X.sum()/1e6).round(2).to_dict())
keep=(cpm>5).sum(axis=1)>=2
cpm=cpm[keep]; print('genes kept',keep.sum())
T=['T1','T2','T3','T4','T5']
def fit(target, comps, rep, space='lin'):
    y=cpm[f'{target}rep{rep}'].values
    A=cpm[[f'{c}rep{rep}' for c in comps]].values
    w,_=nnls(A,y)
    yhat=A@w
    lr=np.log2(y+1)-np.log2(yhat+1)
    return w, lr
def repnoise(t):
    return np.log2(cpm[f'{t}rep1']+1)-np.log2(cpm[f'{t}rep2']+1)
print('\nTarget  rep  weights  sd(log2 resid)  frac|resid|>1')
for t in T:
    comps=[c for c in T if c!=t]
    for rep in (1,2):
        w,lr=fit(t,comps,rep)
        print(t,rep,dict(zip(comps,w.round(3))),'sd=%.3f'%lr.std(),'f>1=%.3f'%(np.abs(lr)>1).mean(), 'f>2=%.4f'%(np.abs(lr)>2).mean())
print('\nreplicate noise (rep1 vs rep2, log2cpm) per tissue')
for t in T:
    r=repnoise(t); print(t,'sd=%.3f'%r.std(),'f>1=%.3f'%(np.abs(r)>1).mean(),'f>2=%.4f'%(np.abs(r)>2).mean())
# cross-rep fits: T3rep2 from rep1 components? also restricted T2+T5 only
print('\nT3 from T2+T5 only')
for rep in (1,2):
    w,lr=fit('T3',['T2','T5'],rep); print(rep,w.round(3),'sd=%.3f'%lr.std(),'f>1=%.3f'%(np.abs(lr)>1).mean())
print('T3 from T1+T2+T4+T5 using mean of reps')
EOF
python3 nnls.py
```
output:
```
libsizes {'T1rep1': 27.13, 'T1rep2': 15.03, 'T2rep1': 29.17, 'T2rep2': 14.63, 'T3rep1': 27.35, 'T3rep2': 26.34, 'T4rep1': 28.4, 'T4rep2': 16.56, 'T5rep1': 27.55, 'T5rep2': 16.59}
genes kept 10632

Target  rep  weights  sd(log2 resid)  frac|resid|>1
T1 1 {'T2': np.float64(0.0), 'T3': np.float64(0.338), 'T4': np.float64(0.0), 'T5': np.float64(0.703)} sd=0.520 f>1=0.043 f>2=0.0187
T1 2 {'T2': np.float64(0.023), 'T3': np.float64(0.977), 'T4': np.float64(0.0), 'T5': np.float64(0.0)} sd=0.564 f>1=0.042 f>2=0.0186
T2 1 {'T1': np.float64(0.0), 'T3': np.float64(0.45), 'T4': np.float64(0.006), 'T5': np.float64(0.573)} sd=0.306 f>1=0.015 f>2=0.0047
T2 2 {'T1': np.float64(0.289), 'T3': np.float64(0.523), 'T4': np.float64(0.309), 'T5': np.float64(0.0)} sd=0.475 f>1=0.050 f>2=0.0096
T3 1 {'T1': np.float64(0.068), 'T2': np.float64(0.262), 'T4': np.float64(0.042), 'T5': np.float64(0.605)} sd=0.211 f>1=0.004 f>2=0.0004
T3 2 {'T1': np.float64(0.12), 'T2': np.float64(0.133), 'T4': np.float64(0.0), 'T5': np.float64(0.788)} sd=0.185 f>1=0.005 f>2=0.0006
T4 1 {'T1': np.float64(0.0), 'T2': np.float64(0.041), 'T3': np.float64(0.436), 'T5': np.float64(0.369)} sd=0.690 f>1=0.125 f>2=0.0274
T4 2 {'T1': np.float64(0.0), 'T2': np.float64(0.241), 'T3': np.float64(0.0), 'T5': np.float64(0.551)} sd=0.831 f>1=0.218 f>2=0.0411
T5 1 {'T1': np.float64(0.105), 'T2': np.float64(0.311), 'T3': np.float64(0.546), 'T4': np.float64(0.041)} sd=0.245 f>1=0.009 f>2=0.0024
T5 2 {'T1': np.float64(0.028), 'T2': np.float64(0
... [430 more chars in r18.json]
```
### r19 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; head -2 named.txt; python3 -c "import numpy,scipy,pandas;print('ok')"
```
output:
```
gene	id	T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
ok
```
### r20 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; head -2 named.txt; head -2 map.txt; wc -l named.txt; awk 'NR>1{for(i=3;i<=12;i++)s[i]+=$i}END{for(i=3;i<=12;i++)printf "%.0f ",s[i];print ""}' named.txt
```
output:
```
gene	id	T1rep1	T1rep2	T2rep1	T2rep2	T3rep1	T3rep2	T4rep1	T4rep2	T5rep1	T5rep2
Xetrov90000001m.g	Xetrov90000001m.g	0	0	0	0	0	0	0	0	0	0
Xetrov90000001m.g	Xetrov90000001m.g
Xetrov90000002m.g	Xetrov90000002m.g
26551 named.txt
27126407 15030188 29166548 14634582 27352329 26335531 28403752 16561057 27551768 16588622
```
### r21 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; cat > mix.py <<'EOF'
import pandas as pd, numpy as np
from scipy.optimize import nnls
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
d=d.groupby(level=0).sum()
cpm=d/d.sum()*1e6
T=['T1','T2','T3','T4','T5']
for rep in ['rep1','rep2']:
    c=cpm[[t+rep for t in T]]
    c.columns=T
    # informative genes: mean CPM>20 and max/min fold>4
    sel=(c.mean(1)>20)&((c.max(1)+1)/(c.min(1)+1)>4)
    x=c[sel]
    print(rep,'n genes',sel.sum())
    for tgt in T:
        others=[t for t in T if t!=tgt]
        for space in ['lin','sqrt']:
            A=x[others].values; b=x[tgt].values
            if space=='sqrt': 
                # fit linear mixture but evaluate in log space
                pass
            w,_=nnls(A,b)
            pred=A@w
            r=np.corrcoef(np.log2(pred+1),np.log2(b+1))[0,1]
            medlfc=np.median(np.abs(np.log2(pred+1)-np.log2(b+1)))
            break
        print(' ',tgt,'w=',dict(zip(others,np.round(w,2))),'logR=%.3f medAbsLFC=%.3f'%(r,medlfc))
EOF
python3 mix.py
```
output:
```
rep1 n genes 379
  T1 w= {'T2': np.float64(0.0), 'T3': np.float64(0.6), 'T4': np.float64(0.0), 'T5': np.float64(0.0)} logR=0.574 medAbsLFC=1.357
  T2 w= {'T1': np.float64(0.0), 'T3': np.float64(0.89), 'T4': np.float64(0.16), 'T5': np.float64(0.0)} logR=0.868 medAbsLFC=0.483
  T3 w= {'T1': np.float64(0.06), 'T2': np.float64(0.23), 'T4': np.float64(0.0), 'T5': np.float64(0.65)} logR=0.982 medAbsLFC=0.165
  T4 w= {'T1': np.float64(0.0), 'T2': np.float64(0.93), 'T3': np.float64(0.0), 'T5': np.float64(0.27)} logR=0.428 medAbsLFC=1.709
  T5 w= {'T1': np.float64(0.0), 'T2': np.float64(0.0), 'T3': np.float64(1.03), 'T4': np.float64(0.03)} logR=0.942 medAbsLFC=0.217
rep2 n genes 486
  T1 w= {'T2': np.float64(0.0), 'T3': np.float64(1.04), 'T4': np.float64(0.0), 'T5': np.float64(0.0)} logR=0.643 medAbsLFC=0.813
  T2 w= {'T1': np.float64(0.25), 'T3': np.float64(1.32), 'T4': np.float64(0.37), 'T5': np.float64(0.0)} logR=0.761 medAbsLFC=1.183
  T3 w= {'T1': np.float64(0.08), 'T2': np.float64(0.14), 'T4': np.float64(0.0), 'T5': np.float64(0.77)} logR=0.971 medAbsLFC=0.205
  T4 w= {'T1': np.float64(0.0), 'T2': np.float64(0.26), 'T3': np.float64(0.0), 'T5': np.float64(0.72)} logR=0.330 medAbsLFC=1.873
  T5 w= {'T1': np.float64(0.0), 'T2': np.float64(0.0), 'T3': np.float64(0.79), 'T4': np.float64(0.03)} logR=0.917 medAbsLFC=0.348

[stderr]
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb030/wk/mix.py:11: Pandas4Warning: Starting with pandas version 4.0 all arg
... [573 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; cat > cpm.py <<'EOF'
import pandas as pd, numpy as np
d=pd.read_csv('named.txt',sep='\t')
d=d.groupby('gene').sum(numeric_only=True)
cpm=d/d.sum()*1e6
cpm.to_csv('cpm.tsv',sep='\t')
m=pd.DataFrame({t:cpm[[t+'rep1',t+'rep2']].mean(1) for t in ['T1','T2','T3','T4','T5']})
m.to_csv('cpm_mean.tsv',sep='\t')
dorsal=['chrd','gsc','nog','admp','sia1','sia2','cer1','dkk1','frzb','hhex','otx2','nodal3.1','nodal5','nodal6','fst','lhx1','foxa4','shh']
ventral=['szl','ventx1.1','ventx1.2','ventx2.2','ventx3.2','bmp4','bmp7.1','wnt8a','msx1','msx2','evx1','cdx1','cdx2','cdx4','tbx6','hoxa1','mixer','sox17a','sox17b.1','nanos1','dazl','vegt','gata4','bix1.1']
for g in dorsal+ventral:
    if g in m.index: print(f"{g:10s}"+''.join(f"{v:9.1f}" for v in m.loc[g])+ f"   T4/T2={m.loc[g,'T4']/(m.loc[g,'T2']+.1):6.2f} T4/T5={m.loc[g,'T4']/(m.loc[g,'T5']+.1):6.2f}")
EOF
python3 cpm.py
```
output:
```
chrd            5.5   1184.8    136.1    339.4     10.9   T4/T2=  0.29 T4/T5= 30.77
gsc             0.9    264.1     22.8    144.8      3.3   T4/T2=  0.55 T4/T5= 42.30
nog             1.4     48.1      4.6     42.5      1.5   T4/T2=  0.88 T4/T5= 27.18
admp            1.9    224.3     23.3    235.9      7.1   T4/T2=  1.05 T4/T5= 32.80
sia1            0.1     11.0      0.9     16.2      0.4   T4/T2=  1.46 T4/T5= 30.72
sia2            0.0      0.4      0.2      3.5      0.1   T4/T2=  7.41 T4/T5= 17.83
cer1            1.1    125.1     32.4    227.9     12.4   T4/T2=  1.82 T4/T5= 18.19
dkk1            0.6     52.5      4.6     80.2      1.0   T4/T2=  1.53 T4/T5= 70.03
frzb            3.4    505.4     85.4    866.4     51.2   T4/T2=  1.71 T4/T5= 16.89
hhex            2.0    168.2     23.5    310.3     11.6   T4/T2=  1.84 T4/T5= 26.63
otx2           42.6    472.7     71.3    427.3     11.0   T4/T2=  0.90 T4/T5= 38.66
nodal3.1        0.3     15.6      0.6     13.5      0.0   T4/T2=  0.86 T4/T5=100.56
nodal5          0.0      0.2      0.0      5.8      0.1   T4/T2= 18.39 T4/T5= 36.55
nodal6          0.1      1.7      4.4     45.8      5.2   T4/T2= 24.78 T4/T5=  8.61
fst             0.1     12.8      0.4      3.8      0.2   T4/T2=  0.29 T4/T5= 13.48
lhx1            2.8    283.3     96.1    223.1     53.5   T4/T2=  0.79 T4/T5=  4.16
foxa4           8.0   1039.6    422.1    952.6    299.3   T4/T2=  0.92 T4/T5=  3.18
shh             0.0      3.5      0.4      0.3      0.1   T4/T2=  0.08 T
... [2236 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; cat > out.py <<'EOF'
import pandas as pd, numpy as np
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
d=d.groupby(level=0).sum()
cpm=d/d.sum()*1e6
T=['T1','T2','T3','T4','T5']
res={}
for rep in ['rep1','rep2']:
    c=cpm[[t+rep for t in T]]; c.columns=T
    l=np.log2(c+1)
    res[rep]=l['T3']-l[['T1','T2','T4','T5']].max(axis=1)
    res[rep+'mz']=l['T3']-l[['T2','T5']].max(axis=1)
r=pd.DataFrame(res)
m=cpm.mean(axis=1)
ok=(cpm[['T3rep1','T3rep2']].min(axis=1)>10)
print('T3 above all others both reps (>0.58 log2):',((r.rep1>0.58)&(r.rep2>0.58)&ok).sum())
print('T3 above T2 and T5 both reps (>0.58):',((r.rep1mz>0.58)&(r.rep2mz>0.58)&ok).sum())
x=r[ok&(r.rep1mz>0.58)&(r.rep2mz>0.58)].sort_values('rep1mz',ascending=False)
print(x.head(30).round(2))
print(cpm.loc[x.head(15).index].round(0))
# controls: same metric for T2 vs (T3,T4) and T5 vs (T3,T1)
for tgt,oth in [('T5',['T3','T1']),('T2',['T3','T4']),('T1',['T3','T5'])]:
    n=0
    v=[]
    for rep in ['rep1','rep2']:
        l=np.log2(cpm[[t+rep for t in T]]+1); l.columns=T
        v.append(l[tgt]-l[oth].max(axis=1))
    ok2=cpm[[tgt+'rep1',tgt+'rep2']].min(axis=1)>10
    print(tgt,'above',oth,((v[0]>0.58)&(v[1]>0.58)&ok2).sum())
EOF
python3 out.py
```
output:
```
T3 above all others both reps (>0.58 log2): 0
T3 above T2 and T5 both reps (>0.58): 0
Empty DataFrame
Columns: [rep1, rep1mz, rep2, rep2mz]
Index: []
Empty DataFrame
Columns: [T1rep1, T1rep2, T2rep1, T2rep2, T3rep1, T3rep2, T4rep1, T4rep2, T5rep1, T5rep2]
Index: []
T5 above ['T3', 'T1'] 16
T2 above ['T3', 'T4'] 28
T1 above ['T3', 'T5'] 134
```
### r24 (ok=True)
```
cd $SHELDON_WORKSPACE/wk/h2; cat > spec.py <<'EOF'
import numpy as np, pandas as pd
from scipy.optimize import nnls
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float); X.index=d['gene']+'|'+d['id']
cpm=X/X.sum()*1e6
cpm=cpm[(cpm>5).sum(axis=1)>=2]
T=['T1','T2','T3','T4','T5']
print('Spearman corr of log cpm'); print(np.log2(cpm+1).corr().round(3))
for thr in (1.5,2,3):
  out=[]
  for t in T:
    ok=np.ones(len(cpm),bool)
    for rep in (1,2):
        y=cpm[f'{t}rep{rep}']; o=cpm[[f'{c}rep{rep}' for c in T if c!=t]].max(axis=1)
        ok&=((y+1)/(o+1)>thr)&(y>10)
    out.append((t,ok.sum()))
  print('genes peaking uniquely, both reps, ratio>',thr,out)
# T3 genes above best mixture, both reps
res={}
for rep in (1,2):
    y=cpm[f'T3rep{rep}'].values; A=cpm[[f'{c}rep{rep}' for c in T if c!='T3']].values
    w,_=nnls(A,y); res[rep]=np.log2(y+1)-np.log2(A@w+1)
r=pd.DataFrame(res,index=cpm.index)
r['min']=r.min(axis=1)
top=r.sort_values('min',ascending=False).head(25)
print(top.round(2))
print(cpm.loc[top.index[:15]].round(0).astype(int).to_string())
# T3 ratio over max others, top genes
for rep in (1,2):
    pass
EOF
python3 spec.py
```
output:
```
Spearman corr of log cpm
        T1rep1  T1rep2  T2rep1  T2rep2  ...  T4rep1  T4rep2  T5rep1  T5rep2
T1rep1   1.000   0.934   0.952   0.885  ...   0.861   0.791   0.964   0.909
T1rep2   0.934   1.000   0.881   0.939  ...   0.769   0.824   0.886   0.958
T2rep1   0.952   0.881   1.000   0.924  ...   0.931   0.864   0.983   0.916
T2rep2   0.885   0.939   0.924   1.000  ...   0.821   0.886   0.898   0.963
T3rep1   0.963   0.888   0.988   0.908  ...   0.930   0.860   0.993   0.924
T3rep2   0.910   0.963   0.923   0.981  ...   0.828   0.896   0.923   0.991
T4rep1   0.861   0.769   0.931   0.821  ...   1.000   0.910   0.933   0.842
T4rep2   0.791   0.824   0.864   0.886  ...   0.910   1.000   0.860   0.908
T5rep1   0.964   0.886   0.983   0.898  ...   0.933   0.860   1.000   0.928
T5rep2   0.909   0.958   0.916   0.963  ...   0.842   0.908   0.928   1.000

[10 rows x 10 columns]
genes peaking uniquely, both reps, ratio> 1.5 [('T1', np.int64(106)), ('T2', np.int64(18)), ('T3', np.int64(0)), ('T4', np.int64(771)), ('T5', np.int64(6))]
genes peaking uniquely, both reps, ratio> 2 [('T1', np.int64(51)), ('T2', np.int64(7)), ('T3', np.int64(0)), ('T4', np.int64(321)), ('T5', np.int64(1))]
genes peaking uniquely, both reps, ratio> 3 [('T1', np.int64(16)), ('T2', np.int64(1)), ('T3', np.int64(0)), ('T4', np.int64(121)), ('T5', np.int64(0))]
                                        1     2   min
LOC101731234|Xetrov90006485m.g       1.26  0.90  0.90
myf5|Xetrov90007873m.g               0.83  1
... [3107 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '{print NF}' GeneExpression_tropicalis.txt | sort | uniq -c | head; cut -f4 GeneExpression_tropicalis.txt | tr ',' '\n' | sed 's/^ *//' | sort | uniq -c | sort -k1nr | grep -iE "organizer|marginal|animal|vegetal|endoderm|ectoderm|mesoderm|blastopore|lip|germ" | head -40; cut -f7 GeneExpression_tropicalis.txt | sort | uniq -c | sort -k1nr | head
```
output:
```
146171 12
    153 0000050 mesoderm
    152 0000042 neuroectoderm
    105 0000311 lateral plate mesoderm
     99 0000057 presomitic mesoderm
     79 XAO0000072 dorsal marginal zone
     78 0000259 paraxial mesoderm
     75 0000090 endoderm
     64 0000001 ectoderm
     62 XAO0000090 endoderm
     59 XAO0000068 marginal zone
     56 XAO0000001 ectoderm
     50 XAO0000202 animal hemisphere
     49 XAO0000050 mesoderm
     45 0004092 preplacodal ectoderm
     44 0000068 marginal zone
     43 0000088 upper blastopore lip
     43 XAO0000086 ciliary marginal zone
     34 0000085 intermediate mesoderm
     34 XAO0000036 animal cap
     33 XAO0000071 dorso-lateral marginal zone
     26 0003044 endomesoderm
     22 0000070 ventro-lateral marginal zone
     19 0000074 involuting marginal zone
     18 0000069 ventral marginal zone
     18 XAO0000057 presomitic mesoderm
     18 XAO0000259 paraxial mesoderm
     16 0000053 head mesoderm
     16 XAO0000205 axial mesoderm
     16 XAO0000311 lateral plate mesoderm
     15 0000072 dorsal marginal zone
     15 XAO0000083 involuted dorsal mesoderm
     15 XAO0000088 upper blastopore lip
     13 0000083 involuted dorsal mesoderm
     12 0004091 non-neural ectoderm
     12 XAO0000069 ventral marginal zone
     12 XAO0000297 animal
     11 0000200 animal blastomere
     11 XAO0000078 blastopore lip
     11 XAO0000235 cardiac mesoderm
     10 0000276 splanchnic layer of lateral plate mesoderm
 141079 cDNA Library/EST
   4890 in situ hybridization
  
... [41 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; cat > nnls.py <<'EOF'
import pandas as pd, numpy as np
from scipy.optimize import nnls
m=pd.read_csv('cpm_mean.tsv',sep='\t',index_col=0)
c=pd.read_csv('cpm.tsv',sep='\t',index_col=0)
expr=m[(m[['T2','T5']].max(1)>20)]
lfc=np.log2((expr.T2+1)/(expr.T5+1))
for thr in [2,3]:
    D=expr[lfc>thr]; V=expr[lfc<-thr]
    print('thr',thr,'nD',len(D),'nV',len(V))
    # fraction of dorsal-specific vs ventral-specific gene expression in each sample, relative to T2 / T5
    for t in ['T1','T3','T4']:
        rD=np.median(D[t]/D['T2']); rV=np.median(V[t]/V['T5'])
        print(f"  {t}: median(T/T2) over dorsal genes={rD:.2f}; median(T/T5) over ventral genes={rV:.2f}")
    G=pd.concat([D,V])
    for t in ['T3','T4']:
      for reps in [t+'rep1',t+'rep2']:
        A=np.log2(G[['T2','T5']].values+1); 
        x,r=nnls(G[['T2','T5']].values,G[t].values if reps is None else c.loc[G.index,reps].values)
        print('  NNLS linear',reps,'coef T2,T5=',np.round(x,2))
    print('  ventral genes in T4 (sorted by T4/T5):')
    vv=V.assign(r=V.T4/V.T5).sort_values('r')
    print(vv[['T1','T2','T3','T4','T5','r']].round(1).to_string()) if thr==3 else None
EOF
python3 nnls.py 2>&1 | head -120
```
output:
```
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb030/wk/nnls.py:5: Pandas4Warning: Starting with pandas version 4.0 all arguments of max will be keyword-only.
  expr=m[(m[['T2','T5']].max(1)>20)]
thr 2 nD 42 nV 17
  T1: median(T/T2) over dorsal genes=0.05; median(T/T5) over ventral genes=0.25
  T3: median(T/T2) over dorsal genes=0.23; median(T/T5) over ventral genes=0.54
  T4: median(T/T2) over dorsal genes=0.57; median(T/T5) over ventral genes=0.40
  NNLS linear T3rep1 coef T2,T5= [0.21 0.44]
  NNLS linear T3rep2 coef T2,T5= [0.18 0.72]
  NNLS linear T4rep1 coef T2,T5= [0.55 0.22]
  NNLS linear T4rep2 coef T2,T5= [0.5  0.39]
  ventral genes in T4 (sorted by T4/T5):
thr 3 nD 22 nV 9
  T1: median(T/T2) over dorsal genes=0.01; median(T/T5) over ventral genes=0.20
  T3: median(T/T2) over dorsal genes=0.14; median(T/T5) over ventral genes=0.43
  T4: median(T/T2) over dorsal genes=0.78; median(T/T5) over ventral genes=0.44
  NNLS linear T3rep1 coef T2,T5= [0.18 0.39]
  NNLS linear T3rep2 coef T2,T5= [0.12 0.56]
  NNLS linear T4rep1 coef T2,T5= [0.62 0.45]
  NNLS linear T4rep2 coef T2,T5= [0.54 0.75]
  ventral genes in T4 (sorted by T4/T5):
             T1    T2     T3     T4     T5    r
gene                                           
szl        31.1   0.6   17.7   22.7   84.6  0.3
bambi     214.9  20.6  129.4   93.5  300.5  0.3
msx1       20.1   3.1   42.8   38.4  100.2  0.4
evx1        0.5   0.4    7.4    9.3   21.8  0.4
ventx1.1   84.1  13.1  157
... [213 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '{print $4}' GeneExpression_tropicalis.txt | tr ',' '\n' | grep -iE "marginal|organizer|lateral|ventral meso|dorsal meso|involuting|blastopore|vegetal|animal" | sort | uniq -c | sort -k1nr | head -40
```
output:
```
105 0000311 lateral plate mesoderm
     79 XAO0000072 dorsal marginal zone
     59 XAO0000068 marginal zone
     50 XAO0000202 animal hemisphere
     44 0000068 marginal zone
     43 0000088 upper blastopore lip
     43 XAO0000086 ciliary marginal zone
     34 XAO0000036 animal cap
     33 XAO0000071 dorso-lateral marginal zone
     22 0000070 ventro-lateral marginal zone
     19 0000074 involuting marginal zone
     18 0000069 ventral marginal zone
     18 XAO0003051 anterior dorsal lateral plate region
     16 0000440 lateral line placode
     16 XAO0000311 lateral plate mesoderm
     15 0000072 dorsal marginal zone
     15 XAO0000083 involuted dorsal mesoderm
     15 XAO0000088 upper blastopore lip
     13 0000083 involuted dorsal mesoderm
     12 XAO0000069 ventral marginal zone
     12 XAO0000297 animal
     11 0000200 animal blastomere
     11 XAO0000078 blastopore lip
     10 0000276 splanchnic layer of lateral plate mesoderm
     10 0004088 animal pole
     10 XAO0000074 involuting marginal zone
     10 XAO0004088 animal pole
      9 0000086 ciliary marginal zone
      9 0000089 lower blastopore lip
      8 0000084 involuted ventral mesoderm
      8 0000281 vegetal yolk mass
      8 XAO0005170 left-right organizer
      7 0000304 lateral
      7 XAO0000200 animal blastomere
      6 0000202 animal hemisphere
      6 0000442 supraorbital lateral line
      6 0003051 anterior dorsal lateral plate region
      6 0004509 dorsal lateral plate mesoderm
      6 0005170 left-r
... [54 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '$7=="in situ hybridization"' GeneExpression_tropicalis.txt > wk/ish.txt; wc -l wk/ish.txt; cut -f4 wk/ish.txt | tr ',' '\n' | sed 's/^ *//;s/XAO//;s/^[0-9]* //' | sort | uniq -c | sort -k1nr | grep -iE "organi|vegetal|germ|pole|blastop|yolk|lip|animal|marginal|endo" ; cut -f5 wk/ish.txt | sort | uniq -c | sort -k2 | head -30
```
output:
```
4890 wk/ish.txt
    135 endoderm
    103 marginal zone
     93 dorsal marginal zone
     57 upper blastopore lip
     56 animal hemisphere
     52 ciliary marginal zone
     36 dorso-lateral marginal zone
     34 animal cap
     30 ventral marginal zone
     29 circumblastoporal collar
     29 involuting marginal zone
     28 endomesoderm
     26 ventro-lateral marginal zone
     20 animal pole
     18 animal blastomere
     17 whole organism
     15 lower blastopore lip
     15 vascular endothelium
     12 animal
     12 blastopore lip
      9 central endoderm
      8 endocardium
      8 left-right organizer
      8 vegetal yolk mass
      7 vegetal hemisphere
      6 blastopore
      6 involuting marginal zone epithelial layer
      5 dorsal endoderm
      5 dorsal endomesoderm
      4 left-right organizer primordium
      4 ventral endoderm
      3 animal cap inner layer
      3 endolymphatic duct
      3 marginal zone (sensu neural)
      3 non-involuting marginal zone
      3 vegetal endoderm
      3 vegetal part
      2 animal cap outer layer
      2 dorsal involuting marginal zone
      2 foregut endoderm
      2 germ cell
      2 hindgut endoderm
      2 pharyngeal endoderm
      2 posterior endoderm
      2 primordial germ cell
      1 anterior endoderm
      1 central vegetal yolk mass
      1 endothelial cell
      1 vegetal
      1 vegetal blastomere
      1 vegetal pole
     12 XAO1000001 NF stage 1
      2 XAO1000006 neurula stage
      9 XAO1000010 juvenile fro
... [896 more chars in r28.json]
```
### r29 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '$5~/stage (9|10|10.25|10.5|11)$/ || $6~/stage (10|10.5|11)$/ {print $4}' GeneExpression_tropicalis.txt | sort | uniq -c | sort -k1nr | head -50; awk -F'\t' '{print $7}' GeneExpression_tropicalis.txt | sort | uniq -c
```
output:
```
27179 XAO0003004 whole organism
    199 unspecified
     40 XAO0000068 marginal zone
     37 XAO0000072 dorsal marginal zone
     16 XAO0000071 dorso-lateral marginal zone
     15 XAO0000072 dorsal marginal zone,0000088 upper blastopore lip
     14 XAO0000050 mesoderm
     13 XAO0000088 upper blastopore lip
     10 XAO0000069 ventral marginal zone
      9 XAO0000001 ectoderm
      9 XAO0000036 animal cap
      9 XAO0000298 dorsal,0000001 ectoderm
      8 XAO0000068 marginal zone,0000050 mesoderm
      7 XAO0000036 animal cap,0000001 ectoderm
      7 XAO0000083 involuted dorsal mesoderm
      7 XAO0000202 animal hemisphere
      6 XAO0000001 ectoderm,0000050 mesoderm
      6 XAO0000072 dorsal marginal zone,0000050 mesoderm
      6 XAO0000298 dorsal
      5 XAO0004088 animal pole
      4 XAO0000070 ventro-lateral marginal zone
      4 XAO0000071 dorso-lateral marginal zone,0000069 ventral marginal zone,0000070 ventro-lateral marginal zone
      4 XAO0000074 involuting marginal zone
      4 XAO0000074 involuting marginal zone,0000068 marginal zone,0000050 mesoderm
      4 XAO0000202 animal hemisphere,0000072 dorsal marginal zone
      4 XAO0000202 animal hemisphere,0000298 dorsal
      4 XAO0000298 dorsal,0000068 marginal zone
      4 XAO0000298 dorsal,0000074 involuting marginal zone
      3 XAO0000071 dorso-lateral marginal zone,0000068 marginal zone
      3 XAO0000078 blastopore lip
      3 XAO0000090 endoderm,0000088 upper blastopore lip,0000281 vegetal yolk mass
      3 XAO
... [1220 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; for t in "dorso-lateral marginal zone" "ventro-lateral marginal zone" "ventral marginal zone" "dorsal marginal zone" "lateral"; do echo "== $t"; awk -F'\t' -v t="$t" '{n=split($4,a,","); for(i=1;i<=n;i++){s=a[i]; sub(/^ *(XAO)?[0-9]+ /,"",s); if(s==t) print $2}}' GeneExpression_tropicalis.txt | sort -u | tr '\n' ' '; echo; done
```
output:
```
== dorso-lateral marginal zone
aplnr atosa cdx1 cdx4 dnal4 dnali1 foxj1 gpr143l hoxd1 kmt5b myf5 myod1 pdss2 sccpdh stk17a tbx6 tbxt tcaf1 vegt ventx1.2 znf670 
== ventro-lateral marginal zone
aplnr bmp4 cdx1 cdx4 hoxd1 mespb mfge8 msgn1 msx1 myf5 myod1 nipbl szl tbxt vegt ventx1.2 ventx2.2 ventx3 wnt8a 
== ventral marginal zone
aplnr bix1 bmp4 cdx1 cdx4 foxa1 mespb msgn1 msx1 msx2 myf5 rasl11b szl tbxt trim29 vegt ventx1.2 ventx3 wnt8a 
== dorsal marginal zone
angptl4 arhgef3 bix1 bmp2 cdc42ep3 cer1 chrd clk2 cpe ctnnb1 dkk1 dnal1 efemp2 eomes fgfr4 foxa1 foxd3 foxd4l1 foxj1 fsaf1 fst fzd7 gdf3 gna13 gnai2 gnaq gnas gsc hoxd1 id3 itpkb iws1 katnal2 kcnh6 mmp14 ndrg1 nodal nodal1 nodal3 nog not otx2 pacrg pla2g7 pls3 ptprk shh sia1 slc5a8 smarce1 tbxt tfdp2 tp53 vangl2 vegt zc4h2 zgpat zic3 znrf3 
== lateral
elavl3 gsx2 irx3 lbx1 lhx1 nanos1 neurog2
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '$7=="in situ hybridization" && ($4~/vegetal|endoderm|ventral|dorsal/) && ($5~/stage (8|9|10|10.25|10.5|11|11.5|12)$/) {print $2"\t"$4"\t"$5}' GeneExpression_tropicalis.txt | sort -u > wk/ish_gast.txt; wc -l wk/ish_gast.txt; cut -f2 wk/ish_gast.txt | tr ',' '\n' | sed 's/^XAO//;s/^ *//' | sort | uniq -c | sort -k1nr | head -40
```
output:
```
225 wk/ish_gast.txt
     81 0000072 dorsal marginal zone
     53 0000298 dorsal
     43 0000090 endoderm
     37 0000050 mesoderm
     27 0000068 marginal zone
     27 0000088 upper blastopore lip
     26 0000069 ventral marginal zone
     23 0000001 ectoderm
     23 0000083 involuted dorsal mesoderm
     18 0003044 endomesoderm
     17 0000070 ventro-lateral marginal zone
     12 0000074 involuting marginal zone
     10 0000084 involuted ventral mesoderm
      9 0000071 dorso-lateral marginal zone
      8 0000202 animal hemisphere
      7 0000207 blastocoel roof
      7 0000281 vegetal yolk mass
      6 0000089 lower blastopore lip
      6 0000294 blastocoel
      6 0000301 deep
      5 0000295 central endoderm
      5 0005304 dorsal endomesoderm
      4 0000205 axial mesoderm
      4 0000299 ventral
      4 0004462 dorsal endoderm
      4 0005301 ventral endoderm
      3 0000036 animal cap
      3 0000042 neuroectoderm
      3 0000224 vegetal part
      3 0000300 superficial
      3 0004066 vegetal endoderm
      3 early involuting
      2 0000076 involuting marginal zone epithelial layer
      2 0000078 blastopore lip
      2 0000082 circumblastoporal collar
      2 0000113 embryo
      2 0000208 blastopore
      2 0003056 anterior
      2 0004406 presumptive axial mesoderm
      2 0004473 ventral mesoderm
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF'
import pandas as pd
m=pd.read_csv('cpm_mean.tsv',sep='\t',index_col=0)
rows=[l.rstrip('\n').split('\t') for l in open('ish_gast.txt')]
for key in ['ventral endoderm','dorsal endoderm','vegetal yolk mass','vegetal endoderm','central endoderm','dorsal endomesoderm','ventral marginal zone','ventro-lateral marginal zone','involuted ventral mesoderm']:
    gs=sorted({r[0] for r in rows if key in r[1]})
    print('==',key)
    for g in gs:
        if g in m.index: print(f"   {g:12s}"+''.join(f"{v:9.1f}" for v in m.loc[g]))
        else: print('   ',g,'NA')
EOF
```
output:
```
== ventral endoderm
   sox17a            4.5    172.2     70.1   1043.0    116.1
    sox17b NA
    ventx3 NA
== dorsal endoderm
   dkk1              0.6     52.5      4.6     80.2      1.0
   gdf3              6.9    150.5    148.1    497.6    167.7
    nodal3 NA
   six1              0.1      1.9      0.7      6.1      0.6
== vegetal yolk mass
   cer1              1.1    125.1     32.4    227.9     12.4
   gata6            11.4    183.0    105.3    700.5    118.4
   mixer            19.9    964.5    665.1   3008.6    912.9
   otx1             59.1     48.8     13.5    119.3      9.0
   sox17a            4.5    172.2     70.1   1043.0    116.1
== vegetal endoderm
    kdm6b NA
    sox17b NA
== central endoderm
   gdf3              6.9    150.5    148.1    497.6    167.7
   hnf1b             0.1      4.3      2.4     74.9      3.4
   osr1              2.1     45.1     26.7    109.2     23.3
   sox17a            4.5    172.2     70.1   1043.0    116.1
    sox17b NA
== dorsal endomesoderm
   admp              1.9    224.3     23.3    235.9      7.1
   dkk1              0.6     52.5      4.6     80.2      1.0
   osr1              2.1     45.1     26.7    109.2     23.3
   otx2             42.6    472.7     71.3    427.3     11.0
   six1              0.1      1.9      0.7      6.1      0.6
== ventral marginal zone
   aplnr           111.0    177.5    265.0    147.3    256.7
    bix1 NA
   bmp4            184.3     53.4    107.5    100.1    142.7
   cdx1              8.6     12.8    
... [2175 more chars in r32.json]
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; cat > enr.py <<'EOF'
import pandas as pd, numpy as np, re
from scipy.stats import hypergeom
ish=pd.read_csv('ish.txt',sep='\t',header=None)
def stnum(s):
    m=re.search(r'NF stage (\d+(\.\d+)?)',str(s)); return float(m.group(1)) if m else 99
ish['st']=ish[4].map(stnum)
e=ish[(ish.st>=8)&(ish.st<=12.5)]
cats={'ECT':['animal hemisphere','animal cap','animal pole','animal blastomere','animal','animal cap inner layer','animal cap outer layer','ectoderm'],
'DOR':['dorsal marginal zone','upper blastopore lip','dorsal involuting marginal zone','dorsal endomesoderm','involuted dorsal mesoderm'],
'VEN':['ventral marginal zone','ventro-lateral marginal zone','lower blastopore lip'],
'DL':['dorso-lateral marginal zone'],
'VEG':['endoderm','vegetal yolk mass','vegetal hemisphere','central endoderm','vegetal endoderm','vegetal part','vegetal','vegetal pole','vegetal blastomere','dorsal endoderm','ventral endoderm','central vegetal yolk mass','endomesoderm'],
'MZ':['marginal zone','circumblastoporal collar','involuting marginal zone']}
gs={k:set() for k in cats}
for _,r in e.iterrows():
    terms=[re.sub(r'^XAO\d+ ','',t.strip()) for t in str(r[3]).split(',')]
    for k,v in cats.items():
        if any(t in v for t in terms): gs[k].add(str(r[1]).lower())
for k in gs: print(k,len(gs[k]))
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
d.index=d.index.str.lower(); d=d.groupby(level=0).sum()
cpm=d/d.sum()*1e6
T=['T1','T2','T3','T4','T5']
m=pd.DataFrame({t:np.log2(cpm[[t+'rep1',t+'rep2']]+1).mean(axis=1) for t in T})
expr=cpm.max(axis=1)>5
m=m[expr]
univ=set(m.index)&set().union(*gs.values())
print('universe annotated',len(univ))
for t in T:
    fc=m[t]-m.drop(columns=t).mean(axis=1)
    top=set(fc.sort_values(ascending=False).index[:150])&univ
    out=[]
    for k in gs:
        g=gs[k]&univ; x=len(top&g)
        p=hypergeom.sf(x-1,len(univ),len(g),len(top))
        out.append(f'{k}:{x}/{len(g)} p={p:.1e}')
    print(t,len(top),' '.join(out))
    print('   e.g.',sorted(top)[:40])
EOF
python3 enr.py
```
output:
```
ECT 73
DOR 60
VEN 12
DL 19
VEG 21
MZ 44
universe annotated 136
T1 5 ECT:4/47 p=4.8e-02 DOR:0/39 p=1.0e+00 VEN:1/12 p=3.7e-01 DL:0/12 p=1.0e+00 VEG:0/15 p=1.0e+00 MZ:0/34 p=1.0e+00
   e.g. ['dlx5', 'foxi1', 'lhx5', 'tfap2a', 'trim29']
T2 23 ECT:3/47 p=1.0e+00 DOR:15/39 p=6.6e-05 VEN:0/12 p=1.0e+00 DL:2/12 p=6.4e-01 VEG:3/15 p=4.8e-01 MZ:5/34 p=7.4e-01
   e.g. ['admp', 'cer1', 'chrd', 'cpe', 'dkk1', 'fgf20', 'fgf8', 'foxa4', 'foxj1', 'fst', 'gata4', 'gsc', 'hhex', 'lhx5', 'mmp14', 'myf5', 'nodal1', 'nog', 'otx2', 'plekhg5', 'sia1', 'sox2', 'zic1']
T3 24 ECT:3/47 p=1.0e+00 DOR:2/39 p=1.0e+00 VEN:6/12 p=7.4e-03 DL:6/12 p=7.4e-03 VEG:2/15 p=7.9e-01 MZ:15/34 p=1.6e-05
   e.g. ['aplnr', 'cdx1', 'cdx2', 'cdx4', 'chrd', 'fgf20', 'fgf8', 'foxa4', 'hoxd1', 'lhx5', 'mespb', 'mix1', 'msgn1', 'msx1', 'myf5', 'pnhd', 'rasl11b', 'sox2', 'tcf12', 'vegt', 'ventx1.2', 'wnt11b', 'wnt5b', 'wnt8a']
T4 23 ECT:1/47 p=1.0e+00 DOR:15/39 p=6.6e-05 VEN:1/12 p=9.0e-01 DL:0/12 p=1.0e+00 VEG:10/15 p=4.9e-06 MZ:2/34 p=9.9e-01
   e.g. ['admp', 'cass4', 'cer1', 'chrd', 'dazl', 'dkk1', 'foxa1', 'gata4', 'gdf3', 'gsc', 'hhex', 'hnf1b', 'mixer', 'nodal', 'nodal1', 'nog', 'osr1', 'otx2', 'plekhg5', 'sia1', 'sox17a', 'tbx2', 'wnt8a']
T5 27 ECT:6/47 p=9.6e-01 DOR:2/39 p=1.0e+00 VEN:9/12 p=2.0e-05 DL:5/12 p=6.2e-02 VEG:4/15 p=3.4e-01 MZ:11/34 p=3.5e-02
   e.g. ['aplnr', 'cdx1', 'cdx2', 'cdx4', 'dlx5', 'fgf20', 'fgf8', 'foxi1', 'gdf3', 'hoxd1', 'mespb', 'mix1', 'mixer', 'msgn1', 'msx1', 'msx2', 'pnhd', 'rasl11b', 'sz
... [81 more chars in r33.json]
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE/wk/h2; cat > lat.py <<'EOF'
import numpy as np, pandas as pd
from scipy.optimize import nnls
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float); X.index=d['gene']
X=X.groupby(level=0).sum()
cpm=X/X.sum()*1e6
cpm=cpm[(cpm>5).sum(axis=1)>=2]
T=['T1','T2','T3','T4','T5']
res={}; pred={}
for rep in (1,2):
    y=cpm[f'T3rep{rep}'].values; A=cpm[[f'{c}rep{rep}' for c in T if c!='T3']].values
    w,_=nnls(A,y); res[rep]=pd.Series(np.log2(y+1)-np.log2(A@w+1),index=cpm.index)
r=pd.DataFrame(res)
DL="aplnr cdx1 cdx4 hoxd1 myf5 myod1 tbx6 mespb msgn1 ventx1.2 ventx2.2 msx1 szl wnt8a bmp4 tbxt".split()
DM="chrd gsc cer1 dkk1 nog otx2 sia1 fst foxd3 shh nodal3.1 admp frzb".split()
for name,gs in [('lateral/ventrolat',DL),('dorsal',DM)]:
    gs=[g for g in gs if g in r.index]
    print(name); print(pd.concat([r.loc[gs].round(2), cpm.loc[gs].round(0).astype(int)],axis=1).to_string())
    print('mean resid',r.loc[gs].mean().round(3).to_dict(),' genome-wide sd',r.std().round(3).to_dict())
# percentile of mean residual of DL set vs random sets
rng=np.random.default_rng(0); gs=[g for g in DL if g in r.index]; m=r.loc[gs].mean(axis=1).mean()
null=[r.sample(len(gs),random_state=i).mean(axis=1).mean() for i in range(2000)]
print('DL set mean resid',round(m,3),'empirical p(null>=m)',np.mean(np.array(null)>=m))
EOF
python3 lat.py
```
output:
```
lateral/ventrolat
             1     2  T1rep1  T1rep2  T2rep1  T2rep2  T3rep1  T3rep2  T4rep1  T4rep2  T5rep1  T5rep2
gene                                                                                                
aplnr     0.24  0.37     209      14     236     119     360     170     155     140     369     144
cdx1      0.08 -0.47      13       4      18       7      76      63      34      53     107     110
cdx4      0.14 -0.28      15       4      41      29     110      79       5       3     144     116
hoxd1     0.23  0.19      14       2      24       7      75      49       3       2      93      53
myf5      0.83  1.96       1       0      26      32      26      30       4       2      12       3
mespb    -0.04 -0.08       1       0      20      13      43      46      26      54      63      59
msgn1    -0.18 -0.23       0       0       1       2       4       8       4       8       8      12
ventx1.2 -0.40 -0.90      49      48      14       7     104     114      94     143     209     264
ventx2.2 -0.08 -0.16     162     150     119      92     218     246     107     163     305     309
msx1     -0.56 -0.93      16      25       3       4      38      48      28      49      88     113
szl      -1.51 -1.96      21      42       1       1       7      28      16      30      32     137
wnt8a    -0.25 -0.23       9       2      20       7     127     124     180     297     227     183
bmp4     -0.16 -0.36     169     200      52      54     102     113
... [1648 more chars in r34.json]
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF'
import pandas as pd, numpy as np
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
d=d.groupby(level=0).sum()
print((d.sum()/1e6).round(2).to_dict())
cpm=d/d.sum()*1e6
g=['nanos1','dazl','ddx4','dnd1','grip2','pgat','gdf1','bicc1','trim36','plin2','otx1','hes7.1','hes1','tbx6','msgn1','meis3','foxd5','tbxt','myod1','wnt8a','ventx3.2','ventx3.1','szl','bambi','id3','mespa','hoxa1','hoxb1','hhex','sia1','nodal3.2','foxi1','krt12.4']
g=[x for x in g if x in cpm.index]
print(cpm.loc[g].round(0).astype(int).to_string())
EOF
```
output:
```
{'T1rep1': 27.13, 'T1rep2': 15.03, 'T2rep1': 29.17, 'T2rep2': 14.63, 'T3rep1': 27.35, 'T3rep2': 26.34, 'T4rep1': 28.4, 'T4rep2': 16.56, 'T5rep1': 27.55, 'T5rep2': 16.59}
          T1rep1  T1rep2  T2rep1  T2rep2  T3rep1  T3rep2  T4rep1  T4rep2  T5rep1  T5rep2
gene                                                                                    
nanos1         3       1       4       1       3       1     306     401       4       2
dazl          21      26      24      23      26      25     253     413      22      31
ddx4         153     166     144     170     155     156     148     155     151     155
dnd1          16      17      36      36      38      33     335     448      42      45
grip2          3       1       5       2       4       3     219     222       6       3
gdf1           8       9      21      21      29      30     234     654      34      50
bicc1         24       6      43       8      49      10     865     466      65      21
trim36        67     107      35      57      45      61     112      72      40      53
plin2        224     131     283     164     298     186     580     582     302     215
otx1          50      68      25      73      11      16     123     116      11       7
hes7.1         9      23      12      45       4      13       7       5       3       4
hes1          10       6      21      25      13      10      22      17      12       6
msgn1          0       0       1       2       4       8       4       8       8    
... [1339 more chars in r35.json]
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF'
import pandas as pd, numpy as np
c=pd.read_csv('cpm.tsv',sep='\t',index_col=0)
D=['chrd','gsc','admp','sia1','cer1','dkk1','hhex','frzb']
V=['szl','ventx1.1','ventx1.2','msx1','evx1','bambi']
VE=['ventx3.1','ventx3.2']
for s in c.columns:
    d=np.exp(np.log(c.loc[D,s]+1).mean()); v=np.exp(np.log(c.loc[V,s]+1).mean()); ve=np.exp(np.log(c.loc[VE,s]+1).mean())
    print(f"{s:8s} dorsal_gm={d:7.1f} ventralMZ_gm={v:7.1f} ventx3_gm={ve:7.1f} log2(D/V)={np.log2(d/v):6.2f}")
EOF
```
output:
```
T1rep1   dorsal_gm=    3.2 ventralMZ_gm=   26.7 ventx3_gm=    2.5 log2(D/V)= -3.06
T1rep2   dorsal_gm=    1.8 ventralMZ_gm=   35.2 ventx3_gm=    3.3 log2(D/V)= -4.26
T2rep1   dorsal_gm=  134.6 ventralMZ_gm=    6.0 ventx3_gm=    3.5 log2(D/V)=  4.49
T2rep2   dorsal_gm=  190.1 ventralMZ_gm=    5.2 ventx3_gm=    2.0 log2(D/V)=  5.19
T3rep1   dorsal_gm=   26.8 ventralMZ_gm=   35.6 ventx3_gm=   16.8 log2(D/V)= -0.41
T3rep2   dorsal_gm=   17.4 ventralMZ_gm=   62.3 ventx3_gm=   21.1 log2(D/V)= -1.84
T4rep1   dorsal_gm=  179.5 ventralMZ_gm=   38.2 ventx3_gm=   85.5 log2(D/V)=  2.23
T4rep2   dorsal_gm=  171.6 ventralMZ_gm=   61.2 ventx3_gm=  191.1 log2(D/V)=  1.49
T5rep1   dorsal_gm=   10.2 ventralMZ_gm=   93.9 ventx3_gm=   37.5 log2(D/V)= -3.21
T5rep2   dorsal_gm=    4.6 ventralMZ_gm=  159.2 ventx3_gm=   69.8 log2(D/V)= -5.12
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE/wk/h2; cat > frac.py <<'EOF'
import numpy as np, pandas as pd
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float); X.index=d['gene']+'|'+d['id']
cpm=X/X.sum()*1e6
for rep in (1,2):
    c=lambda t: cpm[f'{t}rep{rep}']
    T1,T2,T3,T4,T5=[c(t) for t in ['T1','T2','T3','T4','T5']]
    dors=(T2>20)&(T2>8*T5)&(T2>8*T1)&(T2>2*T4)
    vent=(T5>20)&(T5>8*T2)&(T5>4*T1)&(T5>4*T4)
    fd=(T3/T2)[dors]; fv=(T3/T5)[vent]
    print(f'rep{rep}: DMZ-specific n={dors.sum()} median T3/T2={fd.median():.3f} IQR {fd.quantile(.25):.3f}-{fd.quantile(.75):.3f}')
    print(f'      VMZ-specific n={vent.sum()} median T3/T5={fv.median():.3f} IQR {fv.quantile(.25):.3f}-{fv.quantile(.75):.3f}')
    print('   dorsal genes:',', '.join(f'{i.split("|")[0]}:{v:.2f}' for i,v in fd.sort_values().items()))
    print('   ventral genes:',', '.join(f'{i.split("|")[0]}:{v:.2f}' for i,v in fv.sort_values().items()))
EOF
python3 frac.py
```
output:
```
rep1: DMZ-specific n=2 median T3/T2=0.222 IQR 0.187-0.257
      VMZ-specific n=0 median T3/T5=nan IQR nan-nan
   dorsal genes: chrd:0.15, foxd3:0.29
   ventral genes: 
rep2: DMZ-specific n=13 median T3/T2=0.173 IQR 0.100-0.318
      VMZ-specific n=0 median T3/T5=nan IQR nan-nan
   dorsal genes: frzb2:0.02, fzd8:0.05, chrd:0.08, trabd2a:0.10, cpe:0.11, gjb2:0.17, cfd:0.17, gli1:0.23, vcan:0.26, foxd3:0.32, t2:0.37, foxb1:0.39, myf5:0.94
   ventral genes:
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF'
import pandas as pd, numpy as np
from scipy.optimize import nnls
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
d=d.groupby(level=0).sum()
cpm=d/d.sum()*1e6
T=['T1','T2','T3','T4','T5']
R={}
for rep in ['rep1','rep2']:
    c=cpm[[t+rep for t in T]]; c.columns=T
    sel=(c.mean(axis=1)>20)&((c.max(axis=1)+1)/(c.min(axis=1)+1)>4)
    x=c[sel]; oth=['T1','T2','T4','T5']
    w,_=nnls(x[oth].values,x['T3'].values)
    pred=c[oth].values@w
    R[rep]=np.log2(c['T3']+1)-np.log2(pred+1)
    R[rep+'_obs']=c['T3']; R[rep+'_pred']=pred
R=pd.DataFrame(R)
ok=(R.rep1_obs>20)&(R.rep2_obs>20)
R['mean']=(R.rep1+R.rep2)/2
r=R[ok].sort_values('mean')
print('top positive residuals (T3 > pool)'); print(r.tail(20).round(2).to_string())
print('top negative'); print(r.head(15).round(2).to_string())
for g in ['myf5','tbx6','msgn1','wnt8a','fgf8','cdx2','t','chrd','gsc','ventx1.1','szl','myod1','hoxd1','foxa4','eomes']:
    if g in R.index: print(g, R.loc[g,['rep1','rep2']].round(2).to_dict())
EOF
```
output:
```
top positive residuals (T3 > pool)
                   rep1  rep1_obs  rep1_pred  rep2  rep2_obs  rep2_pred  mean
gene                                                                         
dennd2c            0.37    104.65      80.88  0.51     98.26      68.90  0.44
irx2               0.29     25.00      20.26  0.59     53.29      35.02  0.44
Xetrov90029410m.g  0.31     53.89      43.23  0.59     39.24      25.76  0.45
LOC100490274       0.57     38.03      25.25  0.33     41.02      32.32  0.45
pfkfb3             0.53    129.56      89.63  0.40    145.85     110.51  0.46
rgs16              0.26     36.40      30.28  0.67     21.53      13.18  0.46
Xetrov90008963m.g  0.56     35.32      23.62  0.37     30.95      23.78  0.46
lrrc8c             0.54     56.45      38.63  0.47    112.70      81.08  0.50
foxc1              0.20     69.75      60.38  0.80     76.28      43.26  0.50
sox2               0.43    218.73     162.44  0.63    339.70     218.70  0.53
zic3               0.37    298.83     230.47  0.73    291.13     174.87  0.55
meis3              0.41     98.27      73.52  0.72     85.16      51.39  0.57
Xetrov90012312m.g  0.81     23.72      13.06  0.34     31.49      24.60  0.58
irx1               0.39     31.12      23.43  0.81     46.36      26.00  0.60
LOC100494294       0.44     49.87      36.61  0.77     56.84      32.87  0.60
zeb2               0.39     74.75      56.91  0.87     42.72      22.92  0.63
zic1               0.47    293.36     212.23  0.84    471.17 
... [2083 more chars in r38.json]
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE/wk/h2; cat > frac2.py <<'EOF'
import numpy as np, pandas as pd
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float); X.index=d['gene']+'|'+d['id']
cpm=X/X.sum()*1e6
for rep in (1,2):
    c=lambda t: cpm[f'{t}rep{rep}']
    T1,T2,T3,T4,T5=[c(t) for t in ['T1','T2','T3','T4','T5']]
    mx=np.maximum(T2,T5)
    sel=(mx>20)&(np.abs(np.log2((T2+1)/(T5+1)))>2)
    f=((T3-T5)/(T2-T5))[sel]
    dh=sel&(T2>T5); vh=sel&(T5>T2)
    fd=f[dh[sel]]; fv=f[vh[sel]]
    print(f'rep{rep}: implied DMZ fraction f=(T3-T5)/(T2-T5)')
    print(f'  dorsal-high genes n={len(fd)} median f={fd.median():.3f} IQR {fd.quantile(.25):.3f}..{fd.quantile(.75):.3f}; frac f>1: {(fd>1).mean():.2f}')
    print(f'  ventral-high genes n={len(fv)} median f={fv.median():.3f} IQR {fv.quantile(.25):.3f}..{fv.quantile(.75):.3f}; frac f<0 (T3>T5): {(fv<0).mean():.2f}')
    # T3 outside range [min,max] of T2,T5 by >1.5x
    out_hi=(T3>1.5*mx)&(T3>20); print('  genes with T3 >1.5x max(T2,T5):',out_hi.sum(), ' vs T5>1.5x max(T2,T3):',((T5>1.5*np.maximum(T2,T3))&(T5>20)).sum(), ' T2>1.5x max(T3,T5):',((T2>1.5*np.maximum(T3,T5))&(T2>20)).sum())
    print('  ventral-high genes, ranked f (T3 as fraction):', ', '.join(f'{i.split("|")[0]}:{v:.2f}' for i,v in fv.sort_values().head(12).items()))
EOF
python3 frac2.py
```
output:
```
rep1: implied DMZ fraction f=(T3-T5)/(T2-T5)
  dorsal-high genes n=27 median f=0.139 IQR 0.114..0.216; frac f>1: 0.00
  ventral-high genes n=13 median f=0.539 IQR 0.485..0.588; frac f<0 (T3>T5): 0.00
  genes with T3 >1.5x max(T2,T5): 2  vs T5>1.5x max(T2,T3): 26  T2>1.5x max(T3,T5): 87
  ventral-high genes, ranked f (T3 as fraction): cdx1:0.35, klf17:0.41, cdx2:0.43, wnt8a:0.49, tfap2a:0.49, ventx3.1:0.53, ventx1.2:0.54, dlx5:0.57, ventx1.1:0.58, msx1:0.59, ventx3.2:0.67, bambi:0.70
rep2: implied DMZ fraction f=(T3-T5)/(T2-T5)
  dorsal-high genes n=63 median f=0.137 IQR 0.061..0.251; frac f>1: 0.00
  ventral-high genes n=28 median f=0.506 IQR 0.399..0.611; frac f<0 (T3>T5): 0.00
  genes with T3 >1.5x max(T2,T5): 1  vs T5>1.5x max(T2,T3): 43  T2>1.5x max(T3,T5): 192
  ventral-high genes, ranked f (T3 as fraction): hoxd1:0.08, pnhd:0.20, grhl3:0.28, mespb:0.29, grhl1:0.33, wnt8a:0.34, foxi1:0.38, tfap2a:0.40, ventx2.1:0.41, klf17:0.43, lmo4.2:0.44, klf5:0.44
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF'
import pandas as pd, numpy as np
d=pd.read_csv('named.txt',sep='\t').set_index('gene').drop(columns='id')
cpm=d/d.sum()*1e6
x=np.log2(cpm[(cpm.mean(axis=1)>10)]+1)
x=x.loc[x.var(axis=1).sort_values().index[-1000:]]
x=x.sub(x.mean(axis=1),axis=0)
print(x.corr(method='spearman').round(2).to_string())
EOF
```
output:
```
T1rep1  T1rep2  T2rep1  T2rep2  T3rep1  T3rep2  T4rep1  T4rep2  T5rep1  T5rep2
T1rep1    1.00    0.55    0.12   -0.35    0.38   -0.23   -0.41   -0.82    0.36   -0.27
T1rep2    0.55    1.00   -0.51    0.18   -0.34    0.40   -0.69   -0.55   -0.34    0.32
T2rep1    0.12   -0.51    1.00   -0.05    0.70   -0.41    0.18   -0.19    0.52   -0.62
T2rep2   -0.35    0.18   -0.05    1.00   -0.44    0.73   -0.46    0.00   -0.62    0.41
T3rep1    0.38   -0.34    0.70   -0.44    1.00   -0.44    0.06   -0.42    0.87   -0.47
T3rep2   -0.23    0.40   -0.41    0.73   -0.44    1.00   -0.68   -0.15   -0.49    0.81
T4rep1   -0.41   -0.69    0.18   -0.46    0.06   -0.68    1.00    0.68    0.15   -0.49
T4rep2   -0.82   -0.55   -0.19    0.00   -0.42   -0.15    0.68    1.00   -0.33    0.01
T5rep1    0.36   -0.34    0.52   -0.62    0.87   -0.49    0.15   -0.33    1.00   -0.35
T5rep2   -0.27    0.32   -0.62    0.41   -0.47    0.81   -0.49    0.01   -0.35    1.00
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE/wk/h2; cat > ctrl.py <<'EOF'
import numpy as np, pandas as pd
from scipy.stats import mannwhitneyu
d=pd.read_csv('../named.txt',sep='\t')
X=d.iloc[:,2:].astype(float); X.index=d['gene']+'|'+d['id']
rng=np.random.default_rng(1)
def ftest(T2,T3,T5):
    mx=np.maximum(T2,T5); sel=(mx>20)&(np.abs(np.log2((T2+1)/(T5+1)))>2)
    f=((T3-T5)/(T2-T5))[sel]; dh=(T2>T5)[sel]
    return f[dh], f[~dh]
for rep in (1,2):
    cp=lambda t: X[f'{t}rep{rep}']/X[f'{t}rep{rep}'].sum()*1e6
    T2,T3,T5=cp('T2'),cp('T3'),cp('T5')
    fd,fv=ftest(T2,T3,T5)
    print(f'rep{rep} real: dorsal f med {fd.median():.3f} ventral f med {fv.median():.3f}  MWU p={mannwhitneyu(fd,fv).pvalue:.2e}')
    # synthetic pool with matched weight w=0.25 and independent Poisson noise (counts at 25M depth)
    for w in (0.14,0.3):
        sims=[]
        for s in range(20):
            lam2=T2*25; lam5=T5*25
            a2,a5=rng.poisson(lam2)/25,rng.poisson(lam5)/25
            b2,b5=rng.poisson(lam2)/25,rng.poisson(lam5)/25
            syn=w*b2+(1-w)*b5
            fd_,fv_=ftest(pd.Series(a2,index=X.index),pd.Series(syn,index=X.index),pd.Series(a5,index=X.index))
            sims.append((fd_.median(),fv_.median()))
        sims=np.array(sims); print(f'   synthetic pool w={w}: dorsal f med {sims[:,0].mean():.3f}  ventral f med {sims[:,1].mean():.3f}')
EOF
python3 ctrl.py
```
output:
```
rep1 real: dorsal f med 0.139 ventral f med 0.539  MWU p=2.18e-06
   synthetic pool w=0.14: dorsal f med 0.141  ventral f med 0.143
   synthetic pool w=0.3: dorsal f med 0.300  ventral f med 0.303
rep2 real: dorsal f med 0.137 ventral f med 0.506  MWU p=2.22e-09
   synthetic pool w=0.14: dorsal f med 0.140  ventral f med 0.141
   synthetic pool w=0.3: dorsal f med 0.300  ventral f med 0.299
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' '$2=="myf5" || $2=="tbx6" || $2=="hoxd1"' GeneExpression_tropicalis.txt | grep -i "marginal" | cut -f2,4,5,6 | head
```
output:
```
hoxd1	XAO0000072 dorsal marginal zone,0000071 dorso-lateral marginal zone,0000068 marginal zone,0000070 ventro-lateral marginal zone	XAO1000021 NF stage 11	XAO1000021 NF stage 11
myf5	XAO0000071 dorso-lateral marginal zone	XAO1000020 NF stage 10	XAO1000021 NF stage 11
myf5	XAO0000071 dorso-lateral marginal zone,0000069 ventral marginal zone	XAO1000020 NF stage 10	XAO1000020 NF stage 10
myf5	XAO0000071 dorso-lateral marginal zone,0000050 mesoderm	XAO1000020 NF stage 10	XAO1000020 NF stage 10
myf5	XAO0000302 dorso-lateral,0000071 dorso-lateral marginal zone	XAO1000021 NF stage 11	XAO1000021 NF stage 11
myf5	XAO0000071 dorso-lateral marginal zone,0000050 mesoderm	XAO1000031 NF stage 10.5	XAO1000031 NF stage 10.5
myf5	XAO0000071 dorso-lateral marginal zone,0000069 ventral marginal zone,0000070 ventro-lateral marginal zone	XAO1000022 NF stage 12	XAO1000022 NF stage 12
myf5	XAO0000071 dorso-lateral marginal zone	XAO1000021 NF stage 11	XAO1000021 NF stage 11
myf5	XAO0000071 dorso-lateral marginal zone	XAO1000021 NF stage 11	XAO1000021 NF stage 11
myf5	XAO0000071 dorso-lateral marginal zone	XAO1000031 NF stage 10.5	XAO1000031 NF stage 10.5
```
### r43 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do python3 -c "import json,sys;d=json.load(open('$f'));print(d['id'],d['arguments']['command'][:80].replace('\n',' '))"; done | tail -12
```
output:
```
r31 cd $SHELDON_WORKSPACE; awk -F'\t' '$7=="in situ hybridization" && ($4~/vegetal|e
r32 cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF' import pandas as pd m=pd.read_csv('c
r33 cd $SHELDON_WORKSPACE/wk; cat > enr.py <<'EOF' import pandas as pd, numpy as np,
r34 cd $SHELDON_WORKSPACE/wk/h2; cat > lat.py <<'EOF' import numpy as np, pandas as 
r35 cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF' import pandas as pd, numpy as np d=p
r36 cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF' import pandas as pd, numpy as np c=p
r37 cd $SHELDON_WORKSPACE/wk/h2; cat > frac.py <<'EOF' import numpy as np, pandas as
r38 cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF' import pandas as pd, numpy as np fro
r39 cd $SHELDON_WORKSPACE/wk/h2; cat > frac2.py <<'EOF' import numpy as np, pandas a
r40 cd $SHELDON_WORKSPACE/wk; python3 - <<'EOF' import pandas as pd, numpy as np d=p
r41 cd $SHELDON_WORKSPACE/wk/h2; cat > ctrl.py <<'EOF' import numpy as np, pandas as
r42 cd $SHELDON_WORKSPACE; awk -F'\t' '$2=="myf5" || $2=="tbx6" || $2=="hoxd1"' Gene
```
### r44 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do python3 -c "import json,sys;d=json.load(open('$f'));c=d['arguments']['command'];print(d['id'],c[:60].replace('\n',' '))" ; done | grep -E "h2|Gene|marginal" 
```
output:
```
r18 mkdir -p $SHELDON_WORKSPACE/wk/h2; cd $SHELDON_WORKSPACE/wk/
r24 cd $SHELDON_WORKSPACE/wk/h2; cat > spec.py <<'EOF' import nu
r25 cd $SHELDON_WORKSPACE; awk -F'\t' '{print NF}' GeneExpressio
r27 cd $SHELDON_WORKSPACE; awk -F'\t' '{print $4}' GeneExpressio
r30 cd $SHELDON_WORKSPACE; for t in "dorso-lateral marginal zone
r34 cd $SHELDON_WORKSPACE/wk/h2; cat > lat.py <<'EOF' import num
r37 cd $SHELDON_WORKSPACE/wk/h2; cat > frac.py <<'EOF' import nu
r39 cd $SHELDON_WORKSPACE/wk/h2; cat > frac2.py <<'EOF' import n
r41 cd $SHELDON_WORKSPACE/wk/h2; cat > ctrl.py <<'EOF' import nu
```
### r45 (ok=True)
```
cd $SHELDON_WORKSPACE/wk; python3 -c "
import numpy as np
L=[l.rstrip('\n').split('\t') for l in open('named.txt')]
h=L[0][2:];X=np.array([[float(v) for v in r[2:]] for r in L[1:]])
X=X/X.sum(0)*1e6; k=(X>5).sum(1)>=2; Y=np.log2(X[k]+1)
for rep in (0,1):
  idx=[2*t+rep for t in range(5)]; Z=Y[:,idx]; v=Z.var(1); top=np.argsort(-v)[:1000]; C=np.corrcoef(Z[top].T)
  print('rep',rep+1); print(np.round(C,2))
"
```
output:
```
rep 1
[[1.   0.68 0.77 0.27 0.76]
 [0.68 1.   0.93 0.67 0.88]
 [0.77 0.93 1.   0.64 0.97]
 [0.27 0.67 0.64 1.   0.65]
 [0.76 0.88 0.97 0.65 1.  ]]
rep 2
[[1.   0.63 0.78 0.14 0.74]
 [0.63 1.   0.89 0.51 0.78]
 [0.78 0.89 1.   0.49 0.95]
 [0.14 0.51 0.49 1.   0.55]
 [0.74 0.78 0.95 0.55 1.  ]]
```
### r46 (ok=True)
```
ls -t $SHELDON_RETRIEVALS | head -3
```
output:
```
r45.json
r44.json
r43.json
```

## Final answer
T1rep1: Animal Cap; T1rep2: Animal Cap; T2rep1: Dorsal Marginal Zone (Organizer); T2rep2: Dorsal Marginal Zone (Organizer); T3rep1: Lateral Marginal Zone; T3rep2: Lateral Marginal Zone; T4rep1: Vegetal Mass (Endoderm); T4rep2: Vegetal Mass (Endoderm); T5rep1: Ventral Marginal Zone; T5rep2: Ventral Marginal Zone

## Files the agent left in its workspace
- wk/cpm.py (835 B)
- wk/cpm.tsv (4188708 B)
- wk/cpm_mean.tsv (2396860 B)
- wk/enr.py (2004 B)
- wk/h2/ctrl.py (1299 B)
- wk/h2/frac.py (874 B)
- wk/h2/frac2.py (1245 B)
- wk/h2/lat.py (1298 B)
- wk/h2/nnls.py (1390 B)
- wk/h2/spec.py (1092 B)
- wk/ish.txt (1133019 B)
- wk/ish_gast.txt (19887 B)
- wk/map.txt (791300 B)
- wk/mix.py (992 B)
- wk/named.txt (1962738 B)
- wk/nnls.py (1126 B)
- wk/out.py (1202 B)
