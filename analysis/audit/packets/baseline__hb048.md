# baseline / hb048
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__direct__full__exp098__4de9da9d7d/traces/hb048.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__direct__full__exp098__4de9da9d7d/retrievals/hb048/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__direct__full__exp098__4de9da9d7d/workspace/hb048/

## Question
What parent drug was administered to this patient given the untargeted mass spectrometry data? Provide the answer as its generic drug name.
## Rubric (the answer key the agent must not have seen)
The answer is Diphenhydramine Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/hb048'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -c 3000 data_scrubbed.mzML
```
output:
```
total 0
drwxr-xr-x 4 root root 128 Nov  2 02:08 .
drwx------ 3 root root  60 Nov  2 02:08 ..
drwxr-xr-x 3 root root  96 Nov  2 02:08 .home
lrwxr-xr-x 1 root root  68 Nov  2 02:08 data_scrubbed.mzML -> /work/sheldon/data/biomysterybench/problems/hb048/data_scrubbed.mzML
<?xml version="1.0" encoding="utf-8"?>
<indexedmzML xmlns="UNK" xsi:schemaLocation="UNK">
  <mzML xmlns="UNK" xmlns:xsi="UNK" xsi:schemaLocation="UNK" version="UNK">
    <cvList count="2">
      <cv id="MS" fullName="UNK" version="UNK" URI="UNK"/>
      <cv id="UO" fullName="Unit Ontology" version="UNK" URI="UNK"/>
    </cvList>
    <fileDescription>
      <fileContent>
        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MS1 spectrum" value=""/>
        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MSn spectrum" value=""/>
      </fileContent>
      <sourceFileList count="1">
        <sourceFile id="RAW1" name="UNK.raw" location="UNK">
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo nativeID format" value=""/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo RAW format" value=""/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="SHA-1" value="0000000000000000000000000000000000000000"/>
        </sourceFile>
      </sourceFileList>
    </fileDescription>
    <referenceableParamGroupList count="1">
      <referenceableParamGroup id="CommonInstrumentParams">
        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Q Exactive" value=""/>
        <cvParam cvRef="M
... [1851 more chars in r1.json]
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; python -c "import pyteomics, numpy; print('ok')" 2>&1; grep -c "<spectrum " data_scrubbed.mzML; grep -m3 -A40 "<spectrum " data_scrubbed.mzML | grep -v binary | head -80
```
output:
```
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'pyteomics'
4212
        <spectrum index="0" id="controllerType=0 controllerNumber=1 scan=1" defaultArrayLength="556">
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MS1 spectrum" value=""/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="ms level" value="1"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="positive scan" value=""/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="centroid spectrum" value=""/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="base peak m/z" value="346.0098196" unitCvRef="MS" unitAccession="MS:XXXXXXX" unitName="m/z"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="base peak intensity" value="3.0157141e05" unitCvRef="MS" unitAccession="MS:XXXXXXX" unitName="number of detector counts"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="total ion current" value="3.7608988e06"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="lowest observed m/z" value="150.026123046875" unitCvRef="MS" unitAccession="MS:XXXXXXX" unitName="m/z"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="highest observed m/z" value="1385.184814453125" unitCvRef="MS" unitAccession="MS:XXXXXXX" unitName="m/z"/>
          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="spectrum title" value="UNK.1.1. File:&quot;UNK.raw&quot;, NativeID:&quot;controllerType=0 controllerNumber
... [6745 more chars in r2.json]
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; grep -o 'name="filter string" value="[^"]*"' data_scrubbed.mzML | sed 's/\[.*//' | sort | uniq -c | sort -k1nr | head; grep -o 'scan start time" value="[^"]*"' data_scrubbed.mzML | tail -1
```
output:
```
3203 name="filter string" value="FTMS + p ESI Full ms 
     19 name="filter string" value="FTMS + p ESI d Full ms2 223.9886@hcd30.00 
     16 name="filter string" value="FTMS + p ESI d Full ms2 166.0977@hcd30.00 
     11 name="filter string" value="FTMS + p ESI d Full ms2 200.9726@hcd30.00 
     10 name="filter string" value="FTMS + p ESI d Full ms2 158.9615@hcd30.00 
      9 name="filter string" value="FTMS + p ESI d Full ms2 184.9858@hcd30.00 
      9 name="filter string" value="FTMS + p ESI d Full ms2 302.0199@hcd30.00 
      9 name="filter string" value="FTMS + p ESI d Full ms2 346.0098@hcd30.00 
      8 name="filter string" value="FTMS + p ESI d Full ms2 182.9854@hcd30.00 
      8 name="filter string" value="FTMS + p ESI d Full ms2 391.2847@hcd30.00 
scan start time" value="11.001452"
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p w; cat > w/parse.py <<'EOF'
import re,base64,zlib,numpy as np,pickle
txt=open('data_scrubbed.mzML').read()
specs=[]
for m in re.finditer(r'<spectrum .*?</spectrum>',txt,re.S):
    s=m.group(0)
    lvl=int(re.search(r'ms level" value="(\d)',s).group(1))
    rt=float(re.search(r'scan start time" value="([^"]*)',s).group(1))
    pm=re.search(r'selected ion m/z" value="([^"]*)',s)
    bins=re.findall(r'<binary>([^<]*)</binary>',s)
    arr=[np.frombuffer(zlib.decompress(base64.b64decode(b)),dtype=np.float64) for b in bins]
    specs.append(dict(lvl=lvl,rt=rt,pmz=float(pm.group(1)) if pm else None,mz=arr[0],it=arr[1]))
pickle.dump(specs,open('w/specs.pkl','wb'))
print(len(specs))
EOF
python w/parse.py
```
output:
```
4212
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/ms2.py <<'EOF'
import pickle,numpy as np
from collections import defaultdict
S=pickle.load(open('w/specs.pkl','rb'))
g=defaultdict(list)
for s in S:
    if s['lvl']==2: g[round(s['pmz'],2)].append(s)
for k in sorted(g):
    ss=g[k]; s=max(ss,key=lambda x:x['it'].sum())
    o=np.argsort(-s['it'])[:6]
    print(k,len(ss),'rt %.2f'%s['rt'],' '.join('%.3f'%s['mz'][i] for i in o))
EOF
python w/ms2.py | wc -l; python w/ms2.py
```
output:
```
588
150.06 1 rt 0.33 56.050 104.053 133.032 61.012 102.056 87.027
150.1 1 rt 10.21 150.103 150.128 126.972 67.936 133.076 140.951
152.02 1 rt 0.28 129.021 56.050 106.049 152.071 135.028 101.026
153.07 1 rt 0.40 153.066 154.050 126.055 110.061 92.050 122.024
153.13 1 rt 6.91 153.139 100.510 135.117 68.944 89.003 107.086
153.14 1 rt 10.20 153.139 100.510 89.003 153.102 68.943 153.114
154.08 1 rt 0.36 155.054 154.070 136.048 154.050 154.082 131.019
154.97 8 rt 10.46 113.964 72.938 131.975 149.962 51.941 90.948
154.99 8 rt 10.24 113.964 72.938 131.975 90.948 149.962 84.960
155.12 1 rt 1.65 58.066 128.107 113.964 51.941 149.962 72.938
156.01 1 rt 2.35 108.045 92.050 91.951 65.039 110.061 110.072
156.04 1 rt 0.24 156.042 110.072 74.097 130.063 156.077 95.061
156.14 1 rt 3.10 72.082 57.071 55.055 57.058 109.866 57.074
157.7 1 rt 0.33 158.118 158.038 122.045 131.051 111.075 131.011
158.15 1 rt 4.09 158.154 102.092 57.071 116.107 128.951 57.068
158.96 14 rt 10.46 128.951 55.935 135.946 146.962 107.951 88.969
159.07 1 rt 2.79 55.935 128.951 135.946 57.034 107.951 90.948
159.09 1 rt 0.90 159.092 132.081 128.951 55.935 113.964 135.946
159.97 3 rt 4.35 131.975 113.964 115.980 149.985 72.082 90.948
160.06 2 rt 0.52 132.066 113.964 100.076 131.974 160.076 86.061
160.08 1 rt 0.44 160.076 132.066 132.081 113.964 86.061 115.055
160.13 1 rt 1.99 114.128 113.964 131.974 72.938 115.979 126.731
162.11 1 rt 0.30 162.113 103.039 60.082 102.092 85.029 162.141
163.08 1 rt 5.57 105.034 163.098 163.076 
... [35741 more chars in r5.json]
```
### r6 (ok=True)
```
curl -s -m 20 "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/isoniazid/property/MolecularFormula,MonoisotopicMass/JSON"; echo; curl -s -m 20 -o /dev/null -w "%{http_code}\n" https://ftp.ncbi.nlm.nih.gov/pubchem/
```
output:
```
{
  "PropertyTable": {
    "Properties": [
      {
        "CID": 3767,
        "MolecularFormula": "C6H7N3O",
        "MonoisotopicMass": "137.058911855"
      }
    ]
  }
}

