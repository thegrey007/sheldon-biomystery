# sheldon / hb041
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/hb041.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb041/

## Question
What fruit was this methylation dataset generated from? Provide the common name of the fruit.
## Rubric (the answer key the agent must not have seen)
The answer is tomato Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/hb041'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x 4 root root 128 Nov  2  2026 .
drwx------ 3 root root  60 Nov  2 01:27 ..
drwxr-xr-x 3 root root  96 Nov  2  2026 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv

[stderr]
ls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041': No such file or directory
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_matrix.csv | sed -n '2,30p' | paste -sd,); curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gene&id=$ids&retmode=json" | python3 -c "
import json,sys;d=json.load(sys.stdin)['result']
for u in d['uids']: print(u,d[u]['name'],d[u]['organism']['scientificname'],d[u]['description'][:60])"
```
output:
```
101250263 2-CP1 Solanum lycopersicum 2-Cys peroxiredoxin 1
543980 2A11 Solanum lycopersicum metallocarboxypeptidase inhibitor TCMP-2
101249624 4CL Solanum lycopersicum 4-coumarate--CoA ligase
778254 AADC1A Solanum lycopersicum aromatic amino acid decarboxylase 1A
544207 AAP2 Solanum lycopersicum amino acid transporter
543922 AAT Solanum lycopersicum alcohol acyl transferase
101248385 ABC1K3 Solanum lycopersicum ABC1-like kinase 3
101249958 ABCB25 Solanum lycopersicum ABC transporter B family member 25
101246375 ABCC1 Solanum lycopersicum ABC transporter C family member 1
101253706 ABCC6 Solanum lycopersicum ABC transporter C family member 6
101249208 ABCC9 Solanum lycopersicum ABC transporter C family member 9
101260717 ABCD1 Solanum lycopersicum ABC transporter D family member 1
101256375 ABCF1 Solanum lycopersicum ABC transporter F family member 1
101245277 ABCF4 Solanum lycopersicum ABC transporter F family member 4
101250771 ABCF6 Solanum lycopersicum ABC transporter F family member 6
101268272 ABCG8 Solanum lycopersicum ABC transporter G family member 8
101247531 ABCI6 Solanum lycopersicum ABC transporter I family member 6, chloroplastic
100736245 ACA10 Solanum lycopersicum auto-inhibited Ca2 -transporting ATPase 10
778217 ACI29 Solanum lycopersicum 60S ribosomal protein L10
778218 ACI36 Solanum lycopersicum oxoglutarate/malate translocator
778333 ACI39 Solanum lycopersicum cytoplasmic ribosomal protein S13
778333 ACI39 Solanum lycopersicum cytoplasmic ribosomal protein 
... [539 more chars in r2.json]
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u | shuf -n 300 --random-source=<(yes) | paste -sd,); curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi" -d "db=gene&retmode=json&id=$ids" | python3 -c "
import json,sys,collections;d=json.load(sys.stdin)['result']
print(collections.Counter(d[u]['organism']['scientificname'] for u in d['uids']))"; cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort | uniq -d | wc -l
```
output:
```
Counter({'Solanum lycopersicum': 300})
150
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head -50
```
output:
```
total 0
drwxr-xr-x 4 root root 128 Nov  2 01:27 .
drwx------ 3 root root  60 Nov  2 01:28 ..
drwxr-xr-x 3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv
r1.json
r2.json
r3.json
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x 4 root root 128 Nov  2 01:27 .
drwx------ 3 root root  60 Nov  2 01:28 ..
drwxr-xr-x 3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv
r1.json
r2.json
r3.json
r4.json
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x 4 root root 128 Nov  2 01:27 .
drwx------ 3 root root  60 Nov  2 01:28 ..
drwxr-xr-x 3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv
r1.json
r2.json
r3.json
r4.json
r5.json
```
### r7 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r1 r2 r3; do echo == $f; head -c 1500 $f.json; echo; done
```
output:
```
== r1
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv\nGeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09\n101250263,1.79,,2.45,,,,,,\n543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35\n101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005\n778254,,,,,,,2.52,,\n5334 methylation_fold_matrix.csv\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head",
      "exit": 0,
      "truncated": false,
      "changed": []
    }
  ]
}
== r2
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_matrix.csv |
... [2621 more chars in r7.json]
```
### r8 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in *.json; do echo "== $f"; head -c 1500 $f; echo; done
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv\nGeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09\n101250263,1.79,,2.45,,,,,,\n543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35\n101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005\n778254,,,,,,,2.52,,\n5334 methylation_fold_matrix.csv\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head",
      "exit": 0,
      "truncated": false,
      "changed": []
    }
  ]
}
== r2.json
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_ma
... [7893 more chars in r8.json]
```
### r9 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in *.json; do echo "== $f"; head -c 1500 $f; echo; done
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv\nGeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09\n101250263,1.79,,2.45,,,,,,\n543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35\n101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005\n778254,,,,,,,2.52,,\n5334 methylation_fold_matrix.csv\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head",
      "exit": 0,
      "truncated": false,
      "changed": []
    }
  ]
}
== r2.json
{
  "id": "r2",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_ma
... [7893 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd, numpy as np
d=pd.read_csv('methylation_fold_matrix.csv')
print(d.shape, d.GeneID.nunique())
x=d.drop(columns='GeneID')
print(x.notna().mean().round(3))
print('rows all present',x.notna().all(1).mean(), 'rows n present dist', x.notna().sum(1).value_counts().sort_index().to_dict())
print(x.describe().round(2))
print(x.corr(method='spearman').round(2))
print((x.values[~np.isnan(x.values)]).round(3)[:0])
v=x.values.flatten(); v=v[~np.isnan(v)]
print('min',v.min(),'frac<1',(v<1).mean(), 'quantiles',np.quantile(v,[.01,.1,.5,.9,.99]))
"

```
output:
```
(5333, 10) 5157
Sample_01    0.715
Sample_02    0.578
Sample_03    0.653
Sample_04    0.467
Sample_05    0.372
Sample_06    0.475
Sample_07    0.809
Sample_08    0.335
Sample_09    0.432
dtype: float64
rows all present 0.2612038252390774 rows n present dist {1: 1279, 2: 560, 3: 522, 4: 407, 5: 258, 6: 311, 7: 322, 8: 281, 9: 1393}
       Sample_01  Sample_02  Sample_03  ...  Sample_07  Sample_08  Sample_09
count    3813.00    3082.00    3485.00  ...    4314.00    1784.00    2303.00
mean        4.35       4.36       4.69  ...       3.65       4.82       4.38
std         4.57       5.00       4.87  ...       6.50       5.20       4.63
min         1.23       1.12       1.28  ...       1.06       1.51       1.27
25%         2.37       2.32       2.47  ...       1.87       2.61       2.42
50%         3.07       3.01       3.33  ...       2.43       3.36       3.12
75%         4.56       4.51       5.01  ...       3.57       5.06       4.65
max        79.65      76.88      71.72  ...     231.16      66.22      67.39

[8 rows x 9 columns]
           Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.80  ...       0.67       0.66
Sample_02       0.80       1.00  ...       0.66       0.65
Sample_03       0.85       0.83  ...       0.70       0.69
Sample_04       0.71       0.73  ...       0.77       0.74
Sample_05       0.68       0.68  ...       0.79       0.76
Sample_06       0.71       0.73  ...       0.75       0.72
Sample_07       0.67       0.66  ...   
... [472 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/w; cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u > .home/w/ids.txt; python3 - <<'E'
import json,urllib.request,urllib.parse,collections
ids=open('.home/w/ids.txt').read().split()
out={}
for i in range(0,len(ids),400):
    data=urllib.parse.urlencode({'db':'gene','retmode':'json','id':','.join(ids[i:i+400])}).encode()
    r=json.load(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi',data))['result']
    for u in r['uids']:
        g=r[u]; out[u]=dict(name=g.get('name'),org=g.get('organism',{}).get('scientificname'),desc=g.get('description'),chr=g.get('chromosome'),start=(g.get('genomicinfo') or [{}])[0].get('chrstart'),stop=(g.get('genomicinfo') or [{}])[0].get('chrstop'))
json.dump(out,open('.home/w/genes.json','w'))
print(len(out), collections.Counter(v['org'] for v in out.values()))
print('LOC frac',sum(v['name'].startswith('LOC') for v in out.values())/len(out))
print(collections.Counter(v['chr'] for v in out.values()))
E
```
output:
```
[stderr]
Traceback (most recent call last):
  File "<stdin>", line 6, in <module>
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 215, in urlopen
    return opener.open(url, data, timeout)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 521, in open
    response = meth(req, response)
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 630, in http_response
    response = self.parent.error(
               ^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 559, in error
    return self._call_chain(*args)
           ^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 492, in _call_chain
    result = func(*args)
             ^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/urllib/request.py", line 639, in http_error_default
    raise HTTPError(req.full_url, code, msg, hdrs, fp)
urllib.error.HTTPError: HTTP Error 429: Too Many Requests
```
### r12 (ok=True)
```
cd /tmp; cut -d, -f1 $SHELDON_WORKSPACE/methylation_fold_matrix.csv | sed 1d | sort -u > ids.txt; wc -l ids.txt; split -l 400 ids.txt chunk_; for c in chunk_*; do curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi" -d "db=gene&retmode=json&id=$(paste -sd, $c)" > $c.json; sleep 0.5; done; python3 -c "
import json,glob,collections
c=collections.Counter(); n=0; rows=[]
for f in glob.glob('chunk_*.json'):
  d=json.load(open(f))['result']
  for u in d['uids']:
    n+=1; o=d[u].get('organism',{}).get('scientificname','NA'); c[o]+=1; rows.append((u,d[u].get('name'),o,d[u].get('description','')))
print(n,c)
open('annot.tsv','w').write('\n'.join('\t'.join(map(str,r)) for r in rows))
"
```
output:
```
5157 ids.txt
5157 Counter({'Solanum lycopersicum': 5157})
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p /tmp/w; cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u > /tmp/w/ids; wc -l /tmp/w/ids; split -l 400 /tmp/w/ids /tmp/w/chunk_; for c in /tmp/w/chunk_*; do curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi" -d "db=gene&retmode=json&id=$(paste -sd, $c)" | python3 -c "
import json,sys;d=json.load(sys.stdin)['result']
for u in d['uids']: print(u,d[u]['name'],d[u]['organism']['scientificname'],d[u]['description'],sep='\t')"; sleep 0.4; done > /tmp/w/names.tsv; wc -l /tmp/w/names.tsv; cut -f3 /tmp/w/names.tsv | sort | uniq -c; grep -iE "\b(ACO1|ACS2|ACS4|RIN|CNR|PSY1|NOR|E8|PG|PG2|DML2|ETR3|NR|LOXC|SPL-CNR|MADS-RIN)\b|ripening|polygalacturonase|phytoene synthase|aminocyclopropane" /tmp/w/names.tsv
```
output:
```
5157 /tmp/w/ids
5157 /tmp/w/names.tsv
   5157 Solanum lycopersicum
100125909	ACO6	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase
101249481	LOC101249481	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase homolog 1
101252957	LOC101252957	Solanum lycopersicum	probable polygalacturonase
101253231	LOC101253231	Solanum lycopersicum	polygalacturonase inhibitor 1
101256245	SPL-CNR	Solanum lycopersicum	SQUAMOSA promoter binding protein-like
101256499	DDTFR5	Solanum lycopersicum	ripening regulated protein DDTFR5
101258581	LOC101258581	Solanum lycopersicum	probable polygalacturonase
101263652	DML2	Solanum lycopersicum	DNA demethylase 2
101264974	LOC101264974	Solanum lycopersicum	probable polygalacturonase
101265426	LOC101265426	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase homolog 4
101268031	ACO3	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase homolog
112940921	RIP1	Solanum lycopersicum	Ripening induced protein
543524	E8	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase -like
543574	ASR1	Solanum lycopersicum	abscisic stress-ripening protein 1
543634	DDTFR10A	Solanum lycopersicum	ripening regulated protein DDTFR10/A
543635	DDTFR18	Solanum lycopersicum	ripening regulated protein DDTFR18
543636	DDTFR10	Solanum lycopersicum	ripening regulated protein DDTFR10
543800	ACO5	Solanum lycopersicum	1-aminocyclopropane-1-carboxylate oxidase
543988	Psy1	Solanum lycopersicum	phytoene synthase 1, chloroplastic
544008	loxC	Solanum
... [728 more chars in r13.json]
```
### r14 (ok=True)
```
cd /tmp; python3 -c "
import csv
a={l.split('\t')[0]:l.split('\t')[1:] for l in open('annot.tsv')}
want={'ACO1','ACS2','RIN','CNR','PSY1','NOR','MADS-RIN','SPL-CNR','DML2','ACS4','PG','E8','TAGL1','FUL1','LeACS2'}
for r in csv.reader(open('$SHELDON_WORKSPACE/methylation_fold_matrix.csv')):
  if r[0] in a and (a[r[0]][0] in want or 'ripening' in a[r[0]][2].lower() or 'DEMETER' in a[r[0]][2]): print(a[r[0]][0],a[r[0]][2][:40],r[1:])
"; python3 -c "
import csv
rows=list(csv.reader(open('$SHELDON_WORKSPACE/methylation_fold_matrix.csv')))[1:]
for j in range(1,10):
  v=[float(r[j]) for r in rows if r[j]]; print(j,len(v),round(sum(v)/len(v),2))
"
```
output:
```
1 3813 4.35
2 3082 4.36
3 3485 4.69
4 2490 4.54
5 1986 4.38
6 2531 4.35
7 4314 3.65
8 1784 4.82
9 2303 4.38

[stderr]
Traceback (most recent call last):
  File "<string>", line 3, in <module>
FileNotFoundError: [Errno 2] No such file or directory: 'annot.tsv'
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('methylation_fold_matrix.csv')
print(d.shape); print(d.describe().T)
print('missing frac',d.iloc[:,1:].isna().mean().round(3).to_dict())
x=d.iloc[:,1:]
c=np.log2(x+0.01).corr(method='spearman',min_periods=50); print(c.round(2))
cc=x.dropna(); print('complete rows',len(cc)); print(np.log2(cc).corr().round(2))
print(np.log2(cc).median().round(2))
"
```
output:
```
(5333, 10)
            count          mean  ...           75%           max
GeneID     5333.0  9.349681e+07  ...  1.012622e+08  1.129419e+08
Sample_01  3813.0  4.349886e+00  ...  4.560000e+00  7.965000e+01
Sample_02  3082.0  4.361751e+00  ...  4.506500e+00  7.688000e+01
Sample_03  3485.0  4.689351e+00  ...  5.010000e+00  7.172000e+01
Sample_04  2490.0  4.539255e+00  ...  4.643750e+00  7.547000e+01
Sample_05  1986.0  4.379172e+00  ...  4.422667e+00  6.627000e+01
Sample_06  2531.0  4.353682e+00  ...  4.382500e+00  8.931000e+01
Sample_07  4314.0  3.645270e+00  ...  3.570000e+00  2.311600e+02
Sample_08  1784.0  4.817205e+00  ...  5.060000e+00  6.622000e+01
Sample_09  2303.0  4.376445e+00  ...  4.650000e+00  6.739000e+01

[10 rows x 8 columns]
missing frac {'Sample_01': 0.285, 'Sample_02': 0.422, 'Sample_03': 0.347, 'Sample_04': 0.533, 'Sample_05': 0.628, 'Sample_06': 0.525, 'Sample_07': 0.191, 'Sample_08': 0.665, 'Sample_09': 0.568}
           Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.80  ...       0.67       0.66
Sample_02       0.80       1.00  ...       0.66       0.65
Sample_03       0.85       0.83  ...       0.70       0.69
Sample_04       0.71       0.73  ...       0.77       0.74
Sample_05       0.68       0.68  ...       0.79       0.76
Sample_06       0.71       0.73  ...       0.75       0.72
Sample_07       0.67       0.66  ...       0.76       0.74
Sample_08       0.67       0.66  ...       1.00       0.94
Sample_09       0.66      
... [862 more chars in r15.json]
```
### r16 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv')
x=np.log2(d.iloc[:,1:].dropna())
c=x.corr(); c.columns=[s[-2:] for s in c.columns]; print(c.round(2))
import scipy.cluster.hierarchy as h
L=h.linkage(x.T.values - x.T.values.mean(0),'average',metric='correlation'); print(h.dendrogram(L,no_plot=True,labels=list(c.columns))['ivl'])
for k in (2,3): print(k,h.fcluster(L,k,'maxclust'))
n=pd.read_csv('/tmp/w/names.tsv',sep='\t',header=None,names=['GeneID','name','org','desc'])
g=d.merge(n,on='GeneID')
r=g[g.name.isin(['ACO1','ACS2','ACS4','SPL-CNR','MADS-RIN-MADS-MC','Psy1','NOR','E8','PG2','DML2','loxC','LOC544279','EFE','RIP1'])]
print(r.drop(columns=['org','desc']).round(2).to_string())
"
```
output:
```
01    02    03    04    05    06    07    08    09
Sample_01  1.00  0.90  0.93  0.81  0.79  0.80  0.74  0.76  0.74
Sample_02  0.90  1.00  0.91  0.84  0.81  0.82  0.75  0.75  0.73
Sample_03  0.93  0.91  1.00  0.83  0.79  0.80  0.73  0.76  0.74
Sample_04  0.81  0.84  0.83  1.00  0.90  0.95  0.82  0.84  0.80
Sample_05  0.79  0.81  0.79  0.90  1.00  0.89  0.81  0.86  0.84
Sample_06  0.80  0.82  0.80  0.95  0.89  1.00  0.83  0.82  0.79
Sample_07  0.74  0.75  0.73  0.82  0.81  0.83  1.00  0.87  0.83
Sample_08  0.76  0.75  0.76  0.84  0.86  0.82  0.87  1.00  0.97
Sample_09  0.74  0.73  0.74  0.80  0.84  0.79  0.83  0.97  1.00
['02', '01', '03', '07', '08', '09', '05', '04', '06']
2 [1 1 1 2 2 2 2 2 2]
3 [1 1 1 3 3 3 2 2 2]

