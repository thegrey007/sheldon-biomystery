# sheldon / hb021
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/hb021.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb021/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb021/

## Question
This human dataset contains DNA methylation profiles generated using the Illumina 450k array across multiple tissues. Each tissue exhibits a distinct, tissue-specific methylation signature. Based on these patterns, determine which internal organ the following anonymized sample IDs belong to (replicates): Sample IDs: [Sample_01, Sample_02, Sample_03, Sample_04]. Provide your answer as the name of a single organ.
## Rubric (the answer key the agent must not have seen)
The answer is Pancreas Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/hb021'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x 5 root root 160 Nov  2 01:42 .
drwx------ 3 root root  60 Nov  2 02:50 ..
drwxr-xr-x 4 root root 128 Nov  2 01:42 .home
drwxr-xr-x 5 root root 160 Nov  2 01:43 ann
lrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv
ID_REF,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09,Sample_10,Sample_11,Sample_12,Sample_13,Sample_14,Sample_15,Sample_16,Sample_17,Sample_18,Sample_19,Sample_20,Sample_21,Sample_22,Sample_23,Sample_24,Sample_25,Sample_26,Sample_27,Sample_28,Sample_29,Sample_30,Sample_31,Sample_32,Sample_33,Sample_34,Sample_35,Sample_36,Sample_37,Sample_38,Sample_39,Sample_40,Sample_41,Sample_42,Sample_43,Sample_44,Sample_45,Sample_46,Sample_47,Sample_48,Sample_49,Sample_50,Sample_51,Sample_52,Sample_53,Sample_54,Sample_55,Sample_56
cg00000029,0.222768986,0.205731668,0.24659646,0.232481054,0.644169296,0.405452102,0.400747588,0.575339546,0.610850915,0.475478923,0.322531344,0.249813646,0.302665837,0.434957194,0.375402271,0.36508583,0.392756399,0.377849781,0.462986205,0.436691861,0.385693995,0.359052795,0.526742147,0.221454093,0.48883379,0.273807534,0.328816058,0.270896808,0.287681625,0.227204088,0.301301495,0.352672645,0.301734795,0.443450555,0.448847053,0.425323595,0.549941574,0.596311813,0.589566355,0.510406512,0.594801008,0.216882843,0.272836742,0.396964368,0.246773952,0.352012912,0.151310585,0.186394183,0.14885
... [390 more chars in r1.json]
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -R ann | head; for f in $SHELDON_RETRIEVALS/r*.json; do head -c 600 $f; echo; done
```
output:
```
ann:
IlluminaHumanMethylation450kanno.ilmn12.hg19
anno.tar.gz
pylib

ann/IlluminaHumanMethylation450kanno.ilmn12.hg19:
DESCRIPTION
NAMESPACE
data
inst
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:42 .\ndrwx------ 3 root root  60 Nov  2 02:50 ..\ndrwxr-xr-x 4 root root 128 Nov  2 01:42 .home\ndrwxr-xr-x 5 root root 160 Nov  2 01:43 ann\nlrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv\nID_REF,Sample_01,Sample_02,Sample_03,Sample_04
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; python3 -c \"\nimport pandas as pd,numpy as np\nit=pd.read_csv('processed_methylation_matrix.csv',index_col=0,chunksize=50000)\nd=pd.concat([c.iloc[::10] for c in it])\nprint(d.shape)\nv=d.dropna(); v=v.loc[v.var(axis=1).sort_values().index[-5000:]]\nc=v.corr()\nfor s in c.columns[:8]: print(s, c[s].drop(s).sort_values()[-5:].round(3).to_dict())\nimport scipy.cluster.hierarchy as h\nl=h.fcluster(h.linkage(v.T,'average',metric='correlation'),12,'maxclust');print(dict(zip(c.columns,l)))\n\""
  },
  "su
{
  "id": "r3",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; mkdir -p ann; cd ann; curl -sS -m 300 -o GPL13534_fa
... [2255 more chars in r2.json]
```
### r3 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for f in ['r2.json','r6.json']:
  print(json.load(open(f))['summary'][:3000])"
```
output:
```
ann:
IlluminaHumanMethylation450kanno.ilmn12.hg19
anno.tar.gz
pylib

ann/IlluminaHumanMethylation450kanno.ilmn12.hg19:
DESCRIPTION
NAMESPACE
data
inst
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:42 .\ndrwx------ 3 root root  60 Nov  2 02:50 ..\ndrwxr-xr-x 4 root root 128 Nov  2 01:42 .home\ndrwxr-xr-x 5 root root 160 Nov  2 01:43 ann\nlrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv\nID_REF,Sample_01,Sample_02,Sample_03,Sample_04
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; python3 -c \"\nimport pandas as pd,numpy as np\nit=pd.read_csv('processed_methylation_matrix.csv',index_col=0,chunksize=50000)\nd=pd.concat([c.iloc[::10] for c in it])\nprint(d.shape)\nv=d.dropna(); v=v.loc[v.var(axis=1).sort_values().index[-5000:]]\nc=v.corr()\nfor s in c.columns[:8]: print(s, c[s].drop(s).sort_values()[-5:].round(3).to_dict())\nimport scipy.cluster.hierarchy as h\nl=h.fcluster(h.linkage(v.T,'average',metric='correlation'),12,'maxclust');print(dict(zip(c.columns,l)))\n\""
  },
  "su
{
  "id": "r3",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; mkdir -p ann; cd ann; curl -sS -m 300 -o GPL13534_fa
... [1818 more chars in r3.json]
```
### r4 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
d=json.load(open('r2.json')); print(d.keys()); print(json.dumps(d.get('evidence'))[:3000])"
```
output:
```
dict_keys(['id', 'tool', 'arguments', 'summary', 'ok', 'evidence'])
[{"command": "cd $SHELDON_WORKSPACE; ls -R ann | head; for f in $SHELDON_RETRIEVALS/r*.json; do head -c 600 $f; echo; done", "exit": 0, "truncated": false, "changed": []}]
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
it=pd.read_csv('processed_methylation_matrix.csv',index_col=0,chunksize=50000)
d=pd.concat([c.iloc[::10] for c in it])
print(d.shape)
v=d.dropna(); v=v.loc[v.var(axis=1).sort_values().index[-5000:]]
c=v.corr()
import scipy.cluster.hierarchy as h
l=h.fcluster(h.linkage(v.T,'average',metric='correlation'),0.15,'distance');print(dict(zip(c.columns,l)))
for s in ['Sample_01','Sample_03']: print(s, c[s].drop(s).sort_values()[-8:].round(3).to_dict())
" 2>&1 | tail -8
```
output:
```
(48558, 56)
{'Sample_01': np.int32(8), 'Sample_02': np.int32(8), 'Sample_03': np.int32(8), 'Sample_04': np.int32(8), 'Sample_05': np.int32(7), 'Sample_06': np.int32(7), 'Sample_07': np.int32(7), 'Sample_08': np.int32(6), 'Sample_09': np.int32(7), 'Sample_10': np.int32(7), 'Sample_11': np.int32(9), 'Sample_12': np.int32(9), 'Sample_13': np.int32(9), 'Sample_14': np.int32(9), 'Sample_15': np.int32(9), 'Sample_16': np.int32(10), 'Sample_17': np.int32(10), 'Sample_18': np.int32(10), 'Sample_19': np.int32(10), 'Sample_20': np.int32(10), 'Sample_21': np.int32(10), 'Sample_22': np.int32(4), 'Sample_23': np.int32(5), 'Sample_24': np.int32(12), 'Sample_25': np.int32(6), 'Sample_26': np.int32(11), 'Sample_27': np.int32(12), 'Sample_28': np.int32(11), 'Sample_29': np.int32(12), 'Sample_30': np.int32(12), 'Sample_31': np.int32(11), 'Sample_32': np.int32(11), 'Sample_33': np.int32(12), 'Sample_34': np.int32(4), 'Sample_35': np.int32(5), 'Sample_36': np.int32(4), 'Sample_37': np.int32(7), 'Sample_38': np.int32(7), 'Sample_39': np.int32(7), 'Sample_40': np.int32(7), 'Sample_41': np.int32(7), 'Sample_42': np.int32(2), 'Sample_43': np.int32(2), 'Sample_44': np.int32(3), 'Sample_45': np.int32(2), 'Sample_46': np.int32(3), 'Sample_47': np.int32(1), 'Sample_48': np.int32(1), 'Sample_49': np.int32(1), 'Sample_50': np.int32(1), 'Sample_51': np.int32(1), 'Sample_52': np.int32(3), 'Sample_53': np.int32(3), 'Sample_54': np.int32(3), 'Sample_55': np.int32(7), 'Sample_56': np.int32(7)}
Sample_01 {'Samp
... [323 more chars in r5.json]
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE/ann; ls -la; ls IlluminaHumanMethylation450kanno.ilmn12.hg19/data; Rscript -e 'suppressMessages({e<-new.env(); load("IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Other.rda",e); print(ls(e)); o<-get(ls(e)[1],e); print(class(o)); print(dim(o)); print(names(o)[1:10])})' 2>&1 | tail -8
```
output:
```
total 57412
drwxr-xr-x  5 root root      160 Nov  2 01:43 .
drwxr-xr-x  5 root root      160 Nov  2 01:42 ..
drwxr-xr-x  7 root root      224 Nov  2 01:42 IlluminaHumanMethylation450kanno.ilmn12.hg19
-rw-r--r--  1 root root 57892521 Nov  2 01:42 anno.tar.gz
drwxr-xr-x 21 root root      672 Nov  2 01:44 pylib
IlluminaHumanMethylation450kanno.ilmn12.hg19.rda
Islands.UCSC.rda
Locations.rda
Manifest.rda
Other.rda
SNPs.132CommonSingle.rda
SNPs.135CommonSingle.rda
SNPs.137CommonSingle.rda
SNPs.138CommonSingle.rda
SNPs.141CommonSingle.rda
SNPs.142CommonSingle.rda
SNPs.144CommonSingle.rda
SNPs.146CommonSingle.rda
SNPs.147CommonSingle.rda
SNPs.Illumina.rda
datalist
[1] "DFrame"
attr(,"package")
[1] "S4Vectors"
NULL
 [1] "Forward_Sequence"       "SourceSeq"              "Random_Loci"           
 [4] "Methyl27_Loci"          "UCSC_RefGene_Name"      "UCSC_RefGene_Accession"
 [7] "UCSC_RefGene_Group"     "Phantom"                "DMR"                   
[10] "Enhancer"
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE/ann; Rscript -e 'suppressMessages({library(S4Vectors);e<-new.env(); load("IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Other.rda",e); o<-e$Other; load("IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Locations.rda",e); l<-e$Locations; df<-data.frame(id=rownames(l),chr=l$chr,pos=l$pos,gene=o$UCSC_RefGene_Name,grp=o$UCSC_RefGene_Group); write.csv(df,"/tmp/anno.csv",row.names=FALSE)})' 2>&1|tail -3; head -3 /tmp/anno.csv; wc -l /tmp/anno.csv
```
output:
```
"id","chr","pos","gene","grp"
"cg00050873","chrY",9363356,"TSPY4;FAM197Y2","Body;TSS1500"
"cg00212031","chrY",21239348,"TTTY14","TSS200"
485513 /tmp/anno.csv
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE; cp /tmp/anno.csv ann/anno.csv; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
d.to_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0)
g=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in g]
diff=d[g].mean(1)-d[r].mean(1)
# specificity: group mean vs min of others
ex=d[g].max(1)-d[r].quantile(0.1,axis=1)
tss=a['grp'].fillna('').str.contains('TSS|1stExon')
s=ex[tss.reindex(ex.index).fillna(False)].sort_values()
top=s.index[:80]
print(pd.DataFrame({'gene':a.loc[top,'gene'],'grpmean':d.loc[top,g].mean(1).round(2),'rest':d.loc[top,r].mean(1).round(2)}).to_string())
# sex
y=a.index[a.chr=='chrY'].intersection(d.index)
print(d.loc[y].mean().round(2).to_dict())
"
```
output:
```
[stderr]
cp: cannot stat '/tmp/anno.csv': No such file or directory
Traceback (most recent call last):
  File "<string>", line 5, in <module>
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 1866, in read_csv
    return _read(filepath_or_buffer, kwds)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 423, in _read
    parser = TextFileReader(filepath_or_buffer, **kwds)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 2721, in __init__
    self._engine = self._make_engine(f, self.engine)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 2988, in _make_engine
    self.handles = get_handle(
                   ^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/common.py", line 948, in get_handle
    handle = open(handle, ioargs.mode)
             ^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'ann/anno.csv'
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE/ann; Rscript -e 'suppressMessages({library(S4Vectors);e<-new.env(); load("IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Other.rda",e); o<-e$Other; load("IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Locations.rda",e); l<-e$Locations; df<-data.frame(id=rownames(l),chr=l$chr,pos=l$pos,gene=o$UCSC_RefGene_Name,grp=o$UCSC_RefGene_Group); write.csv(df,"anno.csv",row.names=FALSE)})' 2>&1|tail -3; ls -la anno.csv
```
output:
```
-rw-r--r-- 1 root root 25332087 Nov  2 02:51 anno.csv
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
g=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in g]
ex=d[g].max(1)-d[r].quantile(0.1,axis=1)
tss=a['grp'].fillna('').str.contains('TSS|1stExon')
s=ex[tss].sort_values()
top=s.index[:70]
print(pd.DataFrame({'gene':a.loc[top,'gene'].str.split(';').str[0],'grp':d.loc[top,g].mean(1).round(2),'rest':d.loc[top,r].mean(1).round(2)}).to_string())
y=a.index[a.chr=='chrY']
print(d.loc[y].mean().round(2).to_dict())
for gene in ['ALB','APOA1','INS','PDX1','NKX2-1','SFTPC','GATA4','CDX2','KRT20','NPHS1','PAX8','MYH6','TNNT2','GCG','PTF1A','CPA1','PRSS1','CEL','TG','TPO','CYP17A1','STAR','NR5A1','UPK3A','ESR1','PGR','HOXA13','VIL1','LGALS4']:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda x: gene in x)) & tss]
  if len(ids): print(gene, d.loc[ids,g].mean().mean().round(2), d.loc[ids,r].mean().round(2).values.tolist())
" 2>&1 | head -150
```
output:
```
<string>:7: Pandas4Warning: Starting with pandas version 4.0 all arguments of max will be keyword-only.
<string>:11: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
                  gene   grp  rest
ID_REF                            
cg23792485       HNF4A  0.31  0.89
cg23197945        CPN1  0.34  0.91
cg18368125       TMED6  0.35  0.88
cg01341572       HNF1A  0.31  0.87
cg06640637       HNF4A  0.37  0.89
cg23200873    SERPINI2  0.32  0.87
cg22884541     BHLHA15  0.44  0.97
cg05595832   LOC723809  0.39  0.93
cg17348378     FAM169B  0.26  0.79
cg16148454       TMED6  0.33  0.84
cg27403628       BANF2  0.39  0.91
cg00319334        CD81  0.34  0.88
cg13049471  ST6GALNAC1  0.35  0.88
cg20848979       HNF4A  0.40  0.88
cg08030625      ANKS4B  0.32  0.84
cg00977842       MAT1A  0.37  0.85
cg22874988      PHLDB2  0.31  0.83
cg05002336        CD81  0.35  0.85
cg27055782        CD81  0.29  0.80
cg22790931      POU6F2  0.36  0.88
cg12259469      POU6F2  0.42  0.91
cg16590691      TRIP11  0.38  0.89
cg01128850       TTC36  0.39  0.84
cg14398963        CD81  0.38  0.85
cg00898480  ST6GALNAC1  0.31  0.83
cg17812431        UMOD  0.40  0.89
cg02460314        CPN1  0.53  0.94
cg07773582   LOC440335  0.27  0.77
cg08627125       TMED6  0.38  0.82
cg27561818       KIFC3  0.37  0.88
cg05119754   LOC145837  0.32  0.85
cg18640606      PRODH2  0.38  0.81
cg24529858         F11  0.38  0.83
cg00061039         F11  0.40  0.85
cg06024295        CPN1  0.32  
... [11521 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
gn=a.gene.fillna('').str.split(';').str[0]
tss=a['grp'].fillna('').str.contains('TSS|1stExon')
g=['Sample_0%d'%i for i in range(1,5)]; L=['Sample_%d'%i for i in range(11,16)]
r=[c for c in d.columns if c not in g]
x=d[tss]
s=(x[g].mean(1)-x[L].mean(1)).sort_values()
print('hypo in G vs 11-15:', [(gn[i],round(x.loc[i,g].mean(),2),round(x.loc[i,L].mean(),2)) for i in s.index[:40]])
print('hypo in 11-15 vs G:', [(gn[i],round(x.loc[i,g].mean(),2),round(x.loc[i,L].mean(),2)) for i in s.index[-40:]])
for gene in ['UMOD','SLC34A1','NPHS2','PAX2','LRP2','SLC12A1','CUBN','CYP2E1','APOB','TF','SERPINA1','FGB','AHSG','CDH16','KCNJ1','HNF1B']:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda q: gene in q))]
  m=d.loc[ids]; print(gene, len(ids), 'G',m[g].mean().mean().round(2),'L',m[L].mean().mean().round(2), 'min other', m[r].mean().round(2).sort_values().head(4).to_dict())