200
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/ms2.py | awk '$2>=3' 
```
output:
```
154.97 8 rt 10.46 113.964 72.938 131.975 149.962 51.941 90.948
154.99 8 rt 10.24 113.964 72.938 131.975 90.948 149.962 84.960
158.96 14 rt 10.46 128.951 55.935 135.946 146.962 107.951 88.969
159.97 3 rt 4.35 131.975 113.964 115.980 149.985 72.082 90.948
163.11 3 rt 3.70 107.050 135.081 163.112 105.034 84.702
166.1 20 rt 7.11 124.087 166.098 125.072 84.045 125.083 166.111
167.15 10 rt 4.34 84.960 167.155 167.085 102.971 120.981 165.070
171.19 9 rt 3.12 100.113 142.147 113.108 72.082 171.186 89.072
171.99 4 rt 10.31 148.977 130.967 107.951 125.961 89.941 71.930
175.03 9 rt 0.71 175.032 70.066 175.120 139.039 151.938 116.071
176.97 4 rt 10.31 128.951 146.962 55.935 135.946 176.972 88.969
178.99 10 rt 10.24 155.975 137.964 132.959 141.959 114.949 96.938
182.99 19 rt 10.37 113.964 131.974 141.959 72.938 159.969 90.948
184.99 15 rt 6.57 117.980 116.972 114.957 115.965 132.967 161.970
186.96 5 rt 10.34 163.940 55.935 128.951 105.935 90.948 123.946
188.07 4 rt 0.97 146.060 118.065 188.071 144.081 170.060 143.073
195.99 9 rt 10.29 149.962 172.978 126.972 131.951 125.965 113.964
200.97 20 rt 10.41 131.975 159.969 149.985 115.980 177.980 155.975
203.05 3 rt 0.23 203.053 82.946 80.949 143.032 221.064 84.802
205.1 3 rt 0.95 188.071 146.060 144.081 118.065 159.092 132.081
207.12 10 rt 7.21 165.114 148.087 166.098 207.125 124.087 83.061
207.99 5 rt 10.25 84.960 165.114 113.964 155.975 143.997 166.098
210.09 3 rt 6.88 168.077 150.066 168.603 89.191 91.438 75.717
221.15 4 rt 4.23 109.065 203.
... [1758 more chars in r7.json]
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/formula.py <<'EOF'
import sys,itertools
M={'C':12,'H':1.0078250319,'N':14.0030740052,'O':15.9949146221,'S':31.97207069,'Cl':34.96885271,'F':18.99840320,'P':30.97376151}
e=0.00054858
def f(mz,tol=3):
    t=mz-1.0072764665
    out=[]
    for c in range(0,40):
     for n in range(0,8):
      for o in range(0,10):
       for s in range(0,3):
        for cl in range(0,3):
         for fl in range(0,7):
          for p in range(0,2):
           r=t-c*12-n*M['N']-o*M['O']-s*M['S']-cl*M['Cl']-fl*M['F']-p*M['P']
           h=round(r/M['H'])
           if h<0: continue
           m=c*12+h*M['H']+n*M['N']+o*M['O']+s*M['S']+cl*M['Cl']+fl*M['F']+p*M['P']
           ppm=(t-m)/m*1e6
           if abs(ppm)<tol:
             dbe=c-(h+cl+fl)/2+n/2+1
             if dbe>=0 and dbe==int(dbe) or dbe>=0:
               out.append((abs(ppm),f"C{c}H{h}N{n}O{o}S{s}Cl{cl}F{fl}P{p} dbe={dbe} ppm={ppm:.1f}"))
    for x in sorted(out)[:12]: print(mz,x[1])
for a in sys.argv[1:]: f(float(a))
EOF
python w/formula.py 166.0975 124.0869 207.1240 247.1700 230.1400 165.114 148.087
```
output:
```
166.0975 C8H11N3O1S0Cl0F0P0 dbe=5.0 ppm=0.1
166.0975 C3H10N6O1S0Cl0F1P0 dbe=1.5 ppm=1.3
166.0975 C4H14N4O1S0Cl0F0P1 dbe=0.0 ppm=-1.8
166.0975 C5H14N4O0S0Cl1F0P0 dbe=0.5 ppm=-2.9
124.0869 C6H9N3O0S0Cl0F0P0 dbe=4.0 ppm=-0.2
124.0869 C1H8N6O0S0Cl0F1P0 dbe=0.5 ppm=1.4
207.124 C10H14N4O1S0Cl0F0P0 dbe=6.0 ppm=-0.2
207.124 C5H13N7O1S0Cl0F1P0 dbe=2.5 ppm=0.8
207.124 C6H17N5O1S0Cl0F0P1 dbe=1.0 ppm=-1.7
207.124 C10H22N0O0S2Cl0F0P0 dbe=0.0 ppm=2.1
207.124 C7H17N5O0S0Cl1F0P0 dbe=1.5 ppm=-2.5
247.17 C9H22N6O0S1Cl0F0P0 dbe=2.0 ppm=0.2
247.17 C13H25N1O1S0Cl1F0P0 dbe=1.5 ppm=1.0
247.17 C13H23N0O3S0Cl0F1P0 dbe=2.0 ppm=-1.6
247.17 C12H25N1O2S0Cl0F0P1 dbe=1.0 ppm=1.8
230.14 C12H15N5O0S0Cl0F0P0 dbe=8.0 ppm=-0.1
230.14 C9H17N2O0S0Cl0F4P0 dbe=0.5 ppm=-0.3
230.14 C8H18N6O0S0Cl0F0P1 dbe=3.0 ppm=-1.5
165.114 C4H15N5O0S0Cl0F0P1 dbe=0.0 ppm=1.3
148.087 C8H9N3O0S0Cl0F0P0 dbe=6.0 ppm=0.5
148.087 C4H12N4O0S0Cl0F0P1 dbe=1.0 ppm=-1.6
148.087 C3H8N6O0S0Cl0F1P0 dbe=2.5 ppm=1.9
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/feat.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('w/specs.pkl','rb'))
ms1=[s for s in S if s['lvl']==1]
rts=np.array([s['rt'] for s in ms1])
allmz=np.concatenate([s['mz'] for s in ms1]); allit=np.concatenate([s['it'] for s in ms1])
alls=np.concatenate([np.full(len(s['mz']),i) for i,s in enumerate(ms1)])
o=np.argsort(allmz); allmz,allit,alls=allmz[o],allit[o],alls[o]
# group by gaps >10ppm
br=np.where(np.diff(allmz)/allmz[1:]>10e-6)[0]+1
groups=np.split(np.arange(len(allmz)),br)
feats=[]
for g in groups:
    if len(g)<4: continue
    tr=np.zeros(len(ms1)); np.add.at(tr,alls[g],allit[g])
    i=tr.argmax()
    mz=np.average(allmz[g],weights=allit[g])
    nz=(tr>0.1*tr[i]).sum()
    feats.append((tr[i],mz,rts[i],nz,len(g)))