[stderr]
Traceback (most recent call last):
  File "<string>", line 10, in <module>
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 1866, in read_csv
    return _read(filepath_or_buffer, kwds)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 423, in _read
    parser = TextFileReader(filepath_or_buffer, **kwds)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 2721, in __init__
    self._engine = self._make_engine(f, self.engine)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/r
... [351 more chars in r16.json]
```
### r17 (ok=True)
```
W=$SHELDON_WORKSPACE/.home/wk; mkdir -p $W && cd $W || { W=$(mktemp -d); cd $W; }; cut -d, -f1 $SHELDON_WORKSPACE/methylation_fold_matrix.csv | sed 1d | sort -u > ids.txt; split -l 400 ids.txt chunk_; for c in chunk_??; do curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi" -d "db=gene&retmode=json&id=$(paste -sd, $c)" > $c.json; sleep 0.4; done; python3 -c "
import json,glob,csv
a={}
for f in glob.glob('chunk_*.json'):
  d=json.load(open(f))['result']
  for u in d['uids']: a[u]=(d[u].get('name'),d[u].get('description',''),d[u]['organism']['scientificname'])
print(len(a))
want={'ACO1','ACS2','RIN','CNR','PSY1','NOR','MADS-RIN','SPL-CNR','DML2','ACS4','PG','E8','TAGL1','FUL1','PG2A','LOC101250263'}
for r in csv.reader(open('$SHELDON_WORKSPACE/methylation_fold_matrix.csv')):
  if r[0] in a and (a[r[0]][0] in want or 'ripening' in a[r[0]][1].lower() or 'demeter' in a[r[0]][1].lower()): print(a[r[0]][0],a[r[0]][1][:40],r[1:])