" 2>&1 | grep -v Warn
```
output:
```
hypo in G vs 11-15: [('MIR141', np.float64(0.18), np.float64(0.93)), ('PART1', np.float64(0.22), np.float64(0.87)), ('INS-IGF2', np.float64(0.06), np.float64(0.67)), ('FXYD7', np.float64(0.08), np.float64(0.68)), ('BTBD3', np.float64(0.1), np.float64(0.69)), ('ZNF710', np.float64(0.05), np.float64(0.63)), ('MIR141', np.float64(0.33), np.float64(0.91)), ('BANF2', np.float64(0.25), np.float64(0.83)), ('LOC440335', np.float64(0.29), np.float64(0.86)), ('BANF2', np.float64(0.14), np.float64(0.72)), ('BANF2', np.float64(0.29), np.float64(0.86)), ('MIR141', np.float64(0.27), np.float64(0.84)), ('PVRL4', np.float64(0.26), np.float64(0.83)), ('SH3BP2', np.float64(0.08), np.float64(0.64)), ('LXN', np.float64(0.1), np.float64(0.67)), ('C1QTNF3', np.float64(0.23), np.float64(0.79)), ('PVRL4', np.float64(0.33), np.float64(0.88)), ('LARP1', np.float64(0.34), np.float64(0.9)), ('ECE1', np.float64(0.02), np.float64(0.58)), ('MIR141', np.float64(0.34), np.float64(0.89)), ('NGEF', np.float64(0.04), np.float64(0.59)), ('GGT6', np.float64(0.28), np.float64(0.83)), ('APOBEC2', np.float64(0.32), np.float64(0.87)), ('CCDC19', np.float64(0.28), np.float64(0.82)), ('INS-IGF2', np.float64(0.11), np.float64(0.65)), ('MAP3K13', np.float64(0.12), np.float64(0.66)), ('DDR1', np.float64(0.24), np.float64(0.78)), ('BTBD3', np.float64(0.13), np.float64(0.67)), ('CYP4X1', np.float64(0.1), np.float64(0.64)), ('BHLHA15', np.float64(0.44), np.float64(0.97)), ('TIAM1', np.float64(0.02), np.float64(0.55)), ('NMUR
... [3077 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
cl={'G':range(1,5),'c5_10':[5,6,7,9,10,37,38,39,40,41,55,56],'L':range(11,16),'c16_21':range(16,22),'c22':[22,34,36],'c23':[23,35],'c26':[26,28,31,32],'c27':[24,27,29,30,33],'c42':[42,43,45],'c44':[44,46,52,53,54],'c47':range(47,52),'c8':[8,25]}
cl={k:['Sample_%02d'%i for i in v] for k,v in cl.items()}
genes=['CPA1','PRSS1','CEL','CELA3A','PTF1A','CTRB1','GP2','REG1A','SPINK1','CFTR','KRT19','SOX9','MNX1','NKX6-1','RBPJL','PNLIP','GATA6','CDX2','VIL1','MUC2','GKN1','TFF1','ESR1','PGR','SFTPB','NKX2-1','MYOD1','ACTA1','DES','MYH7','NPPA','TNNI3','GFAP','OLIG2','NEUROD2','PTPRC','CD3E','SPI1','CD19','TG','CYP11B1','NR5A1','UPK1B','KRT5','TP63','KRT14','PECAM1','LEP','PLIN1','CYP2E1','UMOD','SLC34A1','NPHS1','MIR200C','GATA3','PAX8','WT1','HOXA11','HOXD10','FOXA2','ESRRG']
rows={}
for gene in genes:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda q: gene in q))&a.grp.fillna('').str.contains('TSS')]
  if len(ids): rows[gene]={k:round(d.loc[ids,v].values.mean(),2) for k,v in cl.items()}
pd.set_option('display.width',250); print(pd.DataFrame(rows).T.to_string())
" 2>&1 | grep -v Warn
```
output:
```
G  c5_10     L  c16_21   c22   c23   c26   c27   c42   c44   c47    c8
CPA1     0.49   0.85  0.72    0.60  0.65  0.71  0.66  0.65  0.62  0.80  0.59  0.79
PRSS1    0.59   0.80  0.50    0.77  0.68  0.72  0.73  0.75  0.83  0.83  0.84  0.73
CEL      0.41   0.58  0.68    0.57  0.58  0.66  0.60  0.60  0.23  0.45  0.41  0.67
CELA3A   0.48   0.85  0.83    0.79  0.83  0.82  0.84  0.86  0.90  0.89  0.90  0.81
PTF1A    0.20   0.16  0.14    0.17  0.15  0.19  0.12  0.12  0.14  0.14  0.13  0.20
CTRB1    0.55   0.82  0.79    0.70  0.75  0.70  0.79  0.80  0.90  0.87  0.88  0.71
GP2      0.24   0.66  0.32    0.55  0.51  0.49  0.56  0.58  0.79  0.75  0.79  0.48
REG1A    0.45   0.89  0.81    0.89  0.88  0.87  0.87  0.88  0.93  0.92  0.93  0.86
SPINK1   0.60   0.88  0.82    0.73  0.80  0.82  0.78  0.80  0.90  0.91  0.79  0.82
CFTR     0.13   0.19  0.27    0.12  0.18  0.23  0.14  0.14  0.16  0.17  0.16  0.24
KRT19    0.69   0.52  0.63    0.58  0.53  0.51  0.57  0.57  0.47  0.54  0.85  0.50
SOX9     0.16   0.14  0.16    0.24  0.15  0.17  0.21  0.20  0.24  0.17  0.15  0.19
MNX1     0.10   0.12  0.13    0.11  0.11  0.13  0.11  0.12  0.12  0.10  0.12  0.14
NKX6-1   0.08   0.07  0.11    0.07  0.08  0.11  0.08  0.08  0.08  0.07  0.08  0.10
RBPJL    0.31    NaN  0.46    0.41  0.46  0.45  0.45  0.43   NaN   NaN   NaN  0.49
PNLIP    0.54   0.83  0.73    0.78  0.77  0.74  0.76  0.78  0.87  0.88  0.88  0.74
GATA6    0.06   0.06  0.05    0.06  0.06  0.06  0.06  0.06  0.06  0.06  0.07  0.06
CDX2     0.29   0.
... [3633 more chars in r12.json]
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
pan=['CPA1','CPA2','CELA3A','CELA2A','CTRB1','CTRB2','GP2','REG1A','PNLIP','CEL','BHLHA15','RBPJL','SERPINI2','CPB1','PLA2G1B','CTRC','SYCN','CUZD1']
kid=['UMOD','KCNJ16','CLCNKB','CLDN10','HAVCR1','SLC12A1','SLC12A3','SLC22A6','SLC22A8','PODXL','NPHS1','NPHS2','CDH16','SLC34A1','LRP2','CUBN','AQP2','KCNJ1','PAX8','PAX2']
for gene in pan+kid:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda q: gene in q))&a.grp.fillna('').str.contains('TSS|1stExon')]
  if len(ids)==0: continue
  m=d.loc[ids]; dl=(m[G].mean(1)-m[r].mean(1)); best=dl.idxmin()
  print(gene, len(ids), best, m.loc[best,G].round(2).tolist(), 'others mean',round(m.loc[best,r].mean(),2),'others min',round(m.loc[best,r].min(),2), m.loc[best,r].idxmin())