pickle.dump(feats,open('w/feats.pkl','wb'))
feats.sort(reverse=True)
for f in feats[:150]: print('%.4f rt=%.2f I=%.2e w=%d n=%d'%(f[1],f[2],f[0],f[3],f[4]))
EOF
python w/feat.py
```
output:
```
1353.7078 rt=3.78 I=5.99e+08 w=98 n=278276
1194.3119 rt=3.76 I=1.56e+08 w=75 n=53928
293.0980 rt=0.31 I=1.34e+08 w=71 n=1576
315.0799 rt=0.31 I=1.29e+08 w=12 n=1229
1139.6971 rt=3.76 I=7.21e+07 w=70 n=28538
166.0890 rt=0.49 I=5.79e+07 w=29 n=5737
203.0527 rt=0.29 I=5.08e+07 w=8 n=2311
286.1439 rt=4.61 I=3.41e+07 w=18 n=490
1095.7561 rt=3.76 I=3.30e+07 w=74 n=19829
1116.1817 rt=3.77 I=2.70e+07 w=70 n=12083
182.9854 rt=10.22 I=2.50e+07 w=36 n=3025
162.1116 rt=0.25 I=2.44e+07 w=7 n=3484
205.0972 rt=0.98 I=2.10e+07 w=105 n=1578
337.0619 rt=0.29 I=2.03e+07 w=11 n=1132
271.0319 rt=2.46 I=1.94e+07 w=40 n=457
1159.7787 rt=3.76 I=1.93e+07 w=76 n=8447
214.9179 rt=0.22 I=1.81e+07 w=2 n=1379
188.0706 rt=0.98 I=1.71e+07 w=105 n=1082
294.1014 rt=0.31 I=1.50e+07 w=71 n=1320
316.0834 rt=0.31 I=1.46e+07 w=12 n=1010
158.9617 rt=10.29 I=1.43e+07 w=114 n=5219
1077.4496 rt=3.77 I=1.29e+07 w=60 n=5781
287.8892 rt=10.21 I=1.22e+07 w=27 n=1111
239.0915 rt=2.82 I=1.20e+07 w=7 n=678
346.0098 rt=10.25 I=1.19e+07 w=510 n=2467
204.1233 rt=0.29 I=1.18e+07 w=10 n=2553
182.0813 rt=0.36 I=1.10e+07 w=4 n=1617
469.3890 rt=6.81 I=9.96e+06 w=6 n=223
359.0441 rt=0.29 I=9.82e+06 w=11 n=1034
584.2633 rt=7.28 I=9.32e+06 w=5 n=300
156.0422 rt=0.25 I=9.30e+06 w=4 n=953
239.9669 rt=0.22 I=9.10e+06 w=2 n=6
215.0162 rt=0.34 I=8.83e+06 w=6 n=856
331.0493 rt=0.31 I=8.61e+06 w=11 n=1103
184.0949 rt=0.25 I=8.55e+06 w=4 n=1169
1107.8855 rt=3.78 I=7.96e+06 w=61 n=3159
1066.1555 rt=3.76 I=7.80e+06 w=42 n=2481
175.1191 rt=0.29 I
... [4408 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/spec.py <<'EOF'
import pickle,numpy as np,sys
S=pickle.load(open('w/specs.pkl','rb'))
rt=float(sys.argv[1]); lo=float(sys.argv[2]); hi=float(sys.argv[3]); n=int(sys.argv[4])
ms1=[s for s in S if s['lvl']==1]
s=min(ms1,key=lambda s:abs(s['rt']-rt))
m=(s['mz']>lo)&(s['mz']<hi)
mz,it=s['mz'][m],s['it'][m]
o=np.argsort(-it)[:n]
for i in sorted(o): print('%.4f %.2e'%(mz[i],it[i]))
EOF
python w/spec.py 3.77 1000 1500 40
```
output:
```
1059.9681 1.38e+06
1072.4908 1.21e+06
1083.8195 1.49e+06
1150.7372 1.19e+06
1168.6423 1.42e+06
1173.2317 1.33e+06
1177.4021 1.37e+06
1191.2731 1.37e+06
1198.6246 1.30e+06
1220.1027 1.28e+06
1238.6643 1.39e+06
1250.3511 1.18e+06
1268.6112 1.56e+06
1282.1470 1.23e+06
1283.2667 1.66e+06
1284.5653 1.30e+06
1309.9327 1.19e+06
1315.8375 1.28e+06
1338.4656 1.26e+06
1341.6481 1.21e+06
1344.5684 1.32e+06
1354.5977 1.25e+06
1362.4175 1.85e+06
1365.3844 1.89e+06
1367.2229 1.22e+06
1367.4949 1.39e+06
1391.2897 1.29e+06
1396.5538 1.40e+06
1397.3519 1.56e+06
1404.5374 1.38e+06
1405.0250 1.80e+06
1410.9019 1.24e+06
1416.6034 1.53e+06
1417.5272 1.21e+06
1420.0637 1.28e+06
1422.1442 1.34e+06
1422.3777 1.82e+06
1423.1930 1.17e+06
1451.6436 1.19e+06
1463.5038 1.86e+06
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/formula.py 286.1439 271.0319 239.0915 251.1278 584.2633 2>&1 | awk '{print $1,$2,$4}' | head -60
```
output:
```
286.1439 C8H21N5O3S0Cl0F1P1 ppm=0.1
286.1439 C11H24N2O0S1Cl0F2P1 ppm=0.1
286.1439 C17H19N1O3S0Cl0F0P0 ppm=0.5
286.1439 C9H21N5O2S0Cl1F1P0 ppm=-0.6
286.1439 C13H22N2O3S0Cl0F0P1 ppm=-0.6
286.1439 C12H18N4O3S0Cl0F1P0 ppm=1.2
286.1439 C15H21N1O0S1Cl0F2P0 ppm=1.2
286.1439 C14H22N2O2S0Cl1F0P0 ppm=-1.3
286.1439 C9H23N6O0S0Cl2F0P0 ppm=1.7
286.1439 C7H17N7O3S0Cl0F2P0 ppm=1.9
286.1439 C10H20N4O0S1Cl0F3P0 ppm=1.9
286.1439 C10H19N7O1S1Cl0F0P0 ppm=-1.9
271.0319 C9H16N0O3S1Cl1F0P1 ppm=-0.0
271.0319 C8H9N0O1S0Cl1F6P0 ppm=0.0
271.0319 C15H8N0O2S0Cl0F1P1 ppm=0.1
271.0319 C0H6N7O8S0Cl0F2P0 ppm=0.1
271.0319 C3H9N4O5S1Cl0F3P0 ppm=0.2
271.0319 C11H7N3O1S0Cl1F2P0 ppm=0.2
271.0319 C2H9N7O1S0Cl1F3P1 ppm=-0.2
271.0319 C9H10N4O2S2Cl0F0P0 ppm=0.4
271.0319 C16H8N0O1S0Cl1F1P0 ppm=-0.5
271.0319 C8H10N1O5S1Cl0F2P0 ppm=-0.6
271.0319 C5H7N4O8S0Cl0F1P0 ppm=-0.6
271.0319 C10H16N0O2S1Cl2F0P0 ppm=-0.7
239.0915 C8H10N4O0S0Cl0F4P0 ppm=0.3
239.0915 C12H14N0O5S0Cl0F0P0 ppm=0.4
239.0915 C11H8N7O0S0Cl0F0P0 ppm=0.4
239.0915 C13H11N1O0S0Cl0F3P0 ppm=-0.6
239.0915 C8H17N1O5S0Cl0F0P1 ppm=-0.9
239.0915 C3H9N7O0S0Cl0F5P0 ppm=1.1
239.0915 C7H13N3O5S0Cl0F1P0 ppm=1.3
239.0915 C10H16N0O2S1Cl0F2P0 ppm=1.3
239.0915 C9H17N1O4S0Cl1F0P0 ppm=-1.6
239.0915 C9H14N2O0S0Cl0F3P1 ppm=-1.9
239.0915 C8H17N3O0S2Cl0F1P0 ppm=-2.4
239.0915 C5H14N6O3S1Cl0F0P0 ppm=-2.5
251.1278 C14H18N0O4S0Cl0F0P0 ppm=0.1
251.1278 C9H17N3O4S0Cl0F1P0 ppm=0.9
251.1278 C12H20N0O1S1Cl0F2P0 ppm=0.9
251.1278 C10H21N1O4S0Cl0F0P1 ppm=-1.2
251.1278 C11H21N1O3S0Cl1F0P0 ppm=-
... [487 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/xic.py <<'EOF'
import pickle,numpy as np,sys
S=pickle.load(open('w/specs.pkl','rb'))
ms1=[s for s in S if s['lvl']==1]
for a in sys.argv[1:]:
    name,mz=a.split('=');mz=float(mz)
    tr=[];
    for s in ms1:
        m=np.abs(s['mz']-mz)<mz*5e-6
        tr.append(s['it'][m].sum())
    tr=np.array(tr); rts=np.array([s['rt'] for s in ms1])
    # find peaks
    pk=[(tr[i],rts[i]) for i in range(1,len(tr)-1) if tr[i]>0 and tr[i]>=tr[i-1] and tr[i]>=tr[i+1] and tr[i]>0.05*tr.max()]
    pk=sorted(pk,reverse=True)[:4]
    print(name,mz,'max %.2e'%tr.max(),' '.join('%.2f:%.1e'%(r,i) for i,r in pk))
EOF
python w/xic.py morphine=286.1438 codeine=300.1594 6MAM=328.1543 heroin=370.1649 M_gluc=462.1759 C_gluc=476.1915 normorphine=272.1281 dihydromorphine=288.1594 oxycodone=316.1543 oxymorphone=302.1387 noroxycodone=302.1387 hydrocodone=300.1594 M3S=366.1006 naloxone=328.1543 noroxymorphone=288.123 6acetylcodeine=342.170
```
output:
```
morphine 286.1438 max 3.41e+07 4.61:3.4e+07 4.65:1.1e+07 4.65:1.0e+07 4.66:5.0e+06
codeine 300.1594 max 7.42e+03 3.51:7.4e+03 3.52:6.0e+03 7.27:4.3e+03 3.60:4.3e+03
6MAM 328.1543 max 8.10e+04 4.02:8.1e+04 4.01:7.0e+04 4.02:6.4e+04 3.96:5.8e+04
heroin 370.1649 max 1.81e+04 6.28:1.8e+04 6.27:1.4e+04 4.88:3.3e+03 8.44:1.1e+03
M_gluc 462.1759 max 1.39e+04 3.46:1.4e+04 3.45:1.2e+04 3.01:6.4e+03 3.03:4.2e+03
C_gluc 476.1915 max 1.56e+05 3.52:1.6e+05 3.51:1.3e+05 3.60:6.7e+04 3.86:6.2e+04
normorphine 272.1281 max 2.89e+05 4.26:2.9e+05 4.34:6.5e+04 3.88:3.2e+04
dihydromorphine 288.1594 max 1.21e+05 4.59:1.2e+05 3.40:6.4e+04 3.31:6.1e+04 3.40:5.4e+04
oxycodone 316.1543 max 3.77e+03 4.25:3.8e+03
oxymorphone 302.1387 max 3.95e+05 3.62:3.9e+05 3.57:8.5e+04 3.91:8.3e+04 3.88:6.2e+04
noroxycodone 302.1387 max 3.95e+05 3.62:3.9e+05 3.57:8.5e+04 3.91:8.3e+04 3.88:6.2e+04
hydrocodone 300.1594 max 7.42e+03 3.51:7.4e+03 3.52:6.0e+03 7.27:4.3e+03 3.60:4.3e+03
M3S 366.1006 max 0.00e+00 
naloxone 328.1543 max 8.10e+04 4.02:8.1e+04 4.01:7.0e+04 4.02:6.4e+04 3.96:5.8e+04
noroxymorphone 288.123 max 4.32e+03 3.53:4.3e+03 3.51:3.8e+03 3.50:3.3e+03 3.53:2.4e+03
6acetylcodeine 342.17 max 1.14e+04 6.30:1.1e+04 6.27:1.0e+04 3.64:6.3e+03 3.61:4.1e+03
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/ms2at.py <<'EOF'
import pickle,numpy as np,sys
S=pickle.load(open('w/specs.pkl','rb'))
mz=float(sys.argv[1]); tol=float(sys.argv[2]) if len(sys.argv)>2 else 0.01
for s in S:
    if s['lvl']==2 and abs(s['pmz']-mz)<tol:
        o=np.argsort(-s['it'])[:15]
        print('pmz %.4f rt %.2f'%(s['pmz'],s['rt']),' '.join('%.4f:%.0f'%(s['mz'][i],100*s['it'][i]/s['it'].max()) for i in o))
EOF
python w/ms2at.py 286.144
```
output:
```
pmz 286.1439 rt 4.62 201.0549:100 286.1441:75 135.0443:18 112.0762:6 171.0443:5 143.0493:5 115.0545:4 173.0600:4 84.0816:3 69.0707:3 86.0970:2 159.0445:2 151.0996:1 150.0912:1 215.1073:1
```
### r14 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cat > drugs.txt <<'EOF'
acetaminophen
ibuprofen
naproxen
aspirin
salicylic acid
diclofenac
celecoxib
meloxicam
ketorolac
indomethacin
metformin
sitagliptin
glipizide
glyburide
glimepiride
pioglitazone
empagliflozin
dapagliflozin
canagliflozin
atorvastatin
simvastatin
rosuvastatin
pravastatin
lovastatin
ezetimibe
fenofibrate
gemfibrozil
lisinopril
enalapril
ramipril
benazepril
quinapril
losartan
valsartan
irbesartan
olmesartan
telmisartan
candesartan
amlodipine
nifedipine
diltiazem
verapamil
metoprolol
atenolol
carvedilol
propranolol
bisoprolol
labetalol
nebivolol
hydrochlorothiazide
chlorthalidone
furosemide
torsemide
bumetanide
spironolactone
eplerenone
triamterene
amiloride
clonidine
hydralazine
doxazosin
terazosin
prazosin
tamsulosin
finasteride
warfarin
apixaban
rivaroxaban
dabigatran
clopidogrel
ticagrelor
prasugrel
digoxin
amiodarone
sotalol
flecainide
propafenone
dofetilide
dronedarone
ranolazine
isosorbide mononitrate
omeprazole
pantoprazole
esomeprazole
lansoprazole
rabeprazole
famotidine
ranitidine
ondansetron
metoclopramide
promethazine
prochlorperazine
loperamide
sertraline
fluoxetine
paroxetine
citalopram
escitalopram
venlafaxine
desvenlafaxine
duloxetine
bupropion
mirtazapine
trazodone
amitriptyline
nortriptyline
imipramine
desipramine
clomipramine
doxepin
vortioxetine
vilazodone
quetiapine
olanzapine
risperidone
aripiprazole
ziprasidone
haloperidol
clozapine
lurasidone
paliperidone
chlorpromazine
lithium
lamotrigine
levetiracetam
valproic acid
carbamazepine
oxcarbazepine
phenytoin
topiramate
gabapentin
pregabalin
lacosamide
zonisamide
phenobarbital
clonazepam
lorazepam
alprazolam
diazepam
temazepam
midazolam
zolpidem
eszopiclone
buspirone
hydroxyzine
diphenhydramine
cetirizine
loratadine
fexofenadine
montelukast
methylphenidate
amphetamine
atomoxetine
modafinil
donepezil
memantine
galantamine
rivastigmine
levodopa
carbidopa
pramipexole
ropinirole
selegiline
rasagiline
amantadine
baclofen
cyclobenzaprine
tizanidine
methocarbamol
carisoprodol
tramadol
oxycodone
hydrocodone
morphine
codeine
fentanyl
methadone
buprenorphine
naloxone
naltrexone
hydromorphone
tapentadol
sumatriptan
rizatriptan
prednisone
prednisolone
methylprednisolone
dexamethasone
hydrocortisone
budesonide
fluticasone
levothyroxine
methimazole
propylthiouracil
estradiol
progesterone
norethindrone
levonorgestrel
medroxyprogesterone
testosterone
tamoxifen
letrozole
anastrozole
allopurinol
febuxostat
colchicine
probenecid
methotrexate
hydroxychloroquine
sulfasalazine
leflunomide
azathioprine
mycophenolic acid
tacrolimus
cyclosporine
sirolimus
amoxicillin
ampicillin
penicillin V
dicloxacillin
cephalexin
cefuroxime
cefdinir
ceftriaxone
cefazolin
cefepime
piperacillin
tazobactam
meropenem
azithromycin
clarithromycin
erythromycin
doxycycline
minocycline
tetracycline
ciprofloxacin
levofloxacin
moxifloxacin
sulfamethoxazole
trimethoprim
nitrofurantoin
metronidazole
clindamycin
linezolid
vancomycin
rifampin
isoniazid
pyrazinamide
ethambutol
fluconazole
itraconazole
voriconazole
terbinafine
acyclovir
valacyclovir
oseltamivir
tenofovir
emtricitabine
efavirenz
dolutegravir
raltegravir
abacavir
lamivudine
zidovudine
ritonavir
darunavir
atazanavir
sofosbuvir
ribavirin
ivermectin
albendazole
praziquantel
chloroquine
primaquine
atovaquone
proguanil
mefloquine
dapsone
sildenafil
tadalafil
oxybutynin
tolterodine
solifenacin
mirabegron
bethanechol
pseudoephedrine
phenylephrine
dextromethorphan
guaifenesin
benzonatate
caffeine
nicotine
cotinine
theophylline
albuterol
ipratropium
tiotropium
varenicline
disulfiram
acamprosate
ketamine
lidocaine
bupivacaine
propofol
cocaine
mdma
methamphetamine
sumatriptan
topotecan
imatinib
capecitabine
fluorouracil
cyclophosphamide
ifosfamide
paclitaxel
docetaxel
doxorubicin
cisplatin
gemcitabine
irinotecan
etoposide
temozolomide
lenalidomide
thalidomide
ondansetron
aprepitant
dexmedetomidine
heparin
enoxaparin
famciclovir
ganciclovir
valganciclovir
foscarnet
posaconazole
isavuconazonium
caspofungin
micafungin
daptomycin
tigecycline
gentamicin
tobramycin
amikacin
colistin
aztreonam
ertapenem
imipenem
cilastatin
ceftazidime
avibactam
cefiderocol
fosfomycin
mesalamine
ursodiol
lactulose
rifaximin
spironolactone
acetazolamide
mannitol
pentoxifylline
cilostazol
nimodipine
levocetirizine
desloratadine
ranitidine
cimetidine
sucralfate
misoprostol
bisacodyl
senna
docusate
polyethylene glycol
simethicone
meclizine
scopolamine
glycopyrrolate
atropine
neostigmine
pyridostigmine
edrophonium
rocuronium
succinylcholine
vecuronium
sugammadex
ketoprofen
nabumetone
etodolac
piroxicam
sulindac
oxaprozin
mefenamic acid
tolmetin
diflunisal
pyrimethamine
leucovorin
folic acid
cyanocobalamin
pyridoxine
thiamine
riboflavin
nicotinamide
niacin
ascorbic acid
ergocalciferol
cholecalciferol
calcitriol
alendronate
risedronate
raloxifene
denosumab
entacapone
benztropine
trihexyphenidyl
perphenazine
fluphenazine
thioridazine
loxapine
asenapine
iloperidone
brexpiprazole
cariprazine
pimavanserin
lumateperone
valbenazine
tetrabenazine
deutetrabenazine
riluzole
edaravone
dalfampridine
amifampridine
fingolimod
teriflunomide
dimethyl fumarate
siponimod
cladribine
ethosuximide
felbamate
rufinamide
clobazam
perampanel
brivaracetam
eslicarbazepine
cenobamate
vigabatrin
tiagabine
primidone
stiripentol
fenfluramine
cannabidiol
dronabinol
flumazenil
chlordiazepoxide
oxazepam
triazolam
clorazepate
flurazepam
zaleplon
suvorexant
ramelteon
melatonin
doxylamine
dextroamphetamine
lisdexamfetamine
guanfacine
naproxen sodium
EOF
sort -u drugs.txt | wc -l
```
output:
```
460
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cat > fetch.py <<'EOF'
import urllib.request,urllib.parse,json,time
names=sorted(set(l.strip() for l in open('drugs.txt') if l.strip()))
out=open('drugmass.tsv','a')
done=set(l.split('\t')[0] for l in open('drugmass.tsv')) if True else set()
for n in names:
    if n in done: continue
    try:
        u="https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/%s/property/MolecularFormula,MonoisotopicMass/JSON"%urllib.parse.quote(n)
        d=json.load(urllib.request.urlopen(u,timeout=20))['PropertyTable']['Properties'][0]
        out.write(f"{n}\t{d['MolecularFormula']}\t{d['MonoisotopicMass']}\n"); out.flush()
    except Exception as e:
        print('fail',n,e)
    time.sleep(0.22)
EOF
touch drugmass.tsv; python fetch.py; wc -l drugmass.tsv
```
output:
```
fail denosumab HTTP Error 404: PUGREST.NotFound
fail enoxaparin HTTP Error 404: PUGREST.NotFound
fail heparin HTTP Error 404: PUGREST.NotFound
fail ivermectin HTTP Error 404: PUGREST.NotFound
fail polyethylene glycol HTTP Error 404: PUGREST.NotFound
fail sucralfate HTTP Error 404: PUGREST.NotFound
454 drugmass.tsv
```
### r16 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cat > screen.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('specs.pkl','rb'))
ms1=[s for s in S if s['lvl']==1]
rts=np.array([s['rt'] for s in ms1])
allmz=np.concatenate([s['mz'] for s in ms1]); allit=np.concatenate([s['it'] for s in ms1])
alls=np.concatenate([np.full(len(s['mz']),i) for i,s in enumerate(ms1)])
o=np.argsort(allmz); allmz,allit,alls=allmz[o],allit[o],alls[o]
def xic(mz,ppm=5):
    a=np.searchsorted(allmz,mz*(1-ppm*1e-6)); b=np.searchsorted(allmz,mz*(1+ppm*1e-6))
    tr=np.zeros(len(ms1)); np.add.at(tr,alls[a:b],allit[a:b]); return tr
H=1.007276
mods={'M':0,'+O':15.9949,'+2O':31.9898,'-CH2':-14.0157,'gluc':176.0321,'O+gluc':192.0270,'sulf':79.9568,'acetyl':42.0106,'-C2H4':-28.0313,'+H2':2.0157,'-CH2+gluc':162.0164,'COOH(+O2-H2)':29.9742}
res=[]
for l in open('drugmass.tsv'):
    n,f,m=l.strip().split('\t'); m=float(m)
    for k,d in mods.items():
        mz=m+d+H
        if mz<150 or mz>1500: continue
        tr=xic(mz); i=tr.argmax()
        if tr[i]>2e5:
            # require peak width: number of scans >20% max within +-0.3min
            w=((tr>0.2*tr[i])&(np.abs(rts-rts[i])<0.5)).sum()
            res.append((tr[i],n,f,k,mz,rts[i],w))
res.sort(reverse=True)
for r in res: print('%.2e %-20s %-14s %-12s %.4f rt=%.2f w=%d'%r)
EOF
python screen.py
```
output:
```
5.71e+07 mdma                 C11H15NO2      -C2H4        166.0863 rt=0.49 w=25
5.71e+07 dextroamphetamine    C9H13N         COOH(+O2-H2) 166.0863 rt=0.49 w=25
5.71e+07 amphetamine          C9H13N         COOH(+O2-H2) 166.0863 rt=0.49 w=25
3.41e+07 morphine             C17H19NO3      M            286.1438 rt=4.61 w=10
3.41e+07 hydromorphone        C17H19NO3      M            286.1438 rt=4.61 w=10
3.41e+07 hydrocodone          C18H21NO3      -CH2         286.1437 rt=4.61 w=10
3.41e+07 diphenhydramine      C17H21NO       COOH(+O2-H2) 286.1438 rt=4.61 w=10
3.41e+07 codeine              C18H21NO3      -CH2         286.1437 rt=4.61 w=10
3.41e+07 atomoxetine          C17H21NO       COOH(+O2-H2) 286.1438 rt=4.61 w=10
2.10e+07 primidone            C12H14N2O2     -CH2         205.0971 rt=0.98 w=98
2.10e+07 melatonin            C13H16N2O2     -C2H4        205.0972 rt=0.98 w=98
1.94e+07 nitrofurantoin       C8H6N4O5       +2O          271.0309 rt=2.46 w=36
1.46e+07 letrozole            C17H11N5       COOH(+O2-H2) 316.0829 rt=0.31 w=6
1.46e+07 chlordiazepoxide     C16H14ClN3O    +O           316.0847 rt=0.31 w=6
1.19e+07 efavirenz            C14H9ClF3NO2   COOH(+O2-H2) 346.0089 rt=10.25 w=9
1.18e+07 gabapentin           C9H17NO2       +2O          204.1230 rt=0.29 w=9
6.62e+06 probenecid           C13H19NO4S     COOH(+O2-H2) 316.0850 rt=0.33 w=5
5.64e+06 triazolam            C17H12Cl2N4    +O           359.0461 rt=0.25 w=3
5.30e+06 allopurinol          C5H4N4O        +2O          169.035
... [12605 more chars in r16.json]
```
### r17 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cd ..; for m in 256.1696 272.1645 242.154 432.2017 464.1915 312.1594 502.2952; do echo "== $m"; python w/ms2at.py $m 0.01; done
```
output:
```
== 256.1696
pmz 256.1699 rt 3.42 167.0858:100 165.0704:2 152.0623:1 166.0786:1 112.2905:0 133.1149:0 53.6732:0 52.7885:0 133.5196:0 143.3218:0 67.9727:0 52.9764:0
== 272.1645
pmz 272.1646 rt 3.56 167.0858:100 88.0763:15 183.0811:3 155.0854:2 88.0812:2 272.1649:1 216.3868:1 165.0705:1 256.2093:1 191.7736:1 61.6977:1 121.0914:1 210.6840:1 100.7885:1 152.0623:1
== 242.154
pmz 242.1541 rt 2.76 91.0548:100 242.1546:38 251.0732:13 102.9949:12 188.5431:12 75.5373:10 87.8919:10 83.2447:10 98.1630:10 142.4277:10 84.9304:9
pmz 242.1542 rt 3.35 167.0859:100 167.0717:5 138.3660:4 54.0714:4 165.0705:4 109.1316:4 178.5478:4 81.2956:3 52.4589:3 61.5754:3 66.2807:3 58.1816:3 68.2714:3 167.0753:3
== 432.2017
pmz 432.2024 rt 3.19 167.0858:100 256.1697:4 167.0712:3 131.0343:3 85.0290:2 131.5529:2 202.1678:2 250.4337:2 68.7092:2 136.6951:2 138.1523:2 97.9925:2 55.8023:1
== 464.1915
pmz 464.1923 rt 3.30 288.1598:100 203.0705:94 137.0599:17 112.0761:4 464.1903:3 175.0751:3 84.0814:2 143.0502:2 171.0432:2 69.0707:2 218.7647:2 218.4486:2 434.4395:2 113.6135:2 67.6565:2
== 312.1594
pmz 312.1597 rt 4.99 227.0705:100 169.0650:53 112.0762:44 312.1596:20 141.0702:19 197.0602:19 199.0756:17 69.0706:13 131.0497:7 84.0814:6 86.0971:6 164.1080:5 161.0599:5 187.0754:3 169.0792:3
== 502.2952
pmz 502.2934 rt 4.96 361.2755:100 81.0703:43 95.0863:39 460.0728:38 224.9212:38 168.8389:38 490.9181:37 179.4306:33 186.2827:33 56.1129:32 79.0550:32 154.4545:32 67.0551:31 77.1855:30 70.8675:30
```
### r18 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/xic.py chlorotheo=215.0330 chlorotheoNa=237.0150; for m in 271.0319 239.0915 166.0975 195.1018 251.1278; do echo "== $m"; python w/ms2at.py $m 0.01 | head -3; done
```
output:
```
chlorotheo 215.033 max 0.00e+00 
chlorotheoNa 237.015 max 0.00e+00 
== 271.0319
pmz 271.0320 rt 2.32 156.0115:100 108.0449:47 92.0501:19 271.0323:10 110.0602:7 68.0501:6 116.0283:4 69.3909:3 280.3293:3 115.6902:3 66.8560:3 69.3793:3 55.4426:3 135.0347:3 79.9766:3
pmz 271.0320 rt 2.57 156.0116:100 108.0449:32 92.0500:16 212.7316:12 62.9076:10 68.6499:9 142.5326:9 85.9368:9 128.0258:9 61.5960:8 67.3331:8 50.7696:8 53.6690:8
== 239.0915
pmz 239.0916 rt 2.80 193.0862:100 179.0705:91 239.0916:27 221.0808:9 165.0545:6 147.0811:3 175.0762:3 105.0705:2 55.0187:2 203.0707:2 133.0650:2 149.0965:2 177.0913:2 161.0600:1 91.0549:1
== 166.0975
pmz 166.0977 rt 5.07 124.0872:100 166.0977:27 120.0814:11 125.0711:7 84.9603:7 84.0448:6 68.9434:5 142.9675:4 118.9439:3 55.3099:3 61.4559:3 54.4526:3 80.1746:3
pmz 166.0978 rt 5.32 124.0873:100 166.0977:26 120.0810:12 68.9435:9 125.0716:8 155.9758:6 142.9675:5 84.9602:4 124.0965:4 84.0450:4 153.4180:3 87.5858:3 102.9492:3 141.8952:3 82.8604:2
pmz 166.0977 rt 5.58 124.0872:100 166.0977:35 120.0811:10 68.9435:10 142.9671:10 155.9749:7 125.0711:7 84.0451:5 84.9384:3 84.9604:3 141.9588:3 137.9641:3 124.7004:3 89.2545:2 64.3396:2
== 195.1018
pmz 195.1018 rt 4.80 167.0705:100 95.0498:97 149.0599:30 123.0808:13 121.0287:10 195.1021:5 139.0392:3 167.0591:1 144.5829:1 154.8948:1 111.3898:1 99.5600:1 135.5007:1 54.8702:1 56.8800:1
== 251.1278
pmz 251.1277 rt 4.05 205.1224:100 149.0599:97 233.1173:72 121.0289:13 269.0096:6 159.9347:6 131.7642:5 183.7222:5 58.0
... [240 more chars in r18.json]
```
### r19 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/xic.py SMZ=271.0318 AcSMZ=313.0424 SMZgluc=447.0639 SMZ_OH=287.0267 SMX=254.0594 AcSMX=296.0700 TMP=291.1452 ; python w/ms2at.py 313.0424 0.01
```
output:
```
SMZ 271.0318 max 1.94e+07 2.46:1.9e+07 2.43:7.9e+06 2.36:7.5e+06 2.38:6.1e+06
AcSMZ 313.0424 max 0.00e+00 
SMZgluc 447.0639 max 2.58e+03 3.04:2.6e+03
SMZ_OH 287.0267 max 0.00e+00 
SMX 254.0594 max 8.59e+02 8.50:8.6e+02 8.52:8.3e+02
AcSMX 296.07 max 0.00e+00 
TMP 291.1452 max 5.97e+03 3.10:6.0e+03 3.09:5.4e+03 3.11:4.5e+03 2.92:3.6e+03
```
### r20 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/xic.py a=166.0975 b=207.1240 c=247.1668 d=230.1400 e=239.0915 f=195.1018 g=584.2633 h=469.389
```
output:
```
a 166.0975 max 2.80e+06 10.20:2.8e+06 10.25:8.7e+05 7.14:6.0e+05 7.14:5.9e+05
b 207.124 max 4.05e+05 10.24:4.1e+05 10.21:3.9e+05 7.14:2.6e+05 7.14:2.4e+05
c 247.1668 max 2.75e+06 10.21:2.8e+06 10.25:4.8e+05 10.29:2.8e+05
d 230.14 max 1.47e+06 10.21:1.5e+06 10.25:3.4e+05 10.29:2.4e+05 7.14:1.0e+05
e 239.0915 max 1.20e+07 2.82:1.2e+07
f 195.1018 max 5.28e+06 4.82:5.3e+06
g 584.2633 max 9.32e+06 7.28:9.3e+06
h 469.389 max 9.96e+06 6.81:1.0e+07 6.91:1.2e+06 6.78:1.0e+06
```
### r21 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/ms2at.py 584.26 0.02; python w/ms2at.py 585.27 0.02; python w/ms2at.py 299.14 0.01; python w/spec.py 7.28 280 700 30
```
output:
```
pmz 585.2717 rt 3.22 299.1402:100 285.1240:52 241.6782:33 180.3258:32 550.6745:30 316.7364:28 74.3255:28 243.9403:27 160.6112:27 124.1246:26 258.5901:26 62.1889:24 65.9280:22
pmz 585.2709 rt 3.99 299.1418:100 285.1243:86 478.6938:23
pmz 585.2713 rt 4.83 299.1393:100 271.1451:4 315.3170:2 589.6597:2 415.4321:2 284.1151:2 230.9466:2 150.9095:2 205.8299:2 55.6093:2 57.6345:1 55.3066:1
pmz 585.2703 rt 7.22 299.1393:100 517.7982:8 566.4375:7 188.9542:6 123.3945:6 91.9467:5 59.7167:5 55.5965:5 71.3937:5 89.9348:5 70.2403:5 55.1202:5 89.2550:5 65.6981:5 68.7133:5
pmz 299.1391 rt 3.59 299.1379:100 216.6175:29 318.5192:25 54.7341:19 101.9393:19 157.3622:19
pmz 299.1393 rt 3.94 299.1391:100 240.1252:26 147.6724:16 225.1034:16 160.0900:16 87.0791:15 174.3838:15 122.6491:15 159.5240:14 62.2578:13 61.4754:13 72.9476:13 174.3660:13 122.4740:13 71.0314:12
pmz 299.1387 rt 7.30 299.1395:100 91.9525:11 98.6152:8 271.1443:8 63.2499:6 75.1168:6 61.1616:6 83.3658:6 256.8985:6 70.6596:5
280.2353 1.93e+05
281.2479 1.73e+05
297.2426 1.62e+05
299.1388 1.11e+06
300.1423 2.22e+05
346.0095 2.86e+05
423.2518 1.47e+05
517.3868 1.37e+05
519.4024 4.70e+05
520.4059 1.58e+05
543.4022 1.78e+05
545.4177 1.38e+05
577.4833 5.95e+05
578.4868 2.51e+05
583.2555 5.82e+05
584.2633 9.32e+06
585.2691 7.26e+06
586.2725 2.21e+06
587.2759 4.35e+05
591.4596 1.78e+05
595.4930 8.84e+05
596.4963 3.86e+05
597.4486 2.14e+05
607.2524 2.84e+05
612.5202 2.42e+05
615.4597 3.65e+05
617.4752 4.62e+06
618.4787 1.82e+06
619.4835 5.10e+0
... [19 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/list.py <<'EOF'
import pickle,numpy as np
F=pickle.load(open('w/feats.pkl','rb'))
S=pickle.load(open('w/specs.pkl','rb'))
ms2=[s for s in S if s['lvl']==2]
F=[f for f in F if 0.8<f[2]<9.8 and f[0]>5e5 and f[1]<1000]
F.sort(reverse=True)
for f in F[:120]:
    c=[s for s in ms2 if abs(s['pmz']-f[1])<0.01 and abs(s['rt']-f[2])<0.3]
    fr=''
    if c:
        s=max(c,key=lambda s:s['it'].max()); o=np.argsort(-s['it'])[:6]; fr=' '.join('%.3f'%s['mz'][i] for i in o)
    print('%.4f rt=%.2f I=%.1e | %s'%(f[1],f[2],f[0],fr))
EOF
python w/list.py
```
output:
```
286.1439 rt=4.61 I=3.4e+07 | 201.055 286.144 135.044 112.076 171.044 143.049
205.0972 rt=0.98 I=2.1e+07 | 188.071 146.060 144.081 118.065 159.092 132.081
271.0319 rt=2.46 I=1.9e+07 | 156.012 108.045 92.050 271.032 110.060 68.050
188.0706 rt=0.98 I=1.7e+07 | 146.060 118.065 188.071 144.081 170.060 143.073
239.0915 rt=2.82 I=1.2e+07 | 193.086 179.070 239.092 221.081 165.054 147.081
469.3890 rt=6.81 I=1.0e+07 | 415.357 97.101 69.071 83.087 81.071 406.016
584.2633 rt=7.28 I=9.3e+06 | 
585.2702 rt=7.28 I=7.3e+06 | 299.139 517.798 566.438 188.954 123.394 91.947
183.1494 rt=3.12 I=6.6e+06 | 72.082 113.964 131.974 57.071 155.974 156.139
287.1473 rt=4.61 I=6.5e+06 | 
195.1018 rt=4.82 I=5.3e+06 | 167.070 95.050 149.060 123.081 121.029 195.102
617.4755 rt=7.28 I=4.6e+06 | 339.250 619.452 488.427 332.338 316.607 91.954
251.1278 rt=4.49 I=4.6e+06 | 209.117 153.055 139.039 135.044 102.004 57.071
491.3717 rt=6.81 I=4.5e+06 | 491.371 54.597 91.950 141.609 130.075 349.235
432.3113 rt=4.31 I=4.4e+06 | 414.302 76.040 321.259 339.269 158.082 175.149
414.3005 rt=4.32 I=4.3e+06 | 76.040 414.301 201.164 339.270 215.180 321.258
163.1137 rt=3.88 I=4.1e+06 | 107.050 135.081 163.112 105.034 84.702
256.1680 rt=3.40 I=3.9e+06 | 167.086 165.070 152.062 166.079 112.291 133.115
223.0964 rt=3.90 I=3.9e+06 | 181.086 163.075 153.055 139.039 71.050 195.102
563.4287 rt=6.89 I=3.8e+06 | 339.250 283.188 109.774 392.510 297.938 563.427
502.2935 rt=5.00 I=3.6e+06 | 361.275 81.070 95.086 460.073 224.921 168.839
526.2
... [5569 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/formula.py 183.1494 228.2072 212.1183 394.0717 463.2331 286.2017 488.2983 2>&1 | awk '{print $1,$2,$4}' | grep -v "P1" | awk '{c[$1]++; if(c[$1]<=5) print}'
```
output:
```
183.1494 C10H18N2O1S0Cl0F0P0 ppm=1.2
228.2072 C12H25N3O1S0Cl0F0P0 ppm=0.7
212.1183 C10H15N0O0S0Cl0F4P0 ppm=0.2
212.1183 C13H13N3O0S0Cl0F0P0 ppm=0.4
212.1183 C8H12N6O0S0Cl0F1P0 ppm=1.3
394.0717 C17H16N1O0S2Cl0F5P0 ppm=-0.0
394.0717 C18H17N0O8S1Cl0F0P0 ppm=0.0
394.0717 C17H11N7O3S1Cl0F0P0 ppm=0.0
394.0717 C14H13N4O3S1Cl0F4P0 ppm=-0.1
394.0717 C20H14N4O0S2Cl0F1P0 ppm=0.1
463.2331 C16H36N6O3S2Cl0F2P0 ppm=-0.0
463.2331 C22H37N1O7S0Cl1F0P0 ppm=-0.1
463.2331 C18H33N5O2S0Cl1F4P0 ppm=-0.1
463.2331 C17H36N4O7S0Cl1F1P0 ppm=0.4
286.2017 C15H27N1O4S0Cl0F0P0 ppm=1.5
488.2983 C28H46N0O1S0Cl2F1P0 ppm=0.1
488.2983 C26H40N1O4S0Cl0F3P0 ppm=0.2
488.2983 C32H41N1O1S1Cl0F0P0 ppm=0.3
488.2983 C24H43N5O0S1Cl1F1P0 ppm=-0.3
488.2983 C22H46N1O8S0Cl1F0P0 ppm=-0.4
```
### r24 (ok=True)
```
cd $SHELDON_WORKSPACE; for m in 212.1183 183.1494 228.2072 156.1385 394.0717; do echo "== $m"; python w/ms2at.py $m 0.01 | head -3; done
```
output:
```
== 212.1183
pmz 212.1183 rt 2.41 212.1184:100 119.0607:35 94.0656:23 195.0925:12 212.1482:3 71.6943:3 132.5531:3 106.3002:2 152.2552:2 54.5830:2
== 183.1494
pmz 183.1495 rt 3.09 72.0815:100 113.9641:25 131.9744:8 57.0707:8 155.9744:5 156.1387:4 141.9593:4 132.9592:4 72.9379:3 159.9693:3 90.9484:2 114.9489:2 183.1504:1 55.0550:1 177.9571:1
== 228.2072
pmz 228.2072 rt 3.11 72.0816:100 183.1501:40 156.1389:34 228.2320:15 218.2317:12 77.8610:12 231.9114:10 87.5902:10 69.0615:9 139.5072:9 51.7140:9 54.2673:8 54.8715:8
== 156.1385
pmz 156.1385 rt 3.10 72.0815:100 57.0708:16 55.0551:2 57.0581:1 109.8659:1 57.0736:1 94.9867:1 99.7182:1 66.6167:0 50.2693:0 57.0731:0
== 394.0717
pmz 394.0717 rt 4.90 171.0588:100 394.0720:45 125.0712:27 97.0767:19 348.0840:8 100.0220:7 376.0175:3 180.6182:3 61.7994:3 97.4351:3 370.6554:3 61.6119:3 85.0768:3 65.8199:2
```
### r25 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/cl.py <<'EOF'
import pickle,numpy as np
F=pickle.load(open('w/feats.pkl','rb'))
F=[f for f in F if 0.5<f[2]<9.9 and f[0]>2e5]
arr=np.array([(f[1],f[2],f[0]) for f in F])
for mz,rt,I in arr:
    m=(np.abs(arr[:,0]-(mz+1.99705))<0.003)&(np.abs(arr[:,1]-rt)<0.05)
    if m.any():
        r=arr[m][0][2]/I
        if 0.2<r<0.8: print('%.4f rt=%.2f I=%.1e ratio=%.2f'%(mz,rt,I,r))
EOF
python w/cl.py
```
output:
```
190.0030 rt=6.43 I=6.5e+05 ratio=0.40
337.1656 rt=6.53 I=1.3e+06 ratio=0.39
358.2441 rt=6.43 I=8.8e+05 ratio=0.39
380.2100 rt=6.89 I=5.3e+05 ratio=0.43
395.2208 rt=6.81 I=8.8e+05 ratio=0.39
563.0385 rt=2.46 I=1.1e+06 ratio=0.21
1009.7715 rt=3.76 I=1.2e+06 ratio=0.69
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/formula.py 337.1656 190.0030 358.2441 395.2208 2>&1 | grep -E "Cl[12]|S[12]" | grep -v P1 | head -30; python w/ms2at.py 337.1656 0.01; python w/xic.py a=337.1656 b=339.1627 c=339.1690
```
output:
```
337.1656 C19H28N0O1S2Cl0F0P0 dbe=6.0 ppm=0.5
337.1656 C16H24N2O0S0Cl1F3P0 dbe=4.0 ppm=0.9
337.1656 C16H31N1O0S2Cl1F0P0 dbe=1.5 ppm=-1.0
337.1656 C11H24N6O4S1Cl0F0P0 dbe=3.0 ppm=1.0
337.1656 C14H27N3O1S2Cl0F1P0 dbe=2.5 ppm=1.1
190.003 C3H3N5O3S1Cl0F0P0 dbe=5.0 ppm=0.3
190.003 C6H6N2O0S2Cl0F1P0 dbe=4.5 ppm=0.4
190.003 C4H9N1O3S0Cl2F0P0 dbe=0.0 ppm=-1.2
190.003 C7H6N0O4S0Cl1F0P0 dbe=4.5 ppm=1.4
190.003 C1H5N5O0S2Cl0F2P0 dbe=1.0 ppm=1.5
190.003 C0H6N6O2S1Cl1F0P0 dbe=0.5 ppm=-2.2
358.2441 C22H33N2O0S1Cl0F0P0 dbe=7.5 ppm=1.1
358.2441 C14H33N5O1S1Cl0F2P0 dbe=0.0 ppm=-1.6
358.2441 C17H32N5O0S1Cl0F1P0 dbe=4.0 ppm=1.6
358.2441 C19H34N2O1S1Cl0F1P0 dbe=3.5 ppm=-2.1
358.2441 C21H35N0O1S0Cl1F1P0 dbe=3.5 ppm=2.2
358.2441 C16H34N3O1S0Cl1F2P0 dbe=0.0 ppm=2.7
395.2208 C20H31N4O2S0Cl1F0P0 dbe=7.0 ppm=-0.1
395.2208 C15H30N7O2S0Cl1F1P0 dbe=3.5 ppm=0.4
395.2208 C17H34N2O6S1Cl0F0P0 dbe=2.0 ppm=-0.6
395.2208 C13H30N6O1S1Cl0F4P0 dbe=0.0 ppm=-0.7
395.2208 C20H39N0O1S2Cl1F0P0 dbe=1.0 ppm=1.1
pmz 337.1675 rt 6.56 189.0066:100 185.0105:77 128.4284:73 260.4714:67 159.7689:67 60.5625:63 113.9180:62 84.0645:61 178.1558:59 185.1000:59 136.5097:57 142.0850:55 53.3934:54 68.9909:50 154.3978:49
a 337.1656 max 7.08e+04 6.56:7.1e+04 6.60:3.6e+04 6.61:2.6e+04 6.63:1.8e+04
b 339.1627 max 5.23e+05 6.53:5.2e+05
c 339.169 max 4.65e+03 6.28:4.7e+03
```
### r27 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/xic.py hippurate=180.0655 LPC16=496.3398 PC34_1=760.5851 LPC18_2=520.3398 bilirubin=585.2708 carnitine=162.1125 acetylcarn=204.1230 DPH_didesmethyl=228.1383 DMAA_Na=265.0835 DMAA=243.1016 benzhydrol=167.0855 cortisol=363.2166 indoxylsulfate=214.0169
```
output:
```
hippurate 180.0655 max 3.18e+05 1.61:3.2e+05 1.63:3.0e+05 1.63:2.8e+05 1.65:2.7e+05
LPC16 496.3398 max 6.82e+05 5.19:6.8e+05 5.22:1.6e+05 5.11:1.2e+05 5.12:8.3e+04
PC34_1 760.5851 max 7.87e+04 6.80:7.9e+04 6.89:5.1e+04 6.52:4.8e+04 6.48:4.6e+04
LPC18_2 520.3398 max 5.13e+05 5.03:5.1e+05 4.96:1.2e+05
bilirubin 585.2708 max 7.26e+06 7.28:7.3e+06 3.96:2.3e+06 4.84:4.7e+05 3.20:4.2e+05
carnitine 162.1125 max 2.43e+07 0.25:2.4e+07 0.29:2.4e+07
acetylcarn 204.123 max 1.18e+07 0.29:1.2e+07 0.25:1.1e+07 0.33:6.0e+06
DPH_didesmethyl 228.1383 max 5.72e+03 3.18:5.7e+03 3.16:5.2e+03 3.24:5.0e+03 3.26:2.8e+03
DMAA_Na 265.0835 max 1.13e+05 4.29:1.1e+05 0.36:2.8e+04 0.42:2.3e+04 0.39:1.6e+04
DMAA 243.1016 max 1.64e+04 3.66:1.6e+04 3.19:4.7e+03 3.20:4.4e+03 4.91:3.5e+03
benzhydrol 167.0855 max 3.98e+06 4.29:4.0e+06 3.40:3.0e+06 3.33:1.3e+06 3.32:8.8e+05
cortisol 363.2166 max 8.18e+05 3.43:8.2e+05 3.21:9.9e+04
indoxylsulfate 214.0169 max 1.03e+04 0.67:1.0e+04 0.61:9.0e+03 0.74:8.9e+03 0.58:7.4e+03
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE; python w/xic.py phenazopyridine=214.1087 PAP_OH=230.1036 oxytetracycline=461.1554 tetracycline=445.1605 trimethoprim=291.1452 methenamine=141.1135 nitrofurantoin=239.0411
```
output:
```
phenazopyridine 214.1087 max 1.94e+04 10.29:1.9e+04 10.20:1.4e+04 6.15:1.2e+04 6.16:1.1e+04
PAP_OH 230.1036 max 1.01e+04 10.20:1.0e+04 6.81:5.7e+03 6.53:5.6e+03 6.24:5.2e+03
oxytetracycline 461.1554 max 0.00e+00 
tetracycline 445.1605 max 3.63e+03 3.29:3.6e+03
trimethoprim 291.1452 max 5.97e+03 3.10:6.0e+03 3.09:5.4e+03 3.11:4.5e+03 2.92:3.6e+03
methenamine 141.1135 max 0.00e+00 
nitrofurantoin 239.0411 max 0.00e+00
```
### r29 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > w/area.py <<'EOF'
import pickle,numpy as np,sys
S=pickle.load(open('w/specs.pkl','rb'))
ms1=[s for s in S if s['lvl']==1]; rts=np.array([s['rt'] for s in ms1])
for a in sys.argv[1:]:
    n,mz,rt=a.split(':'); mz=float(mz); rt=float(rt)
    tr=np.array([s['it'][np.abs(s['mz']-mz)<mz*5e-6].sum() for s in ms1])
    m=np.abs(rts-rt)<0.25
    area=np.trapz(tr[m],rts[m]*60)
    print(n,'%.2e'%area, 'fwhm scans',(tr[m]>0.5*tr[m].max()).sum())
EOF
python w/area.py SMZ:271.0318:2.46 SMZNa:293.0138:2.46 DPH:256.1696:3.40 DPHox:272.1645:3.55 DPHdm:242.1539:3.34 DPHg:432.2017:3.18 DMAA167:167.0855:4.29 DMAANa:265.0835:4.29
```
output:
```
[stderr]
Traceback (most recent call last):
  File "/work/sheldon/runs/biomysterybench__direct__full__exp098__4de9da9d7d/workspace/hb048/w/area.py", line 8, in <module>
    area=np.trapz(tr[m],rts[m]*60)
         ^^^^^^^^
  File "/usr/local/bio/lib/python3.12/site-packages/numpy/__init__.py", line 769, in __getattr__
    raise AttributeError(f"module {__name__!r} has no attribute {attr!r}")
AttributeError: module 'numpy' has no attribute 'trapz'. Did you mean: 'trace'?
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; sed -i 's/np.trapz/np.trapezoid/' w/area.py; python w/area.py SMZ:271.0318:2.46 SMZNa:293.0138:2.46 DPH:256.1696:3.40 DPHox:272.1645:3.55 DPHdm:242.1539:3.34 DPHg:432.2017:3.18 DMAA167:167.0855:4.29 DMAANa:265.0835:4.29 piperine:286.1438:4.61
```
output:
```
SMZ 7.28e+07 fwhm scans 7
SMZNa 4.37e+06 fwhm scans 7
DPH 6.36e+06 fwhm scans 6
DPHox 2.13e+06 fwhm scans 8
DPHdm 7.13e+05 fwhm scans 7
DPHg 1.51e+06 fwhm scans 5
DMAA167 5.63e+06 fwhm scans 2
DMAANa 1.28e+05 fwhm scans 1
piperine 6.67e+07 fwhm scans 2
```

## Final answer
I identified two drugs in this sample. My answer is **sulfamethizole**, but it isn't certain: diphenhydramine is also clearly present and could be the intended answer.

**Sulfamethizole (strongest drug signal, about 10× diphenhydramine by peak area)**
- There is a large peak at 2.46 min: m/z 271.0319 is the protonated molecule (written [M+H]⁺ below). It matches sulfamethizole's formula, C9H10N4O2S2, within 0.4 ppm.
- The same peak also appears as sodium adducts, singly and as a sodium-bound pair of molecules (m/z 293.014 and 563.039). That points to a high concentration.
- Fragmentation confirms the structure. It gives the standard sulfonamide fragments (m/z 156.012, 108.045 and 92.050). It also gives m/z 116.028, which matches the protonated aminomethylthiadiazole part of sulfamethizole.
- No acetylated or glucuronide forms were found. That fits sulfamethizole, which is mostly excreted unchanged.
- I found no other sulfonamide, and no ingredients of combination products such as phenazopyridine or oxytetracycline.

**Diphenhydramine (also present, with a full set of metabolites)**
- The parent drug is at 3.40 min (m/z 256.170) and fragments to m/z 167.086, the typical diphenhydramine fragment.
- Its usual metabolites are there too:
  - N-desmethyl form (m/z 242.154)
  - N-oxide (m/z 272.165)
  - N-glucuronide (m/z 432.202)
  - diphenylmethoxyacetic acid, seen as m/z 167 plus its sodium adduct at 4.29 min
- This shows the patient really took it. However, it is a common over-the-counter drug, so it may be a co-medication.

I chose sulfamethizole because it is the most abundant drug in the run and is far less likely to be incidental. If the question is about a drug recognised mainly through its metabolites, diphenhydramine fits better.

**Other strong peaks I ruled out**
- m/z 286.144 is piperine from food. It fragments to m/z 201.055 and 135.044, so it is not morphine or another opioid of the same mass.
- m/z 585.27 is bilirubin.
- The signals late in the run and at high m/z around 3.8 min look like background or noise.

**sulfamethizole**

## Files the agent left in its workspace
- w/area.py (426 B)
- w/cl.py (362 B)
- w/drugmass.tsv (16160 B)
- w/drugs.txt (5446 B)
- w/feat.py (883 B)
- w/feats.pkl (1402500 B)
- w/fetch.py (669 B)
- w/formula.py (957 B)
- w/list.py (508 B)
- w/ms2.py (364 B)
- w/ms2at.py (366 B)
- w/parse.py (655 B)
- w/screen.py (1248 B)
- w/spec.py (363 B)
- w/specs.pkl (40996559 B)
- w/xic.py (583 B)
