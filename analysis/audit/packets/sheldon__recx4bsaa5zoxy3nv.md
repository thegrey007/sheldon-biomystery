# sheldon / recx4bsaa5zoxy3nv
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/recx4bsaa5zoxy3nv.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recx4bsaa5zoxy3nv/

## Question
Identify the gene that was knocked down in the K562 cell line based on the provided transcript level quantification. The candidate list is: MBNL1, ADD3, VEGFA, RBFOX1, RBFOX2, PTBP1, QKI, SRSF1, SRSF2, HNRNPA1, NOVA1, SF3B1, HSP90AB1, EGR1, HBB, ALB, ACTB, RBM39, GADD45A.
## Rubric (the answer key the agent must not have seen)
Expected answer is: MBNL1 Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x  8 root root  256 Nov  2 01:38 .
drwx------  3 root root   60 Nov  2 02:50 ..
drwxr-xr-x  5 root root  160 Nov  2 01:47 .home
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl1.tsv
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl2.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd1.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd2.tsv
drwxr-xr-x 34 root root 1088 Nov  2 01:52 w
target_id	length	eff_length	est_counts	tpm
ENST00000456328.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000362751.1|DDX11L1-202|DDX11L1|1657|processed_transcript|	1657	1497.34	93.8336	1.38754
ENST00000450305.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000002844.2|DDX11L1-201|DDX11L1|632|transcribed_unprocessed_pseudogene|	632	472.415	0	0
ENST00000488147.1|ENSG00000227232.5|OTTHUMG00000000958.1|OTTHUMT00000002839.1|WASH7P-201|WASH7P|1351|unprocessed_pseudogene|	1351	1191.34	1960.29	36.433
ENST00000619216.1|ENSG00000278267.1|-|-|MIR6859-1-201|MIR6859-1|68|miRNA|	68	12.6535	1.68093	2.94136
206512 ctrl1.tsv
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r15.json
r16.json
r17.json
r18.json
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; ls w; ls $SHELDON_RETRIEVALS | wc -l; for f in $SHELDON_RETRIEVALS/*.json; do python3 -c "import json,sys;d=json.load(open('$f'));print('$f',d.get('command','')[:300])"; done 2>/dev/null | head -50
```
output:
```
Homo_sapiens.GRCh38.genes.gtf.gz
all.g
all.gc
all.gt
ctrl1.bt
ctrl1.g
ctrl1.gc
ctrl1.gt
ctrl2.bt
ctrl2.g
ctrl2.gc
ctrl2.gt
de.py
de.tsv
de_pos.tsv
down20.txt
g2id.tsv
gc.awk
genes.pos
iso_ids.txt
kd1.bt
kd1.g
kd1.gc
kd1.gt
kd2.bt
kd2.g
kd2.gc
kd2.gt
lfc5.txt
oga.json
ogt.json
py
46
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r1.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r10.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r11.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r12.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r13.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r14.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r15.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r16.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r17.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r18.json 
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recx4bsaa5zoxy3nv/r19.json 
/work/sheldon/runs/
... [3786 more chars in r2.json]
```
### r3 (ok=True)
```
cd $SHELDON_RETRIEVALS; head -c 600 r1.json; echo; python3 - <<'E'
import json,glob,os
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs:
    d=json.load(open(f))
    print(f, list(d.keys())[:6])
    break
E
```
output:
```
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x  8 root root  256 Nov  2 01:38 .\ndrwx------  3 root root   60 Nov  2 02:50 ..\ndrwxr-xr-x  5 root root  160 Nov  2 01:47 .home\nlrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl1.tsv\nlrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl2.tsv\nlrwxr-
r1.json ['id', 'tool', 'arguments', 'summary', 'ok', 'evidence']
```
### r4 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs[3:]:
    d=json.load(open(f))
    print('=====',f, d['arguments'].get('command','')[:400])
    print(str(d['summary'])[:900])
E
```
output:
```
===== r4.json cd $SHELDON_WORKSPACE; awk -F'\t' '{c=($2+$4)/2; k=($6+$8)/2; mx=($6>$8?$6:$8); mn=($2<$4?$2:$4); if(c>2 && mx<mn) print $1"\t"c"\t"k"\t"log((k+0.5)/(c+0.5))/log(2)"\t"$2"\t"$4"\t"$6"\t"$8"\t"$3"\t"$5"\t"$7"\t"$9}' /tmp/all.g | sort -t$'\t' -k4,4g | awk '$10>100' | head -40
[stderr]
awk: cannot open "/tmp/all.g" (No such file or directory)
===== r5.json cd $SHELDON_WORKSPACE; mkdir -p w; for f in ctrl1 ctrl2 kd1 kd2; do awk -F'\t' 'NR>1{split($1,a,"|"); k=a[6]"|"a[8]; g[k]+=$5; c[k]+=$4} END{for(k in g) print k"\t"g[k]"\t"c[k]}' $f.tsv | sort > w/$f.g; done; join -t$'\t' w/ctrl1.g w/ctrl2.g | join -t$'\t' - w/kd1.g | join -t$'\t' - w/kd2.g > w/all.g; awk -F'\t' '{c=($2+$4)/2; k=($6+$8)/2; mx=($6>$8?$6:$8); mn=($2<$4?$2:$4); if(c>2 && mx<mn && $3>
ALDH1A2|nonsense_mediated_decay	9.62916	0.188768	-3.87835	12.9869	6.27142	0.0672541	0.310282	1694.7	511.374	9.05421	27.8032
COPA|processed_transcript	8.84758	0.203031	-3.73293	7.95014	9.74501	0.406061	0	136.384	104.273	7.17432	0
CLIC4|nonsense_mediated_decay	4.39009	0	-3.28986	5.54857	3.2316	0	0	642.359	233.767	0	0
ATAD5|non_stop_decay	4.1373	0	-3.21329	3.66396	4.61065	0	0	643.934	506.365	0	0
POTEE|nonsense_mediated_decay	4.68548	0.224618	-2.83918	4.04589	5.32507	0.296283	0.152954	356.525	292.035	27.4328	9.41479
TMED7|processed_transcript	8.05916	0.805888	-2.71244	10.0088	6.10952	1.01833	0.593446	291.716	111.169	30.5976	11.7593
UBE2G2|nonsense_mediated_decay	10.3922	1.23732	-2.64835	12.7054	8.07896	1.49614	0.978509	290.
... [38538 more chars in r4.json]
```
### r5 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs[10:28]:
    d=json.load(open(f))
    print('=====',f, d['arguments'].get('command','')[:250].replace('\n',' '))
    print(str(d['summary'])[:700])
E
```
output:
```
===== r11.json cd $SHELDON_WORKSPACE; grep -wE "^(OGT|MGEA5|OGA|GFPT1|GFPT2|UAP1|HCFC1|TET1|TET2|TET3|NUP62|SP1)\b" w/all.gt; paste <(cut -f1,4,5 ctrl1.tsv) <(cut -f4,5 ctrl2.tsv) <(cut -f4,5 kd1.tsv) <(cut -f4,5 kd2.tsv) | grep -E "\|(OGT|MGEA5)\|" | awk -F'\t' '{
GFPT1	97.087	103.118	65.5039	67.5649
GFPT2	0.0150965	0.0791074	0.029266	0.0219842
HCFC1	33.8766	36.8508	38.4391	34.2034
HCFC1-AS1	0.112868	0.181409	0	0
NUP62	52.232	50.6019	52.1415	44.3934
OGA	132.337	143.245	133.07	144.126
OGT	414.192	378.067	207.019	189.14
SP1	46.4027	45.0534	33.5469	33.7012
TET1	15.3394	15.3693	12.9786	11.7294
TET2	4.3012	4.10809	3.27416	2.84937
TET2-AS1	0.0222965	0	0	0
TET3	8.36437	8.85188	7.581	6.55189
UAP1	130.792	141.865	171.369	165.618
OGT-202 protein_coding 19365.2 11578.3 15955.6 10179.6 TPM 80.8806 77.3809 64.588 61.8361
OGT-210 retained_intron 47432.2 25897.5 21110.6 13091.3 TPM 148.267 129.533 63.955 59.4938
OGT-201 protein_coding 0 0 0 0 TPM 0 0 0 0
OGT-208 ret
===== r12.json cd $SHELDON_WORKSPACE; grep -wE "^(SFSWAP|GFPT1|GNPNAT1|PGM3|UAP1|NAGK|GNE|SLC5A3|OGA|OGT|SRSF7|SRSF5|SRSF6|SRSF10|SRSF11|TRA2B|HNRNPC|HNRNPU|HNRNPK|HNRNPH1|RBM25|RBM39|PRPF8|SNRNP200|SRRM1|SRRM2|THOC1|NXF1|ZC3H14|PABPN1|CCAR1|ELAVL1|QKI|RBFOX2|KHSRP
OGT	414.2	378.1	207.0	189.1	-1.00
SRRM2-AS1	0.9	1.1	0.4	0.3	-0.78
NAGK	13.8	14.3	8.7	8.9	-0.64
GFPT1	97.1	103.1	65.5	67.6	-0.59
CCAR1	134.7	124.5	95.0	96.5	-0.43
GNE	9.2	9.7	7.3	6.6	-0.43
QKI	143.7	145.2	108.9	109.7	-0.40
PGM3	78.2	86.1	62.3	63.2	-0.39
SRSF5	252.4	26
... [14602 more chars in r5.json]
```
### r6 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs[19:]:
    d=json.load(open(f))
    c=d['arguments'].get('command','')
    if 'ls -la' in c[:60]: continue
    print('=====',f, c[:250].replace('\n',' '))
    print(str(d['summary'])[:600])
E
```
output:
```
===== r20.json cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; head -c 1500 $f; echo; done; ls $SHELDON_WORKSPACE/w
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 7 root root 224 Nov  2 01:38 .\ndrwx------ 3 root root  60 Nov  2 01:38 ..\ndrwxr-xr-x 3 root root  96 Nov  2 01:38 .home\nlrwxr-xr-x 1 root root  71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl1.tsv\nlrwxr-xr-x 1 root root  71 Nov  2 01:38 ctrl2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl2.tsv\nlrwxr
===== r21.json cd $SHELDON_RETRIEVALS; ls; for f in r*.json; do echo "== $f"; head -c 600 $f; echo; done 2>/dev/null | head -150; ls $SHELDON_WORKSPACE/w
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r15.json
r16.json
r17.json
r18.json
r19.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 7 root root 224 Nov  2 01:38 .\ndrwx------ 3 root root  60 Nov  2 01:38 ..\ndrwxr-xr-x 3 root root  96 Nov  2 01:38 .home\nlrwxr-xr-x 1 root root  71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problem
===== r22
... [17679 more chars in r6.json]
```
### r7 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs[30:]:
    d=json.load(open(f))
    c=d['arguments'].get('command','')
    if 'RETRIEVALS' in c[:40]: continue
    print('=====',f, c[:300].replace('\n',' '))
    print(str(d['summary'])[:1200])
E
```
output:
```
===== r31.json cd $SHELDON_WORKSPACE; wc -l w/all.gt; ls w; awk -F'\t' '{c=($2+$3)/2; k=($4+$5)/2; mx=($4>$5?$4:$5); mn=($2<$3?$2:$3); if(c>20 && mx<mn) printf "%s\t%.1f\t%.1f\t%.2f\n",$1,c,k,log((k+1)/(c+1))/log(2)}' w/all.gt | sort -t$'\t' -k4,4g > w/down20.txt; wc -l w/down20.txt; grep -nwE "^(TAL1|OGT|HMBS|URO
57113 w/all.gt
all.g
all.gt
ctrl1.bt
ctrl1.g
ctrl1.gt
ctrl2.bt
ctrl2.g
ctrl2.gt
kd1.bt
kd1.g
kd1.gt
kd2.bt
kd2.g
kd2.gt
2778 w/down20.txt
51:HMBS	153.1	67.3	-1.17
105:OGT	396.1	198.1	-1.00
137:UROS	47.2	24.4	-0.92
469:GFPT1	100.1	66.5	-0.58
491:GFI1B	41.8	27.9	-0.57
654:TAL1	91.2	64.8	-0.49
848:KLF1	38.1	28.3	-0.42
===== r32.json cd $SHELDON_WORKSPACE; paste <(cut -f1,2,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(TAL1|STIL|KLF1|GFI1B|NFAT5)\|" | awk -F'\t' '{split($1,a,"|"); if($3+$4+$5+$6>1) print a[5],a[8],$2,$3,$4,$5,$6}'
TAL1-202 protein_coding 4642 34.3786 34.922 32.8842 30.7702
TAL1-201 protein_coding 5001 5.77439 4.4371 2.59858 2.59378
TAL1-203 processed_transcript 1796 4.80282 5.47518 3.03654 2.93464
TAL1-204 processed_transcript 237 31.1627 30.3117 15.461 25.9012
TAL1-206 processed_transcript 504 16.7724 14.4391 8.55338 4.95485
STIL-202 protein_coding 5225 5.63276 4.72373 7.49636 6.47042
STIL-201 protein_coding 5087 0 1.42023e-09 1.74809 0.167775
STIL-203 protein_coding 5009 13.707 14.7821 14.2295 18.3726
STIL-204 protein_coding 4558 3.88399 3.02093 5.78362 4.37663
STIL-209 protein_coding 2984 5.38809 5.46017 0.9125
... [13259 more chars in r7.json]
```
### r8 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
fs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))
for f in fs[39:]:
    d=json.load(open(f))
    c=d['arguments'].get('command','')
    print('=====',f, c[:400].replace('\n',' '))
    print(str(d['summary'])[:2500])
E
```
output:
```
===== r40.json cd $SHELDON_WORKSPACE; python3 - <<'EOF' import pandas as pd r=pd.read_csv('w/de.tsv',sep='\t',index_col=0) x=r[(r.pc==1)&(r.baseMean>300)&(r.padj<1e-5)].sort_values('log2FoldChange') print(x.head(40)[['baseMean','log2FoldChange','padj']].to_string()) print('n pc down lfc<-0.66 padj<1e-5 base>300:',((x.log2FoldChange<-0.658)).sum()) print(r.loc[[g for g in ['OGT','OGA','HMBS','UROS','ALAS2','NAGK'
baseMean  log2FoldChange           padj
g                                                     
POTEE       1810.536482       -2.333238  2.830393e-113
POTEF        379.454276       -2.276236   1.529651e-38
POTEI       2362.068075       -2.200995  2.966772e-114
CCDC144A     444.029509       -2.183976   2.745318e-34
BEST1        338.804458       -1.829195   6.060876e-17
ZNF780B      588.306431       -1.563353   2.567248e-26
IL20RB      1376.612574       -1.537103   2.139269e-33
NEB          682.076389       -1.527214   8.520403e-23
SLCO1A2      433.813073       -1.391480   5.720441e-17
ERV3-1      2316.145253       -1.374337   2.050966e-48
ZNF891       443.158964       -1.344352   1.414927e-16
ZFP69B       492.008863       -1.325666   1.313021e-13
MFSD4B       426.870823       -1.275005   2.989863e-15
LTB4R        681.556380       -1.251490   2.463031e-19
C1RL         419.011050       -1.250844   8.552385e-12
FAM228B      396.330557       -1.249072   4.346997e-13
DENND4A     1795.860894       -1.248659   7.910957e-06
ZNF852       473.872440       -1.233641   2.117852e-14
... [9761 more chars in r8.json]
```
### r9 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json
for f in ['r45.json','r46.json','r36.json','r11.json']:
    d=json.load(open(f))
    print('=====',f, d['arguments'].get('command','')[:1500])
    print(str(d['summary'])[:3500])
E
```
output:
```
===== r45.json cd $SHELDON_WORKSPACE; grep -oE "^ENST[0-9.]+\|[^|]+\|[^|]+\|[^|]+\|(OGA|OGT|GFPT1)-2[0-9]+" ctrl1.tsv | awk -F'|' '{print $1,$5}' > w/iso_ids.txt; cat w/iso_ids.txt | tr '\n' ';'; echo; curl -s -m 60 "https://rest.ensembl.org/lookup/symbol/homo_sapiens/OGT?expand=1;content-type=application/json" -o w/ogt.json; curl -s -m 60 "https://rest.ensembl.org/lookup/symbol/homo_sapiens/OGA?expand=1;content-type=application/json" -o w/oga.json; ls -la w/ogt.json w/oga.json
ENST00000357308.8 GFPT1-201;ENST00000361060.5 GFPT1-202;ENST00000493759.2 GFPT1-203;ENST00000494201.1 GFPT1-204;ENST00000361464.7 OGA-202;ENST00000439817.5 OGA-205;ENST00000462994.1 OGA-207;ENST00000482611.5 OGA-209;ENST00000357797.9 OGA-201;ENST00000494347.5 OGA-211;ENST00000479811.5 OGA-208;ENST00000461645.1 OGA-206;ENST00000492204.1 OGA-210;ENST00000370094.7 OGA-203;ENST00000429860.1 OGA-204;ENST00000373719.7 OGT-202;ENST00000488174.5 OGT-210;ENST00000373701.7 OGT-201;ENST00000472270.1 OGT-208;ENST00000498566.3 OGT-211;ENST00000444774.3 OGT-203;ENST00000455587.3 OGT-204;ENST00000459760.1 OGT-205;ENST00000462638.1 OGT-206;ENST00000466181.1 OGT-207;ENST00000474633.1 OGT-209;
-rw-r--r-- 1 root root 124697 Nov  2 01:52 w/oga.json
-rw-r--r-- 1 root root 134839 Nov  2 01:52 w/ogt.json
===== r46.json cd $SHELDON_WORKSPACE/w; python3 - <<'EOF'
import json
for f,ids in [('ogt.json',['ENST00000373719','ENST00000488174','ENST00000459760','ENST00000472270','ENST00000498566']),('oga.json',['ENST00000361464','ENS
... [6228 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; head -2 w/de.tsv; python3 - <<'E'
import pandas as pd
r=pd.read_csv('w/de.tsv',sep='\t',index_col=0)
c=['TRIM28','SETDB1','ATF7IP','MPHOSPH8','TASOR','PPHLN1','ZNF274','CBX5','CBX3','SAFB','HNRNPU','CTCF','SFPQ','NONO','CPSF6','PSPC1','ZC3H4','EXOSC10','MTREX','ZCCHC8','RBM7','ZFC3H1','PAPOLG','NXF1','ALYREF','THOC2','SRSF1','SRSF3','METTL3','METTL14','YTHDC1','WTAP','ZC3H13','VIRMA','DNMT1','UHRF1','EZH2','SUZ12','DOT1L','SETD2','KMT2A','BRD4','MYC','GATA1','TAL1','LMO2','HCFC1','THAP11','ZNF143','GABPA','GABPB1','NRF1','YY1','SP1','KLF1','NFE2','OGT','OGA','GFPT1','SFSWAP','CLK1','TET2','ATRX','DAXX','SMCHD1','LRIF1','HNRNPK','HNRNPL','PTBP1','RBFOX2','QKI','CCAR1','KHDC4','CDK9','POTEE','DDX5','DDX17','SRRM2','SON']
x=r.loc[[g for g in c if g in r.index],['baseMean','log2FoldChange','padj']]
print(x.round(4).to_string())
E
```
output:
```
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183
            baseMean  log2FoldChange    padj
g                                           
TRIM28    13477.1891          0.4270  0.0000
SETDB1     3114.0409          0.0972  0.3806
ATF7IP     4226.4999          0.1556  0.2052
MPHOSPH8   2249.3394         -0.3534  0.0006
PPHLN1     2194.3088         -0.3262  0.0018
ZNF274     1814.3357         -0.3616  0.0006
CBX5      14220.9923         -0.2058  0.0109
CBX3       8692.0731          0.1019  0.2714
SAFB       6414.0537          0.4265  0.0000
HNRNPU    31897.8180         -0.0917  0.3078
CTCF       2464.1933          0.3281  0.0008
SFPQ      22439.7454          0.1293  0.1670
NONO      35537.1010          0.3958  0.0000
CPSF6      8019.6859         -0.1018  0.2836
PSPC1      2172.6291          0.2982  0.0043
ZC3H4      1078.4346         -0.1163  0.7745
EXOSC10    5895.8775          0.1242  0.2073
MTREX      7990.1357         -0.0134  0.9092
ZCCHC8     2623.7792         -0.0665  0.5835
RBM7       2011.0945          0.5868  0.0000
ZFC3H1     8575.6090         -0.3243  0.0001
PAPOLG     1381.1576          0.4049  0.0016
NXF1       2175.7379          0.1461  0.2314
ALYREF     2789.4817          0.3777  0.0001
THOC2     11347.8148         -0.0453  0.6613
SRSF1      9550.4657          0.0238  0.8481
SRSF3      7284.2937          
... [2309 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd
r=pd.read_csv('w/de.tsv',sep='\t',index_col=0)
print(r.loc[[g for g in ['HMBS','UROS','ALAS1','ALAS2','HMOX1','ATF5','CBS','PABPC1L','XIST','NEAT1','MALAT1','GABPB1-AS1','TAL1'] if g in r.index],['baseMean','log2FoldChange','padj']].round(4).to_string())
x=r[(r.baseMean>1500)].sort_values('log2FoldChange')
print(x.head(30)[['baseMean','log2FoldChange','padj','pc']].round(4).to_string())
E
paste <(cut -f1,2,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(HMBS|UROS)\|" | awk -F'\t' '{split($1,a,"|"); if($3+$4+$5+$6>2) print a[5],a[8],$2,$3,$4,$5,$6}'
```
output:
```
baseMean  log2FoldChange    padj
g                                             
HMBS         3808.9658         -0.9399  0.0000
UROS         1663.0988         -0.8159  0.0000
ALAS1        1173.3554          0.1651  0.2161
ALAS2        2216.2865         -0.3310  0.0074
HMOX1          17.6520          0.6504     NaN
ATF5        11295.7180         -0.6202  0.0000
CBS         16693.5397         -0.4859  0.0000
PABPC1L      7320.7236         -0.7968  0.0000
XIST        43288.3799         -0.7244  0.0000
NEAT1       25029.1795         -0.4387  0.0000
MALAT1      50452.6467         -0.5440  0.0000
GABPB1-AS1   4859.1467         -1.4591  0.0000
TAL1         6608.0514         -0.0400  0.7156
              baseMean  log2FoldChange    padj  pc
g                                                 
POTEE        1810.5365         -2.3332  0.0000   1
POTEI        2362.0681         -2.2010  0.0000   1
FAR2P4       2238.2637         -1.5971  0.0000   0
GABPB1-AS1   4859.1467         -1.4591  0.0000   0
ERV3-1       2316.1453         -1.3743  0.0000   1
DENND4A      1795.8609         -1.2487  0.0000   1
FAXDC2       1573.1994         -1.2247  0.0000   1
CUTALP       1774.4812         -1.2202  0.0020   0
DNHD1        2632.7504         -1.2091  0.0000   1
MUC19        1642.0530         -1.1776  0.0000   1
AC079466.1  23665.0663         -1.1735  0.0000   0
TENM1        2248.0608         -1.1482  0.0000   1
CCDC18-AS1   2148.4270         -1.1311  0.0000   0
C21orf58     2114.6533         -1.0661  0.00
... [2709 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE; grep -wE "AC079466.1|GABPB1-AS1|FAR2P4|ERV3-1|LINC01667|GABPB1|POTEE" w/genes.pos; paste <(cut -f1,2,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(AC079466.1|GABPB1-AS1|ERV3-1)\|" | awk -F'\t' '{split($1,a,"|"); if($3+$4+$5+$6>2) print a[1],a[5],a[8],$2,$3,$4,$5,$6}'
```
output:
```
POTEE	ENSG00000188219	2	131218067	131265278
FAR2P4	ENSG00000231431	2	131279290	131309068
ERV3-1	ENSG00000213462	7	64990809	65006743
ENST00000394323.2 ERV3-1-201 protein_coding 2719 29.6386 24.7505 8.3987 7.89552
ENST00000528878.1 ERV3-1-202 processed_transcript 1729 15.1474 16.9689 6.51301 6.42342
ENST00000535538.1 ERV3-1-203 processed_transcript 358 15.824 17.8602 8.10409 7.71161
ENST00000619314.1 GABPB1-AS1-206 antisense 1076 7.11196 4.04743 4.1219 2.89894
ENST00000560359.1 GABPB1-AS1-204 antisense 709 4.88647 4.83973 1.84791 0.882561
ENST00000499624.3 GABPB1-AS1-202 antisense 16182 13.2498 11.3506 3.93098 3.38862
ENST00000558593.1 GABPB1-AS1-203 antisense 507 10.9208 13.338 2.92507 2.76223
ENST00000587961.1 AC079466.1-201 lincRNA 4453 246.789 202.66 97.1455 74.4154
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE/w; for g in AC079466.1 GABPB1-AS1 LINC01667; do id=$(awk -v g=$g '$1==g{print $2}' g2id.tsv); echo "$g $id $(grep -w $id genes.pos)"; done; zcat Homo_sapiens.GRCh38.genes.gtf.gz | awk -F'\t' '$3=="gene" && $1=="17"' | grep -E 'ENSG00000267' | head -0; id=$(awk '$1=="AC079466.1"{print $2}' g2id.tsv); zcat Homo_sapiens.GRCh38.genes.gtf.gz | awk -F'\t' -v id=$id '$3=="gene" && index($9,id)' | cut -f1,4,5,7,9 | head
```
output:
```
AC079466.1 ENSG00000266976 
GABPB1-AS1 ENSG00000244879 
LINC01667 ENSG00000280081 

[stderr]

gzip: Homo_sapiens.GRCh38.genes.gtf.gz: unexpected end of file

gzip: Homo_sapiens.GRCh38.genes.gtf.gz: unexpected end of file
```
### r14 (ok=True)
```
cd $SHELDON_WORKSPACE/w; for id in ENSG00000266976 ENSG00000244879 ENSG00000280081; do curl -s -m 30 "https://rest.ensembl.org/lookup/id/$id?content-type=application/json" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id'),d.get('display_name'),d.get('seq_region_name'),d.get('start'),d.get('end'),d.get('strand'),d.get('description'))"; done; curl -s -m 30 "https://rest.ensembl.org/overlap/region/human/17:?feature=gene;content-type=application/json" >/dev/null
```
output:
```
ENSG00000266976 ERVE-5 19 28606688 28615229 1 endogenous retrovirus group E member 5 [Source:HGNC Symbol;Acc:HGNC:58089]
ENSG00000244879 GABPB1-AS1 15 50354758 50372202 1 GABPB1 antisense RNA 1 [Source:HGNC Symbol;Acc:HGNC:44157]
ENSG00000280081 LINC01667 21 9810381 9810503 -1 long intergenic non-protein coding RNA 1667 [Source:HGNC Symbol;Acc:HGNC:52455]
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE/w; curl -s -m 280 -o full.gtf.gz https://ftp.ensembl.org/pub/release-95/gtf/homo_sapiens/Homo_sapiens.GRCh38.95.chr.gtf.gz; ls -la full.gtf.gz; zcat full.gtf.gz 2>/dev/null | awk -F'\t' '$3=="gene"{match($9,/gene_id "[^"]+"/); id=substr($9,RSTART+9,RLENGTH-10); print id"\t"$1"\t"$4"\t"$5}' > genes2.pos; wc -l genes2.pos; cut -f2 genes2.pos | sort | uniq -c | tr '\n' ' '
```
output:
```
-rw-r--r-- 1 root root 37831748 Nov  2 02:58 full.gtf.gz
50670 genes2.pos
   5317 1    2240 10    3285 11    2969 12    1335 13    2230 14    2179 15    2513 16    3024 17     274 18    4006 2    3050 3    2510 4    2878 5    2907 6    2917 7    2386 8    2275 9    2375 X
```
### r16 (ok=True)
```
cd $SHELDON_WORKSPACE/w; curl -s -m 280 -C - -o full.gtf.gz https://ftp.ensembl.org/pub/release-95/gtf/homo_sapiens/Homo_sapiens.GRCh38.95.chr.gtf.gz; ls -la full.gtf.gz; zcat full.gtf.gz 2>/dev/null | awk -F'\t' '$3=="gene"{match($9,/gene_id "[^"]+"/); id=substr($9,RSTART+9,RLENGTH-10); print id"\t"$1"\t"$4"\t"$5}' > genes2.pos; cut -f2 genes2.pos | sort | uniq -c | tr '\n' ' '
```
output:
```
-rw-r--r-- 1 root root 43661749 Nov  2 02:59 full.gtf.gz
   5317 1    2240 10    3285 11    2969 12    1335 13    2230 14    2179 15    2513 16    3024 17    1183 18    2959 19    4006 2    1397 20     833 21    1353 22    3050 3    2510 4    2878 5    2907 6    2917 7    2386 8    2275 9      37 MT    2375 X     518 Y
```
### r17 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
g2=pd.read_csv('g2id.tsv',sep='\t',header=None,names=['g','id']).drop_duplicates('g').set_index('g')
pos=pd.read_csv('genes2.pos',sep='\t',header=None,names=['id','chr','s','e'],dtype={'chr':str}).set_index('id')
r=r.join(g2).join(pos,on='id')
x=r[r.baseMean>300]
print(x.groupby('chr').log2FoldChange.agg(['median','count']).sort_values('median').round(3).T.to_string())
z=x[x.index.str.match(r'^(ZNF|ZFP|ZSCAN|ZKSCAN)')]
print('ZNF all median',z.log2FoldChange.median(), len(z)); print(z.groupby('chr').log2FoldChange.agg(['median','count']).round(2).T.to_string())
# chr19 bins
c=x[x.chr=='19'].copy(); c['bin']=(c.s//5e6).astype(int)
print(c.groupby('bin').log2FoldChange.agg(['median','count']).round(2).T.to_string())
c=x[x.chr=='X'].copy(); c['bin']=(c.s//10e6).astype(int)
print('X',c.groupby('bin').log2FoldChange.agg(['median','count']).round(2).T.to_string())
E
```
output:
```
chr          21        4        2        6        9      18       13       10       12       15       14        7         1      3       17        5        8       16       22       11        X       20       19      MT
median    0.026    0.045    0.057    0.067    0.069    0.07    0.073    0.073    0.081    0.086    0.091    0.092     0.095    0.1    0.103    0.118    0.121    0.132    0.141    0.145    0.155    0.177    0.181   0.298
count   116.000  326.000  640.000  524.000  393.000  136.00  158.000  368.000  521.000  339.000  307.000  488.000  1035.000  533.0  600.000  437.000  324.000  491.000  247.000  575.000  363.000  263.000  677.000  16.000
ZNF all median -0.1716614218430806 296
chr         1    10    11    12    14    15     16   17   18      19     2    20    22      3     4     5      6      7     8     9     X
median   0.13 -0.31  0.16 -0.28  0.24 -0.18  -0.02  0.2 -0.3   -0.31  0.01  0.09  0.12  -0.38  0.02 -0.27  -0.18  -0.14 -0.08 -0.14 -0.15
count   16.00  9.00  7.00  8.00  3.00  9.00  24.00  4.0  7.0  107.00  6.00  8.00  3.00  11.00  4.00  6.00  15.00  26.00  9.00  5.00  9.00
bin        0      1      2      3      4      5      6      7      8      9      10     11
median    0.3   0.25   0.17   0.23  -0.43  -0.15   0.06   0.21   0.12   0.19  -0.18   0.11
count   106.0  49.00  90.00  72.00  18.00  13.00  19.00  63.00  53.00  92.00  45.00  57.00
X bin        0      1      2      3      4      5      6      7     8     9      10     11     12     13    14    
... [232 more chars in r17.json]
```
### r18 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls -la $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE/w 2>/dev/null | head
```
output:
```
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r15.json
r16.json
r17.json
r18.json
46
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recx4bsaa5zoxy3nv
total 0
drwxr-xr-x  8 root root  256 Nov  2 01:38 .
drwx------  3 root root   60 Nov  2 03:00 ..
drwxr-xr-x  5 root root  160 Nov  2 01:47 .home
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl1.tsv
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl2.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd1.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd2.tsv
drwxr-xr-x 36 root root 1152 Nov  2 02:58 w
Homo_sapiens.GRCh38.genes.gtf.gz
all.g
all.gc
all.gt
ctrl1.bt
ctrl1.g
ctrl1.gc
ctrl1.gt
ctrl2.bt
ctrl2.g
```
### r19 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE/w 2>/dev/null | head -50
```
output:
```
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r15.json
r16.json
r17.json
r18.json
46
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recx4bsaa5zoxy3nv
ctrl1.tsv
ctrl2.tsv
kd1.tsv
kd2.tsv
w
Homo_sapiens.GRCh38.genes.gtf.gz
all.g
all.gc
all.gt
ctrl1.bt
ctrl1.g
ctrl1.gc
ctrl1.gt
ctrl2.bt
ctrl2.g
ctrl2.gc
ctrl2.gt
de.py
de.tsv
de_pos.tsv
down20.txt
full.gtf.gz
g2id.tsv
gc.awk
genes.pos
genes2.pos
iso_ids.txt
kd1.bt
kd1.g
kd1.gc
kd1.gt
kd2.bt
kd2.g
kd2.gc
kd2.gt
lfc5.txt
oga.json
ogt.json
py
```
### r20 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; head -3 ctrl1.tsv; ls w 2>/dev/null | head -50
```
output:
```
total 0
drwxr-xr-x  8 root root  256 Nov  2 01:38 .
drwx------  3 root root   60 Nov  2 03:00 ..
drwxr-xr-x  5 root root  160 Nov  2 01:47 .home
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl1.tsv
lrwxr-xr-x  1 root root   71 Nov  2 01:38 ctrl2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/ctrl2.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd1.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd1.tsv
lrwxr-xr-x  1 root root   69 Nov  2 01:38 kd2.tsv -> /work/sheldon/data/biomysterybench/problems/recx4bsaa5zoxy3nv/kd2.tsv
drwxr-xr-x 36 root root 1152 Nov  2 02:58 w
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r15.json
r16.json
r17.json
r18.json
46
target_id	length	eff_length	est_counts	tpm
ENST00000456328.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000362751.1|DDX11L1-202|DDX11L1|1657|processed_transcript|	1657	1497.34	93.8336	1.38754
ENST00000450305.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000002844.2|DDX11L1-201|DDX11L1|632|transcribed_unprocessed_pseudogene|	632	472.415	0	0
Homo_sapiens.GRCh38.genes.gtf.gz
all.g
all.gc
all.gt
ctrl1.bt
ctrl1.g
ctrl1.gc
ctrl1.gt
ctrl2.bt
ctrl2.g
ctrl2.gc
ctrl2.gt
de.py
de.tsv
de_pos.tsv
down20.txt
full.gtf.gz
g2id.tsv
gc.awk
genes.pos
genes2.pos
iso_ids.txt
kd1.bt
kd1.g
kd1.gc
kd1.gt
kd2.bt
kd2.g
kd2.gc
kd2.gt
lfc5.txt
oga.json
ogt.json
py
```
### r21 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -3 de.tsv all.gt all.g; wc -l de.tsv all.gt; cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; head -c 300 $f; echo; done 2>/dev/null | head -150
```
output:
```
==> de.tsv <==
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183
POTEE	1810.5364815912237	-2.333238198742607	0.10138900601894434	-23.012733730781875	3.475646506460327e-117	2.8303927325359675e-113	1	1810.5364815912237

==> all.gt <==
A1BG	4.0668	5.42335	5.24132	5.44252
A1BG-AS1	2.16586	1.36312	1.07933	0.617151
A1CF	0.00488733	0.00785821	0.00475484	0.00710323

==> all.g <==
A1BG-AS1|antisense	2.16586	129.013	1.36312	60.0314	1.07933	66.0453	0.617151	29.0059
A1BG|processed_transcript	0.304164	27.122	0.481161	26.8062	0.34737	31.9525	0.284375	17.3891
A1BG|protein_coding	0	0	0	0	0	0	0	0
  18432 de.tsv
  57113 all.gt
  75545 total
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x  8 root root  256 Nov  2 01:38 .\ndrwx------  3 root root   60 Nov  2 02:50 ..\ndrwxr-xr-x 
== r2.json
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls w; ls $SHELDON_RETRIEVALS | wc -l; for f in $SHELDON_RETRIEVALS/*.json; do python3 -c \"import json,sys;d=json.load(open('$f'));print('$f',d.get('command','')[:300])\"; done 2>/dev/null | head -50"
  },
== r3.json
{
  "id": "r3",
  "tool": "run_shell",
  "arguments": {
    "command": "cd
... [6492 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la w; for f in $SHELDON_RETRIEVALS/*.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d.get('args',d))[:300])" ; done 2>&1 | head -150
```
output:
```
total 102272
drwxr-xr-x  36 root root     1152 Nov  2 02:58 .
drwxr-xr-x   8 root root      256 Nov  2 01:38 ..
-rw-r--r--   1 root root 22023748 Nov  2 01:51 Homo_sapiens.GRCh38.genes.gtf.gz
-rw-r--r--   1 root root  5705398 Nov  2 01:38 all.g
-rw-r--r--   1 root root  1539067 Nov  2 01:42 all.gc
-rw-r--r--   1 root root  1772641 Nov  2 01:38 all.gt
-rw-r--r--   1 root root     1081 Nov  2 01:38 ctrl1.bt
-rw-r--r--   1 root root  3007031 Nov  2 01:38 ctrl1.g
-rw-r--r--   1 root root   853772 Nov  2 01:42 ctrl1.gc
-rw-r--r--   1 root root   829086 Nov  2 01:38 ctrl1.gt
-rw-r--r--   1 root root     1078 Nov  2 01:38 ctrl2.bt
-rw-r--r--   1 root root  2968940 Nov  2 01:38 ctrl2.g
-rw-r--r--   1 root root   842074 Nov  2 01:42 ctrl2.gc
-rw-r--r--   1 root root   812580 Nov  2 01:38 ctrl2.gt
-rw-r--r--   1 root root      938 Nov  2 01:47 de.py
-rw-r--r--   1 root root  2640717 Nov  2 01:48 de.tsv
-rw-r--r--   1 root root   939494 Nov  2 01:51 de_pos.tsv
-rw-r--r--   1 root root    63843 Nov  2 01:41 down20.txt
-rw-r--r--   1 root root 43661749 Nov  2 02:59 full.gtf.gz
-rw-r--r--   1 root root  1452432 Nov  2 01:49 g2id.tsv
-rw-r--r--   1 root root      126 Nov  2 01:42 gc.awk
-rw-r--r--   1 root root  1383742 Nov  2 01:51 genes.pos
-rw-r--r--   1 root root  2162186 Nov  2 02:59 genes2.pos
-rw-r--r--   1 root root      684 Nov  2 01:51 iso_ids.txt
-rw-r--r--   1 root root     1076 Nov  2 01:38 kd1.bt
-rw-r--r--   1 root root  2999125 Nov  2 01:38 kd1.g
-rw-r--r--   1 root root   8
... [19455 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d.get('args',d))[:300])" ; done 2>&1 | head -150
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -5 ctrl1.tsv; wc -l ctrl1.tsv; ls $SHELDON_RETRIEVALS | head'}, 'summary': 'total 0\ndrwxr-xr-x  8 root root  256 Nov  2 01:38 .\ndrwx------  3 root root   60 Nov  2 02:50 ..\ndrwxr-xr-x  5 root root  160
== r2.json
{'id': 'r2', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls w; ls $SHELDON_RETRIEVALS | wc -l; for f in $SHELDON_RETRIEVALS/*.json; do python3 -c "import json,sys;d=json.load(open(\'$f\'));print(\'$f\',d.get(\'command\',\'\')[:300])"; done 2>/dev/null | head -50'}, 'summary
== r3.json
{'id': 'r3', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_RETRIEVALS; head -c 600 r1.json; echo; python3 - <<'E'\nimport json,glob,os\nfs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))\nfor f in fs:\n    d=json.load(open(f))\n    print(f, list(d.keys())[:6])\n    break\nE"}, 'su
== r4.json
{'id': 'r4', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_RETRIEVALS; python3 - <<'E'\nimport json,glob\nfs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))\nfor f in fs[3:]:\n    d=json.load(open(f))\n    print('=====',f, d['arguments'].get('command','')[:400])\n    print(str(d['
== r5.json
{'id': 'r5', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_RETRIEVALS; python3 - <<'E'\nimport json,glob\nfs=sorted(glob.glob('*.json'),key=lambda x:int(x[1:-5]))\nfor f in fs[10:28]:\n    d=json.load(open(f))\n    print('====='
... [12888 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 - <<'E'
import json,glob
for i in range(10,47):
    try: d=json.load(open(f'r{i}.json'))
    except Exception as e: print(i,'ERR',e); continue
    c=d.get('arguments',{}).get('command','') if 'arguments' in d else d.get('command','')
    if 'RETRIEVALS' in c[:80] or c.startswith('ls '): continue
    print('=====',i,c[:500].replace('\n',' | '))
    print(str(d.get('summary',''))[:1200])
E
```
output:
```
===== 10 cd $SHELDON_WORKSPACE; head -2 w/de.tsv; python3 - <<'E' | import pandas as pd | r=pd.read_csv('w/de.tsv',sep='\t',index_col=0) | c=['TRIM28','SETDB1','ATF7IP','MPHOSPH8','TASOR','PPHLN1','ZNF274','CBX5','CBX3','SAFB','HNRNPU','CTCF','SFPQ','NONO','CPSF6','PSPC1','ZC3H4','EXOSC10','MTREX','ZCCHC8','RBM7','ZFC3H1','PAPOLG','NXF1','ALYREF','THOC2','SRSF1','SRSF3','METTL3','METTL14','YTHDC1','WTAP','ZC3H13','VIRMA','DNMT1','UHRF1','EZH2','SUZ12','DOT1L','SETD2','KMT2A','BRD4','MYC','GATA1','TAL1','LMO2',
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183
            baseMean  log2FoldChange    padj
g                                           
TRIM28    13477.1891          0.4270  0.0000
SETDB1     3114.0409          0.0972  0.3806
ATF7IP     4226.4999          0.1556  0.2052
MPHOSPH8   2249.3394         -0.3534  0.0006
PPHLN1     2194.3088         -0.3262  0.0018
ZNF274     1814.3357         -0.3616  0.0006
CBX5      14220.9923         -0.2058  0.0109
CBX3       8692.0731          0.1019  0.2714
SAFB       6414.0537          0.4265  0.0000
HNRNPU    31897.8180         -0.0917  0.3078
CTCF       2464.1933          0.3281  0.0008
SFPQ      22439.7454          0.1293  0.1670
NONO      35537.1010          0.3958  0.0000
CPSF6      8019.6859         -0.1018  0.2836
PSPC1      2172.6291          0.2982  0.0043
ZC3H4    
... [25580 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for i in range(27,47):
    d=json.load(open(f'r{i}.json')); c=d['arguments'].get('command','')
    print('==',i,c[:250].replace('\n',' '))
"
```
output:
```
== 27 cd $SHELDON_RETRIEVALS; for f in r9 r10 r11 r12 r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:400]);print('---');print(d['summary'][:3000])"; done
== 28 cd $SHELDON_RETRIEVALS; for f in r10 r13 r14; do python3 -c "import json;d=json.load(open('$f.json'));print('=== $f');print(d['arguments']['command']);print(d['summary'][:4000])"; done
== 29 cd $SHELDON_RETRIEVALS; python3 -c " import json for i in [11,12,13,14,15,16]:     d=json.load(open(f'r{i}.json')); print('==',i); print(d['summary'][:3000]) "
== 30 cd $SHELDON_RETRIEVALS; for f in r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:600]);print('---');print(d['summary'][:3500])"; done
== 31 cd $SHELDON_WORKSPACE; wc -l w/all.gt; ls w; awk -F'\t' '{c=($2+$3)/2; k=($4+$5)/2; mx=($4>$5?$4:$5); mn=($2<$3?$2:$3); if(c>20 && mx<mn) printf "%s\t%.1f\t%.1f\t%.2f\n",$1,c,k,log((k+1)/(c+1))/log(2)}' w/all.gt | sort -t$'\t' -k4,4g > w/down20.txt; 
== 32 cd $SHELDON_WORKSPACE; paste <(cut -f1,2,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(TAL1|STIL|KLF1|GFI1B|NFAT5)\|" | awk -F'\t' '{split($1,a,"|"); if($3+$4+$5+$6>1) print a[5],a[8],$2,$3,$4,$5,$6}'
== 33 cd $SHELDON_WORKSPACE; ls w; grep -wE "^(SFSWAP|HNRNPA2B1|SRSF4|CLK2|CLK3|CLK4|RBM15|RBM15B|KHDC4|NUDT21|U2AF2|TRA2A|HCFC1)" w/all.gt; awk -F'\t' '{c=($2+$3)/2; k=($4+$5)/2; mx=($4>$5?$4:$5); mn
... [3122 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -3 de.tsv; head -3 all.gt; head -3 ../ctrl1.tsv; cat de.py; python3 - <<'E'
import pandas as pd
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
print(r.columns.tolist())
h=r[r.baseMean>10000].sort_values('log2FoldChange')
print(h.head(25).to_string())
h=r[r.baseMean>2000].sort_values('log2FoldChange')
print(h.head(25).to_string())
print(r.sort_values('padj').head(30).to_string())
E
```
output:
```
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183
POTEE	1810.5364815912237	-2.333238198742607	0.10138900601894434	-23.012733730781875	3.475646506460327e-117	2.8303927325359675e-113	1	1810.5364815912237
A1BG	4.0668	5.42335	5.24132	5.44252
A1BG-AS1	2.16586	1.36312	1.07933	0.617151
A1CF	0.00488733	0.00785821	0.00475484	0.00710323
target_id	length	eff_length	est_counts	tpm
ENST00000456328.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000362751.1|DDX11L1-202|DDX11L1|1657|processed_transcript|	1657	1497.34	93.8336	1.38754
ENST00000450305.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000002844.2|DDX11L1-201|DDX11L1|632|transcribed_unprocessed_pseudogene|	632	472.415	0	0
import sys; sys.path.insert(0,'w/py')
import pandas as pd, numpy as np
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats
d=pd.read_csv('w/all.gc',sep='\t',header=None,names=['g','pc','c1','c2','k1','k2']).set_index('g')
pc=d['pc']; m=d[['c1','c2','k1','k2']].round().astype(int)
m=m[m.sum(1)>40]
meta=pd.DataFrame({'cond':['c','c','k','k']},index=m.columns)
dds=DeseqDataSet(counts=m.T,metadata=meta,design='~cond',quiet=True); dds.deseq2()
st=DeseqStats(dds,contrast=['cond','k','c'],quiet=True); st.summary()
r=st.results_df; r['pc']=pc.reindex(r.index); r['base']=r.baseMean
r=r.sort_values('padj'); r.to_csv('w/de.tsv',sep='\t')
prin
... [9795 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for i in [40,44,10,11]:
    d=json.load(open(f'r{i}.json')); print('=====',i); print(d['summary'][:3500])
"
```
output:
```
===== 40
baseMean  log2FoldChange           padj
g                                                     
POTEE       1810.536482       -2.333238  2.830393e-113
POTEF        379.454276       -2.276236   1.529651e-38
POTEI       2362.068075       -2.200995  2.966772e-114
CCDC144A     444.029509       -2.183976   2.745318e-34
BEST1        338.804458       -1.829195   6.060876e-17
ZNF780B      588.306431       -1.563353   2.567248e-26
IL20RB      1376.612574       -1.537103   2.139269e-33
NEB          682.076389       -1.527214   8.520403e-23
SLCO1A2      433.813073       -1.391480   5.720441e-17
ERV3-1      2316.145253       -1.374337   2.050966e-48
ZNF891       443.158964       -1.344352   1.414927e-16
ZFP69B       492.008863       -1.325666   1.313021e-13
MFSD4B       426.870823       -1.275005   2.989863e-15
LTB4R        681.556380       -1.251490   2.463031e-19
C1RL         419.011050       -1.250844   8.552385e-12
FAM228B      396.330557       -1.249072   4.346997e-13
DENND4A     1795.860894       -1.248659   7.910957e-06
ZNF852       473.872440       -1.233641   2.117852e-14
CLGN         308.638174       -1.233409   1.686134e-10
NABP1       1291.547030       -1.231296   1.453031e-21
ZNF611       376.367370       -1.225578   1.761087e-09
FAXDC2      1573.199416       -1.224671   2.890496e-29
DNHD1       2632.750422       -1.209111   1.191623e-40
MUC19       1642.053050       -1.177613   2.746454e-29
EPAS1        375.657491       -1.174855   8.178179e-11
ZNF417       563.1591
... [11865 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -3 all.gt; python3 - <<'E'
import pandas as pd
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
print(r.shape, r.log2FoldChange.median())
x=r[(r.baseMean>200)].sort_values('log2FoldChange')
print(x.head(30)[['baseMean','log2FoldChange','padj','pc']].to_string())
x=r[(r.baseMean>2000)&(r.padj<1e-3)].sort_values('stat')
print(x.head(30)[['baseMean','log2FoldChange','padj','pc']].to_string())
E
```
output:
```
A1BG	4.0668	5.42335	5.24132	5.44252
A1BG-AS1	2.16586	1.36312	1.07933	0.617151
A1CF	0.00488733	0.00785821	0.00475484	0.00710323
(18431, 8) -0.007510534125287096
                baseMean  log2FoldChange           padj  pc
g                                                          
GS1-600G8.3   317.165620       -2.640777   5.043097e-41   0
CCDC144CP     329.973612       -2.557333   7.873362e-39   0
POTEE        1810.536482       -2.333238  2.830393e-113   1
AL390726.3    659.941379       -2.315512   1.319928e-51   0
POTEF         379.454276       -2.276236   1.529651e-38   1
LINC01297     464.565479       -2.235163   1.168339e-42   0
POTEI        2362.068075       -2.200995  2.966772e-114   1
CCDC144A      444.029509       -2.183976   2.745318e-34   1
CCDC144B      424.574219       -2.171086   8.144482e-32   0
LINC00656     205.964830       -2.080797   2.856018e-17   0
TLR8-AS1      259.728937       -1.832067   1.550644e-17   0
BEST1         338.804458       -1.829195   6.060876e-17   1
AC073349.2    599.040177       -1.825626   3.938005e-25   0
AC004951.1    391.781550       -1.764405   6.397198e-22   0
FAM106A       331.631652       -1.706117   1.522253e-20   0
PTPRVP        899.312302       -1.699182   8.181754e-30   0
USP32P3       327.301507       -1.694351   1.018506e-15   0
AC006504.1    340.747424       -1.670072   8.921061e-18   0
LINC01873     263.036026       -1.665897   2.361993e-16   0
AC140481.3    583.675214       -1.607668   4.119875e-26   0
FAR2P4       2238.26
... [2499 more chars in r28.json]
```
### r29 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V | tail -26); do python3 -c "
import json;d=json.load(open('$f'));print('==',d['id'],d['arguments']['command'][:250].replace('\n',' '));print(d.get('summary','')[:900])"; done
```
output:
```
== r21 cd $SHELDON_WORKSPACE/w; head -3 de.tsv all.gt all.g; wc -l de.tsv all.gt; cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; head -c 300 $f; echo; done 2>/dev/null | head -150
==> de.tsv <==
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183
POTEE	1810.5364815912237	-2.333238198742607	0.10138900601894434	-23.012733730781875	3.475646506460327e-117	2.8303927325359675e-113	1	1810.5364815912237

==> all.gt <==
A1BG	4.0668	5.42335	5.24132	5.44252
A1BG-AS1	2.16586	1.36312	1.07933	0.617151
A1CF	0.00488733	0.00785821	0.00475484	0.00710323

==> all.g <==
A1BG-AS1|antisense	2.16586	129.013	1.36312	60.0314	1.07933	66.0453	0.617151	29.0059
A1BG|processed_transcript	0.304164	27.122	0.481161	26.8062	0.34737	31.9525	0.284375	17.3891
A1BG|protein_coding	0	0	0	0	0	0	0	0
  18432 de.tsv
  57113 all.gt
  75545 total
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls 
== r22 cd $SHELDON_WORKSPACE; ls -la w; for f in $SHELDON_RETRIEVALS/*.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d.get('args',d))[:300])" ; done 2>&1 | head -150
total 102272
drwxr-xr-x  36 root root     1152 Nov  2 02:58 .
drwxr-xr-x   8 root root      256 Nov  2 01:38 ..
-rw-r--r--   1 root root 22023748 Nov  2 01:51 Homo_sapiens.GRCh38.genes.gtf.gz
-r
... [23077 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; for g in OGT OGA; do echo "## $g"; paste <(cut -f1,2,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | awk -F'\t' -v g=$g '{split($1,a,"|"); if(a[6]==g) printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n",a[5],a[8],$2,$3,$4,$5,$6}'; done; awk -F'\t' '$1=="OGT"||$1=="OGA"||$1=="GFPT1"||$1=="GFPT2"||$1=="ATF4"||$1=="DDIT3"' w/all.gt
```
output:
```
## OGT
OGT-202	protein_coding	5461	80.8806	77.3809	64.588	61.8361
OGT-210	retained_intron	7243	148.267	129.533	63.955	59.4938
OGT-201	protein_coding	3310	0	0	0	0
OGT-208	retained_intron	689	5.96279	9.19448	0.920734	0.333094
OGT-211	processed_transcript	601	2.46684	1.88822	0.0983903	0.407593
OGT-203	protein_coding	556	0.948241	0	0.283173	0.400419
OGT-204	processed_transcript	632	0	0.122764	0	0.140828
OGT-205	processed_transcript	541	172.258	155.203	71.2821	59.2738
OGT-206	retained_intron	400	0.873866	1.58955	2.05044	2.613
OGT-207	retained_intron	421	0.214151	0.85342	0.402513	0.159412
OGT-209	retained_intron	564	2.32071	2.30142	3.43882	4.48167
## OGA
OGA-202	protein_coding	5155	34.1394	34.8943	37.4136	37.4799
OGA-205	protein_coding	5043	7.06917	8.28498	4.0543	2.73325
OGA-207	processed_transcript	1088	7.51057	11.1675	12.7246	13.8996
OGA-209	processed_transcript	1664	4.27273	4.17953	1.54863	1.48434
OGA-201	protein_coding	3263	0.338303	0.434581	0.175201	0.282932
OGA-211	processed_transcript	712	5.63736	2.89972	13.5868	12.2526
OGA-208	processed_transcript	695	10.2308	12.0672	11.6077	11.8735
OGA-206	processed_transcript	743	8.61495	9.70091	16.8923	18.267
OGA-210	processed_transcript	519	29.3679	34.1305	24.7332	36.0192
OGA-203	protein_coding	3314	24.6064	24.997	9.97988	9.44632
OGA-204	protein_coding	769	0.549744	0.488769	0.354285	0.387191
ATF4	447.059	469.372	472.949	465.324
DDIT3	193.509	213.127	182.678	188.249
GFPT1	97.087	103.118	65.5039	67.5649
GFPT2	0.0150965	0.0791074	0.029266	
... [79 more chars in r30.json]
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -40 down20.txt; echo; python3 - <<'E'
import pandas as pd
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
x=r[(r.baseMean>1000)&(r.pc==1)].sort_values('log2FoldChange')
print(x.head(25)[['baseMean','log2FoldChange','padj']].to_string())
E
```
output:
```
RF01956	43.1	0.0	-5.46
MIR3143	37.3	1.1	-4.20
MIR3939	26.2	2.5	-2.94
RNA5SP75	21.1	2.4	-2.72
AL390726.3	68.1	11.8	-2.43
POTEE	28.4	5.2	-2.24
AC060780.3	72.0	16.7	-2.05
MIR421	21.3	5.2	-1.83
FAR2P4	82.0	25.1	-1.67
IL20RB	32.8	9.8	-1.65
AC138393.3	32.0	9.7	-1.63
HTATSF1P2	21.6	6.3	-1.63
AC004674.1	27.1	8.3	-1.59
AC140725.2	30.0	9.4	-1.58
AC118282.4	39.2	12.6	-1.56
MT-TY	48.5	15.8	-1.56
AC005208.1	28.8	9.6	-1.50
AC134978.1	61.5	21.0	-1.50
AC139887.2	69.5	24.2	-1.49
FAXDC2	35.9	12.3	-1.47
GABPB1-AS1	35.6	12.4	-1.45
RN7SL1	45.4	16.3	-1.43
AC079466.1	224.7	85.8	-1.38
ERV3-1	60.1	22.5	-1.38
GUSBP1	24.4	8.8	-1.38
AL009031.1	75.2	28.8	-1.36
F11-AS1	29.6	10.9	-1.36
RN7SL2	77.4	29.6	-1.36
TUFMP1	40.7	15.7	-1.31
MTHFR	59.7	23.7	-1.30
ZNF587	37.9	14.8	-1.30
AC008443.2	27.8	10.8	-1.29
NR2F2-AS1	25.3	9.8	-1.29
DLGAP1-AS2	62.9	25.3	-1.28
MIR3682	24.3	9.4	-1.28
CCDC136	43.8	17.6	-1.26
MCM3AP-AS1	21.7	8.5	-1.26
AL157392.3	48.7	20.0	-1.25
LINC00963	46.6	19.0	-1.25
MIR570	182.3	76.3	-1.25

             baseMean  log2FoldChange           padj
g                                                   
POTEE     1810.536482       -2.333238  2.830393e-113
POTEI     2362.068075       -2.200995  2.966772e-114
IL20RB    1376.612574       -1.537103   2.139269e-33
ERV3-1    2316.145253       -1.374337   2.050966e-48
DENND4A   1795.860894       -1.248659   7.910957e-06
NABP1     1291.547030       -1.231296   1.453031e-21
FAXDC2    1573.199416       -1.224671   2.890496e-29
DNHD1     2632.750422       -1.209111 
... [915 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -3 genes2.pos genes.pos de_pos.tsv; wc -l genes2.pos de_pos.tsv; cd $SHELDON_RETRIEVALS; python3 -c "
import json
d=json.load(open('r17.json')); print(d['arguments']['command'][:1500]); print(d['summary'][:3000])"
```
output:
```
==> genes2.pos <==
ENSG00000223972	1	11869	14409
ENSG00000227232	1	14404	29570
ENSG00000278267	1	17369	17436

==> genes.pos <==
DDX11L1	ENSG00000223972	1	11869	14409
WASH7P	ENSG00000227232	1	14404	29570
MIR6859-1	ENSG00000278267	1	17369	17436

==> de_pos.tsv <==
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base	id	chr	s
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183	ENSG00000196834	2	130459455.0
POTEE	1810.5364815912237	-2.333238198742607	0.10138900601894434	-23.012733730781875	3.475646506460327e-117	2.8303927325359675e-113	1	1810.5364815912237	ENSG00000188219	2	131218067.0
  58676 genes2.pos
   5377 de_pos.tsv
  64053 total
cd $SHELDON_WORKSPACE/w; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
g2=pd.read_csv('g2id.tsv',sep='\t',header=None,names=['g','id']).drop_duplicates('g').set_index('g')
pos=pd.read_csv('genes2.pos',sep='\t',header=None,names=['id','chr','s','e'],dtype={'chr':str}).set_index('id')
r=r.join(g2).join(pos,on='id')
x=r[r.baseMean>300]
print(x.groupby('chr').log2FoldChange.agg(['median','count']).sort_values('median').round(3).T.to_string())
z=x[x.index.str.match(r'^(ZNF|ZFP|ZSCAN|ZKSCAN)')]
print('ZNF all median',z.log2FoldChange.median(), len(z)); print(z.groupby('chr').log2FoldChange.agg(['median','count']).round(2).T.to_string())
# chr19 bins
c=x[x.chr=='19'].copy(); c['bin']=(c.s//5e6).astype(in
... [1970 more chars in r32.json]
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'E'
import pandas as pd, numpy as np
from scipy import stats
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
print(r.shape, r.pc.value_counts().to_dict())
x=r[(r.baseMean>100)]
print('all bm>100: n',len(x),'median lfc',x.log2FoldChange.median().round(3),'frac<-0.4',(x.log2FoldChange<-0.4).mean().round(3))
pc=x[x.pc==1]
print('pc bm>100: n',len(pc),'median',pc.log2FoldChange.median().round(3),'frac<-0.4',(pc.log2FoldChange<-0.4).mean().round(3))
ery=['HMBS','UROS','ALAS2','FECH','PPOX','CPOX','UROD','ALAD','EPOR','TRIM58','KEL','AHSP','GFI1B','RHAG','GATA1','TAL1','KLF1','NFE2','LMO2','LDB1','ZFPM1','HBG1','HBG2','HBE1','HBZ','HBA1','HBA2','HBB','HBD','GYPA','GYPB','GYPC','SLC4A1','SPTA1','SPTB','ANK1','EPB42','TFRC','TFR2','SLC25A37','ABCB10','BLVRB','CA1','CA2','RHD','RHCE','ERMAP','TSPO2','SLC25A38','HEMGN','TMOD1','ALAS1','FLVCR1','MYB','ZNF385D','SOX6','BCL11A','TRIM10','XPO7','SLC2A1','ADD2','DMTN','EPB41','KLF3','TESC','CD36','ICAM4','MKRN1','STRADB']
e=x.reindex([g for g in ery if g in x.index])
print(e[['baseMean','log2FoldChange','padj']].sort_values('log2FoldChange').round(3).to_string())
core=['HMBS','UROS','ALAS2','FECH','PPOX','EPOR','TRIM58','KEL','AHSP','GFI1B','RHAG']
c=x.reindex([g for g in core if g in x.index]).dropna()
print('core n',len(c),'median',c.log2FoldChange.median(), 'frac<-0.4',(c.log2FoldChange<-0.4).mean())
for nm,s in [('core',c),('broad',e.dropna())]:
    print(nm, stats.mannwhitneyu(s.log2FoldChange, pc.drop(s.index,errors='ignore').log2FoldChange))
    # expression-matched null: sample from genes with similar baseMean
    lb=np.log10(pc.baseMean); bins=pd.qcut(lb,20,labels=False); 
    obs=s.log2FoldChange.median(); null=[]
    rng=np.random.default_rng(0)
    sb=bins.reindex(s.index).dropna()
    for _ in range(5000):
        samp=[rng.choice(pc.index[bins==b]) for b in sb]
        null.append(pc.loc[samp].log2FoldChange.median())
    null=np.array(null); print(nm,'obs median',round(obs,3),'null mean',null.mean().round(3),'p',(null<=obs).mean())
E
```
output:
```
(18431, 8) {1: 13300, 0: 5131}
all bm>100: n 12056 median lfc 0.068 frac<-0.4 0.144
pc bm>100: n 10636 median 0.099 frac<-0.4 0.1
           baseMean  log2FoldChange   padj
g                                         
HMBS       3808.966          -0.940  0.000
ERMAP      2564.243          -0.836  0.000
UROS       1663.099          -0.816  0.000
TRIM58      916.747          -0.813  0.000
EPOR        304.385          -0.751  0.000
EPB42       117.859          -0.695  0.026
AHSP        252.363          -0.692  0.001
SOX6        597.876          -0.501  0.001
ICAM4       770.029          -0.487  0.000
KEL        3161.963          -0.458  0.000
SLC4A1      200.774          -0.456  0.063
GYPB        980.556          -0.433  0.001
RHD         631.471          -0.425  0.004
GFI1B      2097.447          -0.366  0.000
ANK1       6458.338          -0.344  0.001
ALAS2      2216.287          -0.331  0.007
ABCB10     4499.359          -0.285  0.001
RHCE        628.649          -0.280  0.074
SPTA1      9819.739          -0.271  0.004
TFR2       6373.163          -0.270  0.002
STRADB     1275.139          -0.231  0.090
PPOX       1593.978          -0.227  0.070
KLF1       1748.487          -0.215  0.151
TMOD1      3745.295          -0.192  0.042
RHAG      17119.141          -0.181  0.035
UROD       9595.485          -0.176  0.044
FECH       3903.669          -0.150  0.127
CA1         860.178          -0.149  0.350
LDB1       6855.489          -0.149  0.097
SLC25A37  22640.396          -0.129  
... [1735 more chars in r33.json]
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE/w; curl -s -m 60 "https://rest.uniprot.org/uniprotkb/stream?query=(xref:interpro-IPR001909)%20AND%20(organism_id:9606)%20AND%20(reviewed:true)&fields=accession,gene_primary&format=tsv" > krab.tsv; wc -l krab.tsv; head -3 krab.tsv
```
output:
```
381 krab.tsv
Entry	Gene Names (primary)
A8K8V0	ZNF785
O14628	ZNF195
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -3 genes2.pos; head -2 g2id.tsv; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
t=pd.read_csv('all.gt',sep='\t',header=None,index_col=0,names=['g','c1','c2','k1','k2'])
t=t[~t.index.duplicated()]
l=np.log2(t+1)
t['l1']=l.k1-(l.c1+l.c2)/2; t['l2']=l.k2-(l.c1+l.c2)/2; t['mn']=t[['l1','l2']].max(1); t['base']=t[['c1','c2']].mean(1)
pc=r['pc']
x=t[(t.base>50)].join(pc,how='inner'); x=x[x.pc==1]
print(x.sort_values('mn').head(30)[['c1','c2','k1','k2','l1','l2']].round(2).to_string())
x=t[(t.base>200)].join(pc,how='inner'); x=x[x.pc==1]
print('base>200, pc');print(x.sort_values('mn').head(15)[['c1','c2','k1','k2','l1','l2']].round(2).to_string())
E
```
output:
```
ENSG00000223972	1	11869	14409
ENSG00000227232	1	14404	29570
ENSG00000278267	1	17369	17436
A1BG	ENSG00000121410
A1BG-AS1	ENSG00000268895
                 c1      c2      k1      k2    l1    l2
g                                                      
ERV3-1        60.61   59.58   23.02   22.03 -1.35 -1.41
MTHFR         67.00   52.35   26.62   20.73 -1.12 -1.47
ZBED9         73.09   67.60   32.11   27.61 -1.11 -1.32
SGK494        62.21   65.03   29.69   26.86 -1.07 -1.21
HMBS         166.92  139.20   72.55   62.13 -1.06 -1.28
NUP62CL       66.31   60.00   29.88   26.96 -1.05 -1.20
SH3BGR        63.87   68.01   31.74   31.33 -1.03 -1.05
BTNL9        114.50  128.88   60.86   54.42 -0.99 -1.14
TGM2          77.62   69.02   37.02   32.18 -0.96 -1.16
INHBE         57.17   51.63   27.36   23.71 -0.96 -1.16
OGT          414.19  378.07  207.02  189.14 -0.93 -1.06
PABPC1L      233.88  208.40  115.36  114.03 -0.93 -0.95
GOLGA8B      114.43  104.76   57.72   46.48 -0.91 -1.22
EPHX2         74.56   78.20   40.56   37.92 -0.90 -0.99
IQSEC2        57.41   50.21   28.61   25.28 -0.89 -1.06
FAM210B       56.71   49.81   28.64   26.22 -0.87 -0.99
RBM41         61.48   55.46   31.85   31.79 -0.85 -0.86
ATF5         253.06  251.04  142.04  138.15 -0.82 -0.86
ZNF655        92.89   76.93   47.51   42.20 -0.82 -0.99
NOSTRIN       60.94   51.98   31.49   28.42 -0.82 -0.96
LYRM7         60.04   45.61   29.44   26.59 -0.81 -0.95
NKIRAS2       83.57   74.63   45.01   40.14 -0.80 -0.96
FBXL13        67.78 
... [1541 more chars in r35.json]
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE; paste <(cut -f1,2,4,5 ctrl1.tsv) <(cut -f4,5 ctrl2.tsv) <(cut -f4,5 kd1.tsv) <(cut -f4,5 kd2.tsv) | grep -E "\|(HMBS|UROS|PKLR|GATA1|ALAS2|FECH|TAL1|KLF1)\|" | awk -F'\t' '{split($1,a,"|"); if($4+$6+$8+$10>1) printf "%s %s %s %s cnt:%s %s %s %s tpm:%s %s %s %s\n",a[1],a[5],a[8],$2,$3,$5,$7,$9,$4,$6,$8,$10}'
```
output:
```
ENST00000371884.6 TAL1-202 protein_coding 4642 cnt:6959.6 4417.92 6868.45 4281.68 tpm:34.3786 34.922 32.8842 30.7702
ENST00000294339.3 TAL1-201 protein_coding 5001 cnt:1262.59 606.295 586.236 389.885 tpm:5.77439 4.4371 2.59858 2.59378
ENST00000459729.1 TAL1-203 processed_transcript 1796 cnt:354.945 252.791 231.48 148.6 tpm:4.80282 5.47518 3.03654 2.93464
ENST00000464796.5 TAL1-204 processed_transcript 237 cnt:136.438 81.6587 67.5522 71.9394 tpm:31.1627 30.3117 15.461 25.9012
ENST00000481091.1 TAL1-206 processed_transcript 504 cnt:261.422 140.336 137.284 51.8969 tpm:16.7724 14.4391 8.55338 4.95485
ENST00000342741.6 PKLR-201 protein_coding 3047 cnt:6635.6 3945.75 3637.69 2445.29 tpm:50.8852 48.4236 27.0392 27.3083
ENST00000392414.7 PKLR-202 protein_coding 2479 cnt:604.399 690.252 709.315 258.706 tpm:5.7699 10.5462 6.56393 3.59921
ENST00000622016.4 UROS-212 protein_coding 563 cnt:9.56719 5.23653 1.92072 2.04001 tpm:0.524737 0.460414 0.102267 0.165923
ENST00000470483.1 UROS-209 processed_transcript 777 cnt:22.5031 12.1171 15.411 11.025 tpm:0.8071 0.696156 0.536183 0.581964
ENST00000484541.5 UROS-210 processed_transcript 857 cnt:151.793 95.1188 88.1465 59.3821 tpm:4.81967 4.83721 2.71468 2.77065
ENST00000368786.5 UROS-203 protein_coding 1216 cnt:716.224 455.818 500.463 250.361 tpm:15.0125 15.297 10.1717 7.68028
ENST00000465577.6 UROS-208 nonsense_mediated_decay 1100 cnt:24.4243 14.0261 8.26855 0 tpm:0.575105 0.52882 0.188801 0
ENST00000650587.1 UROS-222 protein_coding 1172 cnt:26.
... [5897 more chars in r36.json]
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'E'
import pandas as pd, numpy as np
from scipy.stats import mannwhitneyu
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
g2=pd.read_csv('g2id.tsv',sep='\t',header=None,names=['g','id']).drop_duplicates('g').set_index('g')
pos=pd.read_csv('genes2.pos',sep='\t',header=None,names=['id','chr','s','e'],dtype={'chr':str}).set_index('id')
r=r.join(g2).join(pos,on='id')
k=set(pd.read_csv('krab.tsv',sep='\t').iloc[:,1].dropna())
x=r[(r.baseMean>100)&(r.pc==1)].copy()
x['krab']=x.index.isin(k)
print('KRAB expressed',x.krab.sum(),'of',len(k))
x['lb']=np.log10(x.baseMean); x['q']=pd.qcut(x.lb,20,labels=False)
rng=np.random.default_rng(0)
def test(mask,name):
    s=x[mask]; bg=x[~mask]
    obs=s.log2FoldChange.median()
    null=[]
    groups={q:bg[bg.q==q].log2FoldChange.values for q in range(20)}
    cnt=s.q.value_counts()
    for i in range(5000):
        v=np.concatenate([rng.choice(groups[q],n,replace=False) for q,n in cnt.items()])
        null.append(np.median(v))
    null=np.array(null)
    p=(np.sum(null<=obs)+1)/(len(null)+1)
    mw=mannwhitneyu(s.log2FoldChange,bg.log2FoldChange,alternative='less').pvalue
    print(f'{name}: n={len(s)} median={obs:.3f} null median={np.median(null):.3f} [{np.percentile(null,0.5):.3f},{np.percentile(null,99.5):.3f}] perm p={p:.2e} MW p={mw:.2e} frac_down_padj<.05={((s.padj<.05)&(s.log2FoldChange<0)).mean():.2f} up={((s.padj<.05)&(s.log2FoldChange>0)).mean():.2f}')
test(x.krab,'KRAB-ZFP all')
test(x.krab&(x.chr=='19'),'KRAB-ZFP chr19')
test(x.krab&(x.chr!='19'),'KRAB-ZFP non-chr19')
test((~x.krab)&(x.chr=='19'),'non-KRAB chr19 pc')
znf_nonkrab=x.index.str.match(r'^(ZNF|ZFP|ZSCAN|ZKSCAN|ZBTB)')&~x.krab
test(znf_nonkrab,'ZNF-named non-KRAB')
erv=x.index.str.match(r'^ERV')
print(x[erv][['baseMean','log2FoldChange','padj']])
test(erv,'ERV-derived pc genes')
E
```
output:
```
KRAB expressed 252 of 380
KRAB-ZFP all: n=252 median=-0.315 null median=0.033 [-0.035,0.107] perm p=2.00e-04 MW p=5.32e-54 frac_down_padj<.05=0.45 up=0.06
KRAB-ZFP chr19: n=141 median=-0.390 null median=0.011 [-0.092,0.106] perm p=2.00e-04 MW p=3.41e-43 frac_down_padj<.05=0.48 up=0.01
KRAB-ZFP non-chr19: n=111 median=-0.205 null median=0.042 [-0.066,0.147] perm p=2.00e-04 MW p=1.10e-14 frac_down_padj<.05=0.41 up=0.12
non-KRAB chr19 pc: n=687 median=0.225 null median=0.078 [0.036,0.116] perm p=1.00e+00 MW p=1.00e+00 frac_down_padj<.05=0.08 up=0.43
ZNF-named non-KRAB: n=188 median=-0.025 null median=0.067 [-0.007,0.144] perm p=6.00e-04 MW p=2.60e-05 frac_down_padj<.05=0.22 up=0.19
            baseMean  log2FoldChange          padj
g                                                 
ERV3-1   2316.145253       -1.374337  2.050966e-48
ERVK3-1  2277.490895       -0.494192  9.844435e-07
ERVW-1    544.885753       -0.635159  2.408796e-05
ERV-derived pc genes: n=3 median=-0.635 null median=0.106 [-0.503,0.557] perm p=1.40e-03 MW p=2.77e-03 frac_down_padj<.05=1.00 up=0.00
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE; paste <(cut -f1,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | tail -n +2 | awk -F'\t' '{split($1,a,"|"); print a[6]"\t"a[5]"\t"a[8]"\t"$2"\t"$3"\t"$4"\t"$5}' > w/tx.tsv; python3 - <<'E'
import pandas as pd, numpy as np
t=pd.read_csv('w/tx.tsv',sep='\t',header=None,names=['g','tx','bt','c1','c2','k1','k2'])
t['ri']=t.bt=='retained_intron'; t['pcd']=t.bt=='protein_coding'
ri=t[t.ri].groupby('g')[['c1','c2','k1','k2']].sum(); pc=t[t.pcd].groupby('g')[['c1','c2','k1','k2']].sum()
j=ri.join(pc,lsuffix='_ri',rsuffix='_pc',how='inner')
j=j[(j[['c1_ri','c2_ri']].mean(1)>5)&(j[['c1_pc','c2_pc']].mean(1)>5)]
for s in ['c1','c2','k1','k2']: j['f'+s]=j[s+'_ri']/(j[s+'_ri']+j[s+'_pc'])
j['d1']=j.fk1-(j.fc1+j.fc2)/2; j['d2']=j.fk2-(j.fc1+j.fc2)/2
j['lr']=np.log2((j.k1_ri+j.k2_ri+1)/(j.c1_ri+j.c2_ri+1))-np.log2((j.k1_pc+j.k2_pc+1)/(j.c1_pc+j.c2_pc+1))
print(len(j),'median RI-frac delta',j.d1.median(),j.d2.median(),'median log2 RI/PC shift',j.lr.median(), 'sd',j.lr.std())
j['both']=j[['d1','d2']].max(axis=1)
print(j.sort_values('both')[['fc1','fc2','fk1','fk2','lr']].head(20).round(3).to_string())
print('rank of OGT by lr', (j.lr<j.loc['OGT','lr']).sum(), 'of', len(j), 'z', (j.loc['OGT','lr']-j.lr.median())/j.lr.std())
print(j.loc[['OGT','OGA']][['fc1','fc2','fk1','fk2','lr']])
E
```
output:
```
2225 median RI-frac delta 0.009308723582684295 0.020066446942272706 median log2 RI/PC shift 0.14659164413145215 sd 0.4671098292095881
           fc1    fc2    fk1    fk2     lr
g                                         
PRR3     0.418  0.480  0.244  0.262 -1.119
MAGT1    0.388  0.305  0.165  0.141 -1.369
DCP2     0.211  0.286  0.069  0.055 -2.052
HMGCS1   0.406  0.395  0.233  0.250 -1.070
BUB1     0.287  0.305  0.146  0.142 -1.307
LUC7L2   0.423  0.410  0.269  0.243 -1.041
XRCC6    0.181  0.245  0.070  0.009 -2.590
UBA6     0.318  0.297  0.165  0.102 -1.386
CEP152   0.307  0.354  0.190  0.043 -1.671
ERVK3-1  0.400  0.419  0.274  0.241 -0.960
OGT      0.658  0.650  0.522  0.519 -0.799
NKTR     0.779  0.755  0.636  0.637 -0.898
CRAMP1   0.507  0.434  0.340  0.279 -0.863
KMT2C    0.301  0.273  0.140  0.158 -1.110
CRCP     0.202  0.196  0.047  0.073 -1.529
DDX46    0.537  0.527  0.386  0.410 -0.771
ZNF195   0.274  0.279  0.158  0.130 -0.997
ZNF595   0.434  0.405  0.302  0.300 -0.745
MTMR1    0.446  0.458  0.334  0.328 -0.669
TUBE1    0.700  0.791  0.632  0.613 -0.812
rank of OGT by lr 68 of 2225 z -2.02425894466186

[stderr]
<stdin>:5: Pandas4Warning: The 'lsuffix' and 'rsuffix' keywords in DataFrame.join are deprecated and will be removed in a future version. Use the 'suffixes' keyword instead.
<stdin>:6: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
Traceback (most recent call last):
  File "<stdin>", line 14, in <module>
  File "/
... [1246 more chars in r38.json]
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE/w; zcat full.gtf.gz | awk -F'\t' '$3=="transcript" && ($9 ~ /gene_name "(HMBS|UROS|ALAS2|PKLR)"/)' | python3 -c "
import sys,re
for l in sys.stdin:
    f=l.split('\t'); a=f[8]
    tid=re.search('transcript_id \"([^\"]+)',a).group(1); tn=re.search('transcript_name \"([^\"]+)',a).group(1)
    tb=re.search('transcript_biotype \"([^\"]+)',a).group(1)
    tss=f[3] if f[6]=='+' else f[4]
    print(tn,tid,f[0],f[6],tss,f[3],f[4],tb)
" | sort -k5,5n > tss_ery.txt; cat tss_ery.txt
```
output:
```
ALAS2-208 ENST00000498636 X - 55020433 55009113 55020433 protein_coding
ALAS2-207 ENST00000493869 X - 55030976 55017615 55030976 protein_coding
ALAS2-202 ENST00000335854 X - 55030977 55009089 55030977 protein_coding
ALAS2-203 ENST00000396198 X - 55030977 55009055 55030977 protein_coding
ALAS2-204 ENST00000455688 X - 55030977 55020334 55030977 protein_coding
ALAS2-205 ENST00000463868 X - 55030977 55017560 55030977 processed_transcript
ALAS2-206 ENST00000477869 X - 55030977 55017650 55030977 protein_coding
ALAS2-209 ENST00000644983 X - 55030977 55021266 55030977 protein_coding
ALAS2-210 ENST00000650242 X - 55030977 55009055 55030977 protein_coding
ALAS2-201 ENST00000330807 X - 55031064 55009055 55031064 protein_coding
HMBS-207 ENST00000536185 11 + 119084866 119084866 119089739 processed_transcript
HMBS-222 ENST00000545621 11 + 119084881 119084881 119092500 nonsense_mediated_decay
HMBS-223 ENST00000545901 11 + 119084881 119084881 119088975 retained_intron
HMBS-201 ENST00000278715 11 + 119084883 119084883 119093547 protein_coding
HMBS-203 ENST00000442944 11 + 119084883 119084883 119093512 protein_coding
HMBS-209 ENST00000537841 11 + 119084885 119084885 119093516 protein_coding
HMBS-214 ENST00000542729 11 + 119084885 119084885 119093546 protein_coding
HMBS-218 ENST00000543821 11 + 119084888 119084888 119090046 retained_intron
HMBS-226 ENST00000640813 11 + 119084898 119084898 119093483 nonsense_mediated_decay
HMBS-225 ENST00000546302 11 + 119084900 119084900 119092163 protein_codin
... [3740 more chars in r39.json]
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'E'
import json
for f in ['oga.json','ogt.json']:
  d=json.load(open(f)); print('##',d.get('display_name'),d.get('strand'),d.get('start'),d.get('end'))
  ts=d['Transcript']
  can=[t for t in ts if t.get('is_canonical')][0]
  ce=sorted([(e['start'],e['end']) for e in can['Exon']],reverse=(d['strand']==-1))
  introns=[]
  for a,b in zip(ce[:-1],ce[1:]):
    lo=min(a[1],b[1]) if d['strand']==1 else b[1]; 
  # intron coords
  ex=sorted([(e['start'],e['end']) for e in can['Exon']])
  intr=[(ex[i][1]+1,ex[i+1][0]-1) for i in range(len(ex)-1)]
  if d['strand']==-1: intr=intr[::-1]
  print('canonical',can['display_name'],len(ex),'exons')
  for t in ts:
    exs=sorted([(e['start'],e['end']) for e in t['Exon']])
    cov=[]
    for k,(a,b) in enumerate(intr):
      for s,e in exs:
        if s<=a and e>=b: cov.append(k+1)
    print(t['display_name'],t['biotype'],min(x[0] for x in exs),max(x[1] for x in exs),len(exs),'retains introns',cov)
E
```
output:
```
## OGA -1 101784443 101818620
canonical OGA-202 16 exons
OGA-205 protein_coding 101784443 101818465 15 retains introns []
OGA-202 protein_coding 101784450 101818444 16 retains introns []
OGA-207 protein_coding_CDS_not_defined 101786102 101787965 2 retains introns []
OGA-209 protein_coding_CDS_not_defined 101786134 101799332 7 retains introns []
OGA-201 protein_coding 101784443 101818465 15 retains introns []
OGA-211 protein_coding_CDS_not_defined 101786144 101792946 3 retains introns []
OGA-208 protein_coding_CDS_not_defined 101786534 101798017 7 retains introns []
OGA-206 protein_coding_CDS_not_defined 101786563 101791453 3 retains introns [13]
OGA-210 protein_coding_CDS_not_defined 101792608 101794095 2 retains introns []
OGA-203 protein_coding 101797046 101818465 10 retains introns []
OGA-204 protein_coding 101803747 101817866 6 retains introns []
OGA-212 protein_coding 101784443 101818620 17 retains introns []
OGA-213 protein_coding 101784443 101818465 14 retains introns []
OGA-214 protein_coding 101784443 101818465 15 retains introns []
OGA-215 protein_coding 101784443 101818465 16 retains introns []
OGA-216 protein_coding 101784443 101818465 16 retains introns []
OGA-217 protein_coding 101784443 101818465 15 retains introns []
OGA-218 protein_coding 101784443 101818465 4 retains introns []
OGA-219 protein_coding 101784443 101818465 16 retains introns []
OGA-220 protein_coding 101784443 101818465 15 retains introns []
OGA-221 protein_coding 101784443 101818465 17 retains
... [3903 more chars in r40.json]
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE; paste <(cut -f1,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(HMBS|UROS)\|" > w/hu_tpm.tsv; python3 - <<'E'
import pandas as pd, numpy as np
t=pd.read_csv('w/hu_tpm.tsv',sep='\t',header=None)
t['tid']=t[0].str.split('|').str[0].str.split('.').str[0]
t=t.set_index('tid')[[1,2,3,4]]; t.columns=['c1','c2','k1','k2']
s=pd.read_csv('w/tss_ery.txt',sep=' ',header=None,index_col=1)
def grp(r):
    g=r[0].split('-')[0]; p=r[4]
    if g=='HMBS': return 'HMBS_hk(ex1)' if p<119086000 else ('HMBS_ery(ex2)' if p<119089000 else 'HMBS_internal')
    if g=='UROS': return 'UROS_hk(ex1)' if p>125822000 else ('UROS_ery(~125816)' if p>125814000 else 'UROS_internal')
s['grp']=s.apply(grp,axis=1)
t=t.join(s['grp'])
a=t.groupby('grp').sum()
a['lfc_c1k1']=np.log2((a.k1+.1)/(a.c1+.1)); a['lfc_c2k2']=np.log2((a.k2+.1)/(a.c2+.1))
a['lfc_mean']=np.log2((a.k1+a.k2+.2)/(a.c1+a.c2+.2))
print(a.round(2))
# protein coding only
pcset=s[s[7]=='protein_coding'].index
b=t[t.index.isin(pcset)].groupby('grp').sum(); b['lfc']=np.log2((b.k1+b.k2+.2)/(b.c1+b.c2+.2)); print(b.round(2))
E
```
output:
```
c1     c2     k1     k2  lfc_c1k1  lfc_c2k2  lfc_mean
grp                                                                        
HMBS_ery(ex2)      99.25  76.93  37.46  29.39     -1.40     -1.39     -1.40
HMBS_hk(ex1)       61.35  57.63  30.85  29.16     -0.99     -0.98     -0.99
HMBS_internal       6.32   4.64   4.24   3.58     -0.56     -0.36     -0.47
UROS_ery(~125816)  19.99  17.64  10.65  10.33     -0.90     -0.77     -0.84
UROS_hk(ex1)       10.66  11.54   6.55   5.85     -0.69     -0.97     -0.83
UROS_internal      17.36  17.17   8.07   7.37     -1.10     -1.21     -1.15
                      c1     c2     k1     k2   lfc
grp                                                
HMBS_ery(ex2)      44.90  26.35  14.81  13.33 -1.33
HMBS_hk(ex1)       21.08  28.98  10.76   4.09 -1.74
UROS_ery(~125816)  15.59  15.45  10.65   8.16 -0.72
UROS_hk(ex1)        3.92   3.34   2.49   1.89 -0.70
UROS_internal       9.41   9.30   4.14   3.48 -1.27
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE/w; curl -s -m 60 "https://rest.uniprot.org/uniprotkb/stream?query=(keyword:KW-0156)%20AND%20(organism_id:9606)%20AND%20(reviewed:true)&fields=accession,gene_primary&format=tsv" > chromreg.tsv; wc -l chromreg.tsv; python3 - <<'E'
import pandas as pd
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
c=set(pd.read_csv('chromreg.tsv',sep='\t').iloc[:,1].dropna())
x=r[r.index.isin(c)&(r.baseMean>200)].sort_values('log2FoldChange')
print(len(x)); print(x.head(25)[['baseMean','log2FoldChange','padj']].to_string())
E
```
output:
```
317 chromreg.tsv
275
             baseMean  log2FoldChange          padj
g                                                  
PRDM9      273.337106       -0.922498  7.786810e-06
RAG1       435.971072       -0.719917  1.463371e-05
ASH1L     4036.093114       -0.702831  6.553639e-15
DTX3L      573.107523       -0.662797  1.650348e-05
OGT      40910.177556       -0.658755  7.631158e-18
EP400P1   2082.756999       -0.535171  4.338214e-07
PRMT6      421.657126       -0.481681  1.324151e-02
BRCC3      576.917329       -0.460666  9.163119e-03
ZNF518B   2120.098454       -0.443718  1.838225e-04
MBTD1     1578.052257       -0.422334  1.462021e-04
NCOR1     5699.388870       -0.412984  8.323632e-07
NSD1      3059.064003       -0.393468  8.271873e-05
KMT2D    10585.498242       -0.386089  7.303636e-06
L3MBTL1   1156.617838       -0.369668  2.048604e-03
GFI1B     2097.447240       -0.365730  3.224707e-04
L3MBTL3    429.974145       -0.357735  4.319596e-02
ING5      1212.517733       -0.345639  4.415570e-03
ATRX      1644.638137       -0.345620  1.267068e-03
RB1       1923.872344       -0.339728  1.688701e-03
KMT2A    10345.310011       -0.330817  3.057418e-05
SETD1B    1854.830033       -0.327002  6.843767e-03
USP49     1917.149235       -0.291710  1.078512e-02
CHD9      4252.380467       -0.281571  2.833286e-03
PBRM1     2113.427819       -0.267063  1.382703e-02
BPTF      7342.482431       -0.258856  5.188784e-03
```
### r43 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for i in [12,13,14,45,46]:
    d=json.load(open(f'r{i}.json')); print('=====',i); print(d['summary'][:2500])
"
```
output:
```
===== 12
POTEE	ENSG00000188219	2	131218067	131265278
FAR2P4	ENSG00000231431	2	131279290	131309068
ERV3-1	ENSG00000213462	7	64990809	65006743
ENST00000394323.2 ERV3-1-201 protein_coding 2719 29.6386 24.7505 8.3987 7.89552
ENST00000528878.1 ERV3-1-202 processed_transcript 1729 15.1474 16.9689 6.51301 6.42342
ENST00000535538.1 ERV3-1-203 processed_transcript 358 15.824 17.8602 8.10409 7.71161
ENST00000619314.1 GABPB1-AS1-206 antisense 1076 7.11196 4.04743 4.1219 2.89894
ENST00000560359.1 GABPB1-AS1-204 antisense 709 4.88647 4.83973 1.84791 0.882561
ENST00000499624.3 GABPB1-AS1-202 antisense 16182 13.2498 11.3506 3.93098 3.38862
ENST00000558593.1 GABPB1-AS1-203 antisense 507 10.9208 13.338 2.92507 2.76223
ENST00000587961.1 AC079466.1-201 lincRNA 4453 246.789 202.66 97.1455 74.4154
===== 13
AC079466.1 ENSG00000266976 
GABPB1-AS1 ENSG00000244879 
LINC01667 ENSG00000280081 

[stderr]

gzip: Homo_sapiens.GRCh38.genes.gtf.gz: unexpected end of file

gzip: Homo_sapiens.GRCh38.genes.gtf.gz: unexpected end of file
===== 14
ENSG00000266976 ERVE-5 19 28606688 28615229 1 endogenous retrovirus group E member 5 [Source:HGNC Symbol;Acc:HGNC:58089]
ENSG00000244879 GABPB1-AS1 15 50354758 50372202 1 GABPB1 antisense RNA 1 [Source:HGNC Symbol;Acc:HGNC:44157]
ENSG00000280081 LINC01667 21 9810381 9810503 -1 long intergenic non-protein coding RNA 1667 [Source:HGNC Symbol;Acc:HGNC:52455]
===== 45
ENST00000357308.8 GFPT1-201;ENST00000361060.5 GFPT1-202;ENST00000493759.2 GFPT1-203;ENST00000494201.1 GFPT
... [3196 more chars in r43.json]
```
### r44 (ok=True)
```
cd $SHELDON_WORKSPACE/w; ls go* 2>/dev/null; Q='<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE Query><Query virtualSchemaName="default" formatter="TSV" header="0" uniqueRows="1" count="" datasetConfigVersion="0.6"><Dataset name="hsapiens_gene_ensembl" interface="default"><Attribute name="ensembl_gene_id"/><Attribute name="external_gene_name"/><Attribute name="go_id"/><Attribute name="name_1006"/><Attribute name="namespace_1003"/></Dataset></Query>'; curl -s -m 280 --data-urlencode "query=$Q" https://www.ensembl.org/biomart/martservice -o go.tsv; wc -l go.tsv; head -3 go.tsv
```
output:
```
0 go.tsv
{"detail":"Method Not Allowed"}
```
### r45 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -2 de_pos.tsv; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_csv('de.tsv',sep='\t',index_col=0)
g2=pd.read_csv('g2id.tsv',sep='\t',header=None,names=['g','id']).drop_duplicates('g').set_index('g')
pos=pd.read_csv('genes2.pos',sep='\t',header=None,names=['id','chr','s','e']).drop_duplicates('id').set_index('id')
r=r.join(g2).join(pos,on='id')
e=r[r.baseMean>200]
print(e.groupby('chr').log2FoldChange.agg(['median','count']).round(3).T.to_string())
for g in ['AC079466.1','XIST','TSIX','JPX','FTX','OGT','GFPT1','HMBS','POTEI','ERV3-1']:
  if g in r.index: print(g, r.loc[g,['chr','s','baseMean','log2FoldChange','padj']].tolist())
x=r[(r.chr=='X')&(r.s>69e6)&(r.s<75e6)&(r.baseMean>300)].sort_values('s')
print(x[['s','baseMean','log2FoldChange']].round(3).to_string())
E
```
output:
```
g	baseMean	log2FoldChange	lfcSE	stat	pvalue	padj	pc	base	id	chr	s
POTEI	2362.0680753133183	-2.2009946971140986	0.09511532856281013	-23.140273291077946	1.8215580841360773e-118	2.966771651632429e-114	1	2362.0680753133183	ENSG00000196834	2	130459455.0
chr            1      10       11       12       13       14      15      16      17       18       19        2       20       21       22        3        4        5        6        7        8        9      MT        X
median     0.082    0.05    0.142    0.067    0.072    0.085    0.08    0.12    0.08    0.058    0.153    0.039    0.165   -0.002    0.127    0.091    0.035    0.091    0.053    0.073    0.114    0.065   0.298    0.146
count   1104.000  413.00  614.000  569.000  171.000  342.000  368.00  539.00  665.00  144.000  772.000  700.000  285.000  125.000  275.000  570.000  351.000  468.000  561.000  529.000  354.000  418.000  16.000  390.000
AC079466.1 ['19', np.int64(28606688), np.float64(23665.06632257482), np.float64(-1.1735316330456167), np.float64(1.7807709683011063e-30)]
XIST ['X', np.int64(73820651), np.float64(43288.37990755522), np.float64(-0.7244408486168219), np.float64(5.083539671676457e-24)]
TSIX ['X', np.int64(73792205), np.float64(638.090109402048), np.float64(-0.9188717350749833), np.float64(1.3965144064514914e-10)]
JPX ['X', np.int64(73944184), np.float64(1154.1395478191919), np.float64(-0.5308926821377719), np.float64(9.041792499376357e-06)]
FTX ['X', np.int64(73946555), np.float64(604.544094430049), np.flo
... [1822 more chars in r45.json]
```
### r46 (ok=True)
```
cd $SHELDON_WORKSPACE; head -2 ctrl1.tsv; paste <(cut -f1,3,5 ctrl1.tsv) <(cut -f5 ctrl2.tsv) <(cut -f5 kd1.tsv) <(cut -f5 kd2.tsv) | grep -E "\|(OGT|OGA)-2" | awk -F'\t' '{split($1,a,"|"); print a[5],a[8],$3,$4,$5,$6}'
```
output:
```
target_id	length	eff_length	est_counts	tpm
ENST00000456328.2|ENSG00000223972.5|OTTHUMG00000000961.2|OTTHUMT00000362751.1|DDX11L1-202|DDX11L1|1657|processed_transcript|	1657	1497.34	93.8336	1.38754
OGA-202 protein_coding 34.1394 34.8943 37.4136 37.4799
OGA-205 protein_coding 7.06917 8.28498 4.0543 2.73325
OGA-207 processed_transcript 7.51057 11.1675 12.7246 13.8996
OGA-209 processed_transcript 4.27273 4.17953 1.54863 1.48434
OGA-201 protein_coding 0.338303 0.434581 0.175201 0.282932
OGA-211 processed_transcript 5.63736 2.89972 13.5868 12.2526
OGA-208 processed_transcript 10.2308 12.0672 11.6077 11.8735
OGA-206 processed_transcript 8.61495 9.70091 16.8923 18.267
OGA-210 processed_transcript 29.3679 34.1305 24.7332 36.0192
OGA-203 protein_coding 24.6064 24.997 9.97988 9.44632
OGA-204 protein_coding 0.549744 0.488769 0.354285 0.387191
OGT-202 protein_coding 80.8806 77.3809 64.588 61.8361
OGT-210 retained_intron 148.267 129.533 63.955 59.4938
OGT-201 protein_coding 0 0 0 0
OGT-208 retained_intron 5.96279 9.19448 0.920734 0.333094
OGT-211 processed_transcript 2.46684 1.88822 0.0983903 0.407593
OGT-203 protein_coding 0.948241 0 0.283173 0.400419
OGT-204 processed_transcript 0 0.122764 0 0.140828
OGT-205 processed_transcript 172.258 155.203 71.2821 59.2738
OGT-206 retained_intron 0.873866 1.58955 2.05044 2.613
OGT-207 retained_intron 0.214151 0.85342 0.402513 0.159412
OGT-209 retained_intron 2.32071 2.30142 3.43882 4.48167
```
### r47 (ok=True)
```
cd $SHELDON_WORKSPACE/w; timeout 280 bash -c 'curl -s https://ftp.ncbi.nlm.nih.gov/gene/DATA/gene2go.gz | zcat | awk -F"\t" "\$1==9606" > gene2go_hs.tsv'; wc -l gene2go_hs.tsv; head -2 gene2go_hs.tsv
```
output:
```
446672 gene2go_hs.tsv
9606	1	GO:0004888	IBA	enables	transmembrane signaling receptor activity	-	Function
9606	1	GO:0005576	HDA	located_in	extracellular region	16502470|27068509|27559042	Component
```

## Final answer
RBFOX2

## Files the agent left in its workspace
- .home/.cache/fontconfig/5f018a096e28842bee1b2786b7e35d1b-le64.cache-12 (62104 B)
- .home/.cache/fontconfig/CACHEDIR.TAG (200 B)
- .home/.cache/matplotlib/fontlist-v3.11.0.json (39842 B)
- .home/.cache/pip/http-v2/0/0/3/4/0/00340dc40d3f38899c8915431c775e447957f2685b9ddb660fe35e1f (1278 B)
- .home/.cache/pip/http-v2/0/0/3/4/0/00340dc40d3f38899c8915431c775e447957f2685b9ddb660fe35e1f.body (5857 B)
- .home/.cache/pip/http-v2/0/5/c/8/d/05c8dd13462bf87d586d4b596a8d75b3bff925e6a723155a996cee8e (1227 B)
- .home/.cache/pip/http-v2/0/5/c/8/d/05c8dd13462bf87d586d4b596a8d75b3bff925e6a723155a996cee8e.body (11476964 B)
- .home/.cache/pip/http-v2/0/a/f/f/9/0aff96846765be2c4ec38fb34c1094927facb1c7e14ba3dde2d4dafe (1301 B)
- .home/.cache/pip/http-v2/0/a/f/f/9/0aff96846765be2c4ec38fb34c1094927facb1c7e14ba3dde2d4dafe.body (7341 B)
- .home/.cache/pip/http-v2/0/c/f/6/e/0cf6e817e2c5554000c735ecab0f3cf492f7d33b50d5a474a801ba24 (1871 B)
- .home/.cache/pip/http-v2/0/c/f/6/e/0cf6e817e2c5554000c735ecab0f3cf492f7d33b50d5a474a801ba24.body (10411 B)
- .home/.cache/pip/http-v2/0/e/b/4/c/0eb4c921b22cb5176450662ad68b665392d706bdc314b998e328bb4c (1239 B)
- .home/.cache/pip/http-v2/0/e/b/4/c/0eb4c921b22cb5176450662ad68b665392d706bdc314b998e328bb4c.body (80264 B)
- .home/.cache/pip/http-v2/1/3/3/3/7/13337fc4299dc7f53229b4058a83ea87f4acb53e2e6eb4ddcc7272fe (1233 B)
- .home/.cache/pip/http-v2/1/3/3/3/7/13337fc4299dc7f53229b4058a83ea87f4acb53e2e6eb4ddcc7272fe.body (490591 B)
- .home/.cache/pip/http-v2/1/9/8/3/d/1983d4776be34cab56a01975400975c2ad60b36c4c0c2b809c2b91a2 (1232 B)
- .home/.cache/pip/http-v2/1/9/8/3/d/1983d4776be34cab56a01975400975c2ad60b36c4c0c2b809c2b91a2.body (37775 B)
- .home/.cache/pip/http-v2/1/9/9/8/2/1998216c5c14833614e1de24ab2b5065623de76ca7a91bb18e2a7075 (1278 B)
- .home/.cache/pip/http-v2/1/9/9/8/2/1998216c5c14833614e1de24ab2b5065623de76ca7a91bb18e2a7075.body (1406 B)
- .home/.cache/pip/http-v2/1/a/b/a/1/1aba1e64b80ada1bf06559d81211170a10d8d03fb5754939b644484b (1193 B)
- .home/.cache/pip/http-v2/1/a/b/a/1/1aba1e64b80ada1bf06559d81211170a10d8d03fb5754939b644484b.body (34025113 B)
- .home/.cache/pip/http-v2/1/b/6/e/c/1b6ec3cc8317d8b6e18d30b85575371f769ed0d38e77ca7f4a8260da (1247 B)
- .home/.cache/pip/http-v2/1/b/6/e/c/1b6ec3cc8317d8b6e18d30b85575371f769ed0d38e77ca7f4a8260da.body (3007 B)
- .home/.cache/pip/http-v2/1/c/2/4/3/1c2431155fe0533a3b191dc33f03cc3b728e1da5ca084ffcfb94a11f (1196 B)
- .home/.cache/pip/http-v2/1/c/2/4/3/1c2431155fe0533a3b191dc33f03cc3b728e1da5ca084ffcfb94a11f.body (8871592 B)
- .home/.cache/pip/http-v2/1/f/d/d/a/1fddaa47f7a610d283ac11963e1056ae7e348159246655cb5024f3fc (1248 B)
- .home/.cache/pip/http-v2/1/f/d/d/a/1fddaa47f7a610d283ac11963e1056ae7e348159246655cb5024f3fc.body (7021 B)
- .home/.cache/pip/http-v2/2/0/a/7/b/20a7b99e149a3bf617c8dc9dec4f325181fce7c2dba08f1493fe6bfc (1248 B)
- .home/.cache/pip/http-v2/2/0/a/7/b/20a7b99e149a3bf617c8dc9dec4f325181fce7c2dba08f1493fe6bfc.body (9274 B)
- .home/.cache/pip/http-v2/2/0/e/1/0/20e10f4fc988909a746bf843c101fcfdd9ccd6c16c4cc28a5a0f489b (1237 B)
- .home/.cache/pip/http-v2/2/0/e/1/0/20e10f4fc988909a746bf843c101fcfdd9ccd6c16c4cc28a5a0f489b.body (22228 B)
- .home/.cache/pip/http-v2/2/0/f/8/e/20f8e32fbbd222b07b90711a17c2c6d7823c1d84841b7cdce96f6170 (1246 B)
- .home/.cache/pip/http-v2/2/0/f/8/e/20f8e32fbbd222b07b90711a17c2c6d7823c1d84841b7cdce96f6170.body (2351 B)
- .home/.cache/pip/http-v2/2/5/c/0/3/25c03f37e34f43b9fd9c0e92d3f03e251d5c74dda82b7ae5168f7b07 (1214 B)
- .home/.cache/pip/http-v2/2/5/c/0/3/25c03f37e34f43b9fd9c0e92d3f03e251d5c74dda82b7ae5168f7b07.body (10054 B)
- .home/.cache/pip/http-v2/2/6/4/1/7/264179aeab1d8942e5f72419f2c39e8a5577779f5155b081e3ad0fd8 (1897 B)
- .home/.cache/pip/http-v2/2/6/4/1/7/264179aeab1d8942e5f72419f2c39e8a5577779f5155b081e3ad0fd8.body (2732 B)
- .home/.cache/pip/http-v2/2/b/1/d/2/2b1d293c3d18b4323770d2cd4fd26b0d9830fd0996d25d67d5bf7d2c (1257 B)
- .home/.cache/pip/http-v2/2/b/1/d/2/2b1d293c3d18b4323770d2cd4fd26b0d9830fd0996d25d67d5bf7d2c.body (92853 B)
- .home/.cache/pip/http-v2/2/c/6/6/7/2c667a763e0bc93c709e83228dd85ed16ae24e13705712670c4e4e72 (1261 B)
- .home/.cache/pip/http-v2/2/c/6/6/7/2c667a763e0bc93c709e83228dd85ed16ae24e13705712670c4e4e72.body (13427 B)
- .home/.cache/pip/http-v2/2/e/5/e/9/2e5e99253d01ea04be344f61f4a1817de16750577cdc3a149662bb92 (1251 B)
- .home/.cache/pip/http-v2/2/e/5/e/9/2e5e99253d01ea04be344f61f4a1817de16750577cdc3a149662bb92.body (2403 B)
- .home/.cache/pip/http-v2/2/e/a/6/6/2ea66aef50b284007e3b2d86e710eef69978496a8eb6307200dac36b (1870 B)
- .home/.cache/pip/http-v2/2/e/a/6/6/2ea66aef50b284007e3b2d86e710eef69978496a8eb6307200dac36b.body (5296 B)
- .home/.cache/pip/http-v2/2/f/a/2/e/2fa2e4e3e97bf8bb8f82ceb73e73b44ec145184c61dac2b5f54a0be6 (1206 B)
- .home/.cache/pip/http-v2/2/f/a/2/e/2fa2e4e3e97bf8bb8f82ceb73e73b44ec145184c61dac2b5f54a0be6.body (21592 B)
- .home/.cache/pip/http-v2/3/1/5/3/9/31539552f2303282ae40da968a51b4e53cadfeaff6b349f1c1a078d2 (1875 B)
- .home/.cache/pip/http-v2/3/1/5/3/9/31539552f2303282ae40da968a51b4e53cadfeaff6b349f1c1a078d2.body (1575372 B)
- .home/.cache/pip/http-v2/3/2/4/d/4/324d452fb0049fb2bf10d8b96263e1f9fd84df3bc269e3e4a4b15750 (1902 B)
- .home/.cache/pip/http-v2/3/2/4/d/4/324d452fb0049fb2bf10d8b96263e1f9fd84df3bc269e3e4a4b15750.body (3093 B)
- .home/.cache/pip/http-v2/3/7/6/8/8/37688fc067f54df45b3c1c8ec22ddb4d6f977c9fd50167dc58f8a2af (1872 B)
- .home/.cache/pip/http-v2/3/7/6/8/8/37688fc067f54df45b3c1c8ec22ddb4d6f977c9fd50167dc58f8a2af.body (118847 B)
- .home/.cache/pip/http-v2/3/e/4/5/2/3e452bf333df8ab434b237eb8b1e3beee7a01b16817f3cf5b8996639 (1871 B)
- .home/.cache/pip/http-v2/3/e/4/5/2/3e452bf333df8ab434b237eb8b1e3beee7a01b16817f3cf5b8996639.body (785194 B)
- .home/.cache/pip/http-v2/3/f/c/c/c/3fccc65bc5fb2d1b8343a4cf6d4a69e04c8f39222a676e01378a1021 (1280 B)
- .home/.cache/pip/http-v2/3/f/c/c/c/3fccc65bc5fb2d1b8343a4cf6d4a69e04c8f39222a676e01378a1021.body (139903 B)
- .home/.cache/pip/http-v2/4/1/a/e/c/41aec2e5bdd903f15f1f1118d58b99344b8ac4e9c7e16a7d1b8cc25e (1276 B)
- .home/.cache/pip/http-v2/4/1/a/e/c/41aec2e5bdd903f15f1f1118d58b99344b8ac4e9c7e16a7d1b8cc25e.body (6540 B)
- .home/.cache/pip/http-v2/4/4/e/5/b/44e5b11a6caa92636d8ccfe658d420ba4ed8f67f7f4e835b214255aa (1899 B)
- .home/.cache/pip/http-v2/4/4/e/5/b/44e5b11a6caa92636d8ccfe658d420ba4ed8f67f7f4e835b214255aa.body (14909 B)
- .home/.cache/pip/http-v2/4/5/9/c/1/459c164d9ee240dc086ea20e4130182feceabd583aa5367be8f6a67c (1900 B)
- .home/.cache/pip/http-v2/4/5/9/c/1/459c164d9ee240dc086ea20e4130182feceabd583aa5367be8f6a67c.body (11311 B)
- .home/.cache/pip/http-v2/4/5/d/d/2/45dd2436f4b4b72ab1a28d7f19a688bea2e67a50dc555bc7159b3717 (1276 B)
- .home/.cache/pip/http-v2/4/5/d/d/2/45dd2436f4b4b72ab1a28d7f19a688bea2e67a50dc555bc7159b3717.body (6515 B)
- .home/.cache/pip/http-v2/4/6/d/9/3/46d931d6c389ff3935eb8d9163f587b3e17d43304a24a23abc49c696 (1898 B)
- .home/.cache/pip/http-v2/4/6/d/9/3/46d931d6c389ff3935eb8d9163f587b3e17d43304a24a23abc49c696.body (2123 B)
- .home/.cache/pip/http-v2/4/6/d/d/6/46dd6c7d38d9678c38989b4cd14dca9da87ef21be758c0f56968decd (1899 B)
- .home/.cache/pip/http-v2/4/6/d/d/6/46dd6c7d38d9678c38989b4cd14dca9da87ef21be758c0f56968decd.body (177979 B)
- .home/.cache/pip/http-v2/4/8/0/c/2/480c29137fccd20af26b8fa09120cac07977a7aac4c81a101f3b73e7 (1242 B)
- .home/.cache/pip/http-v2/4/8/0/c/2/480c29137fccd20af26b8fa09120cac07977a7aac4c81a101f3b73e7.body (81994 B)
- .home/.cache/pip/http-v2/4/8/6/f/0/486f0aca9efcfc872ae409fb80fb26beadcc72931995985092ddf39f (1203 B)
- .home/.cache/pip/http-v2/4/8/6/f/0/486f0aca9efcfc872ae409fb80fb26beadcc72931995985092ddf39f.body (118939 B)
- .home/.cache/pip/http-v2/4/a/c/c/f/4accf8e7fe5a5d97a7fd6699c128f9b51ae1e037a94ceefc20ad41e8 (1238 B)
- .home/.cache/pip/http-v2/4/a/c/c/f/4accf8e7fe5a5d97a7fd6699c128f9b51ae1e037a94ceefc20ad41e8.body (5152 B)
- .home/.cache/pip/http-v2/4/b/c/2/2/4bc2254e8e4d54c633c048f7452da2dca4b5903c06f90a1620dc81ff (1239 B)
- .home/.cache/pip/http-v2/4/b/c/2/2/4bc2254e8e4d54c633c048f7452da2dca4b5903c06f90a1620dc81ff.body (26362 B)
- .home/.cache/pip/http-v2/4/d/7/5/e/4d75e65dff914facce83de04c93cd89305f0b11d18ddd5b532dd7c93 (1190 B)
- .home/.cache/pip/http-v2/4/d/7/5/e/4d75e65dff914facce83de04c93cd89305f0b11d18ddd5b532dd7c93.body (38268 B)
- .home/.cache/pip/http-v2/4/e/e/3/1/4ee3138b60ee0c1b5c7c6d39d2830adba9f08a2f0a1a300dfb7d80b0 (1874 B)
- .home/.cache/pip/http-v2/4/e/e/3/1/4ee3138b60ee0c1b5c7c6d39d2830adba9f08a2f0a1a300dfb7d80b0.body (423351 B)
- .home/.cache/pip/http-v2/5/2/b/3/2/52b32f78c22c7c141b49830f89592601bcf18d7d1cfa3b0f54832057 (1228 B)
- .home/.cache/pip/http-v2/5/2/b/3/2/52b32f78c22c7c141b49830f89592601bcf18d7d1cfa3b0f54832057.body (31837 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8 (1269 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8.body (6635 B)
- .home/.cache/pip/http-v2/5/9/1/5/9/59159985ab1c6b749595d68122b99f051b3bbcb0d572e7ff8d7b40bf (1202 B)
- .home/.cache/pip/http-v2/5/9/1/5/9/59159985ab1c6b749595d68122b99f051b3bbcb0d572e7ff8d7b40bf.body (775116 B)
- .home/.cache/pip/http-v2/5/d/e/7/4/5de74aa606aaf8588141cbe765382839ecb0982f091a947770ca6fa8 (1276 B)
- .home/.cache/pip/http-v2/5/d/e/7/4/5de74aa606aaf8588141cbe765382839ecb0982f091a947770ca6fa8.body (45571 B)
- .home/.cache/pip/http-v2/6/1/0/1/8/610188904cb9037d66825078d467a156792e646c275ce26b75da9775 (1251 B)
- .home/.cache/pip/http-v2/6/1/0/1/8/610188904cb9037d66825078d467a156792e646c275ce26b75da9775.body (2226 B)
- .home/.cache/pip/http-v2/6/4/c/f/c/64cfc03e83f9fad4049b1d2a1d785c9273270a4ab9788b538f5054e3 (1871 B)
- .home/.cache/pip/http-v2/6/4/c/f/c/64cfc03e83f9fad4049b1d2a1d785c9273270a4ab9788b538f5054e3.body (352598 B)
- .home/.cache/pip/http-v2/6/5/1/e/5/651e58859e8db8c99b9e7068d03984cfd4577518ff0e021c717afbf4 (1277 B)
- .home/.cache/pip/http-v2/6/5/1/e/5/651e58859e8db8c99b9e7068d03984cfd4577518ff0e021c717afbf4.body (3779 B)
- .home/.cache/pip/http-v2/6/5/9/8/a/6598aaf8a5ae43899ef06fead7084fca9c27cea5f13fe04d0150e91f (1233 B)
- .home/.cache/pip/http-v2/6/5/9/8/a/6598aaf8a5ae43899ef06fead7084fca9c27cea5f13fe04d0150e91f.body (7163 B)
- .home/.cache/pip/http-v2/6/6/6/a/e/666ae1e8c9b8247bca43fe81d6930cee9960b8bd2fc12996e1354340 (1228 B)
- .home/.cache/pip/http-v2/6/6/6/a/e/666ae1e8c9b8247bca43fe81d6930cee9960b8bd2fc12996e1354340.body (6519309 B)
- .home/.cache/pip/http-v2/6/6/e/c/7/66ec76a7b6ed4081044f5c7821af293b63c17bc2ac523ff93d5ca7d5 (1873 B)
- .home/.cache/pip/http-v2/6/6/e/c/7/66ec76a7b6ed4081044f5c7821af293b63c17bc2ac523ff93d5ca7d5.body (286196 B)
- .home/.cache/pip/http-v2/6/7/5/2/0/67520c6430e52d3d81d9e711a163cfb5c93d25a1870e0bdb52ea9eae (1236 B)
- .home/.cache/pip/http-v2/6/7/5/2/0/67520c6430e52d3d81d9e711a163cfb5c93d25a1870e0bdb52ea9eae.body (3756 B)
- .home/.cache/pip/http-v2/6/7/9/0/3/67903c176c0f83d1b650cef1ef67cba96f36398c0b20c7ae6d4915b6 (1254 B)
- .home/.cache/pip/http-v2/6/7/9/0/3/67903c176c0f83d1b650cef1ef67cba96f36398c0b20c7ae6d4915b6.body (5462605 B)
- .home/.cache/pip/http-v2/6/9/e/2/b/69e2bd90138f82116ccf40281b18352a8e3174d817cc9189d02aef18 (1281 B)
- .home/.cache/pip/http-v2/6/9/e/2/b/69e2bd90138f82116ccf40281b18352a8e3174d817cc9189d02aef18.body (7079 B)
- .home/.cache/pip/http-v2/6/b/2/2/e/6b22ef655e66995e45017bce9b079f74c4962087b86d81f48240f774 (1234 B)
- .home/.cache/pip/http-v2/6/b/2/2/e/6b22ef655e66995e45017bce9b079f74c4962087b86d81f48240f774.body (21930 B)
- .home/.cache/pip/http-v2/6/c/6/e/e/6c6eeaf6757edbde690577822daacaba826c2b12ce67b57b33e8021d (1233 B)
- .home/.cache/pip/http-v2/6/c/6/e/e/6c6eeaf6757edbde690577822daacaba826c2b12ce67b57b33e8021d.body (8321 B)
- .home/.cache/pip/http-v2/6/e/9/5/e/6e95e98189bddf937993f3feb9469906abbc5e11ade1df01509091e4 (1236 B)
- .home/.cache/pip/http-v2/6/e/9/5/e/6e95e98189bddf937993f3feb9469906abbc5e11ade1df01509091e4.body (348210 B)
- .home/.cache/pip/http-v2/7/1/0/8/f/7108fb94acc29a25a1fdff33412e805bb2116a05168c0c16ebba11fa (1192 B)
- .home/.cache/pip/http-v2/7/1/0/8/f/7108fb94acc29a25a1fdff33412e805bb2116a05168c0c16ebba11fa.body (5198852 B)
- .home/.cache/pip/http-v2/7/1/a/4/4/71a442046063b9a136c5159c2b031ee127445bde859bfdb64a915c39 (1897 B)
- .home/.cache/pip/http-v2/7/1/a/4/4/71a442046063b9a136c5159c2b031ee127445bde859bfdb64a915c39.body (8746 B)
- .home/.cache/pip/http-v2/7/2/8/a/2/728a2f33f382f4dacf08f6df77aad6f3d889f819ba4fa3efad5ec7e4 (1898 B)
- .home/.cache/pip/http-v2/7/2/8/a/2/728a2f33f382f4dacf08f6df77aad6f3d889f819ba4fa3efad5ec7e4.body (138517 B)
- .home/.cache/pip/http-v2/7/2/f/1/f/72f1f771cda8a846ab711ce310ec804b67362c366d502832718add13 (1899 B)
- .home/.cache/pip/http-v2/7/2/f/1/f/72f1f771cda8a846ab711ce310ec804b67362c366d502832718add13.body (80727 B)
- .home/.cache/pip/http-v2/7/3/c/3/a/73c3a780e17f5e947c788a9cb111cdef096f43dbe925001283e27a77 (1901 B)
- .home/.cache/pip/http-v2/7/3/c/3/a/73c3a780e17f5e947c788a9cb111cdef096f43dbe925001283e27a77.body (37310 B)
- .home/.cache/pip/http-v2/7/7/1/c/0/771c07c22f0cf17c6ffb9460a5e542c02f7468cd419613db04fe8f86 (1206 B)
- .home/.cache/pip/http-v2/7/7/1/c/0/771c07c22f0cf17c6ffb9460a5e542c02f7468cd419613db04fe8f86.body (10182 B)
- .home/.cache/pip/http-v2/7/8/c/7/b/78c7bc2162a57c4cdc0667d33528a0ac9456389cc5ef60d69de2a8bf (1871 B)
- .home/.cache/pip/http-v2/7/8/c/7/b/78c7bc2162a57c4cdc0667d33528a0ac9456389cc5ef60d69de2a8bf.body (31278 B)
- .home/.cache/pip/http-v2/7/9/2/1/a/7921ac3318a5cdb592026cc26a94f7a2c1e1f7d3a1dc1e3857fd49f1 (1898 B)
- .home/.cache/pip/http-v2/7/9/2/1/a/7921ac3318a5cdb592026cc26a94f7a2c1e1f7d3a1dc1e3857fd49f1.body (1940 B)
- .home/.cache/pip/http-v2/7/9/5/2/a/7952a1ac9dbd87ae49d6db7456375a6b487aa14d6ff855e17b6c8111 (1192 B)
- .home/.cache/pip/http-v2/7/9/5/2/a/7952a1ac9dbd87ae49d6db7456375a6b487aa14d6ff855e17b6c8111.body (356332 B)
- .home/.cache/pip/http-v2/7/d/1/7/1/7d171d91450aca7f6c8b20492128814bfcc48fc55baa61864b82f408 (1307 B)
- .home/.cache/pip/http-v2/7/d/1/7/1/7d171d91450aca7f6c8b20492128814bfcc48fc55baa61864b82f408.body (3976 B)
- .home/.cache/pip/http-v2/7/f/4/7/a/7f47acfe8524e29f7b580a89074cbf6a173191af0820aef73ec22fa0 (1252 B)
- .home/.cache/pip/http-v2/7/f/4/7/a/7f47acfe8524e29f7b580a89074cbf6a173191af0820aef73ec22fa0.body (5058 B)
- .home/.cache/pip/http-v2/8/0/d/5/a/80d5a310a4c726c6a3c79d2ec4e4b5e78da97b3efa845f5ddb7c2fcc (1288 B)
- .home/.cache/pip/http-v2/8/0/d/5/a/80d5a310a4c726c6a3c79d2ec4e4b5e78da97b3efa845f5ddb7c2fcc.body (2554 B)
- .home/.cache/pip/http-v2/8/7/4/a/2/874a2e976d1c577647a1d46a0622f7bd4650299a23e51bbbaa45c3ce (1275 B)
- .home/.cache/pip/http-v2/8/7/4/a/2/874a2e976d1c577647a1d46a0622f7bd4650299a23e51bbbaa45c3ce.body (62353 B)
- .home/.cache/pip/http-v2/8/8/a/4/a/88a4a90abd3d9a57e417029cb61f00462d27daed6be8ca4d84b8a736 (1253 B)
- .home/.cache/pip/http-v2/8/8/a/4/a/88a4a90abd3d9a57e417029cb61f00462d27daed6be8ca4d84b8a736.body (3295 B)
- .home/.cache/pip/http-v2/8/9/6/7/5/89675f05d421919a519fdd58c1e1c5f5d3819ad98925967fd1704069 (1290 B)
- .home/.cache/pip/http-v2/8/9/6/7/5/89675f05d421919a519fdd58c1e1c5f5d3819ad98925967fd1704069.body (5830 B)
- .home/.cache/pip/http-v2/8/e/a/e/a/8eaea7b1273252b67297539afb810707de89bbdd8c7601b6f5f73d71 (1232 B)
- .home/.cache/pip/http-v2/8/e/a/e/a/8eaea7b1273252b67297539afb810707de89bbdd8c7601b6f5f73d71.body (9119 B)
- .home/.cache/pip/http-v2/9/0/9/d/0/909d04b2088b5bebbb1ed140ec0f01b189e708fe92ac25f5cce1617a (1306 B)
- .home/.cache/pip/http-v2/9/0/9/d/0/909d04b2088b5bebbb1ed140ec0f01b189e708fe92ac25f5cce1617a.body (15009 B)
- .home/.cache/pip/http-v2/9/3/d/a/c/93dace751420225e3d2ce6424b2bbede810b5e2811478b2774542624 (1239 B)
- .home/.cache/pip/http-v2/9/3/d/a/c/93dace751420225e3d2ce6424b2bbede810b5e2811478b2774542624.body (23266 B)
- .home/.cache/pip/http-v2/9/7/3/a/d/973ad0f43e0a82842c5070bf678a81721018190cbf7dbdfcbdb6545d (1253 B)
- .home/.cache/pip/http-v2/9/7/3/a/d/973ad0f43e0a82842c5070bf678a81721018190cbf7dbdfcbdb6545d.body (17665 B)
- .home/.cache/pip/http-v2/9/7/9/c/f/979cf36a0cfaf44efbbabf4c103497381cdba215c8f16ef2842b5e2d (1202 B)
- .home/.cache/pip/http-v2/9/7/9/c/f/979cf36a0cfaf44efbbabf4c103497381cdba215c8f16ef2842b5e2d.body (45617 B)
- .home/.cache/pip/http-v2/9/8/9/0/d/9890d9aea4039c7aba7b0fda327584efe8e8e4ca2f780eedb9c4a03a (1277 B)
- .home/.cache/pip/http-v2/9/8/9/0/d/9890d9aea4039c7aba7b0fda327584efe8e8e4ca2f780eedb9c4a03a.body (2178 B)
- .home/.cache/pip/http-v2/9/b/5/1/6/9b51619e20a708f99372afefd7dbe20a1b5e42ae213f02bf27267976 (1901 B)
- .home/.cache/pip/http-v2/9/b/5/1/6/9b51619e20a708f99372afefd7dbe20a1b5e42ae213f02bf27267976.body (305624 B)
- .home/.cache/pip/http-v2/9/b/8/3/e/9b83e5c748eb7533b7f84be459069e76ce595ec257fd2b44e0b05654 (1871 B)
- .home/.cache/pip/http-v2/9/b/8/3/e/9b83e5c748eb7533b7f84be459069e76ce595ec257fd2b44e0b05654.body (13391 B)
- .home/.cache/pip/http-v2/9/c/8/d/7/9c8d7e3a21aea0aaad2e3481f74395714e8e863a33e6950def548a3c (1275 B)
- .home/.cache/pip/http-v2/9/c/8/d/7/9c8d7e3a21aea0aaad2e3481f74395714e8e863a33e6950def548a3c.body (18156 B)
- .home/.cache/pip/http-v2/a/0/2/a/e/a02ae12c2cda86dbe5d1e4c764177621aaf4bc63848848b16194ca67 (1206 B)
- .home/.cache/pip/http-v2/a/0/2/a/e/a02ae12c2cda86dbe5d1e4c764177621aaf4bc63848848b16194ca67.body (15330 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a (1872 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a.body (38580 B)
- .home/.cache/pip/http-v2/a/1/e/0/a/a1e0a86bad6bf000641a3b4ec8542efc4fb20564c3b5b964ae34d70f (1300 B)
- .home/.cache/pip/http-v2/a/1/e/0/a/a1e0a86bad6bf000641a3b4ec8542efc4fb20564c3b5b964ae34d70f.body (1358 B)
- .home/.cache/pip/http-v2/a/3/e/5/4/a3e54543c3725dd120f2f9ad16a5ee1660cde663f6c748cec9a03c5f (1898 B)
- .home/.cache/pip/http-v2/a/3/e/5/4/a3e54543c3725dd120f2f9ad16a5ee1660cde663f6c748cec9a03c5f.body (690 B)
- .home/.cache/pip/http-v2/a/4/c/7/7/a4c7774304a851dad9a542bf39c9413bd254ed035b05238b9c32e307 (1284 B)
- .home/.cache/pip/http-v2/a/4/c/7/7/a4c7774304a851dad9a542bf39c9413bd254ed035b05238b9c32e307.body (24052 B)
- .home/.cache/pip/http-v2/a/5/6/c/1/a56c179aa807d63158c9ff7ea46e592c4e1220065d818b2849d870d0 (1285 B)
- .home/.cache/pip/http-v2/a/5/6/c/1/a56c179aa807d63158c9ff7ea46e592c4e1220065d818b2849d870d0.body (29979 B)
- .home/.cache/pip/http-v2/a/b/d/d/d/abdddc46265b81c7d6dc73a20f1ad8ef043a66e9e79abdc1379bf71e (1899 B)
- .home/.cache/pip/http-v2/a/b/d/d/d/abdddc46265b81c7d6dc73a20f1ad8ef043a66e9e79abdc1379bf71e.body (13985 B)
- .home/.cache/pip/http-v2/a/c/5/4/0/ac54069ce3005f186e18ca5efecdb2f814d717ad8b72989b4c98c88c (1873 B)
- .home/.cache/pip/http-v2/a/c/5/4/0/ac54069ce3005f186e18ca5efecdb2f814d717ad8b72989b4c98c88c.body (235812 B)
- .home/.cache/pip/http-v2/a/d/c/3/1/adc311f23bee661c9a23b8d1ca003f9ed289dc297bd941c4e96ebba0 (1273 B)
- .home/.cache/pip/http-v2/a/d/c/3/1/adc311f23bee661c9a23b8d1ca003f9ed289dc297bd941c4e96ebba0.body (7552 B)
- .home/.cache/pip/http-v2/b/1/1/9/0/b11909f451f61fb29636217082b1c638b177c59eac335e0200a136e6 (1252 B)
- .home/.cache/pip/http-v2/b/1/1/9/0/b11909f451f61fb29636217082b1c638b177c59eac335e0200a136e6.body (129956 B)
- .home/.cache/pip/http-v2/b/1/f/5/d/b1f5dc01896eee598e8915be35e61304ad2b16363d00711f8576642c (1897 B)
- .home/.cache/pip/http-v2/b/1/f/5/d/b1f5dc01896eee598e8915be35e61304ad2b16363d00711f8576642c.body (126872 B)
- .home/.cache/pip/http-v2/b/2/f/4/e/b2f4e8155493e70b96912c9280fb824b0d9669885872c7519c7b611f (1280 B)
- .home/.cache/pip/http-v2/b/2/f/4/e/b2f4e8155493e70b96912c9280fb824b0d9669885872c7519c7b611f.body (137593 B)
- .home/.cache/pip/http-v2/b/6/3/5/5/b63555b9e82db08c43cbd6548c6d15d51004e60c866fec2002fe25e6 (1896 B)
- .home/.cache/pip/http-v2/b/6/3/5/5/b63555b9e82db08c43cbd6548c6d15d51004e60c866fec2002fe25e6.body (3377 B)
- .home/.cache/pip/http-v2/b/8/6/2/6/b862637a242a4033f1ba3be874e038f3a95ab29277da4c878f7c162d (1901 B)
- .home/.cache/pip/http-v2/b/8/6/2/6/b862637a242a4033f1ba3be874e038f3a95ab29277da4c878f7c162d.body (64599 B)
- .home/.cache/pip/http-v2/b/a/9/9/a/ba99a751150d4e6270490ab171a990a1a4b962a337552aad3ddd0e75 (1897 B)
- .home/.cache/pip/http-v2/b/a/9/9/a/ba99a751150d4e6270490ab171a990a1a4b962a337552aad3ddd0e75.body (2534 B)
- .home/.cache/pip/http-v2/b/c/1/3/6/bc136bd3b2f6ed7e5fd772c204042491e5e162a1a90952601533b5d1 (1275 B)
- .home/.cache/pip/http-v2/b/c/1/3/6/bc136bd3b2f6ed7e5fd772c204042491e5e162a1a90952601533b5d1.body (9118 B)
- .home/.cache/pip/http-v2/c/2/3/e/b/c23ebe1b0ffaf8f3f8879209e9d8c3f132da1eb66f3b624b4826a520 (1221 B)
- .home/.cache/pip/http-v2/c/2/3/e/b/c23ebe1b0ffaf8f3f8879209e9d8c3f132da1eb66f3b624b4826a520.body (410801 B)
- .home/.cache/pip/http-v2/c/4/8/4/d/c484d8e5c3cf3ec96b24d02d88b750cf26dd2594420230fcb91c3285 (1258 B)
- .home/.cache/pip/http-v2/c/4/8/4/d/c484d8e5c3cf3ec96b24d02d88b750cf26dd2594420230fcb91c3285.body (6546 B)
- .home/.cache/pip/http-v2/c/5/b/4/c/c5b4ce150f70569b225af25822480721e80ac2337c815b856210fad1 (1868 B)
- .home/.cache/pip/http-v2/c/5/b/4/c/c5b4ce150f70569b225af25822480721e80ac2337c815b856210fad1.body (6841 B)
- .home/.cache/pip/http-v2/c/8/1/b/1/c81b19d2e95a7cb8ff8fe4cbb70d2fa0360f2380759c981c54e80322 (1262 B)
- ... and 13318 more