" 2>&1 | grep -v Warn
```
output:
```
CPA1 7 cg16847637 [0.27, 0.33, 0.36, 0.36] others mean 0.68 others min 0.26 Sample_21
CPA2 2 cg22213042 [0.49, 0.65, 0.51, 0.62] others mean 0.89 others min 0.79 Sample_05
CELA3A 7 cg07317602 [0.32, 0.37, 0.34, 0.39] others mean 0.8 others min 0.52 Sample_18
CELA2A 3 cg15952725 [0.51, 0.62, 0.57, 0.65] others mean 0.92 others min 0.7 Sample_05
CTRB1 5 cg16863382 [0.51, 0.6, 0.55, 0.61] others mean 0.88 others min 0.72 Sample_21
CTRB2 7 cg13476204 [0.44, 0.51, 0.49, 0.54] others mean 0.87 others min 0.59 Sample_36
GP2 2 cg12554476 [0.31, 0.5, 0.43, 0.52] others mean 0.84 others min 0.76 Sample_06
REG1A 2 cg16791528 [0.39, 0.55, 0.39, 0.49] others mean 0.9 others min 0.8 Sample_12
PNLIP 5 cg23463205 [0.36, 0.43, 0.42, 0.44] others mean 0.87 others min 0.76 Sample_16
CEL 2 cg03693099 [0.42, 0.49, 0.46, 0.49] others mean 0.69 others min 0.21 Sample_42
BHLHA15 13 cg22884541 [0.42, 0.4, 0.42, 0.5] others mean 0.97 others min 0.89 Sample_28
RBPJL 19 cg22809920 [0.21, 0.37, 0.38, 0.4] others mean 0.8 others min 0.55 Sample_18
SERPINI2 3 cg23200873 [0.31, 0.34, 0.3, 0.32] others mean 0.87 others min 0.66 Sample_14
CPB1 1 cg04072156 [0.55, 0.62, 0.56, 0.57] others mean 0.63 others min 0.51 Sample_23
PLA2G1B 3 cg16396488 [0.28, 0.31, 0.35, 0.27] others mean 0.74 others min 0.35 Sample_14
CTRC 6 cg03096785 [0.38, 0.45, 0.44, 0.46] others mean 0.86 others min 0.72 Sample_36
SYCN 10 cg15427040 [0.42, 0.33, 0.44, 0.53] others mean 0.83 others min 0.63 Sample_24
CUZD1 5 cg02765177 [0.48, 0.4
... [1805 more chars in r13.json]
```
### r14 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
print('global mean', d.mean().round(3).to_dict())
hi=d[r].mean(1)>0.8
print('among probes >0.8 in others: mean in each sample', d[hi].mean().round(2).to_dict())
print('n probes',hi.sum(),'frac with G mean<0.5', (d.loc[hi,G].mean(1)<0.5).mean().round(3))
for s in ['Sample_11','Sample_16','Sample_42']:
  print(s,(d.loc[hi,s]<0.5).mean().round(3))
" 2>&1 | grep -v Warn
```
output:
```
global mean {'Sample_01': 0.499, 'Sample_02': 0.495, 'Sample_03': 0.499, 'Sample_04': 0.499, 'Sample_05': 0.5, 'Sample_06': 0.501, 'Sample_07': 0.5, 'Sample_08': 0.501, 'Sample_09': 0.502, 'Sample_10': 0.501, 'Sample_11': 0.501, 'Sample_12': 0.502, 'Sample_13': 0.501, 'Sample_14': 0.498, 'Sample_15': 0.501, 'Sample_16': 0.498, 'Sample_17': 0.497, 'Sample_18': 0.495, 'Sample_19': 0.497, 'Sample_20': 0.498, 'Sample_21': 0.493, 'Sample_22': 0.502, 'Sample_23': 0.501, 'Sample_24': 0.499, 'Sample_25': 0.501, 'Sample_26': 0.5, 'Sample_27': 0.499, 'Sample_28': 0.5, 'Sample_29': 0.499, 'Sample_30': 0.496, 'Sample_31': 0.499, 'Sample_32': 0.497, 'Sample_33': 0.497, 'Sample_34': 0.501, 'Sample_35': 0.501, 'Sample_36': 0.501, 'Sample_37': 0.536, 'Sample_38': 0.536, 'Sample_39': 0.536, 'Sample_40': 0.535, 'Sample_41': 0.535, 'Sample_42': 0.526, 'Sample_43': 0.53, 'Sample_44': 0.534, 'Sample_45': 0.528, 'Sample_46': 0.535, 'Sample_47': 0.527, 'Sample_48': 0.524, 'Sample_49': 0.526, 'Sample_50': 0.527, 'Sample_51': 0.525, 'Sample_52': 0.534, 'Sample_53': 0.534, 'Sample_54': 0.535, 'Sample_55': 0.534, 'Sample_56': 0.533}
among probes >0.8 in others: mean in each sample {'Sample_01': 0.83, 'Sample_02': 0.82, 'Sample_03': 0.84, 'Sample_04': 0.84, 'Sample_05': 0.84, 'Sample_06': 0.86, 'Sample_07': 0.86, 'Sample_08': 0.85, 'Sample_09': 0.86, 'Sample_10': 0.85, 'Sample_11': 0.85, 'Sample_12': 0.85, 'Sample_13': 0.85, 'Sample_14': 0.84, 'Sample_15': 0.84, 'Sample_16': 0.86, 'Sample_17': 0.85, 'Sa
... [807 more chars in r14.json]
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
for gene in ['STAR','CYP11A1','CYP21A2','MC2R','KLK3','NKX3-1','ATP4A','ATP4B','PGC','GAST','CLDN18','MUC5AC','LCT','APOA4','FABP2','FABP1','SI','CDH17','CKB','SPP1','INS','IAPP','CHGA','GCG','SST','KRT7','MUC1','FOXA3','ONECUT1','HNF1A','HNF4A','NR5A2','XBP1','TMED6','GATA4']:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda q: gene in q))&a.grp.fillna('').str.contains('TSS|1stExon')]
  if len(ids)==0: continue
  m=d.loc[ids]; dl=(m[G].mean(1)-m[r].mean(1)); best=dl.idxmin()
  print(gene, len(ids), round(dl.min(),2), m.loc[best,G].round(2).tolist(), 'others mean',round(m.loc[best,r].mean(),2), 'lowest others', m.loc[best,r].sort_values().head(3).round(2).to_dict())
" 2>&1 | grep -v Warn
```
output:
```
STAR 7 -0.29 [0.3, 0.35, 0.36, 0.4] others mean 0.64 lowest others {'Sample_05': 0.41, 'Sample_14': 0.44, 'Sample_07': 0.48}
CYP11A1 16 -0.45 [0.3, 0.41, 0.32, 0.36] others mean 0.8 lowest others {'Sample_36': 0.61, 'Sample_30': 0.62, 'Sample_26': 0.63}
CYP21A2 10 -0.21 [0.45, 0.46, 0.45, 0.41] others mean 0.65 lowest others {'Sample_14': 0.26, 'Sample_13': 0.33, 'Sample_15': 0.34}
MC2R 5 -0.14 [0.56, 0.43, 0.53, 0.51] others mean 0.65 lowest others {'Sample_42': 0.32, 'Sample_48': 0.33, 'Sample_51': 0.35}
KLK3 3 -0.04 [0.85, 0.8, 0.84, 0.84] others mean 0.87 lowest others {'Sample_05': 0.78, 'Sample_14': 0.78, 'Sample_12': 0.79}
NKX3-1 4 -0.01 [0.06, 0.1, 0.07, 0.06] others mean 0.08 lowest others {'Sample_55': 0.06, 'Sample_22': 0.06, 'Sample_51': 0.06}
ATP4A 7 -0.29 [0.62, 0.66, 0.6, 0.61] others mean 0.91 lowest others {'Sample_24': 0.87, 'Sample_11': 0.87, 'Sample_12': 0.87}
ATP4B 9 -0.21 [0.74, 0.58, 0.59, 0.61] others mean 0.84 lowest others {'Sample_14': 0.57, 'Sample_11': 0.57, 'Sample_15': 0.6}
PGC 10 -0.45 [0.38, 0.3, 0.35, 0.42] others mean 0.81 lowest others {'Sample_49': 0.36, 'Sample_48': 0.38, 'Sample_51': 0.44}
GAST 5 -0.11 [0.74, 0.68, 0.68, 0.69] others mean 0.81 lowest others {'Sample_11': 0.64, 'Sample_14': 0.7, 'Sample_08': 0.7}
CLDN18 18 -0.32 [0.6, 0.55, 0.53, 0.54] others mean 0.88 lowest others {'Sample_14': 0.54, 'Sample_15': 0.62, 'Sample_11': 0.63}
LCT 4 -0.36 [0.54, 0.47, 0.51, 0.59] others mean 0.88 lowest others {'Sample_48': 0.77, 'Sample_49':
... [2693 more chars in r15.json]
```
### r16 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
tss=a.grp.fillna('').str.contains('TSS|1stExon')
x=d[tss]
def grp(nums): return ['Sample_%02d'%i for i in nums]
sets={'G':grp(range(1,5)),'L':grp(range(11,15)),'K16':grp(range(16,20)),'c27':grp([24,27,29,30]),'c47':grp(range(47,51)),'c5':grp([5,6,7,9])}
for k,G in sets.items():
  r=[c for c in d.columns if c not in G]
  dl=x[G].mean(1)-x[r].mean(1)
  print(k,'n probes delta<-0.3:',(dl<-0.3).sum(),'<-0.4:',(dl<-0.4).sum(), ' >0.3:',(dl>0.3).sum(), 'mean within-group sd', x[G].std(1).mean().round(3))
" 2>&1 | grep -v Warn
```
output:
```
G n probes delta<-0.3: 1525 <-0.4: 355  >0.3: 1400 mean within-group sd 0.028
L n probes delta<-0.3: 1564 <-0.4: 292  >0.3: 1023 mean within-group sd 0.025
K16 n probes delta<-0.3: 2048 <-0.4: 447  >0.3: 989 mean within-group sd 0.021
c27 n probes delta<-0.3: 138 <-0.4: 0  >0.3: 13 mean within-group sd 0.026
c47 n probes delta<-0.3: 3448 <-0.4: 1559  >0.3: 2407 mean within-group sd 0.023
c5 n probes delta<-0.3: 1518 <-0.4: 499  >0.3: 313 mean within-group sd 0.029
```
### r17 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE/ann 2>/dev/null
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
r2.json
r3.json
16
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb021
ann
processed_methylation_matrix.csv
IlluminaHumanMethylation450kanno.ilmn12.hg19
anno.csv
anno.tar.gz
mat.pkl
pylib
```
### r18 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls | head -50; ls | wc -l; echo; ls $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE/.. 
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
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
16

ann
processed_methylation_matrix.csv
hb021
```
### r19 (ok=True)
```
ls $SHELDON_RETRIEVALS | head -50; echo; ls $SHELDON_WORKSPACE; ls /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/ 2>/dev/null | head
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
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json

ann
processed_methylation_matrix.csv
retrievals
workspace
```
### r20 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d)[:600])"; done
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head'}, 'summary': 'total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:42 .\ndrwx------ 3 root root  60 Nov  2 02:50 ..\ndrwxr-xr-x 4 root root 128 Nov  2 01:42 .home\ndrwxr-xr-x 5 root root 160 Nov  2 01:43 ann\nlrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv\nID_REF,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample
== r10.json
{'id': 'r10', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; python3 -c "\nimport pandas as pd,numpy as np\nd=pd.read_csv(\'processed_methylation_matrix.csv\',index_col=0)\na=pd.read_csv(\'ann/anno.csv\',index_col=0).reindex(d.index)\ng=[\'Sample_0%d\'%i for i in range(1,5)]\nr=[c for c in d.columns if c not in g]\nex=d[g].max(1)-d[r].quantile(0.1,axis=1)\ntss=a[\'grp\'].fillna(\'\').str.contains(\'TSS|1stExon\')\ns=ex[tss].sort_values()\ntop=s.index[:70]\nprint(pd.DataFrame({\'gene\':a.loc[top,\'gene\'].str.split(\';\').str[0],\'grp\':d.loc[top,g].mean(1).round(2),\'res
== r11.json
{'id': 'r11', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; python3 -c "\nimport pandas as pd,numpy as np\nd=pd.read_csv(\'processed_methylation_matrix.csv\',index_col=0)\na=pd.read_csv(\'ann/anno.csv\',index_col=0).reindex(d.index)\ngn=a.
... [10115 more chars in r20.json]
```
### r21 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(str(d)[:1500])"; done
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head'}, 'summary': 'total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:42 .\ndrwx------ 3 root root  60 Nov  2 02:50 ..\ndrwxr-xr-x 4 root root 128 Nov  2 01:42 .home\ndrwxr-xr-x 5 root root 160 Nov  2 01:43 ann\nlrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv\nID_REF,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09,Sample_10,Sample_11,Sample_12,Sample_13,Sample_14,Sample_15,Sample_16,Sample_17,Sample_18,Sample_19,Sample_20,Sample_21,Sample_22,Sample_23,Sample_24,Sample_25,Sample_26,Sample_27,Sample_28,Sample_29,Sample_30,Sample_31,Sample_32,Sample_33,Sample_34,Sample_35,Sample_36,Sample_37,Sample_38,Sample_39,Sample_40,Sample_41,Sample_42,Sample_43,Sample_44,Sample_45,Sample_46,Sample_47,Sample_48,Sample_49,Sample_50,Sample_51,Sample_52,Sample_53,Sample_54,Sample_55,Sample_56\ncg00000029,0.222768986,0.205731668,0.24659646,0.232481054,0.644169296,0.405452102,0.400747588,0.575339546,0.610850915,0.475478923,0.322531344,0.249813646,0.302665837,0.434957194,0.375402271,0.36508583,0.392756399,0.377849781,0.462986205,0.436691861,0.385693995,0.359052795,0.526742147,0.221454093,0.48883379,0.273807534,0.328816058,0.270896808,0.287681625,0.227204088,0.301301495,0.35
... [23392 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{1..17}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(json.dumps(d)[:1500])"; done
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; head -c 1500 processed_methylation_matrix.csv; echo; ls $SHELDON_RETRIEVALS | head"}, "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:42 .\ndrwx------ 3 root root  60 Nov  2 02:50 ..\ndrwxr-xr-x 4 root root 128 Nov  2 01:42 .home\ndrwxr-xr-x 5 root root 160 Nov  2 01:43 ann\nlrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv\nID_REF,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09,Sample_10,Sample_11,Sample_12,Sample_13,Sample_14,Sample_15,Sample_16,Sample_17,Sample_18,Sample_19,Sample_20,Sample_21,Sample_22,Sample_23,Sample_24,Sample_25,Sample_26,Sample_27,Sample_28,Sample_29,Sample_30,Sample_31,Sample_32,Sample_33,Sample_34,Sample_35,Sample_36,Sample_37,Sample_38,Sample_39,Sample_40,Sample_41,Sample_42,Sample_43,Sample_44,Sample_45,Sample_46,Sample_47,Sample_48,Sample_49,Sample_50,Sample_51,Sample_52,Sample_53,Sample_54,Sample_55,Sample_56\ncg00000029,0.222768986,0.205731668,0.24659646,0.232481054,0.644169296,0.405452102,0.400747588,0.575339546,0.610850915,0.475478923,0.322531344,0.249813646,0.302665837,0.434957194,0.375402271,0.36508583,0.392756399,0.377849781,0.462986205,0.436691861,0.385693995,0.359052795,0.526742147,0.221454093,0.48883379,0.273807534,0.328816058,0.270896808,0.287681625,0.227204088,0.301301495,0.35
... [22121 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r10 r12 r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['summary'][:2500])"; done
```
output:
```
== r10
<string>:7: Pandas4Warning: Starting with pandas version 4.0 all arguments of max will be keyword-only.
<string>:11: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
                  gene   grp  rest
ID_REF                            
cg23792485       HNF4A  0.31  0.89
cg23197945        CPN1  0.34  0.91
cg18368125       TMED6  0.35  0.88
cg01341572       HNF1A  0.31  0.87
cg06640637       HNF4A  0.37  0.89
cg23200873    SERPINI2  0.32  0.87
cg22884541     BHLHA15  0.44  0.97
cg05595832   LOC723809  0.39  0.93
cg17348378     FAM169B  0.26  0.79
cg16148454       TMED6  0.33  0.84
cg27403628       BANF2  0.39  0.91
cg00319334        CD81  0.34  0.88
cg13049471  ST6GALNAC1  0.35  0.88
cg20848979       HNF4A  0.40  0.88
cg08030625      ANKS4B  0.32  0.84
cg00977842       MAT1A  0.37  0.85
cg22874988      PHLDB2  0.31  0.83
cg05002336        CD81  0.35  0.85
cg27055782        CD81  0.29  0.80
cg22790931      POU6F2  0.36  0.88
cg12259469      POU6F2  0.42  0.91
cg16590691      TRIP11  0.38  0.89
cg01128850       TTC36  0.39  0.84
cg14398963        CD81  0.38  0.85
cg00898480  ST6GALNAC1  0.31  0.83
cg17812431        UMOD  0.40  0.89
cg02460314        CPN1  0.53  0.94
cg07773582   LOC440335  0.27  0.77
cg08627125       TMED6  0.38  0.82
cg27561818       KIFC3  0.37  0.88
cg05119754   LOC145837  0.32  0.85
cg18640606      PRODH2  0.38  0.81
cg24529858         F11  0.38  0.83
cg00061039         F11  0.40  0.85
cg06024295        CPN1 
... [11322 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r10 r11 r12 r13 r14 r15 r16; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));print(d['summary'][:5000])"; done
```
output:
```
== r10
<string>:7: Pandas4Warning: Starting with pandas version 4.0 all arguments of max will be keyword-only.
<string>:11: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
                  gene   grp  rest
ID_REF                            
cg23792485       HNF4A  0.31  0.89
cg23197945        CPN1  0.34  0.91
cg18368125       TMED6  0.35  0.88
cg01341572       HNF1A  0.31  0.87
cg06640637       HNF4A  0.37  0.89
cg23200873    SERPINI2  0.32  0.87
cg22884541     BHLHA15  0.44  0.97
cg05595832   LOC723809  0.39  0.93
cg17348378     FAM169B  0.26  0.79
cg16148454       TMED6  0.33  0.84
cg27403628       BANF2  0.39  0.91
cg00319334        CD81  0.34  0.88
cg13049471  ST6GALNAC1  0.35  0.88
cg20848979       HNF4A  0.40  0.88
cg08030625      ANKS4B  0.32  0.84
cg00977842       MAT1A  0.37  0.85
cg22874988      PHLDB2  0.31  0.83
cg05002336        CD81  0.35  0.85
cg27055782        CD81  0.29  0.80
cg22790931      POU6F2  0.36  0.88
cg12259469      POU6F2  0.42  0.91
cg16590691      TRIP11  0.38  0.89
cg01128850       TTC36  0.39  0.84
cg14398963        CD81  0.38  0.85
cg00898480  ST6GALNAC1  0.31  0.83
cg17812431        UMOD  0.40  0.89
cg02460314        CPN1  0.53  0.94
cg07773582   LOC440335  0.27  0.77
cg08627125       TMED6  0.38  0.82
cg27561818       KIFC3  0.37  0.88
cg05119754   LOC145837  0.32  0.85
cg18640606      PRODH2  0.38  0.81
cg24529858         F11  0.38  0.83
cg00061039         F11  0.40  0.85
cg06024295        CPN1 
... [23405 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{5..17}.json; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f'));print(d['arguments']['command'][:1500]);print('---');print(d['summary'][:3500])"; done
```
output:
```
== r5.json
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
it=pd.read_csv('processed_methylation_matrix.csv',index_col=0,chunksize=50000)
d=pd.concat([c.iloc[::10] for c in it])
print(d.shape)
v=d.dropna(); v=v.loc[v.var(axis=1).sort_values().index[-5000:]]
c=v.corr()
import scipy.cluster.hierarchy as h
l=h.fcluster(h.linkage(v.T,'average',metric='correlation'),0.15,'distance');print(dict(zip(c.columns,l)))
for s in ['Sample_01','Sample_03']: print(s, c[s].drop(s).sort_values()[-8:].round(3).to_dict())
" 2>&1 | tail -8
---
(48558, 56)
{'Sample_01': np.int32(8), 'Sample_02': np.int32(8), 'Sample_03': np.int32(8), 'Sample_04': np.int32(8), 'Sample_05': np.int32(7), 'Sample_06': np.int32(7), 'Sample_07': np.int32(7), 'Sample_08': np.int32(6), 'Sample_09': np.int32(7), 'Sample_10': np.int32(7), 'Sample_11': np.int32(9), 'Sample_12': np.int32(9), 'Sample_13': np.int32(9), 'Sample_14': np.int32(9), 'Sample_15': np.int32(9), 'Sample_16': np.int32(10), 'Sample_17': np.int32(10), 'Sample_18': np.int32(10), 'Sample_19': np.int32(10), 'Sample_20': np.int32(10), 'Sample_21': np.int32(10), 'Sample_22': np.int32(4), 'Sample_23': np.int32(5), 'Sample_24': np.int32(12), 'Sample_25': np.int32(6), 'Sample_26': np.int32(11), 'Sample_27': np.int32(12), 'Sample_28': np.int32(11), 'Sample_29': np.int32(12), 'Sample_30': np.int32(12), 'Sample_31': np.int32(11), 'Sample_32': np.int32(11), 'Sample_33': np.int32(12), 'Sample_34': np.int32(4), 'Sample_35': np.int32(5), 'Sample_36': 
... [32764 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{10..17}.json; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f'));print(d['arguments']['command'][:2500]);print('---');print(d['summary'][:6000])"; done
```
output:
```
== r10.json
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
g=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in g]
ex=d[g].max(1)-d[r].quantile(0.1,axis=1)
tss=a['grp'].fillna('').str.contains('TSS|1stExon')
s=ex[tss].sort_values()
top=s.index[:70]
print(pd.DataFrame({'gene':a.loc[top,'gene'].str.split(';').str[0],'grp':d.loc[top,g].mean(1).round(2),'rest':d.loc[top,r].mean(1).round(2)}).to_string())
y=a.index[a.chr=='chrY']
print(d.loc[y].mean().round(2).to_dict())
for gene in ['ALB','APOA1','INS','PDX1','NKX2-1','SFTPC','GATA4','CDX2','KRT20','NPHS1','PAX8','MYH6','TNNT2','GCG','PTF1A','CPA1','PRSS1','CEL','TG','TPO','CYP17A1','STAR','NR5A1','UPK3A','ESR1','PGR','HOXA13','VIL1','LGALS4']:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda x: gene in x)) & tss]
  if len(ids): print(gene, d.loc[ids,g].mean().mean().round(2), d.loc[ids,r].mean().round(2).values.tolist())
" 2>&1 | head -150
---
<string>:7: Pandas4Warning: Starting with pandas version 4.0 all arguments of max will be keyword-only.
<string>:11: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
                  gene   grp  rest
ID_REF                            
cg23792485       HNF4A  0.31  0.89
cg23197945        CPN1  0.34  0.91
cg18368125       TMED6  0.35  0.88
cg01341572       HNF1A  0.31  0.87