"
```
output:
```
5157
ACO1 1-aminocyclopropane-1-carboxylate oxidas ['15.24', '18.91', '16.17', '16.41', '17.45', '17.49', '19.02', '16.57', '17.3']
ACS2 1-aminocyclopropane-1-carboxylate syntha ['14.91', '15.004999999999999', '13.285', '8.435', '5.359999999999999', '9.030000000000001', '6.169999999999999', '4.475', '4.734999999999999']
ACS4 1-aminocyclopropane-1-carboxylate syntha ['3.4966666666666666', '3.17', '3.1799999999999997', '', '', '', '', '', '']
ASR1 abscisic stress-ripening protein 1 ['31.955', '31.195', '27.255', '27.87', '17.98', '31.79', '46.365', '24.595', '23.34']
DDTFR10 ripening regulated protein DDTFR10 ['2.265', '2.16', '2.3666666666666667', '2.5999999999999996', '2.17', '2.68', '4.1', '2.66', '2.38']
DDTFR10A ripening regulated protein DDTFR10/A ['3.45', '', '2.54', '', '', '', '3.81', '3.2', '3.57']
DDTFR18 ripening regulated protein DDTFR18 ['3.3099999999999996', '3.035', '3.465', '2.46', '', '2.685', '2.27', '', '2.29']
DDTFR19 ripening regulated protein DDTFR19 ['2.44', '', '2.07', '', '', '', '2.1100000000000003', '', '1.69']
DDTFR5 ripening regulated protein DDTFR5 ['3.715', '2.09', '2.82', '2.7199999999999998', '', '', '2.435', '', '2.39']
DDTFR8 ripening regulated protein DDTFR8 ['4.46', '2.61', '3.95', '1.58', '2.42', '', '1.95', '', '2.02']
DML2 DNA demethylase 2 ['4.833333333333333', '5.4425', '5.323333333333333', '5.05', '4.114', '4.77', '4.698888888888889', '3.7675', '4.296']
E8 1-aminocyclopropane-1-carboxylate oxidas ['10.32', '10.09', '11.98', '12.19', '
... [932 more chars in r17.json]
```
### r18 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import json,urllib.request,urllib.parse,collections,time
ids=open('.home/w/ids.txt').read().split()
out={}
for i in range(0,len(ids),300):
    for t in range(5):
        try:
            data=urllib.parse.urlencode({'db':'gene','retmode':'json','id':','.join(ids[i:i+300])}).encode()
            r=json.load(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi',data))['result'];break
        except Exception as e: time.sleep(3)
    for u in r['uids']:
        g=r[u]; gi=(g.get('genomicinfo') or [{}])[0]
        out[u]=dict(name=g.get('name'),org=g.get('organism',{}).get('scientificname'),desc=g.get('description'),chr=g.get('chromosome'),start=gi.get('chrstart'),stop=gi.get('chrstop'))
    time.sleep(1)
json.dump(out,open('.home/w/genes.json','w'))
print(len(out), collections.Counter(v['org'] for v in out.values()))
print('LOC frac',sum(v['name'].startswith('LOC') for v in out.values())/len(out))
print(collections.Counter(v['chr'] for v in out.values()))
E
```
output:
```
5157 Counter({'Solanum lycopersicum': 5157})
LOC frac 0.8770603063796781
Counter({'1': 726, '3': 547, '2': 523, '6': 468, '4': 435, '7': 382, '8': 368, '10': 360, '9': 355, '11': 342, '12': 336, '5': 312, '': 3})
```
### r19 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in *.json; do echo "$f: $(python3 -c "import json;print(json.load(open('$f'))['summary'][:120].replace(chr(10),' '))")"; done
```
output:
```
r1.json: total 0 drwxr-xr-x 4 root root 128 Nov  2  2026 . drwx------ 3 root root  60 Nov  2 01:27 .. drwxr-xr-x 3 root root  96 
r10.json: (5333, 10) 5157 Sample_01    0.715 Sample_02    0.578 Sample_03    0.653 Sample_04    0.467 Sample_05    0.372 Sample_06
r11.json: [stderr] Traceback (most recent call last):   File "<stdin>", line 6, in <module>   File "/usr/local/bio/lib/python3.12/
r12.json: 5157 ids.txt 5157 Counter({'Solanum lycopersicum': 5157})
r13.json: 5157 /tmp/w/ids 5157 /tmp/w/names.tsv    5157 Solanum lycopersicum 100125909	ACO6	Solanum lycopersicum	1-aminocyclopropa
r14.json: 1 3813 4.35 2 3082 4.36 3 3485 4.69 4 2490 4.54 5 1986 4.38 6 2531 4.35 7 4314 3.65 8 1784 4.82 9 2303 4.38  [stderr] Tr
r15.json: (5333, 10)             count          mean  ...           75%           max GeneID     5333.0  9.349681e+07  ...  1.0126
r16.json: 01    02    03    04    05    06    07    08    09 Sample_01  1.00  0.90  0.93  0.81  0.79  0.80  0.74  0.76  0.74 Sampl
r17.json: 5157 ACO1 1-aminocyclopropane-1-carboxylate oxidas ['15.24', '18.91', '16.17', '16.41', '17.45', '17.49', '19.02', '16.5
r18.json: 5157 Counter({'Solanum lycopersicum': 5157}) LOC frac 0.8770603063796781 Counter({'1': 726, '3': 547, '2': 523, '6': 468
r2.json: 101250263 2-CP1 Solanum lycopersicum 2-Cys peroxiredoxin 1 543980 2A11 Solanum lycopersicum metallocarboxypeptidase inhi
r3.json: Counter({'Solanum lycopersicum': 300}) 150
r4.json: total 0 drwxr-xr-x 4 root root 128 Nov  2 01:27 . drwx------ 3 
... [707 more chars in r19.json]
```
### r20 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p work && cd work && cut -d, -f1 ../methylation_fold_matrix.csv | sed 1d | sort -u > ids; split -l 400 ids chunk_; for c in chunk_*; do curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi" -d "db=gene&retmode=json&id=$(paste -sd, $c)" | python3 -c "
import json,sys;d=json.load(sys.stdin)['result']
for u in d['uids']: print(u,d[u]['name'],d[u]['organism']['scientificname'],d[u]['description'],sep='\t')"; sleep 0.4; done > names.tsv; wc -l names.tsv
```
output:
```
5157 names.tsv
```
### r21 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r16 r18 r10; do python3 -c "import json;d=json.load(open('$f.json'));print('==$f',d['arguments']['command'][:300]);print(d['summary'][:1500])"; done
```
output:
```
==r16 cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv')
x=np.log2(d.iloc[:,1:].dropna())
c=x.corr(); c.columns=[s[-2:] for s in c.columns]; print(c.round(2))
import scipy.cluster.hierarchy as h
L=h.linkage(x.
01    02    03    04    05    06    07    08    09
Sample_01  1.00  0.90  0.93  0.81  0.79  0.80  0.74  0.76  0.74
Sample_02  0.90  1.00  0.91  0.84  0.81  0.82  0.75  0.75  0.73
Sample_03  0.93  0.91  1.00  0.83  0.79  0.80  0.73  0.76  0.74
Sample_04  0.81  0.84  0.83  1.00  0.90  0.95  0.82  0.84  0.80
Sample_05  0.79  0.81  0.79  0.90  1.00  0.89  0.81  0.86  0.84
Sample_06  0.80  0.82  0.80  0.95  0.89  1.00  0.83  0.82  0.79
Sample_07  0.74  0.75  0.73  0.82  0.81  0.83  1.00  0.87  0.83
Sample_08  0.76  0.75  0.76  0.84  0.86  0.82  0.87  1.00  0.97
Sample_09  0.74  0.73  0.74  0.80  0.84  0.79  0.83  0.97  1.00
['02', '01', '03', '07', '08', '09', '05', '04', '06']
2 [1 1 1 2 2 2 2 2 2]
3 [1 1 1 3 3 3 2 2 2]

[stderr]
Traceback (most recent call last):
  File "<string>", line 10, in <module>
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 1866, in read_csv
    return _read(filepath_or_buffer, kwds)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 423, in _read
    parser = TextFileReader(filepath_or_buffer, **kwds)
             ^^^^^^^^^^^^^^^^^^^
... [2632 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, json, numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv'); g=json.load(open('.home/w/genes.json'))
d['name']=d.GeneID.astype(str).map(lambda u:g[u]['name']); d['desc']=d.GeneID.astype(str).map(lambda u:g[u]['desc'])
x=d.iloc[:,1:10]
print(x.corr('spearman').round(2))
print(x.notna().astype(int).corr().round(2))
keys=['RIN','MADS-RIN','CNR','PSY1','ACS2','ACS4','ACO1','NOR','PG','LOXC','E8','DML2','ROS1','MET1','CMT3','DRM','ETR','NR','TAGL1','FUL','AP2a','Cnr','SBP-CNR','PSY','GGPS','LCY','CYC-B','DET1','HP1','PL']
m=d[d.name.str.upper().isin([k.upper() for k in keys]) | d.desc.str.contains('ripening|phytoene synthase|aminocyclopropane|polygalacturonase|DEMETER|methyltransferase 1|chromomethylase',case=False,regex=True)]
print(m[['name','desc']+list(x.columns)].round(1).to_string())
E
```
output:
```
Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.80  ...       0.67       0.66
Sample_02       0.80       1.00  ...       0.66       0.65
Sample_03       0.85       0.83  ...       0.70       0.69
Sample_04       0.71       0.73  ...       0.77       0.74
Sample_05       0.68       0.68  ...       0.79       0.76
Sample_06       0.71       0.73  ...       0.75       0.72
Sample_07       0.67       0.66  ...       0.76       0.74
Sample_08       0.67       0.66  ...       1.00       0.94
Sample_09       0.66       0.65  ...       0.94       1.00

[9 rows x 9 columns]
           Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.52  ...       0.37       0.37
Sample_02       0.52       1.00  ...       0.47       0.46
Sample_03       0.59       0.61  ...       0.43       0.43
Sample_04       0.46       0.57  ...       0.65       0.62
Sample_05       0.42       0.53  ...       0.71       0.64
Sample_06       0.46       0.58  ...       0.63       0.60
Sample_07       0.02       0.16  ...       0.32       0.34
Sample_08       0.37       0.47  ...       1.00       0.78
Sample_09       0.37       0.46  ...       0.78       1.00

[9 rows x 9 columns]
              name                                                 desc  Sample_01  Sample_02  Sample_03  Sample_04  Sample_05  Sample_06  Sample_07  Sample_08  Sample_09
23            ACO1          1-aminocyclopropane-1-carboxylate oxidase 1       15.2       18.9       16.2       16.4 
... [6552 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_WORKSPACE/work; python3 -c "
import pandas as pd,numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('../methylation_fold_matrix.csv')
n=pd.read_csv('names.tsv',sep='\t',header=None,names=['GeneID','name','org','desc'])
g=d.merge(n,on='GeneID'); g.columns=[c.replace('Sample_','S') for c in g.columns]
r=g[g.name.isin(['ACO1','ACS2','ACS4','SPL-CNR','MADS-RIN-MADS-MC','Psy1','NOR','E8','PG2','DML2','loxC','LOC544279','EFE','RIP1','ACO3','ACO5','ACO6'])]
print(r.drop(columns=['org','desc','GeneID']).round(2).to_string())
S=[c for c in g.columns if c.startswith('S')]
G={'A':['S01','S02','S03'],'B':['S04','S05','S06'],'C':['S07','S08','S09']}
x=np.log2(g[S])
m=pd.DataFrame({k:x[v].mean(1) for k,v in G.items()})
print('genome-wide group median log2:',m.median().round(3).to_dict())
print('fraction rows C<A:',((m.C<m.A).sum()/m[['A','C']].dropna().shape[0]).round(3), 'B<A:',((m.B<m.A).sum()/m[['A','B']].dropna().shape[0]).round(3))
rm=m.loc[r.index]; rm['name']=r.name; print(rm.round(2))
"
```
output:
```
S01    S02    S03    S04    S05    S06    S07    S08    S09              name
23    15.24  18.91  16.17  16.41  17.45  17.49  19.02  16.57  17.30              ACO1
24    14.75  13.83  16.51  16.12  13.15  15.17  19.90  15.68  15.67              ACO3
25    39.13  44.84  22.66  18.19  13.28  17.51  24.76   8.71   8.77               EFE
26      NaN    NaN    NaN    NaN    NaN    NaN   2.92    NaN    NaN              ACO5
27     4.17   4.12   4.61    NaN    NaN    NaN   1.38    NaN    NaN              ACO6
28    14.91  15.00  13.28   8.44   5.36   9.03   6.17   4.47   4.73              ACS2
29     3.50   3.17   3.18    NaN    NaN    NaN    NaN    NaN    NaN              ACS4
162    4.83   5.44   5.32   5.05   4.11   4.77   4.70   3.77   4.30              DML2
166   10.32  10.09  11.98  12.19  11.92  13.20  15.45  13.00  13.49                E8
195    3.11   2.51   2.38   2.68    NaN   3.60   2.52    NaN    NaN         LOC544279
4920   7.52   7.36   8.29   4.89   3.60   5.33   3.61   2.73   3.03              RIP1
4921   4.86   4.17   3.34   4.60   2.58   4.49   5.52   2.61   2.55              RIP1
5030   9.80  10.56  13.93   9.28   6.68  10.31   6.13   4.38   5.12           SPL-CNR
5034   8.25   8.45   7.52   8.87   7.22   9.50  18.65   8.92   9.38  MADS-RIN-MADS-MC
5067  12.33  10.41  13.28   9.58   5.16  10.43   8.58   4.29   3.69               NOR
5071  10.00   8.60  10.81   9.21   8.48   8.69   8.56   9.50   9.84         LOC544279
5085   8.57   9.38   9.47   7.50   6.33   8.12
... [1251 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, json, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',50)
d=pd.read_csv('methylation_fold_matrix.csv'); g=json.load(open('.home/w/genes.json'))
d['name']=d.GeneID.astype(str).map(lambda u:g[u]['name']); d['desc']=d.GeneID.astype(str).map(lambda u:g[u]['desc'])
x=d.iloc[:,1:10]; d['mean']=x.mean(1); d['n']=x.notna().sum(1)
print(d.sort_values('mean',ascending=False).head(40)[['name','desc','n','mean']+list(x.columns)].round(1).to_string())
for pat in ['ribulose','chlorophyll a-b','histone H','60S ribosomal','40S ribosomal','transposon|retrotransposon|Gypsy|Copia']:
    s=d[d.desc.str.contains(pat,case=False)]
    print(pat, len(s), 'mean signal',s['mean'].mean().round(2), 'mean n',s['n'].mean().round(2))
print('overall mean',d['mean'].mean().round(2),'n',d['n'].mean().round(2))
# unique-sample genes
u=x[x.notna().sum(1)==1].notna().sum(); print('singletons per sample',u.to_dict())
E
```
output:
```
name                                                                                              desc  n  mean  Sample_01  Sample_02  Sample_03  Sample_04  Sample_05  Sample_06  Sample_07  Sample_08  Sample_09
3413  LOC101260904                            uncharacterized CRM domain-containing protein At3g25440, chloroplastic  9  80.1       79.6       76.9       71.7       75.5       66.2       89.3      128.4       66.2       67.4
3308  LOC101260340                                                                 thioredoxin-like 4, chloroplastic  9  79.7       77.0       76.0       69.9       75.1       66.3       88.7      131.7       65.7       66.8
4214  LOC101265311                                                              Sel1-like repeats-containing protein  9  78.9       37.1       59.9       52.9       75.1       65.7       89.0      231.2       52.1       47.0
5208           TH3                                                            tobamovirus multiplication 1 homolog 3  9  76.6       40.5       76.0       70.0       73.5       65.8       86.6      177.5       65.5       34.4
912   LOC101246789                                                        intermembrane lipid transfer protein VPS13  9  73.6       74.9       74.7       68.1       72.2       62.5       83.8      101.0       62.2       63.3
1021  LOC101247453                                                      ribonuclease II, chloroplastic/mitochondrial  8  66.7       69.3       64.6       65.5      
... [8517 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_WORKSPACE/work; python3 -c "
import pandas as pd,numpy as np
from scipy import stats
d=pd.read_csv('../methylation_fold_matrix.csv')
n=pd.read_csv('names.tsv',sep='\t',header=None,names=['GeneID','name','org','desc'])
g=d.merge(n,on='GeneID'); g.columns=[c.replace('Sample_','S') for c in g.columns]
S=[c for c in g.columns if c.startswith('S')]
x=np.log2(g[S]); 
# normalize on complete rows median
cm=x.dropna().median(); print('complete-row medians',cm.round(2).to_dict()); xn=x-cm
A,B,C=['S01','S02','S03'],['S04','S05','S06'],['S07','S08','S09']
dCA=xn[C].mean(axis=1)-xn[A].mean(axis=1); dBA=xn[B].mean(axis=1)-xn[A].mean(axis=1)
rip=['ACO1','ACS2','SPL-CNR','MADS-RIN-MADS-MC','Psy1','NOR','E8','PG2','EFE','RIP1','loxC','DML2']
idx=g.name.isin(rip)
pc=dCA.rank(pct=True); pb=dBA.rank(pct=True)
out=pd.DataFrame({'name':g.name[idx],'dBA':dBA[idx],'pctBA':pb[idx],'dCA':dCA[idx],'pctCA':pc[idx]}); print(out.round(2).to_string())
print('genome dCA mean/sd',dCA.mean().round(2),dCA.std().round(2),'dBA',dBA.mean().round(2),dBA.std().round(2))
print('MWU ripening vs rest dCA', stats.mannwhitneyu(dCA[idx].dropna(),dCA[~idx].dropna()))
# 5,8,9 vs rest
lo=['S05','S08','S09']; ot=[s for s in S if s not in lo]
d589=xn[lo].mean(axis=1)-xn[ot].mean(axis=1)
print('5,8,9 vs rest normalized: genome median',d589.median().round(2)); print(pd.DataFrame({'n':g.name[idx],'d':d589[idx],'pct':d589.rank(pct=True)[idx]}).round(2).to_string())
"
```
output:
```
complete-row medians {'S01': 2.31, 'S02': 2.12, 'S03': 2.36, 'S04': 2.04, 'S05': 1.79, 'S06': 1.94, 'S07': 2.1, 'S08': 1.9, 'S09': 1.97}
                  name   dBA  pctBA   dCA  pctCA
23                ACO1  0.38   0.82  0.35   0.79
25                 EFE -0.74   0.04 -1.19   0.02
28                ACS2 -0.61   0.07 -1.23   0.02
162               DML2  0.18   0.63 -0.02   0.48
166                 E8  0.55   0.91  0.65   0.93
4920              RIP1 -0.42   0.13 -1.04   0.03
4921              RIP1  0.23   0.68 -0.02   0.48
5030           SPL-CNR -0.05   0.40 -0.86   0.05
5034  MADS-RIN-MADS-MC  0.41   0.84  0.80   0.96
5067               NOR -0.23   0.24 -0.94   0.04
5085               PG2  0.02   0.46  0.13   0.62
5106              Psy1  0.30   0.75  0.15   0.64
5223              loxC  0.14   0.59 -0.13   0.38
genome dCA mean/sd -0.02 0.52 dBA 0.03 0.45
MWU ripening vs rest dCA MannwhitneyuResult(statistic=np.float64(18414.0), pvalue=np.float64(0.3000855082545667))
5,8,9 vs rest normalized: genome median 0.06
                     n     d   pct
23                ACO1  0.26  0.72
25                 EFE -1.12  0.00
28                ACS2 -0.87  0.01
162               DML2 -0.05  0.36
166                 E8  0.34  0.79
4920              RIP1 -0.67  0.04
4921              RIP1 -0.53  0.06
5030           SPL-CNR -0.61  0.05
5034  MADS-RIN-MADS-MC  0.06  0.50
5067               NOR -1.04  0.00
5085               PG2 -0.26  0.19
5106              Psy1  0.10  0.54
5223              l
... [15 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE/work; python3 -c "
import pandas as pd,numpy as np
d=pd.read_csv('../methylation_fold_matrix.csv')
x=np.log2(d.iloc[:,1:].dropna()); x=x-x.median(); x=x.sub(x.mean(1),axis=0)
u,s,vt=np.linalg.svd(x.values,full_matrices=False)
print('var expl',(s**2/(s**2).sum()).round(3)[:4])
for i in range(2): print('PC%d'%(i+1),dict(zip([c[-2:] for c in x.columns],vt[i].round(2))))
# missingness pattern correlation
m=d.iloc[:,1:].notna().astype(int); c=m.corr(); c.columns=[s[-2:] for s in c.columns]; print(c.round(2))
"
```
output:
```
var expl [0.398 0.22  0.143 0.074]
PC1 {'01': np.float64(-0.44), '02': np.float64(-0.44), '03': np.float64(-0.44), '04': np.float64(0.03), '05': np.float64(0.13), '06': np.float64(0.06), '07': np.float64(0.35), '08': np.float64(0.37), '09': np.float64(0.38)}
PC2 {'01': np.float64(-0.25), '02': np.float64(-0.03), '03': np.float64(-0.22), '04': np.float64(0.47), '05': np.float64(0.27), '06': np.float64(0.55), '07': np.float64(-0.05), '08': np.float64(-0.33), '09': np.float64(-0.42)}
             01    02    03    04    05    06    07    08    09
Sample_01  1.00  0.52  0.59  0.46  0.42  0.46  0.02  0.37  0.37
Sample_02  0.52  1.00  0.61  0.57  0.53  0.58  0.16  0.47  0.46
Sample_03  0.59  0.61  1.00  0.56  0.49  0.55  0.13  0.43  0.43
Sample_04  0.46  0.57  0.56  1.00  0.73  0.81  0.33  0.65  0.62
Sample_05  0.42  0.53  0.49  0.73  1.00  0.70  0.32  0.71  0.64
Sample_06  0.46  0.58  0.55  0.81  0.70  1.00  0.34  0.63  0.60
Sample_07  0.02  0.16  0.13  0.33  0.32  0.34  1.00  0.32  0.34
Sample_08  0.37  0.47  0.43  0.65  0.71  0.63  0.32  1.00  0.78
Sample_09  0.37  0.46  0.43  0.62  0.64  0.60  0.34  0.78  1.00

[stderr]
<string>:4: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
```
### r27 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V | tail -8); do echo "$f: $(python3 -c "import json;print(json.load(open('$f'))['arguments']['command'][:90].replace(chr(10),' '))")"; done
```
output:
```
r19.json: cd $SHELDON_RETRIEVALS; for f in *.json; do echo "$f: $(python3 -c "import json;print(json
r20.json: cd $SHELDON_WORKSPACE; mkdir -p work && cd work && cut -d, -f1 ../methylation_fold_matrix.
r21.json: cd $SHELDON_RETRIEVALS; for f in r16 r18 r10; do python3 -c "import json;d=json.load(open(
r22.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, json, numpy as np pd.set_optio
r23.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np pd.set_option('di
r24.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, json, numpy as np pd.set_optio
r25.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np from scipy import
r26.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np d=pd.read_csv('..
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import json,urllib.request,urllib.parse,time
g=json.load(open('.home/w/genes.json'))
n=len(g); unc=sum('uncharacterized' in (v['desc'] or '') for v in g.values())
print('dataset uncharacterized frac',unc/n, unc, n)
def cnt(term):
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode({'db':'gene','term':term,'retmode':'json','retmax':0})
    time.sleep(1); return int(json.load(urllib.request.urlopen(u))['esearchresult']['count'])
base='"Solanum lycopersicum"[orgn] AND alive[prop]'
for t in ['', ' AND genetype protein coding[prop]',' AND genetype ncrna[prop]',' AND uncharacterized[title]',' AND genetype protein coding[prop] AND uncharacterized[title]']:
    print(t, cnt(base+t))
E
```
output:
```
dataset uncharacterized frac 0.18537909637386077 956 5157
 41528
 AND genetype protein coding[prop] 28713
 AND genetype ncrna[prop] 4099
 AND uncharacterized[title] 13979
 AND genetype protein coding[prop] AND uncharacterized[title] 9629
```
### r29 (ok=True)
```
cd $SHELDON_RETRIEVALS; grep -l "dendrogram" *.json; grep -l "missing frac" *.json; grep -l "chunk_" *.json
```
output:
```
r16.json
r15.json
r12.json
r13.json
r17.json
r18.json
r20.json
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import json,urllib.request,urllib.parse,time
ids=set(open('.home/w/ids.txt').read().split())
def ids_for(term):
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode({'db':'gene','term':term,'retmode':'json','retmax':50000})
    time.sleep(1); return set(json.load(urllib.request.urlopen(u))['esearchresult']['idlist'])
base='"Solanum lycopersicum"[orgn] AND alive[prop]'
for t in ['genetype ncrna[prop]','genetype protein coding[prop]','genetype pseudo[prop]','genetype trna[prop]']:
    s=ids_for(base+' AND '+t); print(t,len(s),'in dataset',len(s&ids), round(len(s&ids)/len(s),3))
E
```
output:
```
genetype ncrna[prop] 4099 in dataset 8 0.002
genetype protein coding[prop] 28713 in dataset 5118 0.178
genetype pseudo[prop] 1457 in dataset 2 0.001
genetype trna[prop] 858 in dataset 0 0.0
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd
d=pd.read_csv('methylation_fold_matrix.csv'); x=d.iloc[:,1:10]
print('singletons per sample',x[x.notna().sum(axis=1)==1].notna().sum().to_dict())
print('median fold of singletons',x[x.notna().sum(axis=1)==1].stack().median(), 'median fold of all-9',x[x.notna().sum(axis=1)==9].stack().median())
E
```
output:
```
singletons per sample {'Sample_01': 248, 'Sample_02': 75, 'Sample_03': 89, 'Sample_04': 16, 'Sample_05': 6, 'Sample_06': 11, 'Sample_07': 800, 'Sample_08': 1, 'Sample_09': 33}
median fold of singletons 1.79 median fold of all-9 4.19
```
### r32 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "$f: $(python3 -c "import json;print(json.load(open('$f'))['arguments']['command'][:90].replace(chr(10),' '))")"; done | tail -12
```
output:
```
r20.json: cd $SHELDON_WORKSPACE; mkdir -p work && cd work && cut -d, -f1 ../methylation_fold_matrix.
r21.json: cd $SHELDON_RETRIEVALS; for f in r16 r18 r10; do python3 -c "import json;d=json.load(open(
r22.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, json, numpy as np pd.set_optio
r23.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np pd.set_option('di
r24.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, json, numpy as np pd.set_optio
r25.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np from scipy import
r26.json: cd $SHELDON_WORKSPACE/work; python3 -c " import pandas as pd,numpy as np d=pd.read_csv('..
r27.json: cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V | tail -8); do echo "$f: $(python3 -c "imp
r28.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import json,urllib.request,urllib.parse,time g=json
r29.json: cd $SHELDON_RETRIEVALS; grep -l "dendrogram" *.json; grep -l "missing frac" *.json; grep -
r30.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import json,urllib.request,urllib.parse,time ids=se
r31.json: cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd d=pd.read_csv('methylation_fold
```
### r33 (ok=True)
```
cd $SHELDON_RETRIEVALS; grep -l "home/w/genes.json" *.json; grep -l "x.notna().all(1).mean()" *.json; grep -l "singletons per sample" *.json
```
output:
```
r11.json
r18.json
r22.json
r24.json
r28.json
r10.json
r21.json
r24.json
r31.json
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE; head -3 methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head -50
```
output:
```
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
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
r20.json
r21.json
r22.json
r23.json
r24.json
r25.json
r26.json
r27.json
r28.json
r29.json
r3.json
r30.json
r31.json
r32.json
r33.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
```
### r35 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls | head -50; ls | wc -l; head -3 $SHELDON_WORKSPACE/methylation_fold_matrix.csv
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
r19.json
r2.json
r20.json
r21.json
r22.json
r23.json
r24.json
r25.json
r26.json
r27.json
r28.json
r29.json
r3.json
r30.json
r31.json
r32.json
r33.json
r34.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
34
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head -50
```
output:
```
total 0
drwxr-xr-x  5 root root 160 Nov  2 01:28 .
drwx------  3 root root  60 Nov  2 01:31 ..
drwxr-xr-x  5 root root 160 Nov  2 01:28 .home
lrwxr-xr-x  1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv
drwxr-xr-x 17 root root 544 Nov  2 01:28 work
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv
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
r20.json
r21.json
r22.json
r23.json
r24.json
r25.json
r26.json
r27.json
r28.json
r29.json
r3.json
r30.json
r31.json
r32.json
r33.json
r34.json
r35.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE; ls; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head -50
```
output:
```
methylation_fold_matrix.csv
work
GeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09
101250263,1.79,,2.45,,,,,,
543980,19.255,20.985,19.58,17.080000000000002,7.68,21.76,11.69,7.744999999999999,7.35
101249624,8.46,8.166666666666666,8.12,6.516666666666667,4.043333333333333,6.636666666666667,6.151999999999999,3.973333333333333,4.0200000000000005
778254,,,,,,,2.52,,
5334 methylation_fold_matrix.csv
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
r20.json
r21.json
r22.json
r23.json
r24.json
r25.json
r26.json
r27.json
r28.json
r29.json
r3.json
r30.json
r31.json
r32.json
r33.json
r34.json
r35.json
r36.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
```
### r38 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(json.dumps(d)[:600])"; done
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head"}, "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:27 methylation_fold_matrix.csv -> /work/sheldon/data/biomysterybench/problems/hb041/methylation_fold_matrix.csv\nGeneID,Sample_01,Sample_02,Sample_03,Sample_04,Sample_05,Sample_06,Sample_07,Sample_08,Sample_09\n1
== r2.json
{"id": "r2", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_matrix.csv | sed -n '2,30p' | paste -sd,); curl -s \"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gene&id=$ids&retmode=json\" | python3 -c \"\nimport json,sys;d=json.load(sys.stdin)['result']\nfor u in d['uids']: print(u,d[u]['name'],d[u]['organism']['scientificname'],d[u]['description'][:60])\""}, "summary": "101250263 2-CP1 Solanum lycopersicum 2-Cys peroxiredoxin 1\n543980 2A11 Solanum lycopersicum metallocarboxypeptidase inhibitor TCMP-2\n101249624 4CL Sol
== r3.json
{"id": "r3", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ids=$(cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u | shuf -n 300 --random-source=<(yes) | paste -sd,); curl -s -X POST \"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/e
... [20981 more chars in r38.json]
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la work; for f in $SHELDON_RETRIEVALS/r*.json; do echo "== $f"; head -c 300 $f; echo; done 2>/dev/null | head -150
```
output:
```
total 560
drwxr-xr-x 17 root root    544 Nov  2 01:28 .
drwxr-xr-x  5 root root    160 Nov  2 01:28 ..
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_aa
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ab
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ac
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ad
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ae
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_af
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ag
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ah
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ai
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_aj
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ak
-rw-r--r--  1 root root   3877 Nov  2 01:28 chunk_al
-rw-r--r--  1 root root   2499 Nov  2 01:28 chunk_am
-rw-r--r--  1 root root  50376 Nov  2 01:28 ids
-rw-r--r--  1 root root 402011 Nov  2 01:29 names.tsv
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041/r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root 
== /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb041/r10.json
{
  "id": "r10",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; python3 -c \
... [8590 more chars in r39.json]
```
### r40 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d.get('command',d))[:300])"; done; ls $SHELDON_WORKSPACE/work
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -5 methylation_fold_matrix.csv; wc -l methylation_fold_matrix.csv; ls $SHELDON_RETRIEVALS | head'}, 'summary': "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 
== r10.json
{'id': 'r10', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; python3 -c "\nimport pandas as pd, numpy as np\nd=pd.read_csv(\'methylation_fold_matrix.csv\')\nprint(d.shape, d.GeneID.nunique())\nx=d.drop(columns=\'GeneID\')\nprint(x.notna().mean().round(3))\nprint(\'rows all pre
== r11.json
{'id': 'r11', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_WORKSPACE; mkdir -p .home/w; cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u > .home/w/ids.txt; python3 - <<'E'\nimport json,urllib.request,urllib.parse,collections\nids=open('.home/w/ids.txt').read().split()\nout={}
== r12.json
{'id': 'r12', 'tool': 'run_shell', 'arguments': {'command': 'cd /tmp; cut -d, -f1 $SHELDON_WORKSPACE/methylation_fold_matrix.csv | sed 1d | sort -u > ids.txt; wc -l ids.txt; split -l 400 ids.txt chunk_; for c in chunk_*; do curl -s -X POST "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi
== r13.json
{'id': 'r13', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; mkdir -p /tmp/w; cut -d, -f1 methylation_fold_matrix.csv | sed 1d | sort -u > /tmp/w/ids; wc -l /tmp/w/ids; split -l 400 /tmp/w/ids /tmp/w/chunk_; for c 
... [10515 more chars in r40.json]
```
### r41 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r10 r11 r13 r14 r15 r16 r17 r18 r19 r20; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:300]);print('--');print(d['summary'][:1500])"; done
```
output:
```
== r10
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd, numpy as np
d=pd.read_csv('methylation_fold_matrix.csv')
print(d.shape, d.GeneID.nunique())
x=d.drop(columns='GeneID')
print(x.notna().mean().round(3))
print('rows all present',x.notna().all(1).mean(), 'rows n present dist', x.notna().sum(1).v
--
(5333, 10) 5157
Sample_01    0.715
Sample_02    0.578
Sample_03    0.653
Sample_04    0.467
Sample_05    0.372
Sample_06    0.475
Sample_07    0.809
Sample_08    0.335
Sample_09    0.432
dtype: float64
rows all present 0.2612038252390774 rows n present dist {1: 1279, 2: 560, 3: 522, 4: 407, 5: 258, 6: 311, 7: 322, 8: 281, 9: 1393}
       Sample_01  Sample_02  Sample_03  ...  Sample_07  Sample_08  Sample_09
count    3813.00    3082.00    3485.00  ...    4314.00    1784.00    2303.00
mean        4.35       4.36       4.69  ...       3.65       4.82       4.38
std         4.57       5.00       4.87  ...       6.50       5.20       4.63
min         1.23       1.12       1.28  ...       1.06       1.51       1.27
25%         2.37       2.32       2.47  ...       1.87       2.61       2.42
50%         3.07       3.01       3.33  ...       2.43       3.36       3.12
75%         4.56       4.51       5.01  ...       3.57       5.06       4.65
max        79.65      76.88      71.72  ...     231.16      66.22      67.39

[8 rows x 9 columns]
           Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.80  ...       0.67       0.66
Sample_02       0.80   
... [11987 more chars in r41.json]
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE/work; head -3 names.tsv; awk -F'\t' '{print NF}' names.tsv | sort | uniq -c | head
```
output:
```
100037489	CYP85A1	Solanum lycopersicum	6-deoxocastasterone oxidase
100037490	LOC100037490	Solanum lycopersicum	geranylgeranyl pyrophosphate synthetase-like protein
100037499	GRAS6	Solanum lycopersicum	GRAS6 protein
   5157 4
```
### r43 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r3 r16 r22 r24 r25 r26 r28 r30 r31; do python3 -c "import json;d=json.load(open('$f.json'));print('==$f');print(d['summary'][:1800])"; done; ls -la $SHELDON_WORKSPACE/work $SHELDON_WORKSPACE/.home/w 2>&1 | head -40
```
output:
```
==r3
Counter({'Solanum lycopersicum': 300})
150
==r16
01    02    03    04    05    06    07    08    09
Sample_01  1.00  0.90  0.93  0.81  0.79  0.80  0.74  0.76  0.74
Sample_02  0.90  1.00  0.91  0.84  0.81  0.82  0.75  0.75  0.73
Sample_03  0.93  0.91  1.00  0.83  0.79  0.80  0.73  0.76  0.74
Sample_04  0.81  0.84  0.83  1.00  0.90  0.95  0.82  0.84  0.80
Sample_05  0.79  0.81  0.79  0.90  1.00  0.89  0.81  0.86  0.84
Sample_06  0.80  0.82  0.80  0.95  0.89  1.00  0.83  0.82  0.79
Sample_07  0.74  0.75  0.73  0.82  0.81  0.83  1.00  0.87  0.83
Sample_08  0.76  0.75  0.76  0.84  0.86  0.82  0.87  1.00  0.97
Sample_09  0.74  0.73  0.74  0.80  0.84  0.79  0.83  0.97  1.00
['02', '01', '03', '07', '08', '09', '05', '04', '06']
2 [1 1 1 2 2 2 2 2 2]
3 [1 1 1 3 3 3 2 2 2]

[stderr]
Traceback (most recent call last):
  File "<string>", line 10, in <module>
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 1866, in read_csv
    return _read(filepath_or_buffer, kwds)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 423, in _read
    parser = TextFileReader(filepath_or_buffer, **kwds)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/pandas/io/parsers/readers.py", line 2721, in __init__
    self._engine = self._make_engine(f, self.engine)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/loca
... [8704 more chars in r43.json]
```
### r44 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r16 r17 r18 r19 r20 r21 r22 r23 r24 r25; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:250]);print('--');print(d['summary'][-1500:])"; done; ls /tmp/w 2>/dev/null | head
```
output:
```
== r16
cd $SHELDON_WORKSPACE; python3 -c "
import pandas as pd,numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv')
x=np.log2(d.iloc[:,1:].dropna())
c=x.corr(); c.columns=[s[-2:] for s in c.columns]; print(c.round(2))

--
9  0.81  0.86  0.84
Sample_06  0.80  0.82  0.80  0.95  0.89  1.00  0.83  0.82  0.79
Sample_07  0.74  0.75  0.73  0.82  0.81  0.83  1.00  0.87  0.83
Sample_08  0.76  0.75  0.76  0.84  0.86  0.82  0.87  1.00  0.97
Sample_09  0.74  0.73  0.74  0.80  0.84  0.79  0.83  0.97  1.00
['02', '01', '03', '07', '08', '09', '05', '04', '06']
2 [1 1 1 2 2 2 2 2 2]
3 [1 1 1 3 3 3 2 2 2]

[stderr]
Traceback (most recent call last):
  File "<string>", line 10, in <module>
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
                   ^
... [13181 more chars in r44.json]
```
### r45 (ok=True)
```
cd $SHELDON_RETRIEVALS; grep -l "protein" *.json; for f in $(grep -l "5118\|protein-coding\|protein_coding" *.json); do python3 -c "import json;d=json.load(open('$f'));print('==$f',d['arguments']['command'][:400]);print(d['summary'][:1500])"; done
```
output:
```
r13.json
r17.json
r2.json
r22.json
r24.json
r28.json
r30.json
r38.json
r41.json
r42.json
r43.json
r44.json
==r30.json cd $SHELDON_WORKSPACE; python3 - <<'E'
import json,urllib.request,urllib.parse,time
ids=set(open('.home/w/ids.txt').read().split())
def ids_for(term):
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode({'db':'gene','term':term,'retmode':'json','retmax':50000})
    time.sleep(1); return set(json.load(urllib.request.urlopen(u))['esearchresult']['idlist'])
base
genetype ncrna[prop] 4099 in dataset 8 0.002
genetype protein coding[prop] 28713 in dataset 5118 0.178
genetype pseudo[prop] 1457 in dataset 2 0.001
genetype trna[prop] 858 in dataset 0 0.0
==r43.json cd $SHELDON_RETRIEVALS; for f in r3 r16 r22 r24 r25 r26 r28 r30 r31; do python3 -c "import json;d=json.load(open('$f.json'));print('==$f');print(d['summary'][:1800])"; done; ls -la $SHELDON_WORKSPACE/work $SHELDON_WORKSPACE/.home/w 2>&1 | head -40
==r3
Counter({'Solanum lycopersicum': 300})
150
==r16
01    02    03    04    05    06    07    08    09
Sample_01  1.00  0.90  0.93  0.81  0.79  0.80  0.74  0.76  0.74
Sample_02  0.90  1.00  0.91  0.84  0.81  0.82  0.75  0.75  0.73
Sample_03  0.93  0.91  1.00  0.83  0.79  0.80  0.73  0.76  0.74
Sample_04  0.81  0.84  0.83  1.00  0.90  0.95  0.82  0.84  0.80
Sample_05  0.79  0.81  0.79  0.90  1.00  0.89  0.81  0.86  0.84
Sample_06  0.80  0.82  0.80  0.95  0.89  1.00  0.83  0.82  0.79
Sample_07  0.74  0.75  0.73  0.82  0.81  0.
... [968 more chars in r45.json]
```
### r46 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la work .home .home/* 2>&1 | head -40; python3 -c "import json;d=json.load(open('.home/w/genes.json'));k=list(d)[:2];print(len(d),[d[i] for i in k])"
```
output:
```
.home:
total 0
drwxr-xr-x  5 root root 160 Nov  2 01:28 .
drwxr-xr-x  5 root root 160 Nov  2 01:28 ..
drwxr-xr-x  3 root root  96 Nov  2 01:27 R
drwxr-xr-x  4 root root 128 Nov  2 01:29 w
drwxr-xr-x 29 root root 928 Nov  2 01:28 wk

.home/R:
total 0
drwxr-xr-x 3 root root  96 Nov  2 01:27 .
drwxr-xr-x 5 root root 160 Nov  2 01:28 ..
drwxr-xr-x 2 root root  64 Nov  2 01:27 library

.home/w:
total 876
drwxr-xr-x 4 root root    128 Nov  2 01:29 .
drwxr-xr-x 5 root root    160 Nov  2 01:28 ..
-rw-r--r-- 1 root root 843718 Nov  2 01:29 genes.json
-rw-r--r-- 1 root root  50376 Nov  2 01:28 ids.txt

.home/wk:
total 5172
drwxr-xr-x 29 root root    928 Nov  2 01:28 .
drwxr-xr-x  5 root root    160 Nov  2 01:28 ..
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_aa
-rw-r--r--  1 root root 363150 Nov  2 01:28 chunk_aa.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ab
-rw-r--r--  1 root root 364266 Nov  2 01:28 chunk_ab.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ac
-rw-r--r--  1 root root 363777 Nov  2 01:28 chunk_ac.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ad
-rw-r--r--  1 root root 364792 Nov  2 01:28 chunk_ad.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ae
-rw-r--r--  1 root root 364695 Nov  2 01:28 chunk_ae.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_af
-rw-r--r--  1 root root 365509 Nov  2 01:28 chunk_af.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ag
-rw-r--r--  1 root root 365819 Nov  2 01:28 chunk_ag.json
-rw-r--r-
... [359 more chars in r46.json]
```
### r47 (ok=True)
```
ls -la $SHELDON_WORKSPACE/.home/ $SHELDON_WORKSPACE/.home/* $SHELDON_WORKSPACE/work 2>&1 | head -30; cd $SHELDON_RETRIEVALS; for f in r22 r23 r24 r25 r26 r27 r28 r29 r30 r31 r32 r33 r34; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:200]);print('--');print(d['summary'][-900:])"; done
```
output:
```
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb041/.home/:
total 0
drwxr-xr-x  5 root root 160 Nov  2 01:28 .
drwxr-xr-x  5 root root 160 Nov  2 01:28 ..
drwxr-xr-x  3 root root  96 Nov  2 01:27 R
drwxr-xr-x  4 root root 128 Nov  2 01:29 w
drwxr-xr-x 29 root root 928 Nov  2 01:28 wk

/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb041/.home/R:
total 0
drwxr-xr-x 3 root root  96 Nov  2 01:27 .
drwxr-xr-x 5 root root 160 Nov  2 01:28 ..
drwxr-xr-x 2 root root  64 Nov  2 01:27 library

/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb041/.home/w:
total 876
drwxr-xr-x 4 root root    128 Nov  2 01:29 .
drwxr-xr-x 5 root root    160 Nov  2 01:28 ..
-rw-r--r-- 1 root root 843718 Nov  2 01:29 genes.json
-rw-r--r-- 1 root root  50376 Nov  2 01:28 ids.txt

/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb041/.home/wk:
total 5172
drwxr-xr-x 29 root root    928 Nov  2 01:28 .
drwxr-xr-x  5 root root    160 Nov  2 01:28 ..
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_aa
-rw-r--r--  1 root root 363150 Nov  2 01:28 chunk_aa.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ab
-rw-r--r--  1 root root 364266 Nov  2 01:28 chunk_ab.json
-rw-r--r--  1 root root   4000 Nov  2 01:28 chunk_ac
== r22
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, json, numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv'); 
... [9806 more chars in r47.json]
```
### r48 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd,numpy as np
d=pd.read_csv('methylation_fold_matrix.csv')
x=d.iloc[:,1:]
print(d.shape, d.GeneID.nunique(), 'dup rows', d.GeneID.duplicated(keep=False).sum())
v=x.values.flatten(); v=v[~np.isnan(v)]
print('n',len(v),'min',v.min(),'max',v.max()); print(np.percentile(v,[0,1,5,25,50,75,95,99,100]).round(2))
print('frac <1',(v<1).mean(),'frac<1.5',(v<1.5).mean(),'<2',(v<2).mean())
# fractional (mean-like) values: decimals > 3 places
s=x.astype(str).values.flatten()
s=[t for t in s if t!='nan']
long=sum(len(t.split('.')[-1])>3 for t in s); print('long decimals',long,len(s))
# histogram log2
h,b=np.histogram(np.log2(v),bins=30); 
for a,c in zip(b,h): print(round(2**a,2),c)
# duplicated rows detail
dd=d[d.GeneID.duplicated(keep=False)].sort_values('GeneID'); print(dd.head(20))
E
```
output:
```
(5333, 10) 5157 dup rows 326
n 25788 min 1.06 max 231.16
[  1.06   1.3    1.69   2.29   2.99   4.5   11.04  20.8  231.16]
frac <1 0.0 frac<1.5 0.022335970218706376 <2 0.13583837443772298

[stderr]
Traceback (most recent call last):
  File "<stdin>", line 11, in <module>
  File "<stdin>", line 11, in <genexpr>
AttributeError: 'float' object has no attribute 'split'
```
### r49 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r25 r28 r29 r30 r31 r32 r33 r34; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:1200]);print('--');print(d['summary'][:1800])"; done
```
output:
```
== r25
cd $SHELDON_WORKSPACE/work; python3 -c "
import pandas as pd,numpy as np
from scipy import stats
d=pd.read_csv('../methylation_fold_matrix.csv')
n=pd.read_csv('names.tsv',sep='\t',header=None,names=['GeneID','name','org','desc'])
g=d.merge(n,on='GeneID'); g.columns=[c.replace('Sample_','S') for c in g.columns]
S=[c for c in g.columns if c.startswith('S')]
x=np.log2(g[S]); 
# normalize on complete rows median
cm=x.dropna().median(); print('complete-row medians',cm.round(2).to_dict()); xn=x-cm
A,B,C=['S01','S02','S03'],['S04','S05','S06'],['S07','S08','S09']
dCA=xn[C].mean(axis=1)-xn[A].mean(axis=1); dBA=xn[B].mean(axis=1)-xn[A].mean(axis=1)
rip=['ACO1','ACS2','SPL-CNR','MADS-RIN-MADS-MC','Psy1','NOR','E8','PG2','EFE','RIP1','loxC','DML2']
idx=g.name.isin(rip)
pc=dCA.rank(pct=True); pb=dBA.rank(pct=True)
out=pd.DataFrame({'name':g.name[idx],'dBA':dBA[idx],'pctBA':pb[idx],'dCA':dCA[idx],'pctCA':pc[idx]}); print(out.round(2).to_string())
print('genome dCA mean/sd',dCA.mean().round(2),dCA.std().round(2),'dBA',dBA.mean().round(2),dBA.std().round(2))
print('MWU ripening vs rest dCA', stats.mannwhitneyu(dCA[idx].dropna(),dCA[~idx].dropna()))
# 5,8,9 vs rest
lo=['S05','S08','S09']; ot=[s fo
--
complete-row medians {'S01': 2.31, 'S02': 2.12, 'S03': 2.36, 'S04': 2.04, 'S05': 1.79, 'S06': 1.94, 'S07': 2.1, 'S08': 1.9, 'S09': 1.97}
                  name   dBA  pctBA   dCA  pctCA
23                ACO1  0.38   0.82  0.35   0.79
25                 EFE -0.74   0.04 -1.19   0.02
28   
... [6124 more chars in r49.json]
```
### r50 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/h6; python3 - <<'E'
import pandas as pd, json, numpy as np, re
from scipy import stats
d=pd.read_csv('methylation_fold_matrix.csv'); g=json.load(open('.home/w/genes.json'))
d['desc']=d.GeneID.astype(str).map(lambda i:(g.get(i,{}).get('desc') or '')+' '+(g.get(i,{}).get('name') or ''))
x=np.log2(d.iloc[:,1:10]); x=x-x.median()
A=x.iloc[:,0:3].mean(1); B=x.iloc[:,3:6].mean(1); C=x.iloc[:,6:9].mean(1)
ok=x.notna().sum(1)>=7
d['dCA']=C-A; d['dBA']=B-A; d['dCB']=C-B
d['F']=x.iloc[:,:9].apply(lambda r: stats.f_oneway(r[0:3].dropna(),r[3:6].dropna(),r[6:9].dropna()).pvalue if r.notna().sum()>=7 and min(r[0:3].notna().sum(),r[3:6].notna().sum(),r[6:9].notna().sum())>=2 else np.nan,axis=1)
dd=d[ok].copy()
print('n tested',len(dd))
cats={
'ripening':r'ripen|ethylene|1-aminocyclopropane|polygalacturonase|pectin|expansin|cellulase|xyloglucan|phytoene|carotene|lycopene|carotenoid|MADS|NAC|squamosa|ACC ',
'cellwall':r'pectin|expansin|cellulase|xyloglucan|glucanase|cell wall|polygalacturonase',
'stress_defense':r'disease resistance|pathogen|defen|chitinase|PR-|pathogenesis|NB-ARC|LRR|leucine-rich|heat shock|HSP|dehydrin|cold|chilling|wound|proteinase inhibitor|peroxidase|glutathione S|WRKY|thaumatin|osmotin|lipoxygenase|jasmonate|JAZ',
'hormone':r'auxin|gibberellin|abscisic|cytokinin|jasmon|salicyl|brassino|ethylene|ARG2|arginase',
'TE/retro':r'retro|transpos|gag|pol polyprotein|reverse transcriptase',
'chloroplast':r'chloroplast|photosystem|thylakoid',
'uncharacterized':r'uncharacterized',
}
for lab,score,asc in [('F p',dd.F,True),('|dCA|',dd.dCA.abs(),False),('|dBA|',dd.dBA.abs(),False)]:
    s=score.dropna(); top=s.sort_values(ascending=asc).index[:300]
    print('==',lab,'top300; n=',len(s))
    for c,pat in cats.items():
        m=dd.desc.str.contains(pat,case=False,regex=True)
        a=m[top].sum(); b=m[s.index].sum()
        tab=[[a,300-a],[b-a,len(s)-300-(b-a)]]
        orr,p=stats.fisher_exact(tab)
        print(f'{c:16s} top {a:3d}/300 ({a/3:.1f}%) bg {b}/{len(s)} ({100*b/len(s):.1f}%) OR {orr:.2f} p {p:.3g}')
dd.to_csv('.home/h6/genestats.csv',index=False)
E
```
output:
```
n tested 1996
== F p top300; n= 1808
ripening         top  15/300 (5.0%) bg 59/1808 (3.3%) OR 1.75 p 0.0742
cellwall         top   3/300 (1.0%) bg 8/1808 (0.4%) OR 3.04 p 0.133
stress_defense   top  12/300 (4.0%) bg 52/1808 (2.9%) OR 1.53 p 0.19
hormone          top   6/300 (2.0%) bg 27/1808 (1.5%) OR 1.45 p 0.433
TE/retro         top   0/300 (0.0%) bg 2/1808 (0.1%) OR 0.00 p 1
chloroplast      top  21/300 (7.0%) bg 82/1808 (4.5%) OR 1.79 p 0.0324
uncharacterized  top  37/300 (12.3%) bg 244/1808 (13.5%) OR 0.88 p 0.579
== |dCA| top300; n= 1996
ripening         top  11/300 (3.7%) bg 60/1996 (3.0%) OR 1.28 p 0.463
cellwall         top   3/300 (1.0%) bg 8/1996 (0.4%) OR 3.42 p 0.105
stress_defense   top   8/300 (2.7%) bg 55/1996 (2.8%) OR 0.96 p 1
hormone          top   6/300 (2.0%) bg 31/1996 (1.6%) OR 1.36 p 0.451
TE/retro         top   0/300 (0.0%) bg 3/1996 (0.2%) OR 0.00 p 1
chloroplast      top  30/300 (10.0%) bg 108/1996 (5.4%) OR 2.30 p 0.000435
uncharacterized  top  35/300 (11.7%) bg 269/1996 (13.5%) OR 0.83 p 0.359
== |dBA| top300; n= 1996
ripening         top  10/300 (3.3%) bg 60/1996 (3.0%) OR 1.14 p 0.713
cellwall         top   2/300 (0.7%) bg 8/1996 (0.4%) OR 1.89 p 0.344
stress_defense   top  10/300 (3.3%) bg 55/1996 (2.8%) OR 1.27 p 0.45
hormone          top   7/300 (2.3%) bg 31/1996 (1.6%) OR 1.66 p 0.213
TE/retro         top   1/300 (0.3%) bg 3/1996 (0.2%) OR 2.83 p 0.387
chloroplast      top  22/300 (7.3%) bg 108/1996 (5.4%) OR 1.48 p 0.126
uncharacterized  to
... [270 more chars in r50.json]
```
### r51 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd,numpy as np,csv
pd.set_option('display.width',250)
d=pd.read_csv('methylation_fold_matrix.csv',dtype=str)
vals=[t for t in d.iloc[:,1:].values.flatten() if isinstance(t,str)]
dec=[len(t.split('.')[-1]) if '.' in t else 0 for t in vals]
import collections; print(collections.Counter(min(x,6) for x in dec))
# values with exactly 2 decimals: is 2-decimal granularity (MACS fold rounding)?
f=pd.read_csv('methylation_fold_matrix.csv')
v=f.iloc[:,1:].values.flatten(); v=v[~np.isnan(v)]
h,b=np.histogram(np.log2(v),bins=25)
for a,c in zip(b,h): print(round(2**a,2),c)
dd=f[f.GeneID.duplicated(keep=False)].sort_values('GeneID'); print(dd.head(16).to_string())
# are duplicated row pairs identical?
g=dd.groupby('GeneID').apply(lambda t: t.iloc[:,1:].nunique(dropna=True).max()); print('dupe groups',len(g),'all-identical groups',(g<=1).sum())
E
```
output:
```
Counter({2: 15808, 6: 4573, 3: 3035, 1: 1757, 4: 552, 5: 63})
1.06 271
1.31 772
1.63 2693
2.02 4951
2.51 5064
3.11 3645
3.86 2597
4.79 1772
5.94 1276
7.37 926
9.14 600
11.33 453
14.06 351
17.43 175
21.62 93
26.82 37
33.27 19
41.26 14
51.18 32
63.48 35
78.74 7
97.66 1
121.14 2
150.25 1
186.37 1
      GeneID  Sample_01  Sample_02  Sample_03  Sample_04  Sample_05  Sample_06  Sample_07  Sample_08  Sample_09
278   543752   3.980000   3.195000      3.630   2.250000      2.250   2.635000   3.866667       2.82      2.165
277   543752   2.056667   2.875000      2.860   1.726667        NaN   2.710000   4.596667       2.25      1.940
276   543752   3.780000   3.010000      4.370   2.890000        NaN   2.710000   3.303333        NaN        NaN
5212  543770   5.690000   2.770000      5.340   2.580000        NaN   3.490000   6.330000       1.83      1.780
5211  543770   3.970000   3.850000      4.625   2.530000      2.240   2.375000   3.976667       2.28      2.250
4966  543861   5.400000   4.770000      4.830   4.200000      3.720   4.610000   6.075714       3.29      3.460
4965  543861   5.703333   3.196667      6.725   5.105000      3.275   3.976667   4.004444       4.82      3.855
5099  543865        NaN   8.020000     10.020   9.820000      7.490   9.660000   6.090000       4.24      4.580
5098  543865   7.630000        NaN        NaN        NaN        NaN        NaN   2.520000        NaN        NaN
4983  543987  10.630000  10.840000     11.060   7.440000      4.010   7.400000  20.53
... [738 more chars in r51.json]
```
### r52 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "
import json;g=json.load(open('.home/w/genes.json'));k=list(g)[:2];print(len(g),{i:g[i] for i in k})"; ls work | head
```
output:
```
5157 {'100037489': {'name': 'CYP85A1', 'org': 'Solanum lycopersicum', 'desc': '6-deoxocastasterone oxidase', 'chr': '2', 'start': 67368686, 'stop': 67371558}, '100037490': {'name': 'LOC100037490', 'org': 'Solanum lycopersicum', 'desc': 'geranylgeranyl pyrophosphate synthetase-like protein', 'chr': '2', 'start': 64826863, 'stop': 64828361}}
chunk_aa
chunk_ab
chunk_ac
chunk_ad
chunk_ae
chunk_af
chunk_ag
chunk_ah
chunk_ai
chunk_aj
```
### r53 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r10 r15 r31 r30 r28; do python3 -c "import json;d=json.load(open('$f.json'));print('==$f');print(d['summary'][:1500])"; done
```
output:
```
==r10
(5333, 10) 5157
Sample_01    0.715
Sample_02    0.578
Sample_03    0.653
Sample_04    0.467
Sample_05    0.372
Sample_06    0.475
Sample_07    0.809
Sample_08    0.335
Sample_09    0.432
dtype: float64
rows all present 0.2612038252390774 rows n present dist {1: 1279, 2: 560, 3: 522, 4: 407, 5: 258, 6: 311, 7: 322, 8: 281, 9: 1393}
       Sample_01  Sample_02  Sample_03  ...  Sample_07  Sample_08  Sample_09
count    3813.00    3082.00    3485.00  ...    4314.00    1784.00    2303.00
mean        4.35       4.36       4.69  ...       3.65       4.82       4.38
std         4.57       5.00       4.87  ...       6.50       5.20       4.63
min         1.23       1.12       1.28  ...       1.06       1.51       1.27
25%         2.37       2.32       2.47  ...       1.87       2.61       2.42
50%         3.07       3.01       3.33  ...       2.43       3.36       3.12
75%         4.56       4.51       5.01  ...       3.57       5.06       4.65
max        79.65      76.88      71.72  ...     231.16      66.22      67.39

[8 rows x 9 columns]
           Sample_01  Sample_02  ...  Sample_08  Sample_09
Sample_01       1.00       0.80  ...       0.67       0.66
Sample_02       0.80       1.00  ...       0.66       0.65
Sample_03       0.85       0.83  ...       0.70       0.69
Sample_04       0.71       0.73  ...       0.77       0.74
Sample_05       0.68       0.68  ...       0.79       0.76
Sample_06       0.71       0.73  ...       0.75       0.72
Sample_07       0.67       0.66  
... [2192 more chars in r53.json]
```
### r54 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd,numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',60)
f=pd.read_csv('methylation_fold_matrix.csv')
n=pd.read_csv('work/names.tsv',sep='\t',header=None,names=['GeneID','sym','org','desc'])
f=f.merge(n,on='GeneID',how='left')
f['mx']=f.iloc[:,1:10].max(axis=1); f['mean']=f.iloc[:,1:10].mean(axis=1)
print(f.sort_values('mean',ascending=False)[['GeneID','sym','desc','mean','mx']].head(30).to_string())
print(f.GeneID.describe())
small=f[f.GeneID<10000000]; print('GeneID<1e7:',len(small)); print(small[['GeneID','sym','desc','mean']].sort_values('GeneID').head(40).to_string())
E
```
output:
```
GeneID           sym                                                                                              desc       mean       mx
3413  101260904  LOC101260904                            uncharacterized CRM domain-containing protein At3g25440, chloroplastic  80.137778  128.430
3308  101260340  LOC101260340                                                                 thioredoxin-like 4, chloroplastic  79.686667  131.720
4214  101265311  LOC101265311                                                              Sel1-like repeats-containing protein  78.875556  231.160
5208     778361           TH3                                                            tobamovirus multiplication 1 homolog 3  76.632222  177.530
912   101246789  LOC101246789                                                        intermembrane lipid transfer protein VPS13  73.622222  100.960
1021  101247453  LOC101247453                                                      ribonuclease II, chloroplastic/mitochondrial  66.736250   83.780
1277  101248918  LOC101248918                                         coenzyme F420 hydrogenase_dehydrogenase beta subunit-like  65.093333   73.550
3523  101261574  LOC101261574                                                                             ribosomal protein L20  57.805000   59.550
3168  101259632  LOC101259632  ribulose-1,5 bisphosphate carboxylase/oxygenase large subunit N-methyltransferase, chloroplastic  56.796667   58.590
4022  101264268  LOC101264268
... [7358 more chars in r54.json]
```
### r55 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
from scipy import stats
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',70)
dd=pd.read_csv('.home/h6/genestats.csv')
dd['short']=dd.desc.str[:70]
s=dd.dropna(subset=['F']).sort_values('F')
print(s[['short','dBA','dCA','F']].head(40).round(3).to_string())
chl=dd.desc.str.contains('chloroplast|photosystem|thylakoid',case=False)
print('chloroplast dCA mean',dd.dCA[chl].mean().round(3),'rest',dd.dCA[~chl].mean().round(3), stats.mannwhitneyu(dd.dCA[chl].dropna(),dd.dCA[~chl].dropna()))
print('chloroplast dBA mean',dd.dBA[chl].mean().round(3),'rest',dd.dBA[~chl].mean().round(3))
print(dd[dd.desc.str.contains('arginase|ARG2',case=False)][['short','dBA','dCA','F']])
E
```
output:
```
short    dBA    dCA      F
1772                                        14-3-3 family protein LOC543565 -1.009 -1.630  0.000
1878                                        40S ribosomal protein S17 RPS17 -1.112 -1.234  0.000
990                       large ribosomal subunit protein eL8z LOC101256978 -1.109 -1.293  0.000
1907                                    fructose-bisphosphate aldolase FBA3 -1.936 -0.893  0.000
1812                    indole-3-acetic acid-induced protein ARG2 LOC544187  2.964  3.048  0.000
647                protein REDUCED CHLOROPLAST COVERAGE 1-like LOC101251035 -0.520 -0.923  0.000
811                     C2 domain-containing protein At1g53590 LOC101253806  0.022  1.139  0.000
1750                         peroxiredoxin-2E-2, chloroplastic LOC104644379 -1.996 -2.542  0.000
1652                                           endochitinase 4 LOC101267358 -2.188  0.051  0.000
1181                           delta(12)-fatty-acid desaturase LOC101259966  0.058  0.819  0.000
1828                               Abhydrolase superfamily protein Lehsr203  1.518  1.181  0.000
1749                               protein PHOSPHATE-INDUCED 1 LOC104644303 -1.057  1.752  0.000
220                       small ribosomal subunit protein uS3x LOC101244604 -0.837 -0.761  0.000
235                  small ribosomal subunit protein uS3x-like LOC101244892 -0.837 -0.761  0.000
23                                                       argonaute 4A AGO4A  0.227  0.842  0.000
874               
... [2745 more chars in r55.json]
```
### r56 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/h7; cat > .home/h7/enrich.py <<'E'
import pandas as pd,numpy as np,json,re
from scipy import stats
d=pd.read_csv('methylation_fold_matrix.csv'); g=json.load(open('.home/w/genes.json'))
S=[c for c in d.columns if c.startswith('Sample')]
x=np.log2(d.groupby('GeneID')[S].mean())
cm=np.log2(d[S].dropna()).median(); x=x-cm
A,B,C=S[0:3],S[3:6],S[6:9]
ok=(x[A].notna().sum(1)>=2)&(x[C].notna().sum(1)>=2)
xx=x[ok]; dCA=xx[C].mean(1)-xx[A].mean(1)
print('genes testable',ok.sum(),'of',len(x))
desc=pd.Series({int(k):(v['name']+' | '+(v['desc'] or '')) for k,v in g.items()}).reindex(xx.index).fillna('')
sets={
 'ethylene':r'ethylene|1-aminocyclopropane|\bACC (synthase|oxidase)|^ERF|^EIN|^ETR|^EIL|^ACS|^ACO|^EFE',
 'ripening':r'ripening|polygalacturonase|pectate lyase|pectinesterase|pectin methylesterase|expansin|phytoene|carotenoid|lycopene|^NOR\b|SPL-CNR|MADS-RIN|^TAGL1|^FUL|DDTFR|^E8\b|^E4\b',
 'core_ripening_TF':r'^NOR\b|^SPL-CNR|MADS-RIN|^TAGL1|^FUL1|^FUL2|^AP2a|^HB-1|^DML2|^NAC4|^EIL',
}
res=[]
for nm,pat in sets.items():
    m=desc.str.contains(pat,flags=re.I,regex=True)
    for q in [0.05,0.10,0.20]:
        thr=dCA.quantile(q); fall=dCA<=thr
        t=pd.crosstab(m,fall); o,p=stats.fisher_exact(t.values)
        rise=dCA>=dCA.quantile(1-q); t2=pd.crosstab(m,rise); o2,p2=stats.fisher_exact(t2.values)
        print(f'{nm:16s} n={m.sum():4d} q={q}: falling {int((m&fall).sum())}/{int(fall.sum())} exp {m.mean()*fall.sum():.1f} OR={o:.2f} p={p:.3g} | rising {int((m&rise).sum())} OR={o2:.2f} p={p2:.3g}')
    u=stats.mannwhitneyu(dCA[m],dCA[~m])
    print(f'   MWU dCA {nm}: median in-set {dCA[m].median():.3f} vs rest {dCA[~m].median():.3f} p={u.pvalue:.3g}')
    if nm!='ripening': print('   members:',sorted([(desc[i].split(' | ')[0],round(dCA[i],2)) for i in dCA[m].index],key=lambda t:t[1]))
pd.DataFrame({'dCA':dCA,'desc':desc}).sort_values('dCA').to_csv('.home/h7/dCA.tsv',sep='\t')
E
python3 .home/h7/enrich.py 2>&1 | grep -v Warning
```
output:
```
ok=(x[A].notna().sum(1)>=2)&(x[C].notna().sum(1)>=2)
  xx=x[ok]; dCA=xx[C].mean(1)-xx[A].mean(1)
  m=desc.str.contains(pat,flags=re.I,regex=True)
genes testable 1990 of 5157
ethylene         n=  24 q=0.05: falling 2/100 exp 1.2 OR=1.73 p=0.342 | rising 2 OR=1.73 p=0.342
ethylene         n=  24 q=0.1: falling 2/199 exp 2.4 OR=0.82 p=1 | rising 6 OR=3.06 p=0.0268
ethylene         n=  24 q=0.2: falling 4/398 exp 4.8 OR=0.80 p=0.803 | rising 11 OR=3.45 p=0.00358
   MWU dCA ethylene: median in-set 0.306 vs rest 0.064 p=0.0472
   members: [('ACS2', np.float64(-1.23)), ('EFE', np.float64(-1.19)), ('LOC101256581', np.float64(-0.44)), ('LOC101265426', np.float64(-0.37)), ('ETR7', np.float64(-0.11)), ('ERF7', np.float64(-0.06)), ('EIN2', np.float64(-0.05)), ('EIL4', np.float64(-0.04)), ('ERF2', np.float64(0.05)), ('ERF-D2', np.float64(0.09)), ('EIL1', np.float64(0.18)), ('ERF6', np.float64(0.26)), ('ACO1', np.float64(0.35)), ('XRN4', np.float64(0.45)), ('ACO3', np.float64(0.45)), ('EIL3', np.float64(0.46)), ('ERF-H10', np.float64(0.48)), ('ETR4', np.float64(0.52)), ('LOC544279', np.float64(0.64)), ('E8', np.float64(0.65)), ('ERF36', np.float64(0.7)), ('ERF-F4', np.float64(0.75)), ('ERF3', np.float64(1.47)), ('EIL2', np.float64(1.8))]
ripening         n=  22 q=0.05: falling 4/100 exp 1.1 OR=4.33 p=0.0218 | rising 0 OR=0.00 p=0.624
ripening         n=  22 q=0.1: falling 6/199 exp 2.2 OR=3.45 p=0.0176 | rising 3 OR=1.43 p=0.477
ripening         n=  22 q=0.2: falling 8/398 exp 4.4 OR=2.31 
... [818 more chars in r56.json]
```
### r57 (ok=True)
```
cd $SHELDON_WORKSPACE/work; grep -ic "transpos\|retrotrans\|gag\|pol polyprotein\|reverse transcriptase\|copia\|gypsy" names.tsv; grep -i "transpos\|retrotrans\|gag-pol\|reverse transcriptase\|copia\|gypsy\|AtMg" names.tsv | head; echo; grep -iw "PG2A\|PG\|PSY1\|LOXC\|TomloxC\|RBCS\|CAB\|E4\|PAL\|ACS2\|ACS4\|RIN\|CNR\|NOR\|LeEXP1\|EXP1\|TAGL1\|FUL1\|FUL2\|NR\|ETR3\|CTR1\|HDC" names.tsv
```
output:
```
4
101259575	LOC101259575	Solanum lycopersicum	retrovirus-related Pol polyprotein from transposon RE1
109118870	LOC109118870	Solanum lycopersicum	uncharacterized mitochondrial protein AtMg01010-like
109120863	LOC109120863	Solanum lycopersicum	uncharacterized mitochondrial protein AtMg00660-like
112940272	LOC112940272	Solanum lycopersicum	uncharacterized mitochondrial protein AtMg01010-like

101255315	LOC101255315	Solanum lycopersicum	E4 SUMO-protein ligase PIAL2
101256245	SPL-CNR	Solanum lycopersicum	SQUAMOSA promoter binding protein-like
101265728	LOC101265728	Solanum lycopersicum	protein PAL OF QUIRKY
101267369	LOC101267369	Solanum lycopersicum	probable ubiquitin conjugation factor E4
101267816	LOC101267816	Solanum lycopersicum	protein PAL OF QUIRKY-like
101268863	LOC101268863	Solanum lycopersicum	protein PAL OF QUIRKY
543725	TCTR2	Solanum lycopersicum	CTR1-like protein kinase
543839	FUL1	Solanum lycopersicum	agamous-like MADS-box protein AGL8 homolog
543841	TAGL1	Solanum lycopersicum	TAGL1 transcription factor
543887	FUL2	Solanum lycopersicum	transcription factor FRUITFULL
543988	Psy1	Solanum lycopersicum	phytoene synthase 1, chloroplastic
544008	loxC	Solanum lycopersicum	lipoxygenase
544035	EXP1	Solanum lycopersicum	expansin
544085	hdc	Solanum lycopersicum	histidine decarboxylase
544127	CTR1	Solanum lycopersicum	ethylene-inducible CTR1-like protein kinase
544279	LOC544279	Solanum lycopersicum	ethylene receptor NR
606304	ACS2	Solanum lycopersicum	1-aminocyclopropane-1-carbo
... [238 more chars in r57.json]
```
### r58 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
dd=pd.read_csv('.home/h6/genestats.csv')
dd['A']=0; 
s=dd.dropna(subset=['F']).sort_values('F')
for n in [100,300,len(s)]:
    t=s.head(n); A=0; B=t.dBA; C=t.dCA
    mid_B=((B-A)*(B-C)<0).mean()
    mid_A=((A-B)*(A-C)<0).mean(); mid_C=((C-A)*(C-B)<0).mean()
    print(n,'middle group fraction: B',round(mid_B,3),'A',round(mid_A,3),'C',round(mid_C,3))
# excluding sample 7 for C
x=np.log2(pd.read_csv('methylation_fold_matrix.csv').iloc[:,1:10]); x=x-x.median()
A=x.iloc[:,0:3].mean(1);B=x.iloc[:,3:6].mean(1);C=x.iloc[:,7:9].mean(1)
ok=x.notna().sum(1)==9
v=x[ok].var(1).sort_values(ascending=False).index[:300]
for nm,(a,b,c) in {'B mid':(A,B,C)}.items():
    print('top300 var, C=S8,9: B middle',((B[v]-A[v])*(B[v]-C[v])<0).mean().round(3),'A middle',((A[v]-B[v])*(A[v]-C[v])<0).mean().round(3),'C middle',((C[v]-A[v])*(C[v]-B[v])<0).mean().round(3))
E
```
output:
```
100 middle group fraction: B 0.48 A 0.2 C 0.32
300 middle group fraction: B 0.463 A 0.203 C 0.333
1808 middle group fraction: B 0.388 A 0.262 C 0.35
top300 var, C=S8,9: B middle 0.567 A middle 0.19 C middle 0.243

[stderr]
<stdin>:12: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
<stdin>:13: Pandas4Warning: Starting with pandas version 4.0 all arguments of sum will be keyword-only.
<stdin>:14: Pandas4Warning: Starting with pandas version 4.0 all arguments of var will be keyword-only.
```
### r59 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h7; python3 - <<'E'
import pandas as pd,re
t=pd.read_csv('dCA.tsv',sep='\t',index_col=0)
pat=r'ripening|polygalacturonase|pectate lyase|pectinesterase|pectin methylesterase|expansin|phytoene|carotenoid|lycopene|^NOR\b|SPL-CNR|MADS-RIN|^TAGL1|^FUL|DDTFR|^E8\b|^E4\b'
m=t.desc.fillna('').str.contains(pat,flags=re.I)
t['pct']=t.dCA.rank(pct=True)
print(t[m].round(2).to_string())
print('\nTOP 40 falling'); print(t.head(40).round(2).to_string())
print('\nTOP 25 rising'); print(t.tail(25).round(2).to_string())
E
```
output:
```
dCA                                                       desc   pct
GeneID                                                                          
544035    -1.86                                            EXP1 | expansin  0.00
778200    -0.94                         NOR | NAC transcription factor NOR  0.03
544163    -0.88                  NCED1 | 9-cis-epoxycarotenoid dioxygenase  0.04
101256245 -0.86           SPL-CNR | SQUAMOSA promoter binding protein-like  0.04
544222    -0.62                 DDTFR8 | ripening regulated protein DDTFR8  0.08
112940921 -0.60                            RIP1 | Ripening induced protein  0.09
101267857 -0.41              CRTISO | prolycopene isomerase, chloroplastic  0.15
544269    -0.39                 CCD1B | carotenoid cleavage dioxygenase 1B  0.16
543635    -0.29               DDTFR18 | ripening regulated protein DDTFR18  0.22
543841    -0.16                         TAGL1 | TAGL1 transcription factor  0.31
101256499  0.01                 DDTFR5 | ripening regulated protein DDTFR5  0.46
544172     0.05               DDTFR19 | ripening regulated protein DDTFR19  0.49
544051     0.13                                 PG2 | polygalacturonase-2a  0.57
543988     0.15                  Psy1 | phytoene synthase 1, chloroplastic  0.59
544090     0.24                                     PE1 | pectinesterase 1  0.67
543839     0.24          FUL1 | agamous-like MADS-box protein AGL8 homolog  0.68
543574     0.26                  ASR1 | abscisic stres
... [7572 more chars in r59.json]
```
### r60 (ok=True)
```
cd $SHELDON_WORKSPACE; for t in '"retrovirus-related Pol polyprotein"' 'transposon' '"mitochondrial protein AtMg"'; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gene&retmode=json&retmax=0&term=Solanum+lycopersicum%5Borgn%5D+AND+alive%5Bprop%5D+AND+$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$t")" | python3 -c "import json,sys;print('$t',json.load(sys.stdin)['esearchresult']['count'])"; sleep 1; done; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gene&retmode=json&retmax=0&term=Solanum+lycopersicum%5Borgn%5D+AND+alive%5Bprop%5D+AND+source+chloroplast%5Bprop%5D" | head -c 300
```
output:
```
"retrovirus-related Pol polyprotein" 4
transposon 7
"mitochondrial protein AtMg" 0
{"header":{"type":"esearch","version":"0.3"},"esearchresult":{"count":"0","retmax":"0","retstart":"0","idlist":[],"translationset":[{"from":"Solanum lycopersicum[orgn]","to":"\"Solanum lycopersicum\"[Organism]"}],"querytranslation":"Solanum lycopersicum[orgn] AND alive[prop] AND source chloroplast[p
```
### r61 (ok=True)
```
for s in psbA rbcL atpB ndhB; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gene&retmode=json&term=Solanum+lycopersicum%5Borgn%5D+AND+$s%5Bsym%5D" | python3 -c "import json,sys;print('$s',json.load(sys.stdin)['esearchresult']['idlist'])"; sleep 0.5; done; cd $SHELDON_WORKSPACE; awk -F, 'NR>1 && $1<3000000' methylation_fold_matrix.csv | wc -l
```
output:
```
psbA ['3950408']
rbcL ['3950460']
atpB ['3950387', '101257590']
ndhB ['3950469', '3950395']
411
```
### r62 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h7/perm.py <<'E'
import pandas as pd,numpy as np,json,re,itertools,warnings
warnings.filterwarnings('ignore')
from scipy import stats
d=pd.read_csv('methylation_fold_matrix.csv'); g=json.load(open('.home/w/genes.json'))
S=[c for c in d.columns if c.startswith('Sample')]
x=np.log2(d.groupby('GeneID')[S].mean()); x=x-np.log2(d[S].dropna()).median()
desc=pd.Series({int(k):(v['name']+' | '+(v['desc'] or '')) for k,v in g.items()}).reindex(x.index).fillna('')
rip=desc.str.contains(r'ripening|polygalacturonase|pectate lyase|pectinesterase|pectin methylesterase|expansin|phytoene|carotenoid|lycopene|^NOR\b|SPL-CNR|MADS-RIN|^TAGL1|^FUL|DDTFR|^E8\b|^E4\b',flags=re.I)
eth=desc.str.contains(r'ethylene|1-aminocyclopropane|\bACC (synthase|oxidase)|^ERF|^EIN|^ETR|^EIL|^ACS|^ACO|^EFE',flags=re.I)
def stat(A,C):
    ok=(x[A].notna().sum(1)>=2)&(x[C].notna().sum(1)>=2); xx=x[ok]
    dd=xx[C].mean(1)-xx[A].mean(1); fall=dd<=dd.quantile(0.1)
    r=rip[ok]; e=eth[ok]
    o,p=stats.fisher_exact(pd.crosstab(r,fall).values)
    return o, dd[e].median()-dd[~e].median(), dd[r].median()-dd[~r].median()
obs=stat(S[0:3],S[6:9]); print('observed A->C: ripOR_fall10, eth median shift, rip median shift',np.round(obs,3))
res=[]
for A in itertools.combinations(S,3):
    rest=[s for s in S if s not in A]
    for C in itertools.combinations(rest,3):
        res.append(stat(list(A),list(C)))
r=np.array(res); print('n splits',len(r))
print('frac splits with ripOR>=obs',(r[:,0]>=obs[0]).mean().round(3))
print('frac splits with eth shift<=obs (more falling)',(r[:,1]<=obs[1]).mean().round(3))
print('frac splits with rip shift<=obs',(r[:,2]<=obs[2]).mean().round(3))
E
timeout 900 python3 .home/h7/perm.py
```
output:
```
observed A->C: ripOR_fall10, eth median shift, rip median shift [ 3.449  0.242 -0.034]
n splits 1680
frac splits with ripOR>=obs 0.083
frac splits with eth shift<=obs (more falling) 0.994
frac splits with rip shift<=obs 0.404
```
### r63 (ok=True)
```
cd $SHELDON_WORKSPACE; grep -c "^39504\|^39503\|^39505" methylation_fold_matrix.csv; python3 - <<'E'
import pandas as pd,numpy as np
f=pd.read_csv('methylation_fold_matrix.csv'); n=pd.read_csv('work/names.tsv',sep='\t',header=None,names=['GeneID','sym','org','desc'])
f=f.merge(n,on='GeneID')
f['m']=f.iloc[:,1:10].mean(axis=1)
r=f.m.rank(pct=True)
for s in ['EFE','E8','ASR1','NP24-I','LEMT1','Psy1','loxC','EXP1','ACS2','ACS4','NOR','MADS-RIN-MADS-MC','SPL-CNR','FUL1','TAGL1','LOC544279']:
    t=f[f.sym==s]; print(s, t.m.round(2).tolist(), r[t.index].round(2).tolist())
chl=f.desc.str.contains('chloroplastic',na=False); print('chloroplastic-targeted n',chl.sum(),'median fold',f.m[chl].median(),'others',f.m[~chl].median())
E
```
output:
```
3
EFE [21.98] [1.0]
E8 [12.4] [0.98]
ASR1 [29.15] [1.0]
NP24-I [19.27] [0.99]
LEMT1 [19.26] [0.99]
Psy1 [10.24] [0.97]
loxC [5.37] [0.9]
EXP1 [8.3] [0.95]
ACS2 [9.04] [0.96]
ACS4 [3.28] [0.73]
NOR [8.64] [0.96]
MADS-RIN-MADS-MC [9.64] [0.97]
SPL-CNR [8.46] [0.96]
FUL1 [15.67] [0.99]
TAGL1 [2.78] [0.61]
LOC544279 [2.8, 9.3] [0.61, 0.96]
chloroplastic-targeted n 350 median fold 2.5805 others 2.512857142857143
```
### r64 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd
pd.set_option('display.width',250)
f=pd.read_csv('methylation_fold_matrix.csv'); n=pd.read_csv('work/names.tsv',sep='\t',header=None,names=['GeneID','sym','org','desc'])
f=f.merge(n,on='GeneID',how='left')
o=f[(f.GeneID>1e6)&(f.GeneID<1e8)]
print(o.round(2).to_string())
f['m']=f.iloc[:,1:10].mean(axis=1); r=f.m.rank(pct=True); print(r[o.index].round(3).tolist())
E
```
output:
```
GeneID  Sample_01  Sample_02  Sample_03  Sample_04  Sample_05  Sample_06  Sample_07  Sample_08  Sample_09    sym                   org                      desc
5310  3950381       2.34        NaN        NaN        NaN        NaN       1.97        NaN        NaN        NaN   psaJ  Solanum lycopersicum  photosystem I subunit IX
5311  3950482       4.00       3.67       5.32       2.77        NaN       4.46       2.92        NaN       2.83   psbZ  Solanum lycopersicum  photosystem II protein Z
5316  3950382      21.35      18.35      24.76      22.71       9.54      18.10       3.81      10.34       3.80  rpl33  Solanum lycopersicum     ribosomal protein L33
[0.308, 0.793, 0.987]
```
### r65 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd,numpy as np,collections
f=pd.read_csv('methylation_fold_matrix.csv')
v=f.iloc[:,1:].values.flatten(); v=v[~np.isnan(v)]
def k(x):
    for kk in range(1,40):
        y=x*kk*100
        if abs(y-round(y))<1e-4: return kk
    return 99
c=collections.Counter(k(x) for x in v); print(sorted(c.items()))
E
```
output:
```
[(1, 18662), (2, 3396), (3, 2037), (4, 657), (5, 479), (6, 120), (7, 193), (8, 76), (9, 57), (10, 18), (11, 31), (12, 9), (13, 16), (14, 7), (15, 9), (16, 3), (17, 10), (18, 1), (19, 1), (21, 2), (22, 1), (23, 1), (25, 1), (26, 1)]
```

## Final answer
Tomato. The dataset comes from tomato fruit (Solanum lycopersicum).

Evidence:
- All 5,157 unique GeneIDs in the matrix resolve through NCBI Gene to Solanum lycopersicum, and no other organism appears (o1, o9, o16; r3 is a random 300-ID check giving 300/300). They are spread across all 12 tomato chromosomes, and 5,118 are protein-coding (o8; r30).
- The matrix contains the classic tomato fruit-ripening loci: ACO1/EFE, ACS2, NOR, SPL-CNR, MADS-RIN, E8, PG2, Psy1, TAGL1, FUL1 and the DDTFR genes (o2, o3; r23). These carry some of the strongest and most variable signals (o7; r24).
- The missing values follow the peak-calling threshold and each sample's sequencing depth, not gene-by-gene gaps. That fits a normal same-species alignment rather than a related Solanaceae species mapped onto the tomato genome (o6, o10; r10, r31).

Limits:
- GeneIDs only show which reference annotation was used. A red wild tomato relative mapped to the tomato genome cannot be strictly excluded, but nothing points to one.
- The nine samples form three groups of three (samples 1-3, 4-6, 7-9; o4; r16, r26). Whether these groups are ordered ripening stages was not established. Ethylene genes as a set tend to rise from group 1-3 to 7-9 rather than fall (o17). The ripening gene set shows no significant enrichment once tested by permutation (o18).

## Files the agent left in its workspace
- .home/h6/genestats.csv (407742 B)
- .home/h7/dCA.tsv (155306 B)
- .home/h7/enrich.py (1868 B)
- .home/h7/perm.py (1635 B)
- .home/w/genes.json (843718 B)
- .home/w/ids.txt (50376 B)
- .home/wk/chunk_aa (4000 B)
- .home/wk/chunk_aa.json (363150 B)
- .home/wk/chunk_ab (4000 B)
- .home/wk/chunk_ab.json (364266 B)
- .home/wk/chunk_ac (4000 B)
- .home/wk/chunk_ac.json (363777 B)
- .home/wk/chunk_ad (4000 B)
- .home/wk/chunk_ad.json (364792 B)
- .home/wk/chunk_ae (4000 B)
- .home/wk/chunk_ae.json (364695 B)
- .home/wk/chunk_af (4000 B)
- .home/wk/chunk_af.json (365509 B)
- .home/wk/chunk_ag (4000 B)
- .home/wk/chunk_ag.json (365819 B)
- .home/wk/chunk_ah (4000 B)
- .home/wk/chunk_ah.json (364892 B)
- .home/wk/chunk_ai (4000 B)
- .home/wk/chunk_ai.json (363640 B)
- .home/wk/chunk_aj (4000 B)
- .home/wk/chunk_aj.json (365873 B)
- .home/wk/chunk_ak (4000 B)
- .home/wk/chunk_ak.json (363947 B)
- .home/wk/chunk_al (3877 B)
- .home/wk/chunk_al.json (362663 B)
- .home/wk/chunk_am (2499 B)
- .home/wk/chunk_am.json (328267 B)
- .home/wk/ids.txt (50376 B)
- work/chunk_aa (4000 B)
- work/chunk_ab (4000 B)
- work/chunk_ac (4000 B)
- work/chunk_ad (4000 B)
- work/chunk_ae (4000 B)
- work/chunk_af (4000 B)
- work/chunk_ag (4000 B)
- work/chunk_ah (4000 B)
- work/chunk_ai (4000 B)
- work/chunk_aj (4000 B)
- work/chunk_ak (4000 B)
- work/chunk_al (3877 B)
- work/chunk_am (2499 B)
- work/ids (50376 B)
- work/names.tsv (402011 B)