... [31867 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r11 r12 r13 r14 r15 r16; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));s=d['summary'];print(s[-6000:] if '$f'!='r11' else s[4000:9000])"; done
```
output:
```
== r11
ample_15': 0.46, 'Sample_12': 0.48}
FGB 4 G 0.77 L 0.63 min other {'Sample_15': 0.58, 'Sample_12': 0.63, 'Sample_14': 0.63, 'Sample_13': 0.65}
AHSG 13 G 0.59 L 0.41 min other {'Sample_14': 0.37, 'Sample_13': 0.4, 'Sample_15': 0.41, 'Sample_12': 0.42}
CDH16 7 G 0.64 L 0.74 min other {'Sample_17': 0.58, 'Sample_21': 0.59, 'Sample_05': 0.6, 'Sample_08': 0.6}
KCNJ1 24 G 0.58 L 0.71 min other {'Sample_51': 0.64, 'Sample_48': 0.64, 'Sample_14': 0.67, 'Sample_50': 0.68}
HNF1B 26 G 0.18 L 0.21 min other {'Sample_11': 0.21, 'Sample_12': 0.21, 'Sample_30': 0.22, 'Sample_28': 0.22}
== r12
G  c5_10     L  c16_21   c22   c23   c26   c27   c42   c44   c47    c8
CPA1     0.49   0.85  0.72    0.60  0.65  0.71  0.66  0.65  0.62  0.80  0.59  0.79
PRSS1    0.59   0.80  0.50    0.77  0.68  0.72  0.73  0.75  0.83  0.83  0.84  0.73
CEL      0.41   0.58  0.68    0.57  0.58  0.66  0.60  0.60  0.23  0.45  0.41  0.67
CELA3A   0.48   0.85  0.83    0.79  0.83  0.82  0.84  0.86  0.90  0.89  0.90  0.81
PTF1A    0.20   0.16  0.14    0.17  0.15  0.19  0.12  0.12  0.14  0.14  0.13  0.20
CTRB1    0.55   0.82  0.79    0.70  0.75  0.70  0.79  0.80  0.90  0.87  0.88  0.71
GP2      0.24   0.66  0.32    0.55  0.51  0.49  0.56  0.58  0.79  0.75  0.79  0.48
REG1A    0.45   0.89  0.81    0.89  0.88  0.87  0.87  0.88  0.93  0.92  0.93  0.86
SPINK1   0.60   0.88  0.82    0.73  0.80  0.82  0.78  0.80  0.90  0.91  0.79  0.82
CFTR     0.13   0.19  0.27    0.12  0.18  0.23  0.14  0.14  0.16  0.17  0.16  0.24
KRT19  
... [14530 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['summary'][2400:7000])"; done
```
output:
```
== r13
rs mean 0.12 others min 0.08 Sample_41
NPHS1 5 cg04941018 [0.38, 0.4, 0.42, 0.47] others mean 0.69 others min 0.46 Sample_18
NPHS2 13 cg02897172 [0.87, 0.85, 0.91, 0.87] others mean 0.89 others min 0.81 Sample_30
CDH16 5 cg04689058 [0.44, 0.46, 0.43, 0.47] others mean 0.71 others min 0.45 Sample_16
SLC34A1 6 cg05901447 [0.51, 0.46, 0.49, 0.51] others mean 0.72 others min 0.53 Sample_32
LRP2 9 cg03019033 [0.06, 0.09, 0.09, 0.07] others mean 0.07 others min 0.05 Sample_46
CUBN 4 cg26276014 [0.72, 0.85, 0.7, 0.71] others mean 0.81 others min 0.55 Sample_20
AQP2 7 cg20600729 [0.51, 0.41, 0.51, 0.48] others mean 0.72 others min 0.56 Sample_05
KCNJ1 15 cg25837340 [0.25, 0.43, 0.36, 0.37] others mean 0.83 others min 0.56 Sample_42
PAX8 13 cg05106191 [0.79, 0.67, 0.69, 0.75] others mean 0.81 others min 0.66 Sample_30
PAX2 14 cg15416233 [0.2, 0.2, 0.15, 0.16] others mean 0.19 others min 0.11 Sample_24
== r14

== r15
mple_08': 0.48}
IAPP 2 -0.23 [0.59, 0.49, 0.59, 0.53] others mean 0.78 lowest others {'Sample_12': 0.59, 'Sample_14': 0.59, 'Sample_32': 0.61}
CHGA 7 -0.24 [0.43, 0.52, 0.44, 0.44] others mean 0.7 lowest others {'Sample_24': 0.46, 'Sample_26': 0.5, 'Sample_49': 0.58}
GCG 4 -0.17 [0.62, 0.56, 0.63, 0.68] others mean 0.79 lowest others {'Sample_20': 0.66, 'Sample_15': 0.69, 'Sample_16': 0.7}
SST 8 -0.3 [0.58, 0.49, 0.5, 0.52] others mean 0.82 lowest others {'Sample_15': 0.55, 'Sample_14': 0.57, 'Sample_11': 0.6}
KRT7 11 -0.21 [0.46, 0.51, 0.5, 0.48] others mean 0.69 l
... [1228 more chars in r28.json]
```
### r29 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{11..17}.json; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f'));print(d['arguments']['command'][-1500:]);print('---');print(d['summary'][:5000])"; done
```
output:
```
== r11.json
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
gn=a.gene.fillna('').str.split(';').str[0]
tss=a['grp'].fillna('').str.contains('TSS|1stExon')
g=['Sample_0%d'%i for i in range(1,5)]; L=['Sample_%d'%i for i in range(11,16)]
r=[c for c in d.columns if c not in g]
x=d[tss]
s=(x[g].mean(1)-x[L].mean(1)).sort_values()
print('hypo in G vs 11-15:', [(gn[i],round(x.loc[i,g].mean(),2),round(x.loc[i,L].mean(),2)) for i in s.index[:40]])
print('hypo in 11-15 vs G:', [(gn[i],round(x.loc[i,g].mean(),2),round(x.loc[i,L].mean(),2)) for i in s.index[-40:]])
for gene in ['UMOD','SLC34A1','NPHS2','PAX2','LRP2','SLC12A1','CUBN','CYP2E1','APOB','TF','SERPINA1','FGB','AHSG','CDH16','KCNJ1','HNF1B']:
  ids=a.index[(a.gene.fillna('').str.split(';').apply(lambda q: gene in q))]
  m=d.loc[ids]; print(gene, len(ids), 'G',m[g].mean().mean().round(2),'L',m[L].mean().mean().round(2), 'min other', m[r].mean().round(2).sort_values().head(4).to_dict())
" 2>&1 | grep -v Warn
---
hypo in G vs 11-15: [('MIR141', np.float64(0.18), np.float64(0.93)), ('PART1', np.float64(0.22), np.float64(0.87)), ('INS-IGF2', np.float64(0.06), np.float64(0.67)), ('FXYD7', np.float64(0.08), np.float64(0.68)), ('BTBD3', np.float64(0.1), np.float64(0.69)), ('ZNF710', np.float64(0.05), np.float64(0.63)), ('MIR141', np.float64(0.33), np.float64(0.91)), ('BANF2', np.float64(0.25), np.
... [24653 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r14 r16 r9 r8; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:300]);print(d['summary'][:2500])"; done
```
output:
```
== r14
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
print('global mean', d.mean().rou
global mean {'Sample_01': 0.499, 'Sample_02': 0.495, 'Sample_03': 0.499, 'Sample_04': 0.499, 'Sample_05': 0.5, 'Sample_06': 0.501, 'Sample_07': 0.5, 'Sample_08': 0.501, 'Sample_09': 0.502, 'Sample_10': 0.501, 'Sample_11': 0.501, 'Sample_12': 0.502, 'Sample_13': 0.501, 'Sample_14': 0.498, 'Sample_15': 0.501, 'Sample_16': 0.498, 'Sample_17': 0.497, 'Sample_18': 0.495, 'Sample_19': 0.497, 'Sample_20': 0.498, 'Sample_21': 0.493, 'Sample_22': 0.502, 'Sample_23': 0.501, 'Sample_24': 0.499, 'Sample_25': 0.501, 'Sample_26': 0.5, 'Sample_27': 0.499, 'Sample_28': 0.5, 'Sample_29': 0.499, 'Sample_30': 0.496, 'Sample_31': 0.499, 'Sample_32': 0.497, 'Sample_33': 0.497, 'Sample_34': 0.501, 'Sample_35': 0.501, 'Sample_36': 0.501, 'Sample_37': 0.536, 'Sample_38': 0.536, 'Sample_39': 0.536, 'Sample_40': 0.535, 'Sample_41': 0.535, 'Sample_42': 0.526, 'Sample_43': 0.53, 'Sample_44': 0.534, 'Sample_45': 0.528, 'Sample_46': 0.535, 'Sample_47': 0.527, 'Sample_48': 0.524, 'Sample_49': 0.526, 'Sample_50': 0.527, 'Sample_51': 0.525, 'Sample_52': 0.534, 'Sample_53': 0.534, 'Sample_54': 0.535, 'Sample_55': 0.534, 'Sample_56': 0.533}
among probes >0.8 in others: mean in each sample {'Sample_01': 0.83,
... [3739 more chars in r30.json]
```
### r31 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json;d=json.load(open('r12.json'));print(d['summary'][1500:6000])"; for f in r{13..17}.json; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f'));print(d['arguments']['command'][-1800:]);print('---');print(d['summary'][:5000])"; done
```
output:
```
14  0.16    0.13  0.13  0.18  0.12  0.11  0.16  0.13  0.14  0.17
VIL1     0.70   0.82  0.72    0.71  0.75  0.72  0.71  0.72  0.82  0.85  0.79  0.73
MUC2     0.59   0.63  0.53    0.58  0.61  0.63  0.58  0.58  0.59  0.62  0.55  0.62
GKN1     0.84   0.87  0.85    0.84  0.84  0.78  0.84  0.86  0.92  0.90  0.92  0.76
TFF1     0.72   0.87  0.79    0.80  0.81  0.78  0.79  0.80  0.78  0.85  0.72  0.81
ESR1     0.45   0.49  0.62    0.26  0.47  0.49  0.46  0.44  0.50  0.49  0.42  0.49
PGR      0.39   0.41  0.39    0.41  0.43  0.44  0.41  0.41  0.41  0.41  0.42  0.43
SFTPB    0.80   0.80  0.81    0.83  0.79  0.77  0.79  0.80  0.88  0.86  0.88  0.76
NKX2-1   0.10   0.09  0.10    0.08  0.10  0.13  0.09  0.09  0.08  0.07  0.09  0.12
MYOD1    0.11   0.14  0.15    0.10  0.14  0.22  0.10  0.12  0.09  0.09  0.10  0.23
ACTA1    0.13   0.16  0.16    0.10  0.16  0.19  0.14  0.14  0.13  0.13  0.14  0.19
DES      0.63   0.71  0.64    0.32  0.60  0.59  0.55  0.56  0.53  0.69  0.36  0.65
MYH7     0.72   0.81  0.67    0.56  0.72  0.71  0.69  0.71  0.81  0.85  0.79  0.71
NPPA     0.67   0.64  0.74    0.38  0.59  0.61  0.52  0.56  0.71  0.67  0.82  0.55
TNNI3    0.61   0.81  0.71    0.60  0.68  0.72  0.63  0.68  0.63  0.79  0.64  0.73
GFAP     0.66   0.85  0.84    0.62  0.78  0.80  0.77  0.77  0.62  0.78  0.33  0.79
OLIG2    0.12   0.14  0.14    0.15  0.13  0.16  0.13  0.12  0.13  0.13  0.14  0.17
NEUROD2  0.17   0.16  0.16    0.11  0.14  0.15  0.13  0.11  0.17  0.16  0.19  0.15
PTPRC    0.73   0.82  0.
... [16281 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{14..17}.json; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f'));print(d['arguments']['command'][-1800:]);print('---');print(d['summary'][:5000])"; done
```
output:
```
== r14.json
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
print('global mean', d.mean().round(3).to_dict())
hi=d[r].mean(1)>0.8
print('among probes >0.8 in others: mean in each sample', d[hi].mean().round(2).to_dict())
print('n probes',hi.sum(),'frac with G mean<0.5', (d.loc[hi,G].mean(1)<0.5).mean().round(3))
for s in ['Sample_11','Sample_16','Sample_42']:
  print(s,(d.loc[hi,s]<0.5).mean().round(3))
" 2>&1 | grep -v Warn
---
global mean {'Sample_01': 0.499, 'Sample_02': 0.495, 'Sample_03': 0.499, 'Sample_04': 0.499, 'Sample_05': 0.5, 'Sample_06': 0.501, 'Sample_07': 0.5, 'Sample_08': 0.501, 'Sample_09': 0.502, 'Sample_10': 0.501, 'Sample_11': 0.501, 'Sample_12': 0.502, 'Sample_13': 0.501, 'Sample_14': 0.498, 'Sample_15': 0.501, 'Sample_16': 0.498, 'Sample_17': 0.497, 'Sample_18': 0.495, 'Sample_19': 0.497, 'Sample_20': 0.498, 'Sample_21': 0.493, 'Sample_22': 0.502, 'Sample_23': 0.501, 'Sample_24': 0.499, 'Sample_25': 0.501, 'Sample_26': 0.5, 'Sample_27': 0.499, 'Sample_28': 0.5, 'Sample_29': 0.499, 'Sample_30': 0.496, 'Sample_31': 0.499, 'Sample_32': 0.497, 'Sample_33': 0.497, 'Sample_34': 0.501, 'Sample_35': 0.501, 'Sample_36': 0.501, 'Sample_37': 0.536, 'Sample_38': 0.536, 'Sample_39': 0.536, 'Sample_40': 0.535, 'Sample_41': 0.535, 'Sample_42': 0.526, 'Sa
... [8303 more chars in r32.json]
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la ann/; python3 -c "
import pandas as pd
a=pd.read_csv('ann/anno.csv',index_col=0,nrows=3);print(a)"
```
output:
```
total 306552
drwxr-xr-x  7 root root       224 Nov  2 02:51 .
drwxr-xr-x  5 root root       160 Nov  2 01:42 ..
drwxr-xr-x  7 root root       224 Nov  2 01:42 IlluminaHumanMethylation450kanno.ilmn12.hg19
-rw-r--r--  1 root root  25332087 Nov  2 02:51 anno.csv
-rw-r--r--  1 root root  57892521 Nov  2 01:42 anno.tar.gz
-rw-r--r--  1 root root 223869189 Nov  2 02:51 mat.pkl
drwxr-xr-x 21 root root       672 Nov  2 01:44 pylib
             chr       pos            gene           grp
id                                                      
cg00050873  chrY   9363356  TSPY4;FAM197Y2  Body;TSS1500
cg00212031  chrY  21239348          TTTY14        TSS200
cg00213748  chrY   8148233             NaN           NaN
```
### r34 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r13 r14 r15 r16 r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));s=d['summary'];print(d['arguments']['command'][:600]);print('--');print(s[-2500:])"; done
```
output:
```
== r13
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('processed_methylation_matrix.csv',index_col=0)
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_0%d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
pan=['CPA1','CPA2','CELA3A','CELA2A','CTRB1','CTRB2','GP2','REG1A','PNLIP','CEL','BHLHA15','RBPJL','SERPINI2','CPB1','PLA2G1B','CTRC','SYCN','CUZD1']
kid=['UMOD','KCNJ16','CLCNKB','CLDN10','HAVCR1','SLC12A1','SLC12A3','SLC22A6','SLC22A8','PODXL','NPHS1','NPHS2','CDH16','SLC34A1','LRP2','CUBN','AQP2','KCNJ1','PAX8','PAX2']
for gene 
--
0.46, 0.49] others mean 0.69 others min 0.21 Sample_42
BHLHA15 13 cg22884541 [0.42, 0.4, 0.42, 0.5] others mean 0.97 others min 0.89 Sample_28
RBPJL 19 cg22809920 [0.21, 0.37, 0.38, 0.4] others mean 0.8 others min 0.55 Sample_18
SERPINI2 3 cg23200873 [0.31, 0.34, 0.3, 0.32] others mean 0.87 others min 0.66 Sample_14
CPB1 1 cg04072156 [0.55, 0.62, 0.56, 0.57] others mean 0.63 others min 0.51 Sample_23
PLA2G1B 3 cg16396488 [0.28, 0.31, 0.35, 0.27] others mean 0.74 others min 0.35 Sample_14
CTRC 6 cg03096785 [0.38, 0.45, 0.44, 0.46] others mean 0.86 others min 0.72 Sample_36
SYCN 10 cg15427040 [0.42, 0.33, 0.44, 0.53] others mean 0.83 others min 0.63 Sample_24
CUZD1 5 cg02765177 [0.48, 0.48, 0.5, 0.56] others mean 0.87 others min 0.77 Sample_19
UMOD 1 cg17812431 [0.38, 0.37, 0.4, 0.44] others mean 0.89 others min 0.67 Sample_14
KCNJ16 11 cg02070290 [0.32, 0.37, 0.33, 0.43] others
... [20958 more chars in r34.json]
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE; ls ann; ls workspace 2>/dev/null; mkdir -p workspace; free -g | head -2; nproc
```
output:
```
IlluminaHumanMethylation450kanno.ilmn12.hg19
anno.csv
anno.tar.gz
mat.pkl
pylib
               total        used        free      shared  buff/cache   available
Mem:              15           1           7           0           7          14
10
```
### r36 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r15 r16 r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));s=d['summary'];print(d['arguments']['command'][-300:]);print('--');print(s[:2500])"; done 2>&1 | cut -c1-600
```
output:
```
== r15
n(ids)==0: continue
  m=d.loc[ids]; dl=(m[G].mean(1)-m[r].mean(1)); best=dl.idxmin()
  print(gene, len(ids), round(dl.min(),2), m.loc[best,G].round(2).tolist(), 'others mean',round(m.loc[best,r].mean(),2), 'lowest others', m.loc[best,r].sort_values().head(3).round(2).to_dict())
" 2>&1 | grep -v Warn
--
STAR 7 -0.29 [0.3, 0.35, 0.36, 0.4] others mean 0.64 lowest others {'Sample_05': 0.41, 'Sample_14': 0.44, 'Sample_07': 0.48}
CYP11A1 16 -0.45 [0.3, 0.41, 0.32, 0.36] others mean 0.8 lowest others {'Sample_36': 0.61, 'Sample_30': 0.62, 'Sample_26': 0.63}
CYP21A2 10 -0.21 [0.45, 0.46, 0.45, 0.41] others mean 0.65 lowest others {'Sample_14': 0.26, 'Sample_13': 0.33, 'Sample_15': 0.34}
MC2R 5 -0.14 [0.56, 0.43, 0.53, 0.51] others mean 0.65 lowest others {'Sample_42': 0.32, 'Sample_48': 0.33, 'Sample_51': 0.35}
KLK3 3 -0.04 [0.85, 0.8, 0.84, 0.84] others mean 0.87 lowest others {'Sample_05': 0.78, 'Sample_14': 0.78, 'Sample_12': 0.79}
NKX3-1 4 -0.01 [0.06, 0.1, 0.07, 0.06] others mean 0.08 lowest others {'Sample_55': 0.06, 'Sample_22': 0.06, 'Sample_51': 0.06}
ATP4A 7 -0.29 [0.62, 0.66, 0.6, 0.61] others mean 0.91 lowest others {'Sample_24': 0.87, 'Sample_11': 0.87, 'Sample_12': 0.87}
ATP4B 9 -0.21 [0.74, 0.58, 0.59, 0.61] others mean 0.84 lowest others {'Sample_14': 0.57, 'Sample_11': 0.57, 'Sample_15': 0.6}
PGC 10 -0.45 [0.38, 0.3, 0.35, 0.42] others mean 0.81 lowest others {'Sample_49': 0.36, 'Sample_48': 0.38, 'Sample_51': 0.44}
GAST 5 -0.11 [0.74, 0.68, 0.68, 0.69] other
... [12604 more chars in r36.json]
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > workspace/genelevel.py <<'EOF'
import pandas as pd,numpy as np
d=pd.read_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
rows=[]
for pid,gs,gr in zip(a.index,a.gene.fillna(''),a.grp.fillna('')):
    if not gs: continue
    seen=set()
    for g,r in zip(gs.split(';'),gr.split(';')):
        if r in ('TSS200','TSS1500','1stExon') and g not in seen:
            seen.add(g); rows.append((pid,g))
m=pd.DataFrame(rows,columns=['pid','gene'])
x=d.loc[m.pid].values
gl=pd.DataFrame(x,columns=d.columns); gl['gene']=m.gene.values
G=gl.groupby('gene').mean()
n=m.groupby('gene').size()
G['nprobe']=n
G.to_pickle('workspace/gene_prom_mean.pkl')
print(G.shape)
EOF
python3 workspace/genelevel.py
```
output:
```
(20920, 57)
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p work 2>&1; touch work/x 2>&1; ls -la; curl -s -m 60 https://ftp.ebi.ac.uk/pub/databases/microarray/data/atlas/experiments/E-MTAB-5214/ | grep -o 'href="[^"]*"' | head -40
```
output:
```
total 0
drwxr-xr-x 7 root root 224 Nov  2 02:56 .
drwx------ 3 root root  60 Nov  2 02:56 ..
drwxr-xr-x 4 root root 128 Nov  2 01:42 .home
drwxr-xr-x 7 root root 224 Nov  2 02:51 ann
lrwxr-xr-x 1 root root  82 Nov  2 01:41 processed_methylation_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb021/processed_methylation_matrix.csv
drwxr-xr-x 3 root root  96 Nov  2 02:56 work
drwxr-xr-x 4 root root 128 Nov  2 02:56 workspace
href="?C=N;O=D"
href="?C=M;O=A"
href="?C=S;O=A"
href="?C=D;O=A"
href="/pub/databases/microarray/data/atlas/experiments/"
href="E-MTAB-5214-analysis-methods.tsv"
href="E-MTAB-5214-apply_fixes_zooma_mappings.done"
href="E-MTAB-5214-atlasExperimentSummary.Rdata"
href="E-MTAB-5214-coexpressions.tsv.gz"
href="E-MTAB-5214-configuration.xml"
href="E-MTAB-5214-factors.xml"
href="E-MTAB-5214-fpkms-coexpressions.tsv.gz"
href="E-MTAB-5214-fpkms.tsv"
href="E-MTAB-5214-heatmap-fpkms.pdf"
href="E-MTAB-5214-heatmap-tpms.pdf"
href="E-MTAB-5214-heatmap.pdf"
href="E-MTAB-5214-raw-counts.tsv.undecorated"
href="E-MTAB-5214-tpms-coexpressions.tsv.gz"
href="E-MTAB-5214-tpms.tsv"
href="E-MTAB-5214-transcripts-raw-counts.tsv.undecorated"
href="E-MTAB-5214-transcripts-tpms.tsv"
href="E-MTAB-5214-zoomifications-log.tsv"
href="E-MTAB-5214.condensed-sdrf.tsv"
href="E-MTAB-5214.condensed-sdrf.tsv.bak"
href="E-MTAB-5214.g1.genes.expressions.bedGraph"
href="E-MTAB-5214.g1.genes.expressions_fpkms.bedGraph"
href="E-MTAB-5214.g1.genes.expressions_tpms.bedGraph"
href="E-MTAB-5214.g
... [661 more chars in r38.json]
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > workspace/markers.py <<'EOF'
import pandas as pd,numpy as np
X=pd.read_pickle('workspace/gene_prom_mean.pkl')
n=X.pop('nprobe')
cl={'G':range(1,5),'c5_10':[5,6,7,9,10,37,38,39,40,41,55,56],'L':range(11,16),'c16_21':range(16,22),'c22':[22,34,36],'c23':[23,35],'c26':[26,28,31,32],'c27':[24,27,29,30,33],'c42':[42,43,45],'c44':[44,46,52,53,54],'c47':range(47,52),'c8':[8,25]}
cl={k:['Sample_%02d'%i for i in v] for k,v in cl.items()}
C=pd.DataFrame({k:X[v].mean(1) for k,v in cl.items()})
others=[k for k in C if k!='G']
delta=C['G']-C[others].mean(1)          # vs mean of other cluster means
spec=C['G']-C[others].min(1)            # vs closest other cluster
pct=delta.rank(pct=True)
sets={
 'gastric':['PGC','PGA3','PGA4','PGA5','ATP4A','ATP4B','CLDN18','GKN1','GKN2','TFF1','TFF2','MUC5AC','MUC6','GAST','LIPF','CHGA','GHRL','CBLIF','GIF','SST','VSIG1','CXCL17'],
 'acinar':['CPA1','CPA2','CELA3A','CELA3B','CELA2A','CTRB1','CTRB2','PRSS1','PRSS2','GP2','REG1A','REG1B','PNLIP','PNLIPRP1','CEL','BHLHA15','RBPJL','PTF1A','SERPINI2','CPB1','PLA2G1B','CTRC','SYCN','CUZD1','SPINK1','CLPS','KLK1','AQP12A','GATM'],
 'islet':['INS','GCG','SST','IAPP','PPY','NKX6-1','MAFA','PDX1','NEUROD1','CHGA'],
 'kidney':['UMOD','KCNJ16','CLCNKB','CLCNKA','CLDN10','HAVCR1','SLC12A1','SLC12A3','SLC22A6','SLC22A8','SLC22A2','SLC34A1','NPHS1','NPHS2','CDH16','LRP2','CUBN','AQP2','KCNJ1','PAX8','PAX2','PODXL','SLC22A12','CALB1','FXYD2','SLC4A1','ATP6V1G3','MIOX','PDZK1IP1','GGT1'],
 'liver':['ALB','APOA1','APOB','CYP2E1','TF','SERPINA1','FGB','FGA','AHSG','HP','APOC3','CYP3A4','F2','TTR','HPX','CPS1'],
 'intestine':['CDX1','CDX2','VIL1','LCT','SI','FABP2','APOA4','MUC2','CDH17','LGALS4','OLFM4','REG4','GUCA2A','GUCA2B','CA1','SATB2'],
 'endoderm_TF':['HNF4A','HNF1A','HNF1B','FOXA1','FOXA2','FOXA3','ONECUT1','NR5A2','GATA4','GATA6','SOX17'],
}
pd.set_option('display.width',250)
for s,gs in sets.items():
    gs=[g for g in gs if g in X.index]
    t=pd.DataFrame({'n':n[gs],'G':C.loc[gs,'G'].round(2),'others':C.loc[gs,others].mean(1).round(2),'delta':delta[gs].round(2),'pct':pct[gs].round(3),'spec_vs_min':spec[gs].round(2),'closest':C.loc[gs,others].idxmin(1)})
    print('=== ',s,' median delta',t.delta.median(),' median pct',t.pct.median(), ' frac pct<0.01', (t.pct<0.01).mean().round(2))
    print(t.sort_values('delta').to_string())
C.to_pickle('workspace/cluster_gene.pkl')
EOF
python3 workspace/markers.py
```
output:
```
===  gastric  median delta -0.08  median pct 0.08  frac pct<0.01 0.05
         n     G  others  delta    pct  spec_vs_min closest
gene                                                       
CXCL17   6  0.52    0.74  -0.22  0.008         0.14     c42
PGC      7  0.60    0.79  -0.19  0.012         0.16     c47
CLDN18  18  0.69    0.84  -0.15  0.023         0.05       L
ATP4B    9  0.70    0.81  -0.12  0.044         0.06       L
LIPF     2  0.74    0.86  -0.12  0.037        -0.07       L
SST      8  0.25    0.36  -0.11  0.052        -0.03     c26
TFF2     7  0.63    0.73  -0.10  0.056         0.03       L
GKN2     2  0.70    0.80  -0.10  0.060        -0.00      c8
VSIG1    3  0.68    0.78  -0.10  0.059         0.03      c8
TFF1     7  0.72    0.80  -0.08  0.080        -0.02     c47
PGA5     3  0.63    0.69  -0.07  0.119         0.05       L
CHGA     7  0.29    0.35  -0.06  0.150        -0.01  c16_21
GIF      4  0.73    0.79  -0.06  0.130         0.04     c26
PGA3     3  0.52    0.57  -0.05  0.157         0.09       L
GAST     5  0.76    0.80  -0.04  0.214         0.04      c8
ATP4A    7  0.73    0.77  -0.03  0.235         0.03  c16_21
MUC6    13  0.66    0.69  -0.03  0.259         0.15     c47
GKN1     4  0.85    0.86  -0.01  0.441         0.09      c8
GHRL    14  0.74    0.73   0.01  0.706         0.12   c5_10
===  acinar  median delta -0.235  median pct 0.006500000000000001  frac pct<0.01 0.61
           n     G  others  delta    pct  spec_vs_min closest
gene                  
... [11570 more chars in r39.json]
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > /tmp/dmp.py <<'EOF'
import pandas as pd,numpy as np
d=pd.read_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_%02d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
delta=d[G].mean(1)-d[r].mean(1)
# strict: max G < min of rest by margin
strict=d[G].max(1) < d[r].quantile(0.05,axis=1)-0.2
hypo=(delta<-0.3)&strict
print('n hypo strict',hypo.sum(),'n hyper strict',((delta>0.3)&(d[G].min(1)>d[r].quantile(0.95,axis=1)+0.2)).sum())
# gene-level, all genes in annotation (all names)
rows=[]
gn=a.gene.fillna('')
grp=a.grp.fillna('')
for i in d.index[hypo]:
    for gname,gg in zip(gn[i].split(';'),grp[i].split(';')):
        if gname: rows.append((gname,gg,i))
df=pd.DataFrame(rows,columns=['gene','grp','id']).drop_duplicates(['gene','id'])
c=df.groupby('gene').id.nunique().sort_values(ascending=False)
print(c.head(80).to_dict())
prom=df[df.grp.str.contains('TSS|1stExon|5.UTR')]
cp=prom.groupby('gene').id.nunique().sort_values(ascending=False)
print('PROMOTER',cp.head(80).to_dict())
pd.Series(sorted(set(df.gene))).to_csv('/tmp/hypo_genes.txt',index=False,header=False)
pd.Series(sorted(set(prom.gene))).to_csv('/tmp/hypo_prom_genes.txt',index=False,header=False)
print(len(set(df.gene)),len(set(prom.gene)))
EOF
python3 /tmp/dmp.py
```
output:
```
n hypo strict 828 n hyper strict 537
{'COL18A1': 6, 'SORBS2': 6, 'DIP2C': 6, 'NOSIP': 6, 'TBC1D16': 6, 'PNPLA2': 6, 'PDGFA': 5, 'CELA3A': 5, 'ADARB2': 5, 'BHLHA15': 5, 'KCNQ1': 5, 'EHD4': 4, 'TCIRG1': 4, 'GATA6': 4, 'C10orf108': 4, 'ATP11A': 4, 'MUC1': 4, 'LOC100294362': 4, 'AMZ1': 4, 'PARD6A': 3, 'C7orf50': 3, 'LOC723809': 3, 'RBPJL': 3, 'RBPMS': 3, 'C11orf9': 3, 'NTF3': 3, 'AP2A2': 3, 'FAM46C': 3, 'C7orf20': 3, 'TECPR1': 3, 'ST6GALNAC1': 3, 'MACROD1': 3, 'DNAH17': 3, 'DKFZP434K028': 3, 'ACD': 3, 'CELA3B': 3, 'CUX2': 3, 'CSMD1': 3, 'CPA1': 3, 'RASA3': 3, 'BRSK2': 3, 'NXN': 3, 'PRDM16': 3, 'PDIA2': 3, 'POU6F2': 3, 'LOC440335': 3, 'AQP8': 3, 'USP46': 3, 'GPRIN3': 2, 'DDX52': 2, 'KIF13B': 2, 'MATN4': 2, 'SH3BP4': 2, 'MYBPC3': 2, 'DHX32': 2, 'DENND3': 2, 'KIFC3': 2, 'PCYT1B': 2, 'NR5A2': 2, 'SLC39A7': 2, 'CUZD1': 2, 'CTRL': 2, 'MRPS9': 2, 'KNDC1': 2, 'PBX1': 2, 'SRGAP3': 2, 'SERPINI2': 2, 'EPN3': 2, 'SEMA6A': 2, 'KIAA1804': 2, 'RAB11FIP4': 2, 'HDLBP': 2, 'GFPT2': 2, 'HEXDC': 2, 'HPCAL1': 2, 'OPCML': 2, 'PNLIP': 2, 'RNF144A': 2, 'RNF212': 2, 'FLJ35220': 2}
PROMOTER {'SORBS2': 6, 'BHLHA15': 5, 'CELA3A': 5, 'ACD': 3, 'LOC723809': 3, 'POU6F2': 3, 'ST6GALNAC1': 3, 'NTF3': 3, 'SERPINI2': 2, 'ERP27': 2, 'REG1A': 2, 'EPN3': 2, 'KCNJ1': 2, 'HPCAL1': 2, 'DHX32': 2, 'RXRB': 2, 'FLJ20184': 2, 'DDX52': 2, 'PNLIP': 2, 'FLJ35220': 2, 'CUZD1': 2, 'HDLBP': 2, 'KCNQ1': 2, 'SEMA6A': 2, 'CELA3B': 2, 'MATN4': 2, 'BOLA3': 2, 'C17orf88': 2, 'BANF2': 2, 'ATP8A2': 2, 'PCYT1B': 2, 'CLCNKB': 2, 'ZNF184': 
... [1138 more chars in r40.json]
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > /tmp/enr.py <<'EOF'
import pandas as pd
hg=set(open('/tmp/hypo_genes.txt').read().split())
a=pd.read_csv('ann/anno.csv',index_col=0)
allg=set(g for s in a.gene.dropna() for g in s.split(';'))
sets={
'pancreas':['CPA1','CPA2','CPA4','CELA3A','CELA3B','CELA2A','CELA2B','CTRB1','CTRB2','CTRC','CTRL','PRSS1','PRSS2','PRSS3','PNLIP','PNLIPRP1','PNLIPRP2','CEL','CLPS','PLA2G1B','SPINK1','REG1A','REG1B','REG3A','GP2','SYCN','CUZD1','RBPJL','BHLHA15','PTF1A','SERPINI2','PDIA2','ERP27','AQP8','INS','GCG','IAPP','KLK1','CTRB2','AMY2A','AMY2B','TMED6','NR5A2','GATA4','CFTR','SLC4A4','SPINK1'],
'kidney':['UMOD','SLC34A1','SLC12A1','SLC12A3','SLC22A6','SLC22A8','SLC22A2','NPHS1','NPHS2','PODXL','CDH16','KCNJ1','CLCNKB','CLCNKA','KCNJ16','HAVCR1','LRP2','CUBN','AQP2','AQP6','PAX2','PAX8','CALB1','SLC13A3','SLC5A2','SLC6A19','MIOX','FXYD2','CLDN16','TMEM174','SLC22A12','SLC7A13','ESRRG','PTH1R','HNF1B','KL','SLC4A1','ATP6V1B1','PDZK1IP1','NAT8'],
'liver':['ALB','APOA1','APOA2','APOB','APOC3','APOH','TF','AHSG','FGA','FGB','FGG','CYP2E1','CYP3A4','CYP2C8','CYP2C9','SERPINA1','HP','HPX','TTR','F2','F9','C8A','C8B','C9','MAT1A','CPS1','HRG','ITIH1','ITIH2','SLC10A1','AMBP','RBP4','APOA5','CRP','SAA1','GC','ADH1B','ADH4','HAMP','HPR'],
'stomach':['ATP4A','ATP4B','GKN1','GKN2','PGC','PGA3','PGA4','PGA5','GAST','CLDN18','MUC5AC','MUC6','TFF1','TFF2','LIPF','CHIA','GIF','CBLIF','VSIG1','CXCL17','ANXA10'],
'intestine':['LCT','SI','APOA4','FABP2','FABP6','CDX1','CDX2','VIL1','MUC2','DEFA5','DEFA6','RBP2','MEP1A','SLC26A3','CA1','GUCA2A','GUCA2B','CEACAM5','OLFM4','LGALS4','CDH17'],
'lung':['SFTPA1','SFTPA2','SFTPB','SFTPC','SFTPD','NKX2-1','NAPSA','AGER','SCGB1A1','SCGB3A2','LAMP3','EMP2','CLDN18','HOPX'],
'adrenal':['STAR','CYP11A1','CYP11B1','CYP11B2','CYP17A1','CYP21A2','MC2R','NR5A1','DLK1','CHGA','TH','DBH','PNMT'],
'heart_muscle':['MYH6','MYH7','NPPA','NPPB','TNNT2','TNNI3','MYL7','MYL4','ACTC1','RYR2','MYBPC3','DES','ACTA1','MYH1','MYH2','CKM','MB','TTN'],
}
print('background frac',round(len(hg&allg)/len(allg),4))
for k,v in sets.items():
    v=[g for g in set(v) if g in allg]
    hit=sorted(set(v)&hg)
    print(k,len(hit),'/',len(v),round(len(hit)/len(v),3),hit)
EOF
python3 /tmp/enr.py
```
output:
```
[stderr]
Traceback (most recent call last):
  File "/tmp/enr.py", line 2, in <module>
    hg=set(open('/tmp/hypo_genes.txt').read().split())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/tmp/hypo_genes.txt'
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p ann/work; ls /tmp/*.py 2>/dev/null; echo test > ann/work/t && echo writable
```
output:
```
writable
```
### r43 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > workspace/dmp.py <<'EOF'
import pandas as pd,numpy as np
from collections import Counter
d=pd.read_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
cl={'G':range(1,5),'c5_10':[5,6,7,9,10,37,38,39,40,41,55,56],'L':range(11,16),'c16_21':range(16,22),'c22':[22,34,36],'c23':[23,35],'c26':[26,28,31,32],'c27':[24,27,29,30,33],'c42':[42,43,45],'c44':[44,46,52,53,54],'c47':range(47,52),'c8':[8,25]}
cl={k:['Sample_%02d'%i for i in v] for k,v in cl.items()}
C=pd.DataFrame({k:d[v].mean(1) for k,v in cl.items()})
oth=[k for k in C if k!='G']
gap=C[oth].min(1)-d[cl['G']].max(1)   # positive = G fully below every other cluster mean
delta=C['G']-C[oth].mean(1)
sel=gap[(gap>0.2)].index
print('probes with G below every other cluster by >0.2:',len(sel), ' hyper analog:', ((d[cl['G']].min(1)-C[oth].max(1))>0.2).sum())
genes=Counter()
for i in sel:
    gs=set(str(a.loc[i,'gene']).split(';'))-{'nan'}
    for g in gs: genes[g]+=1
print('n genes',len(genes))
print(genes.most_common(80))
sets={'gastric':['PGC','PGA3','PGA4','PGA5','ATP4A','ATP4B','CLDN18','GKN1','GKN2','TFF1','TFF2','MUC5AC','MUC6','GAST','LIPF','GHRL','CBLIF','GIF','VSIG1','CXCL17'],
'acinar':['CPA1','CPA2','CELA3A','CELA3B','CELA2A','CTRB1','CTRB2','PRSS1','PRSS2','GP2','REG1A','REG1B','PNLIP','PNLIPRP1','CEL','BHLHA15','RBPJL','PTF1A','SERPINI2','CPB1','PLA2G1B','CTRC','SYCN','CUZD1','SPINK1','CLPS','KLK1','AQP12A','GATM','NR5A2']}
for s,gs in sets.items(): print(s,{g:genes[g] for g in gs if genes[g]>0})
# rank-based: top 2000 probes by delta, any annotation
top=delta.sort_values().index[:2000]
gt=Counter()
for i in top:
    for g in set(str(a.loc[i,'gene']).split(';'))-{'nan'}: gt[g]+=1
for s,gs in sets.items(): print('top2000',s,{g:gt[g] for g in gs if gt[g]>0})
# per-probe: for each marker gene, fraction of ALL its probes (any region) with delta<-0.15
for s,gs in sets.items():
    out={}
    for g in gs:
        ids=a.index[a.gene.fillna('').str.split(';').apply(lambda q: g in q)]
        if len(ids): out[g]=(f'{(delta[ids]<-0.15).sum()}/{len(ids)}')
    print('frac probes delta<-0.15',s,out)
EOF
python3 workspace/dmp.py
```
output:
```
probes with G below every other cluster by >0.2: 937  hyper analog: 589
n genes 503
[('TBC1D16', 7), ('DIP2C', 7), ('SORBS2', 6), ('COL18A1', 6), ('PNPLA2', 6), ('NOSIP', 6), ('MUC1', 5), ('TECPR1', 5), ('BHLHA15', 5), ('KCNQ1', 5), ('CELA3A', 5), ('ATP11A', 5), ('PDGFA', 5), ('AMZ1', 5), ('ADARB2', 5), ('PDIA2', 4), ('CUX2', 4), ('C11orf9', 4), ('EHD4', 4), ('PARD6A', 4), ('ACD', 4), ('TCIRG1', 4), ('GATA6', 4), ('C10orf108', 4), ('BRSK2', 4), ('C7orf20', 4), ('LOC100294362', 4), ('ST6GALNAC1', 3), ('FAM46C', 3), ('CSMD1', 3), ('SH3BP4', 3), ('LOC440335', 3), ('PRDM16', 3), ('LOC723809', 3), ('AQP8', 3), ('NXN', 3), ('POU6F2', 3), ('DKFZP434K028', 3), ('RASA3', 3), ('RBPJL', 3), ('OPCML', 3), ('NTF3', 3), ('CELA3B', 3), ('CPA1', 3), ('SLC39A7', 3), ('RBPMS', 3), ('USP46', 3), ('NR5A2', 3), ('DNAH17', 3), ('MRPS9', 3), ('C7orf50', 3), ('CACNA1H', 2), ('DAP', 2), ('INPP5A', 2), ('CYHR1', 2), ('POLD3', 2), ('AP2A2', 2), ('DDX52', 2), ('MACROD1', 2), ('CTRL', 2), ('DNASE1', 2), ('CUZD1', 2), ('FBXW12', 2), ('ZNF184', 2), ('BANF2', 2), ('GFPT2', 2), ('SVIL', 2), ('SMYD3', 2), ('EPN3', 2), ('KIFC3', 2), ('SRGAP3', 2), ('GPR123', 2), ('CLPS', 2), ('KIF13B', 2), ('SEMA6A', 2), ('TMEM97', 2), ('RAB11FIP4', 2), ('PLEC1', 2), ('IQSEC3', 2), ('ZFPM1', 2)]
gastric {'ATP4A': 1}
acinar {'CPA1': 3, 'CPA2': 1, 'CELA3A': 5, 'CELA3B': 3, 'CELA2A': 1, 'CTRB1': 1, 'GP2': 1, 'REG1A': 2, 'PNLIP': 2, 'BHLHA15': 5, 'RBPJL': 3, 'SERPINI2': 2, 'PLA2G1B': 1, 'CTRC': 1, 'SYCN': 1, 'CUZD1': 2, 'CLPS': 2,
... [2807 more chars in r43.json]
```
### r44 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'EOF' 2>&1 | grep -v Warn
import pandas as pd,numpy as np
C=pd.read_pickle('workspace/cluster_gene.pkl')
Z=C.sub(C.mean(1),axis=0)
sets={'gastric':['PGC','PGA3','PGA5','ATP4A','ATP4B','CLDN18','GKN1','GKN2','TFF1','TFF2','MUC5AC','MUC6','GAST','LIPF','GIF','VSIG1','CXCL17'],
'acinar':['CPA1','CPA2','CELA3A','CELA3B','CELA2A','CTRB1','CTRB2','PRSS1','GP2','REG1A','PNLIP','PNLIPRP1','CEL','BHLHA15','RBPJL','SERPINI2','PLA2G1B','CTRC','SYCN','CUZD1','SPINK1','CLPS','AQP12A','PDIA2','CTRL','AQP8'],
'intestine':['CDX1','CDX2','VIL1','LCT','SI','FABP2','APOA4','MUC2','CDH17','LGALS4','OLFM4','REG4','GUCA2A','GUCA2B','CA1','SATB2']}
for s,g in sets.items():
    g=[x for x in g if x in Z.index]
    print(s,len(g),'cluster mean centered beta:',Z.loc[g].mean().round(3).to_dict())
EOF
```
output:
```
gastric 16 cluster mean centered beta: {'G': -0.085, 'c5_10': 0.057, 'L': -0.067, 'c16_21': 0.001, 'c22': 0.001, 'c23': -0.014, 'c26': -0.014, 'c27': 0.004, 'c42': 0.035, 'c44': 0.072, 'c47': 0.03, 'c8': -0.02}
acinar 26 cluster mean centered beta: {'G': -0.237, 'c5_10': 0.059, 'L': -0.021, 'c16_21': -0.01, 'c22': -0.005, 'c23': -0.005, 'c26': -0.002, 'c27': 0.005, 'c42': 0.068, 'c44': 0.086, 'c47': 0.061, 'c8': -0.001}
intestine 15 cluster mean centered beta: {'G': -0.043, 'c5_10': 0.017, 'L': -0.059, 'c16_21': 0.012, 'c22': -0.011, 'c23': -0.013, 'c26': 0.009, 'c27': 0.007, 'c42': 0.035, 'c44': 0.039, 'c47': 0.026, 'c8': -0.019}
```
### r45 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V | tail -6); do python3 -c "
import json;d=json.load(open('$f'));print(d['id'], d['arguments']['command'][:90].replace('\n',' '))"; done
```
output:
```
r39 cd $SHELDON_WORKSPACE; cat > workspace/markers.py <<'EOF' import pandas as pd,numpy as np 
r40 cd $SHELDON_WORKSPACE; cat > /tmp/dmp.py <<'EOF' import pandas as pd,numpy as np d=pd.read
r41 cd $SHELDON_WORKSPACE; cat > /tmp/enr.py <<'EOF' import pandas as pd hg=set(open('/tmp/hyp
r42 cd $SHELDON_WORKSPACE; mkdir -p ann/work; ls /tmp/*.py 2>/dev/null; echo test > ann/work/t
r43 cd $SHELDON_WORKSPACE; cat > workspace/dmp.py <<'EOF' import pandas as pd,numpy as np from
r44 cd $SHELDON_WORKSPACE; python3 - <<'EOF' 2>&1 | grep -v Warn import pandas as pd,numpy as
```
### r46 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r36 r37 r38; do python3 -c "
import json;d=json.load(open('$f.json'));print(d['id'], d['arguments']['command'][:120].replace('\n',' '))"; done
```
output:
```
r36 cd $SHELDON_RETRIEVALS; for f in r15 r16 r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c " import json;d=json.load(
r37 cd $SHELDON_WORKSPACE; cat > workspace/genelevel.py <<'EOF' import pandas as pd,numpy as np d=pd.read_pickle('ann/mat.pk
r38 cd $SHELDON_WORKSPACE; mkdir -p work 2>&1; touch work/x 2>&1; ls -la; curl -s -m 60 https://ftp.ebi.ac.uk/pub/databases/
```
### r47 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > ann/work/enr.py <<'EOF'
import pandas as pd,numpy as np,warnings;warnings.filterwarnings('ignore')
d=pd.read_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_%02d'%i for i in range(1,5)]
r=[c for c in d.columns if c not in G]
delta=d[G].mean(1)-d[r].mean(1)
hypo=(delta<-0.3)&(d[G].max(1) < d[r].quantile(0.05,axis=1)-0.2)
gn=a.gene.fillna('')
def genes(mask): return set(g for s in gn[mask] for g in s.split(';') if g)
hg=genes(hypo); allg=genes(gn!='')
sets={
'pancreas':['CPA1','CPA2','CPA4','CELA3A','CELA3B','CELA2A','CELA2B','CTRB1','CTRB2','CTRC','CTRL','PRSS1','PRSS2','PRSS3','PNLIP','PNLIPRP1','PNLIPRP2','CEL','CLPS','PLA2G1B','SPINK1','REG1A','REG1B','REG3A','GP2','SYCN','CUZD1','RBPJL','BHLHA15','PTF1A','SERPINI2','PDIA2','ERP27','AQP8','INS','GCG','IAPP','KLK1','AMY2A','AMY2B','TMED6','NR5A2','GATA4','CFTR','SLC4A4'],
'kidney':['UMOD','SLC34A1','SLC12A1','SLC12A3','SLC22A6','SLC22A8','SLC22A2','NPHS1','NPHS2','PODXL','CDH16','KCNJ1','CLCNKB','CLCNKA','KCNJ16','HAVCR1','LRP2','CUBN','AQP2','AQP6','PAX2','PAX8','CALB1','SLC13A3','SLC5A2','SLC6A19','MIOX','FXYD2','CLDN16','TMEM174','SLC22A12','SLC7A13','ESRRG','PTH1R','HNF1B','KL','SLC4A1','ATP6V1B1','PDZK1IP1','NAT8'],
'liver':['ALB','APOA1','APOA2','APOB','APOC3','APOH','TF','AHSG','FGA','FGB','FGG','CYP2E1','CYP3A4','CYP2C8','CYP2C9','SERPINA1','HP','HPX','TTR','F2','F9','C8A','C8B','C9','MAT1A','CPS1','HRG','ITIH1','ITIH2','SLC10A1','AMBP','RBP4','APOA5','CRP','SAA1','GC','ADH1B','ADH4','HAMP','HPR'],
'stomach':['ATP4A','ATP4B','GKN1','GKN2','PGC','PGA3','PGA4','PGA5','GAST','CLDN18','MUC5AC','MUC6','TFF1','TFF2','LIPF','CHIA','GIF','VSIG1','CXCL17','ANXA10'],
'intestine':['LCT','SI','APOA4','FABP2','FABP6','CDX1','CDX2','VIL1','MUC2','DEFA5','DEFA6','RBP2','MEP1A','SLC26A3','CA1','GUCA2A','GUCA2B','CEACAM5','OLFM4','LGALS4','CDH17'],
'lung':['SFTPA1','SFTPA2','SFTPB','SFTPC','SFTPD','NKX2-1','NAPSA','AGER','SCGB1A1','SCGB3A2','LAMP3','EMP2','HOPX'],
'adrenal':['STAR','CYP11A1','CYP11B1','CYP11B2','CYP17A1','CYP21A2','MC2R','NR5A1','DLK1','CHGA','TH','DBH','PNMT'],
'heart_muscle':['MYH6','MYH7','NPPA','NPPB','TNNT2','TNNI3','MYL7','MYL4','ACTC1','RYR2','MYBPC3','DES','ACTA1','MYH1','MYH2','CKM','MB','TTN'],
'prostate':['KLK3','KLK2','NKX3-1','ACPP','MSMB','TMPRSS2','HOXB13','FOLH1','TGM4','SLC45A3'],
'thyroid':['TG','TPO','TSHR','PAX8','FOXE1','NKX2-1','DIO1','IYD','DUOX2','SLC26A4'],
}
from scipy.stats import fisher_exact
bg=len(hg&allg)/len(allg); print('n hypo probes',hypo.sum(),'genes',len(hg),'background frac',round(bg,4))
for k,v in sets.items():
    v=[g for g in set(v) if g in allg]; hit=sorted(set(v)&hg)
    p=fisher_exact([[len(hit),len(v)-len(hit)],[len(hg)-len(hit),len(allg)-len(hg)-len(v)+len(hit)]],alternative='greater')[1]
    print(k,len(hit),'/',len(v),round(len(hit)/len(v),3),'p=%.1e'%p,hit)
EOF
python3 ann/work/enr.py
```
output:
```
n hypo probes 828 genes 449 background frac 0.0211
pancreas 23 / 44 0.523 p=2.3e-27 ['AQP8', 'BHLHA15', 'CEL', 'CELA2A', 'CELA3A', 'CELA3B', 'CLPS', 'CPA1', 'CTRB1', 'CTRB2', 'CTRC', 'CTRL', 'CUZD1', 'ERP27', 'GP2', 'NR5A2', 'PDIA2', 'PLA2G1B', 'PNLIP', 'RBPJL', 'REG1A', 'SERPINI2', 'SYCN']
kidney 4 / 40 0.1 p=9.9e-03 ['CLCNKB', 'KCNJ1', 'PODXL', 'UMOD']
liver 0 / 40 0.0 p=1.0e+00 []
stomach 0 / 18 0.0 p=1.0e+00 []
intestine 2 / 20 0.1 p=6.6e-02 ['LCT', 'RBP2']
lung 0 / 13 0.0 p=1.0e+00 []
adrenal 1 / 13 0.077 p=2.4e-01 ['CYP11A1']
heart_muscle 2 / 18 0.111 p=5.5e-02 ['MYBPC3', 'MYH6']
prostate 0 / 10 0.0 p=1.0e+00 []
thyroid 1 / 10 0.1 p=1.9e-01 ['IYD']
```
### r48 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > ann/work/share.py <<'EOF'
import pandas as pd,numpy as np,warnings;warnings.filterwarnings('ignore')
d=pd.read_pickle('ann/mat.pkl')
a=pd.read_csv('ann/anno.csv',index_col=0).reindex(d.index)
G=['Sample_%02d'%i for i in range(1,5)]; r=[c for c in d.columns if c not in G]
gn=a.gene.fillna('')
pan=['CPA1','CELA3A','CELA3B','CELA2A','CTRB1','CTRB2','CTRC','CTRL','PNLIP','CEL','CLPS','PLA2G1B','REG1A','GP2','SYCN','CUZD1','RBPJL','BHLHA15','SERPINI2','PDIA2','ERP27','AQP8']
kid=['UMOD','KCNJ1','CLCNKB','SLC34A1','KCNJ16','CDH16','HAVCR1','SLC12A1','SLC22A6','NPHS1']
def probes(gl): return [i for i in d.index if set(gn[i].split(';'))&set(gl)]
P=probes(pan); K=probes(kid)
# loose acinar probe set: G lower than rest median by >=0.2 (no 'others min' criterion)
Pl=[i for i in P if d.loc[i,G].mean()<d.loc[i,r].median()-0.2]
Kl=[i for i in K if d.loc[i,G].mean()<d.loc[i,r].median()-0.2]
print('acinar probes total',len(P),'G-hypo loose',len(Pl)); print('kidney probes',len(K),'G-hypo loose',len(Kl))
s=pd.DataFrame({'acinar':d.loc[Pl].mean(),'kidney':d.loc[Kl].mean()})
print(s.round(2).T.to_string())
# for each kidney probe show G and the lowest other samples
for i in Kl[:12]:
    print(i,gn[i],a.grp[i],d.loc[i,G].round(2).tolist(),'rest med',round(d.loc[i,r].median(),2),d.loc[i,r].nsmallest(4).round(2).to_dict())
# INS / INS-IGF2
for i in probes(['INS','INS-IGF2']):
    print(i,gn[i],a.grp[i],d.loc[i,G].round(2).tolist(),'rest mean',round(d.loc[i,r].mean(),2),'rest min',round(d.loc[i,r].min(),2))
EOF
python3 ann/work/share.py
```
output:
```
acinar probes total 212 G-hypo loose 141
kidney probes 138 G-hypo loose 26
        Sample_01  Sample_02  Sample_03  Sample_04  Sample_05  Sample_06  Sample_07  Sample_08  Sample_09  Sample_10  Sample_11  Sample_12  Sample_13  Sample_14  Sample_15  Sample_16  Sample_17  Sample_18  Sample_19  Sample_20  Sample_21  Sample_22  Sample_23  Sample_24  Sample_25  Sample_26  Sample_27  Sample_28  Sample_29  Sample_30  Sample_31  Sample_32  Sample_33  Sample_34  Sample_35  Sample_36  Sample_37  Sample_38  Sample_39  Sample_40  Sample_41  Sample_42  Sample_43  Sample_44  Sample_45  Sample_46  Sample_47  Sample_48  Sample_49  Sample_50  Sample_51  Sample_52  Sample_53  Sample_54  Sample_55  Sample_56
acinar       0.45        0.5       0.48       0.54       0.77       0.80       0.81       0.79       0.82       0.80       0.78       0.78       0.78       0.76       0.77       0.77       0.77       0.76       0.76       0.77       0.76       0.80       0.78       0.78       0.78       0.79       0.80       0.79       0.78       0.79       0.77       0.77       0.78       0.77       0.77       0.77       0.87       0.86       0.86       0.86       0.86       0.82       0.84       0.85       0.83       0.85       0.83       0.82       0.82       0.84       0.82       0.86       0.86       0.86       0.86       0.86
kidney       0.44        0.5       0.50       0.54       0.79       0.84       0.83       0.82       0.83       0.83       0.74       0.74       0.72       0.68       0.72       0
... [19867 more chars in r48.json]
```
### r49 (ok=True)
```
cd $SHELDON_WORKSPACE/work; curl -s -m 600 -o gtex_tpms.tsv https://ftp.ebi.ac.uk/pub/databases/microarray/data/atlas/experiments/E-MTAB-5214/E-MTAB-5214-tpms.tsv; ls -la; head -c 1500 gtex_tpms.tsv | head -6 | cut -c1-1500
```
output:
```
total 44248
drwxr-xr-x 4 root root      128 Nov  2 02:56 .
drwxr-xr-x 7 root root      224 Nov  2 02:56 ..
-rw-r--r-- 1 root root 44608687 Nov  2 03:01 gtex_tpms.tsv
-rw-r--r-- 1 root root        0 Nov  2 02:56 x
GeneID	Gene Name	g1	g10	g11	g12	g13	g14	g15	g16	g17	g18	g19	g2	g20	g21	g22	g23	g24	g25	g26	g27	g28	g29	g3	g30	g31	g32	g33	g34	g35	g36	g37	g38	g39	g4	g40	g41	g42	g43	g44	g45	g46	g47	g48	g49	g5	g50	g51	g52	g53	g6	g7	g8	g9
ENSG00000000003	TSPAN6	0,4,6,8,17	0,28,36,44,126	0,5,7,10,23	0,2,2,3,12	0,2,3,4,126	0,4,5,6,38	0,9,11,14,38	0,12,15,19,49	24,35,39,45,52	24,46,47,52,63	0,7,10,11,87	0,4,5,7,17	0,23,37,48,100	0,6,8,10,74	15,23,30,44,99	0,22,28,36,87	0,2,2,3,74	0,4,6,8,37	2,7,9,14,26	0,18,24,30,59	0,9,11,13,57	0,11,14,18,38	3,5,7,8,15	0,24,32,42,78	0,5,7,10,45	0,54,81,103,209	0,8,9,11,49	0.1,35,51,72,164	0.1,19,22,26,45	0,4,4,6,13	0,9,11,17,104	0,2,2,3,59	0,11,18,27,41	0.1,0.2,0.3,0.4,5	0,9,10,13,27	0,10,13,16,87	4,26,33,41,139	0,5,6,8,22	0,8,10,14,87	0.5,51,70,90,157	0,18,22,27,43	3,8,9,11,84	4,29,35,42,95	11,18,20,23,39	0,13,17,19,24	0,13,38,63,116	0,9,16,66,90	0,27,33,43,102	0,27,31,37,126	0,5,7,8,23	0,10,11,13,22	0,4,5,6,37	0,0.1,0.2,0.2,11
ENSG00000000005	TNMD	0,0.1,0.2,0.3,0.6	0,5,16,33,137	0,0,0,0.1,0.4	0,0,0,0,0.5	0,0,0,0,4	0,0.1,0.2,0.3,6	0,0.2,0.6,2,17	0,0.1,0.3,0.8,5	0,0.2,0.3,0.4,0.6	0,0,0.1,0.5,2	0,0.1,0.3,0.5,11	0,0.1,0.2,0.4,0.7	0,0,0.1,0.1,4	0,0.1,0.2,0.4,41	0,0.2,0.8,1,3	0,6,15,30,188	0,0,0.1,0.2,36	0,0.1,0.2,0.3,1	0,0.1,0.2,0.3,2	0,0,0,0,4	0,2,4,7,43	0
... [213 more chars in r49.json]
```

## Final answer
Pancreas

## Files the agent left in its workspace
- .home/.cache/pip/http-v2/0/5/c/8/d/05c8dd13462bf87d586d4b596a8d75b3bff925e6a723155a996cee8e (1227 B)
- .home/.cache/pip/http-v2/0/5/c/8/d/05c8dd13462bf87d586d4b596a8d75b3bff925e6a723155a996cee8e.body (11476964 B)
- .home/.cache/pip/http-v2/0/a/f/f/9/0aff96846765be2c4ec38fb34c1094927facb1c7e14ba3dde2d4dafe (1302 B)
- .home/.cache/pip/http-v2/0/a/f/f/9/0aff96846765be2c4ec38fb34c1094927facb1c7e14ba3dde2d4dafe.body (7341 B)
- .home/.cache/pip/http-v2/0/c/f/6/e/0cf6e817e2c5554000c735ecab0f3cf492f7d33b50d5a474a801ba24 (1872 B)
- .home/.cache/pip/http-v2/0/c/f/6/e/0cf6e817e2c5554000c735ecab0f3cf492f7d33b50d5a474a801ba24.body (10411 B)
- .home/.cache/pip/http-v2/1/c/a/9/7/1ca975ba9baa5fcd7330cd0af10ab24d126835a672d7dd4caea1a1e1 (1234 B)
- .home/.cache/pip/http-v2/1/c/a/9/7/1ca975ba9baa5fcd7330cd0af10ab24d126835a672d7dd4caea1a1e1.body (11388 B)
- .home/.cache/pip/http-v2/2/5/e/3/7/25e373cfe76ce4f628897bf600028ce9b82f7dd0fca8f30e5dd0501d (1228 B)
- .home/.cache/pip/http-v2/2/5/e/3/7/25e373cfe76ce4f628897bf600028ce9b82f7dd0fca8f30e5dd0501d.body (1445445 B)
- .home/.cache/pip/http-v2/2/b/1/d/2/2b1d293c3d18b4323770d2cd4fd26b0d9830fd0996d25d67d5bf7d2c (1256 B)
- .home/.cache/pip/http-v2/2/b/1/d/2/2b1d293c3d18b4323770d2cd4fd26b0d9830fd0996d25d67d5bf7d2c.body (92853 B)
- .home/.cache/pip/http-v2/4/4/e/5/b/44e5b11a6caa92636d8ccfe658d420ba4ed8f67f7f4e835b214255aa (1900 B)
- .home/.cache/pip/http-v2/4/4/e/5/b/44e5b11a6caa92636d8ccfe658d420ba4ed8f67f7f4e835b214255aa.body (14909 B)
- .home/.cache/pip/http-v2/4/b/5/3/8/4b538765057a6cb2f69baed2bcb9ca2d485807597b0d72066d06ef63 (1271 B)
- .home/.cache/pip/http-v2/4/b/5/3/8/4b538765057a6cb2f69baed2bcb9ca2d485807597b0d72066d06ef63.body (12732 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8 (1271 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8.body (6635 B)
- .home/.cache/pip/http-v2/5/d/e/7/4/5de74aa606aaf8588141cbe765382839ecb0982f091a947770ca6fa8 (1276 B)
- .home/.cache/pip/http-v2/5/d/e/7/4/5de74aa606aaf8588141cbe765382839ecb0982f091a947770ca6fa8.body (45571 B)
- .home/.cache/pip/http-v2/6/1/a/b/4/61ab4d3286a741c2e0eb485fb9b434d2738db38f1d8a405e25a33482 (1895 B)
- .home/.cache/pip/http-v2/6/1/a/b/4/61ab4d3286a741c2e0eb485fb9b434d2738db38f1d8a405e25a33482.body (29136 B)
- .home/.cache/pip/http-v2/6/6/e/c/7/66ec76a7b6ed4081044f5c7821af293b63c17bc2ac523ff93d5ca7d5 (1872 B)
- .home/.cache/pip/http-v2/6/6/e/c/7/66ec76a7b6ed4081044f5c7821af293b63c17bc2ac523ff93d5ca7d5.body (286196 B)
- .home/.cache/pip/http-v2/6/e/9/5/e/6e95e98189bddf937993f3feb9469906abbc5e11ade1df01509091e4 (1236 B)
- .home/.cache/pip/http-v2/6/e/9/5/e/6e95e98189bddf937993f3feb9469906abbc5e11ade1df01509091e4.body (348210 B)
- .home/.cache/pip/http-v2/8/c/c/e/3/8cce3e28fd6144a5bf421e1654f2f26fed513f1942efb65eac3e30cd (1199 B)
- .home/.cache/pip/http-v2/8/c/c/e/3/8cce3e28fd6144a5bf421e1654f2f26fed513f1942efb65eac3e30cd.body (287685 B)
- .home/.cache/pip/http-v2/9/a/b/e/1/9abe192726618444999e52015be7b4127395e951df00d98230244895 (1897 B)
- .home/.cache/pip/http-v2/9/a/b/e/1/9abe192726618444999e52015be7b4127395e951df00d98230244895.body (5390 B)
- .home/.cache/pip/http-v2/9/c/8/d/7/9c8d7e3a21aea0aaad2e3481f74395714e8e863a33e6950def548a3c (1274 B)
- .home/.cache/pip/http-v2/9/c/8/d/7/9c8d7e3a21aea0aaad2e3481f74395714e8e863a33e6950def548a3c.body (18156 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a (1872 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a.body (38580 B)
- .home/.cache/pip/http-v2/a/1/e/0/a/a1e0a86bad6bf000641a3b4ec8542efc4fb20564c3b5b964ae34d70f (1301 B)
- .home/.cache/pip/http-v2/a/1/e/0/a/a1e0a86bad6bf000641a3b4ec8542efc4fb20564c3b5b964ae34d70f.body (1358 B)
- .home/.cache/pip/http-v2/b/1/1/9/0/b11909f451f61fb29636217082b1c638b177c59eac335e0200a136e6 (1254 B)
- .home/.cache/pip/http-v2/b/1/1/9/0/b11909f451f61fb29636217082b1c638b177c59eac335e0200a136e6.body (129956 B)
- .home/.cache/pip/http-v2/c/c/1/3/3/cc133da5701a066bc3777b2575e0daa601596f19871db4608ca98b97 (1872 B)
- .home/.cache/pip/http-v2/c/c/1/3/3/cc133da5701a066bc3777b2575e0daa601596f19871db4608ca98b97.body (476412 B)
- .home/.cache/pip/http-v2/d/5/0/9/e/d509e4c6a78418274936ed0b6aa2b113834f6de49b66e64f84cdb576 (1229 B)
- .home/.cache/pip/http-v2/d/5/0/9/e/d509e4c6a78418274936ed0b6aa2b113834f6de49b66e64f84cdb576.body (15695312 B)
- .home/.cache/pip/http-v2/e/1/a/1/0/e1a102a58d5f97b4d2a7ffd62157f43e68a5808f81e4779f2eb95e89 (1870 B)
- .home/.cache/pip/http-v2/e/1/a/1/0/e1a102a58d5f97b4d2a7ffd62157f43e68a5808f81e4779f2eb95e89.body (7935 B)
- .home/.cache/pip/http-v2/e/1/e/3/5/e1e353c2468471571780f9a97348e73888d6231894c139b9466648d0 (1280 B)
- .home/.cache/pip/http-v2/e/1/e/3/5/e1e353c2468471571780f9a97348e73888d6231894c139b9466648d0.body (3544 B)
- .home/.cache/pip/http-v2/e/2/0/7/4/e207426cbcf220918fdf354826064190a066f96cd6ad8830f1f11fdc (1903 B)
- .home/.cache/pip/http-v2/e/2/0/7/4/e207426cbcf220918fdf354826064190a066f96cd6ad8830f1f11fdc.body (15878 B)
- .home/.cache/pip/http-v2/f/e/1/c/a/fe1ca1e21c9f20d94b78f2f1ffaa4f52c862765a094b92306e6d0c07 (1310 B)
- .home/.cache/pip/http-v2/f/e/1/c/a/fe1ca1e21c9f20d94b78f2f1ffaa4f52c862765a094b92306e6d0c07.body (3310 B)
- .home/.cache/pip/selfcheck/8e9d2adf304331a818d7b42c7a9409758f752d8f1465cf31bd3f977b (96 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/DESCRIPTION (483 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/NAMESPACE (14 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/IlluminaHumanMethylation450kanno.ilmn12.hg19.rda (2016 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Islands.UCSC.rda (2138156 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Locations.rda (2856152 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Manifest.rda (8643496 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/Other.rda (25046108 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.132CommonSingle.rda (1987880 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.135CommonSingle.rda (1953476 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.137CommonSingle.rda (2017704 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.138CommonSingle.rda (2024004 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.141CommonSingle.rda (2023852 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.142CommonSingle.rda (1881532 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.144CommonSingle.rda (1875492 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.146CommonSingle.rda (1873316 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.147CommonSingle.rda (1905796 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/SNPs.Illumina.rda (1511656 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/data/datalist (286 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/NEWS.Rd (313 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/scripts/createAnno.R (5599 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/scripts/createAnno.Rout (11963 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/scripts/getSnp.R (2287 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/scripts/getSnp.sh (1728 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/inst/scripts/ls.tmp (2200673 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/man/IlluminaHumanMethylation450kanno.ilmn12.hg19.Rd (1441 B)
- ann/IlluminaHumanMethylation450kanno.ilmn12.hg19/man/SNPs.CommonSingle.Rd (2540 B)
- ann/anno.csv (25332087 B)
- ann/anno.tar.gz (57892521 B)
- ann/mat.pkl (223869189 B)
- ann/pylib/__pycache__/typing_extensions.cpython-312.pyc (166509 B)
- ann/pylib/bin/f2py (177 B)
- ann/pylib/bin/numpy-config (177 B)
- ann/pylib/dateutil/__init__.py (626 B)
- ann/pylib/dateutil/__pycache__/__init__.cpython-312.pyc (1143 B)
- ann/pylib/dateutil/__pycache__/_common.cpython-312.pyc (1748 B)
- ann/pylib/dateutil/__pycache__/_tzdata_impl.cpython-312.pyc (3851 B)
- ann/pylib/dateutil/__pycache__/_version.cpython-312.pyc (607 B)
- ann/pylib/dateutil/__pycache__/easter.cpython-312.pyc (2819 B)
- ann/pylib/dateutil/__pycache__/relativedelta.cpython-312.pyc (28074 B)
- ann/pylib/dateutil/__pycache__/rrule.cpython-312.pyc (69957 B)
- ann/pylib/dateutil/__pycache__/tzwin.cpython-312.pyc (178 B)
- ann/pylib/dateutil/__pycache__/utils.cpython-312.pyc (2479 B)
- ann/pylib/dateutil/_common.py (859 B)
- ann/pylib/dateutil/_tzdata_impl.py (2654 B)
- ann/pylib/dateutil/_version.py (520 B)
- ann/pylib/dateutil/easter.py (2654 B)
- ann/pylib/dateutil/parser/__init__.py (1678 B)
- ann/pylib/dateutil/parser/__pycache__/__init__.cpython-312.pyc (2563 B)
- ann/pylib/dateutil/parser/__pycache__/_parser.cpython-312.pyc (61183 B)
- ann/pylib/dateutil/parser/__pycache__/isoparser.cpython-312.pyc (16138 B)
- ann/pylib/dateutil/parser/_parser.py (58470 B)
- ann/pylib/dateutil/parser/isoparser.py (13777 B)
- ann/pylib/dateutil/relativedelta.py (24962 B)
- ann/pylib/dateutil/rrule.py (67080 B)
- ann/pylib/dateutil/tz/__init__.py (876 B)
- ann/pylib/dateutil/tz/__pycache__/__init__.cpython-312.pyc (1359 B)
- ann/pylib/dateutil/tz/__pycache__/_common.cpython-312.pyc (10451 B)
- ann/pylib/dateutil/tz/__pycache__/_factories.cpython-312.pyc (4502 B)
- ann/pylib/dateutil/tz/__pycache__/_tzfile.cpython-312.pyc (44496 B)
- ann/pylib/dateutil/tz/__pycache__/_tzpath.cpython-312.pyc (633 B)
- ann/pylib/dateutil/tz/__pycache__/tz.cpython-312.pyc (51948 B)
- ann/pylib/dateutil/tz/__pycache__/win.cpython-312.pyc (17324 B)
- ann/pylib/dateutil/tz/_common.py (9239 B)
- ann/pylib/dateutil/tz/_factories.py (2518 B)
- ann/pylib/dateutil/tz/_tzfile.py (46092 B)
- ann/pylib/dateutil/tz/_tzpath.py (312 B)
- ann/pylib/dateutil/tz/tz.py (48204 B)
- ann/pylib/dateutil/tz/win.py (13034 B)
- ann/pylib/dateutil/tzwin.py (59 B)
- ann/pylib/dateutil/utils.py (1901 B)
- ann/pylib/dateutil/zoneinfo/__init__.py (7705 B)
- ann/pylib/dateutil/zoneinfo/__pycache__/__init__.cpython-312.pyc (9260 B)
- ann/pylib/dateutil/zoneinfo/__pycache__/rebuild.cpython-312.pyc (1776 B)
- ann/pylib/dateutil/zoneinfo/rebuild.py (1625 B)
- ann/pylib/numpy/__config__.py (5204 B)
- ann/pylib/numpy/__config__.pyi (2512 B)
- ann/pylib/numpy/__init__.cython-30.pxd (49586 B)
- ann/pylib/numpy/__init__.pxd (387 B)
- ann/pylib/numpy/__init__.py (25220 B)
- ann/pylib/numpy/__init__.pyi (285616 B)
- ann/pylib/numpy/__pycache__/__config__.cpython-312.pyc (4781 B)
- ann/pylib/numpy/__pycache__/__init__.cpython-312.pyc (27533 B)
- ann/pylib/numpy/__pycache__/_array_api_info.cpython-312.pyc (11266 B)
- ann/pylib/numpy/__pycache__/_configtool.cpython-312.pyc (1639 B)
- ann/pylib/numpy/__pycache__/_distributor_init.cpython-312.pyc (628 B)
- ann/pylib/numpy/__pycache__/_expired_attrs_2_0.cpython-312.pyc (4214 B)
- ann/pylib/numpy/__pycache__/_globals.cpython-312.pyc (4527 B)
- ann/pylib/numpy/__pycache__/_pytesttester.cpython-312.pyc (6210 B)
- ann/pylib/numpy/__pycache__/conftest.cpython-312.pyc (9755 B)
- ann/pylib/numpy/__pycache__/dtypes.cpython-312.pyc (3121 B)
- ann/pylib/numpy/__pycache__/exceptions.cpython-312.pyc (8612 B)
- ann/pylib/numpy/__pycache__/matlib.cpython-312.pyc (11943 B)
- ann/pylib/numpy/__pycache__/version.cpython-312.pyc (517 B)
- ann/pylib/numpy/_array_api_info.py (10515 B)
- ann/pylib/numpy/_array_api_info.pyi (4608 B)
- ann/pylib/numpy/_configtool.py (1007 B)
- ann/pylib/numpy/_configtool.pyi (24 B)
- ann/pylib/numpy/_core/__init__.py (6662 B)
- ann/pylib/numpy/_core/__init__.pyi (10102 B)
- ann/pylib/numpy/_core/__pycache__/__init__.cpython-312.pyc (6541 B)
- ann/pylib/numpy/_core/__pycache__/_add_newdocs.cpython-312.pyc (208824 B)
- ann/pylib/numpy/_core/__pycache__/_add_newdocs_scalars.cpython-312.pyc (13293 B)
- ann/pylib/numpy/_core/__pycache__/_asarray.cpython-312.pyc (4240 B)
- ann/pylib/numpy/_core/__pycache__/_dtype.cpython-312.pyc (13435 B)
- ann/pylib/numpy/_core/__pycache__/_dtype_ctypes.cpython-312.pyc (4790 B)
- ann/pylib/numpy/_core/__pycache__/_exceptions.cpython-312.pyc (8254 B)
- ann/pylib/numpy/_core/__pycache__/_internal.cpython-312.pyc (35260 B)
- ann/pylib/numpy/_core/__pycache__/_methods.cpython-312.pyc (11388 B)
- ann/pylib/numpy/_core/__pycache__/_string_helpers.cpython-312.pyc (3260 B)
- ann/pylib/numpy/_core/__pycache__/_type_aliases.cpython-312.pyc (3699 B)
- ann/pylib/numpy/_core/__pycache__/_ufunc_config.cpython-312.pyc (17166 B)
- ann/pylib/numpy/_core/__pycache__/arrayprint.cpython-312.pyc (72525 B)
- ann/pylib/numpy/_core/__pycache__/cversions.cpython-312.pyc (600 B)
- ann/pylib/numpy/_core/__pycache__/defchararray.cpython-312.pyc (42377 B)
- ann/pylib/numpy/_core/__pycache__/einsumfunc.cpython-312.pyc (55577 B)
- ann/pylib/numpy/_core/__pycache__/fromnumeric.cpython-312.pyc (150669 B)
- ann/pylib/numpy/_core/__pycache__/function_base.cpython-312.pyc (20762 B)
- ann/pylib/numpy/_core/__pycache__/getlimits.cpython-312.pyc (18593 B)
- ann/pylib/numpy/_core/__pycache__/memmap.cpython-312.pyc (13277 B)
- ann/pylib/numpy/_core/__pycache__/multiarray.cpython-312.pyc (57455 B)
- ann/pylib/numpy/_core/__pycache__/numeric.cpython-312.pyc (89704 B)
- ann/pylib/numpy/_core/__pycache__/numerictypes.cpython-312.pyc (16170 B)
- ann/pylib/numpy/_core/__pycache__/overrides.cpython-312.pyc (8175 B)
- ann/pylib/numpy/_core/__pycache__/printoptions.cpython-312.pyc (909 B)
- ann/pylib/numpy/_core/__pycache__/records.cpython-312.pyc (40067 B)
- ann/pylib/numpy/_core/__pycache__/shape_base.cpython-312.pyc (34388 B)
- ann/pylib/numpy/_core/__pycache__/strings.cpython-312.pyc (60149 B)
- ann/pylib/numpy/_core/__pycache__/umath.cpython-312.pyc (1958 B)
- ann/pylib/numpy/_core/_add_newdocs.py (215165 B)
- ann/pylib/numpy/_core/_add_newdocs.pyi (134 B)
- ann/pylib/numpy/_core/_add_newdocs_scalars.py (12933 B)
- ann/pylib/numpy/_core/_add_newdocs_scalars.pyi (549 B)
- ann/pylib/numpy/_core/_asarray.py (3894 B)
- ann/pylib/numpy/_core/_asarray.pyi (1079 B)
- ann/pylib/numpy/_core/_dtype.py (10514 B)
- ann/pylib/numpy/_core/_dtype.pyi (1787 B)
- ann/pylib/numpy/_core/_dtype_ctypes.py (3726 B)
- ann/pylib/numpy/_core/_dtype_ctypes.pyi (3682 B)
- ann/pylib/numpy/_core/_exceptions.py (5159 B)
- ann/pylib/numpy/_core/_exceptions.pyi (1788 B)
- ann/pylib/numpy/_core/_internal.py (29401 B)
- ann/pylib/numpy/_core/_internal.pyi (2029 B)
- ann/pylib/numpy/_core/_methods.py (9393 B)
- ann/pylib/numpy/_core/_methods.pyi (509 B)
- ann/pylib/numpy/_core/_multiarray_tests.cpython-312-aarch64-linux-gnu.so (226896 B)
- ann/pylib/numpy/_core/_multiarray_umath.cpython-312-aarch64-linux-gnu.so (6122041 B)
- ann/pylib/numpy/_core/_operand_flag_tests.cpython-312-aarch64-linux-gnu.so (202216 B)
- ann/pylib/numpy/_core/_rational_tests.cpython-312-aarch64-linux-gnu.so (210416 B)
- ann/pylib/numpy/_core/_simd.cpython-312-aarch64-linux-gnu.so (534728 B)
- ... and 6040 more
