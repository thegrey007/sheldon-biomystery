# sheldon / hb048
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/hb048.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb048/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/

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
drwxr-xr-x 4 root root 128 Nov  2  2026 .
drwx------ 3 root root  60 Nov  2 01:27 ..
drwxr-xr-x 3 root root  96 Nov  2  2026 .home
lrwxr-xr-x 1 root root  68 Nov  2 01:27 data_scrubbed.mzML -> /work/sheldon/data/biomysterybench/problems/hb048/data_scrubbed.mzML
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
... [1852 more chars in r1.json]
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 -c "import pyteomics, numpy; print('ok')" 2>&1; grep -c "<spectrum " data_scrubbed.mzML; grep -o 'name="[a-z ]*polarity[a-z ]*"\|ms level" value="[0-9]"' data_scrubbed.mzML | sort | uniq -c; grep -o 'name="scan start time" value="[0-9.]*"' data_scrubbed.mzML | tail -1
```
output:
```
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'pyteomics'
4212
   4212 ms level" value="1"
   1009 ms level" value="2"
name="scan start time" value="11.001452"
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/venv; python3 -m venv .home/venv 2>&1|tail -1; .home/venv/bin/pip -q install pyteomics numpy lxml 2>&1|tail -2; grep -o 'positive scan\|negative scan' data_scrubbed.mzML | sort | uniq -c; grep -o 'name="selected ion m/z" value="[0-9.]*"' data_scrubbed.mzML | head -3
```
output:
```
[notice] A new release of pip is available: 25.0.1 -> 26.2.2
[notice] To update, run: python3 -m pip install --upgrade pip
   4212 positive scan
name="selected ion m/z" value="346.00977622669"
name="selected ion m/z" value="158.961533549848"
name="selected ion m/z" value="391.284798822524"
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/ms2.py <<'EOF'
from pyteomics import mzml
import numpy as np, collections
rows=[]
for s in mzml.MzML('data_scrubbed.mzML'):
    if s.get('ms level')==2:
        p=s['precursorList']['precursor'][0]['selectedIonList']['selectedIon'][0]
        mz=p['selected ion m/z']; rt=s['scanList']['scan'][0]['scan start time']
        I=s['intensity array']; M=s['mz array']
        o=np.argsort(I)[::-1][:6]
        rows.append((mz,float(rt),p.get('peak intensity',0),[(round(M[i],4),int(I[i])) for i in o]))
import pickle; pickle.dump(rows,open('.home/ms2.pkl','wb'))
# group by precursor ~0.01
g=collections.defaultdict(list)
for r in rows: g[round(r[0],2)].append(r)
for k,v in sorted(g.items(), key=lambda kv:-max(x[2] for x in kv[1]))[:80]:
    b=max(v,key=lambda x:x[2])
    print(f"{b[0]:.4f} n={len(v)} rt={b[1]:.2f} I={b[2]:.2e} frags={b[3][:5]}")
EOF
.home/venv/bin/python .home/ms2.py
```
output:
```
[stderr]
Traceback (most recent call last):
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/ms2.py", line 4, in <module>
    for s in mzml.MzML('data_scrubbed.mzML'):
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/mzml.py", line 139, in __init__
    super(MzML, self).__init__(*args, **kwargs)
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/auxiliary/utils.py", line 147, in __init__
    super(ArrayConversionMixin, self).__init__(*args, **kwargs)
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/xml.py", line 782, in __init__
    raise PyteomicsError('Parsing PSI formats requires `psims`.')
pyteomics.auxiliary.structures.PyteomicsError: Pyteomics error, message: 'Parsing PSI formats requires `psims`.'
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/parse.py <<'EOF'
from lxml import etree
import numpy as np, base64, zlib, pickle
ns='{UNK}'
out=[]
for ev,el in etree.iterparse('data_scrubbed.mzML',tag=ns+'spectrum'):
    d={}
    for c in el.iter(ns+'cvParam'):
        d.setdefault(c.get('name'),c.get('value'))
    arrs=[]
    for b in el.iter(ns+'binaryDataArray'):
        names=[c.get('name') for c in b.iter(ns+'cvParam')]
        raw=base64.b64decode(b.find(ns+'binary').text or '')
        if 'zlib compression' in names: raw=zlib.decompress(raw)
        dt=np.float64 if '64-bit float' in names else np.float32
        arrs.append((('mz' if 'm/z array' in names else 'int'),np.frombuffer(raw,dt)))
    a=dict(arrs)
    out.append(dict(ms=int(d.get('ms level',1)),rt=float(d.get('scan start time',0)),pmz=float(d['selected ion m/z']) if 'selected ion m/z' in d else None,pint=float(d.get('peak intensity',0) or 0),mz=a.get('mz'),i=a.get('int')))
    el.clear()
pickle.dump(out,open('.home/spec.pkl','wb'))
print(len(out),sum(s['ms']==2 for s in out))
EOF
.home/venv/bin/python .home/parse.py
```
output:
```
4212 1009
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/ms2.py <<'EOF'
import pickle,numpy as np,collections
S=pickle.load(open('.home/spec.pkl','rb'))
rows=[s for s in S if s['ms']==2]
g=collections.defaultdict(list)
for r in rows: g[round(r['pmz'],2)].append(r)
for k,v in sorted(g.items(), key=lambda kv:-max(x['pint'] for x in kv[1]))[:70]:
    b=max(v,key=lambda x:x['pint'])
    o=np.argsort(b['i'])[::-1][:5]
    print(f"{b['pmz']:.4f} n={len(v)} rt={b['rt']:.2f} I={b['pint']:.1e} ",[(round(float(b['mz'][j]),3),int(b['i'][j]/b['i'][o[0]]*100)) for j in o])
EOF
.home/venv/bin/python .home/ms2.py
```
output:
```
286.1439 n=1 rt=4.62 I=4.2e+07  [(201.055, 100), (286.144, 75), (135.044, 18), (112.076, 6), (171.044, 5)]
293.0979 n=18 rt=0.47 I=3.1e+07  [(160.061, 100), (132.066, 75), (86.061, 8), (293.098, 7), (114.055, 7)]
162.1125 n=1 rt=0.30 I=1.7e+07  [(162.113, 100), (103.039, 28), (60.082, 20), (102.092, 7), (85.029, 7)]
188.0706 n=4 rt=0.97 I=1.4e+07  [(146.06, 100), (118.065, 24), (188.071, 22), (144.081, 18), (170.06, 6)]
346.0100 n=32 rt=10.27 I=1.4e+07  [(112.1, 100), (302.02, 28), (70.066, 18), (217.027, 16), (172.03, 9)]
203.0528 n=3 rt=0.23 I=1.2e+07  [(203.053, 100), (82.946, 3), (80.949, 2), (143.032, 0), (221.064, 0)]
205.0972 n=3 rt=0.95 I=1.2e+07  [(188.071, 100), (146.06, 94), (144.081, 15), (118.065, 11), (159.092, 9)]
204.1232 n=1 rt=0.35 I=1.0e+07  [(85.029, 100), (204.123, 34), (60.082, 14), (145.05, 12), (144.102, 3)]
182.9854 n=19 rt=10.37 I=1.0e+07  [(113.964, 100), (131.974, 27), (141.959, 17), (72.938, 12), (159.969, 10)]
215.0163 n=1 rt=0.36 I=9.5e+06  [(215.016, 100), (72.082, 20), (215.176, 4), (70.066, 3), (88.585, 2)]
331.0550 n=1 rt=0.32 I=9.5e+06  [(331.053, 100), (287.055, 38), (225.055, 32), (243.065, 25), (269.045, 17)]
315.0798 n=14 rt=0.49 I=7.8e+06  [(315.08, 100), (182.042, 8), (257.075, 4), (239.064, 1), (154.011, 0)]
158.9616 n=14 rt=10.46 I=7.1e+06  [(128.951, 100), (55.935, 81), (135.946, 47), (146.962, 33), (107.951, 22)]
219.0268 n=1 rt=0.28 I=6.6e+06  [(82.946, 100), (130.123, 27), (90.977, 26), (85.029, 25), (219.084, 10)]
359.0443 n=1 
... [5978 more chars in r6.json]
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/screen.py <<'EOF'
import pickle,numpy as np,re
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
mass={'C':12.0,'H':1.0078250319,'N':14.0030740052,'O':15.9949146221,'S':31.97207069,'Cl':34.96885271,'F':18.99840320,'P':30.97376151,'Br':78.9183376,'I':126.904468}
def mono(f): return sum(mass[e]*(int(n) if n else 1) for e,n in re.findall(r'([A-Z][a-z]?)(\d*)',f))
drugs=dict(l.split(':') for l in open('.home/drugs.txt').read().split() )
def xic(mz,ppm=5):
    rt=[];I=[]
    for s in M1:
        m=s['mz'];i=s['i']
        if m is None or len(m)==0: continue
        lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)])
        I.append(i[lo:hi].sum());rt.append(s['rt'])
    return np.array(rt),np.array(I)
res=[]
for n,f in drugs.items():
    mz=mono(f)+1.00727646
    rt,I=xic(mz)
    if I.max()>0:
        k=I.argmax(); res.append((I.max(),n,f,round(mz,4),round(rt[k],2),int((I>I.max()*0.1).sum())))
for r in sorted(res,reverse=True)[:60]: print(f"{r[0]:.2e}",*r[1:])
EOF
cat > .home/drugs.txt <<'EOF'
diphenhydramine:C17H21NO nordiphenhydramine:C16H19NO dinordiphenhydramine:C15H17NO diphenhydramineNoxide:C17H21NO2 diphenylmethoxyaceticacid:C15H14O3 benzhydrol:C13H12O chlorotheophylline:C7H7ClN4O2 orphenadrine:C18H23NO
acetaminophen:C8H9NO2 APAPsulfate:C8H9NO5S APAPgluc:C14H17NO8 APAPcys:C11H14N2O4S APAPNAC:C13H16N2O5S ibuprofen:C13H18O2 caffeine:C8H10N4O2 paraxanthine:C7H8N4O2 theophylline:C7H8N4O2 methylxanthine:C6H6N4O2
metformin:C4H11N5 atenolol:C14H22N2O3 metoprolol:C15H25NO3 propranolol:C16H21NO2 carvedilol:C24H26N2O4 lisinopril:C21H31N3O5 enalapril:C20H28N2O5 losartan:C22H23ClN6O valsartan:C24H29N5O3 amlodipine:C20H25ClN2O5 nifedipine:C17H18N2O6 hydrochlorothiazide:C7H8ClN3O4S2 furosemide:C12H11ClN2O5S
atorvastatin:C33H35FN2O5 simvastatin:C25H38O5 rosuvastatin:C22H28FN3O6S omeprazole:C17H19N3O3S pantoprazole:C16H15F2N3O4S ranitidine:C13H22N4O3S famotidine:C8H15N7O2S3 cimetidine:C10H16N6S
sertraline:C17H17Cl2N fluoxetine:C17H18F3NO norfluoxetine:C16H16F3NO citalopram:C20H21FN2O escitalopram:C20H21FN2O paroxetine:C19H20FNO3 venlafaxine:C17H27NO2 desvenlafaxine:C16H25NO2 bupropion:C13H18ClNO hydroxybupropion:C13H18ClNO2 trazodone:C19H22ClN5O mirtazapine:C17H19N3 amitriptyline:C20H23N nortriptyline:C19H21N duloxetine:C18H19NOS
quetiapine:C21H25N3O2S olanzapine:C17H20N4S risperidone:C23H27FN4O2 aripiprazole:C23H27Cl2N3O2 haloperidol:C21H23ClFNO2 clozapine:C18H19ClN4 lamotrigine:C9H7Cl2N5 carbamazepine:C15H12N2O CBZepoxide:C15H12N2O2 levetiracetam:C8H14N2O2 gabapentin:C9H17NO2 pregabalin:C8H17NO2 topiramate:C12H21NO8S phenytoin:C15H12N2O2 valproate:C8H16O2 lithium:Li
morphine:C17H19NO3 codeine:C18H21NO3 oxycodone:C18H21NO4 hydrocodone:C18H21NO3 tramadol:C16H25NO2 Odesmethyltramadol:C15H23NO2 fentanyl:C22H28N2O norfentanyl:C14H20N2O methadone:C21H27NO EDDP:C20H23N buprenorphine:C29H41NO4 naloxone:C19H21NO4 naltrexone:C20H23NO4 cocaine:C17H21NO4 benzoylecgonine:C16H19NO4 amphetamine:C9H13N methamphetamine:C10H15N MDMA:C11H15NO2 THC:C21H30O2 THCCOOH:C21H28O4 nicotine:C10H14N2 cotinine:C10H12N2O hydroxycotinine:C10H12N2O2
diazepam:C16H13ClN2O nordiazepam:C15H11ClN2O oxazepam:C15H11ClN2O2 lorazepam:C15H10Cl2N2O2 alprazolam:C17H13ClN4 clonazepam:C15H10ClN3O3 midazolam:C18H13ClFN3 zolpidem:C19H21N3O
cetirizine:C21H25ClN2O3 loratadine:C22H23ClN2O2 desloratadine:C19H19ClN2 fexofenadine:C32H39NO4 hydroxyzine:C21H27ClN2O2 chlorpheniramine:C16H19ClN2 promethazine:C17H20N2S doxylamine:C17H22N2O dextromethorphan:C18H25NO dextrorphan:C17H23NO guaifenesin:C10H14O4 pseudoephedrine:C10H15NO phenylephrine:C9H13NO2 ondansetron:C18H19N3O metoclopramide:C14H22ClN3O2 loperamide:C29H33ClN2O2
amoxicillin:C16H19N3O5S ampicillin:C16H19N3O4S cephalexin:C16H17N3O4S ciprofloxacin:C17H18FN3O3 levofloxacin:C18H20FN3O4 sulfamethoxazole:C10H11N3O3S acetylSMX:C12H13N3O4S trimethoprim:C14H18N4O3 metronidazole:C6H9N3O3 azithromycin:C38H72N2O12 clarithromycin:C38H69NO13 erythromycin:C37H67NO13 doxycycline:C22H24N2O8 vancomycin:C66H75Cl2N9O24 linezolid:C16H20FN3O4 fluconazole:C13H12F2N6O acyclovir:C8H11N5O3 valacyclovir:C13H20N6O4 oseltamivir:C16H28N2O4 hydroxychloroquine:C18H26ClN3O chloroquine:C18H26ClN3 nitrofurantoin:C8H6N4O5 clindamycin:C18H33ClN2O5S
prednisone:C21H26O5 prednisolone:C21H28O5 dexamethasone:C22H29FO5 hydrocortisone:C21H30O5 methotrexate:C20H22N8O5 tamoxifen:C26H29NO warfarin:C19H16O4 apixaban:C25H25N5O4 rivaroxaban:C19H18ClN3O5S clopidogrel:C16H16ClNO2S aspirin:C9H8O4 salicylicacid:C7H6O3 salicyluricacid:C9H9NO4 naproxen:C14H14O3 diclofenac:C14H11Cl2NO2 celecoxib:C17H14F3N3O2S allopurinol:C5H4N4O oxypurinol:C5H4N4O2 levothyroxine:C15H11I4NO4 sitagliptin:C16H15F6N5O glipizide:C21H27N5O4S glyburide:C23H28ClN3O5S pioglitazone:C19H20N2O3S empagliflozin:C23H27ClO7 tamsulosin:C20H28N2O5S finasteride:C23H36N2O2 sildenafil:C22H30N6O4S montelukast:C35H36ClNO3S lidocaine:C14H22N2O MEGX:C12H18N2O ketamine:C13H16ClNO norketamine:C12H14ClNO propofol:C12H18O mycophenolicacid:C17H20O6 tacrolimus:C44H69NO12 cyclosporine:C62H111N11O12 meprobamate:C9H18N2O4 methocarbamol:C11H15NO5 cyclobenzaprine:C20H21N baclofen:C10H12ClNO2 tizanidine:C9H8ClN5S donepezil:C24H29NO3 memantine:C12H21N ropinirole:C16H24N2O levodopa:C9H11NO4 carbidopa:C10H14N2O4 benztropine:C21H25NO piperine:C17H19NO3 primidone:C12H14N2O2 phenobarbital:C12H12N2O3 oxcarbazepine:C15H12N2O2 MHD:C15H14N2O2 zonisamide:C8H8N2O3S lacosamide:C13H18N2O3 buspirone:C21H31N5O2 hydroxyhydrochloro:C18H26ClN3O2 emtricitabine:C8H10FN3O3S tenofovir:C9H14N5O4P lamivudine:C8H11N3O3S efavirenz:C14H9ClF3NO2 dolutegravir:C20H19F2N3O5 raltegravir:C20H21FN6O5 abacavir:C14H18N6O zidovudine:C10H13N5O4 ritonavir:C37H48N6O5S2 darunavir:C27H37N3O7S isoniazid:C6H7N3O acetylisoniazid:C8H9N3O2 rifampicin:C43H58N4O12 pyrazinamide:C5H5N3O ethambutol:C10H24N2O2 mesalamine:C7H7NO3 acetylmesalamine:C9H9NO4 sulfasalazine:C18H14N4O5S sulfapyridine:C11H11N3O2S acetylsulfapyridine:C13H13N3O3S verapamil:C27H38N2O4 diltiazem:C22H26N2O4S labetalol:C19H24N2O3 clonidine:C9H9Cl2N3 spironolactone:C24H32O4S canrenone:C22H28O3 digoxin:C41H64O14 amiodarone:C25H29I2NO3 flecainide:C17H20F6N2O3 sotalol:C12H20N2O3S quinine:C20H24N2O2 primaquine:C15H21N3O mefloquine:C17H16F6N2O ivermectin:C48H74O14 albendazole:C12H15N3O2S praziquantel:C19H24N2O2
EOF
.home/venv/bin/python .home/screen.py
```
output:
```
[stderr]
Traceback (most recent call last):
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/screen.py", line 17, in <module>
    mz=mono(f)+1.00727646
       ^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/screen.py", line 5, in mono
    def mono(f): return sum(mass[e]*(int(n) if n else 1) for e,n in re.findall(r'([A-Z][a-z]?)(\d*)',f))
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/screen.py", line 5, in <genexpr>
    def mono(f): return sum(mass[e]*(int(n) if n else 1) for e,n in re.findall(r'([A-Z][a-z]?)(\d*)',f))
                            ~~~~^^^
KeyError: 'Li'
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE; sed -i 's/ lithium:Li//' .home/drugs.txt; .home/venv/bin/python .home/screen.py
```
output:
```
3.41e+07 piperine C17H19NO3 286.1438 4.61 18
3.41e+07 morphine C17H19NO3 286.1438 4.61 18
3.86e+06 diphenhydramine C17H21NO 256.1696 3.4 12
3.57e+06 fexofenadine C32H39NO4 502.2952 5.0 7
1.67e+06 diphenhydramineNoxide C17H21NO2 272.1645 3.55 16
8.18e+05 hydrocortisone C21H30O5 363.2166 3.43 9
8.13e+05 cyclosporine C62H111N11O12 1202.8486 3.79 3
7.82e+05 vancomycin C66H75Cl2N9O24 1448.4375 3.78 3
5.63e+05 levothyroxine C15H11I4NO4 777.694 3.88 7
5.04e+05 nordiphenhydramine C16H19NO 242.1539 3.33 18
3.67e+05 pregabalin C8H17NO2 160.1332 0.25 45
3.17e+05 cotinine C10H12N2O 177.1022 0.46 23
2.26e+05 propofol C12H18O 179.143 7.14 63
2.21e+05 prednisolone C21H28O5 361.201 3.47 8
1.51e+05 nordiazepam C15H11ClN2O 271.0633 2.46 40
1.51e+05 hydroxyhydrochloro C18H26ClN3O2 352.1786 6.4 9
1.45e+05 theophylline C7H8N4O2 181.072 0.64 140
1.45e+05 paraxanthine C7H8N4O2 181.072 0.64 140
1.37e+05 ibuprofen C13H18O2 207.138 3.59 34
1.20e+05 MDMA C11H15NO2 194.1176 4.61 438
8.10e+04 naloxone C19H21NO4 328.1543 4.02 28
7.26e+04 methamphetamine C10H15N 150.1277 10.2 6
6.61e+04 metronidazole C6H9N3O3 172.0717 7.14 1590
6.42e+04 nicotine C10H14N2 163.123 10.2 5
6.29e+04 guaifenesin C10H14O4 199.0965 2.84 103
5.39e+04 chlorpheniramine C16H19ClN2 275.131 4.92 14
5.33e+04 aspirin C9H8O4 181.0495 6.43 5
5.30e+04 oxypurinol C5H4N4O2 153.0407 0.34 3
5.27e+04 zidovudine C10H13N5O4 268.104 0.36 2
4.89e+04 caffeine C8H10N4O2 195.0877 2.03 731
4.59e+04 methylxanthine C6H6N4O2 167.0564 2.72 28
3.88e+04 simvas
... [1367 more chars in r8.json]
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/chk.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M2=[s for s in S if s['ms']==2]
M1=[s for s in S if s['ms']==1]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
for name,mz in [('fexo',502.2952),('terfenadine',472.3210),('fexo-H2O',484.2846),('dph',256.1696),('dphNO',272.1645),('nordph',242.1539),('dph+O',272.1645),('chlorotheo',215.0330),('hydrocortisone',363.2166)]:
    x=xic(mz); k=x[:,1].argmax(); print(name,mz,'apex',round(x[k,0],2),f"{x[k,1]:.2e}")
    for s in M2:
        if abs(s['pmz']-mz)<0.01:
            o=np.argsort(s['i'])[::-1][:8]; print('   MS2 rt',round(s['rt'],2),[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in o])
# all MS2 with 167.086 fragment
print('--- spectra containing 167.0855 fragment')
for s in M2:
    m=s['mz'];i=s['i']
    sel=np.abs(m-167.0855)<0.003
    if sel.any() and i[sel].max()>0.2*i.max(): print(round(s['pmz'],4),round(s['rt'],2),f"{s['pint']:.1e}")
EOF
.home/venv/bin/python .home/chk.py
```
output:
```
fexo 502.2952 apex 5.0 3.57e+06
   MS2 rt 4.96 [(361.2755, 100), (81.0703, 42), (95.0863, 38), (460.0728, 38), (224.9212, 37), (168.8389, 37), (490.9181, 37), (179.4306, 33)]
terfenadine 472.321 apex 0.0 0.00e+00
fexo-H2O 484.2846 apex 5.01 1.56e+04
dph 256.1696 apex 3.4 3.86e+06
   MS2 rt 3.42 [(167.0858, 100), (165.0704, 2), (152.0623, 1), (166.0786, 0), (112.2905, 0), (133.1149, 0), (53.6732, 0), (52.7885, 0)]
dphNO 272.1645 apex 3.55 1.67e+06
   MS2 rt 3.56 [(167.0858, 100), (88.0763, 15), (183.0811, 2), (155.0854, 2), (88.0812, 1), (272.1649, 1), (216.3868, 1), (165.0705, 1)]
nordph 242.1539 apex 3.33 5.04e+05
   MS2 rt 2.76 [(91.0548, 100), (242.1546, 38), (251.0732, 12), (102.9949, 12), (188.5431, 11), (75.5373, 10), (87.8919, 9), (83.2447, 9)]
   MS2 rt 3.35 [(167.0859, 100), (167.0717, 4), (138.366, 3), (54.0714, 3), (165.0705, 3), (109.1316, 3), (178.5478, 3), (81.2956, 3)]
dph+O 272.1645 apex 3.55 1.67e+06
   MS2 rt 3.56 [(167.0858, 100), (88.0763, 15), (183.0811, 2), (155.0854, 2), (88.0812, 1), (272.1649, 1), (216.3868, 1), (165.0705, 1)]
chlorotheo 215.033 apex 0.0 0.00e+00
hydrocortisone 363.2166 apex 3.43 8.18e+05
   MS2 rt 3.44 [(363.2153, 100), (121.0653, 78), (345.2069, 34), (97.0657, 32), (119.0861, 28), (343.058, 23), (205.5217, 21), (107.6278, 21)]
--- spectra containing 167.0855 fragment
418.2231 3.19 2.8e+05
432.2024 3.19 1.1e+06
167.0858 3.35 1.1e+06
242.1542 3.35 3.5e+05
256.1699 3.42 4.4e+06
167.1545 3.48 3.6e+05
272.1646 3.56 8.1e+05
167.0857 4.3 3
... [50 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/chk2.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
H=1.00727646;Na=22.98922
for name,mz in [('modafinil H',274.0896),('modafinil Na',296.0716),('modafinilacid H',275.0736),('modafinilacid Na',297.0556),('modafinil sulfone',290.0845),('benzhydrol H',185.0961),('benzhydrol Na',207.0780),('benzophenone',183.0804),('cyclizine',267.1856),('norcyclizine',253.1699),('DPMAA Na',265.0835),('DPMAA H',243.1016),('dphGluc',432.2017),('dph+hex',418.2224),('NformylnorDPH',270.1489),('dph-OH',272.1645),('chlorotheoNa',237.0150),('orphenadrine',270.1852),('ion167.0855',167.0855),('ion167.1545',167.1545),('dphNa',278.1515),('hydroxyDPH gluc',448.1966),('nordph gluc',418.1860),('DPMAA gluc',419.1337),('DPMAA glycine',300.1230)]:
    x=xic(mz); k=x[:,1].argmax()
    peaks=[(round(x[j,0],2),f"{x[j,1]:.1e}") for j in range(1,len(x)-1) if x[j,1]>max(x[k,1]*0.1,1e4) and x[j,1]>=x[j-1,1] and x[j,1]>=x[j+1,1]]
    print(name,mz,'apex',round(x[k,0],2),f"{x[k,1]:.2e}",peaks[:6])
EOF
.home/venv/bin/python .home/chk2.py
```
output:
```
modafinil H 274.0896 apex 3.83 4.32e+04 [(np.float64(3.83), '4.3e+04'), (np.float64(3.88), '3.2e+04')]
modafinil Na 296.0716 apex 2.79 3.04e+03 []
modafinilacid H 275.0736 apex 5.99 3.74e+03 []
modafinilacid Na 297.0556 apex 7.2 2.00e+03 []
modafinil sulfone 290.0845 apex 4.7 1.02e+04 [(np.float64(4.7), '1.0e+04')]
benzhydrol H 185.0961 apex 0.0 0.00e+00 []
benzhydrol Na 207.078 apex 0.74 6.33e+03 []
benzophenone 183.0804 apex 4.69 2.50e+05 [(np.float64(4.69), '2.5e+05'), (np.float64(4.7), '1.4e+05')]
cyclizine 267.1856 apex 0.0 0.00e+00 []
norcyclizine 253.1699 apex 0.0 0.00e+00 []
DPMAA Na 265.0835 apex 4.29 1.13e+05 [(np.float64(0.36), '2.8e+04'), (np.float64(0.39), '1.6e+04'), (np.float64(0.42), '2.3e+04'), (np.float64(4.29), '1.1e+05')]
DPMAA H 243.1016 apex 3.66 1.64e+04 [(np.float64(3.66), '1.6e+04')]
dphGluc 432.2017 apex 3.18 1.06e+06 [(np.float64(3.18), '1.1e+06')]
dph+hex 418.2224 apex 3.18 4.24e+05 [(np.float64(3.17), '4.2e+05'), (np.float64(3.18), '4.2e+05')]
NformylnorDPH 270.1489 apex 4.35 2.40e+05 [(np.float64(4.35), '2.4e+05')]
dph-OH 272.1645 apex 3.55 1.67e+06 [(np.float64(3.55), '1.7e+06'), (np.float64(3.56), '9.6e+05')]
chlorotheoNa 237.015 apex 0.0 0.00e+00 []
orphenadrine 270.1852 apex 0.0 0.00e+00 []
ion167.0855 167.0855 apex 4.29 3.98e+06 [(np.float64(3.32), '8.8e+05'), (np.float64(3.33), '1.3e+06'), (np.float64(3.4), '3.0e+06'), (np.float64(4.29), '4.0e+06')]
ion167.1545 167.1545 apex 4.61 2.05e+05 [(np.float64(0.01), '2.7e+04'), (np.float64(0.02), '
... [648 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/feat.py <<'EOF'
import pickle,numpy as np,collections
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
best={}
for s in M1:
    if not (0.8<s['rt']<9.5): continue
    m,i=s['mz'],s['i']
    sel=i>2e5
    for mz,it in zip(m[sel],i[sel]):
        k=round(mz,3)
        if k not in best or best[k][0]<it: best[k]=(it,s['rt'],mz)
# merge
items=sorted(best.values(),reverse=True)
seen=[]
for it,rt,mz in items:
    if any(abs(mz-m2)<0.005 and abs(rt-r2)<0.3 for m2,r2 in seen): continue
    seen.append((mz,rt))
    if len(seen)>90: break
    print(f"{mz:.4f} rt={rt:.2f} I={it:.1e}")
EOF
.home/venv/bin/python .home/feat.py | awk '{printf "%s  ", $0; if(NR%3==0) print ""}'
```
output:
```
286.1439 rt=4.61 I=3.4e+07  205.0971 rt=0.98 I=2.1e+07  271.0318 rt=2.46 I=1.9e+07  
188.0706 rt=0.98 I=1.7e+07  239.0914 rt=2.82 I=1.2e+07  293.0979 rt=0.84 I=1.2e+07  
469.3891 rt=6.81 I=1.0e+07  584.2633 rt=7.28 I=9.3e+06  585.2691 rt=7.28 I=7.3e+06  
183.1494 rt=3.12 I=6.6e+06  287.1472 rt=4.61 I=6.5e+06  346.0099 rt=6.21 I=6.3e+06  
195.1017 rt=4.82 I=5.3e+06  617.4752 rt=7.28 I=4.6e+06  251.1279 rt=4.49 I=4.6e+06  
491.3708 rt=6.81 I=4.5e+06  432.3111 rt=4.31 I=4.4e+06  414.3005 rt=4.32 I=4.3e+06  
315.0798 rt=0.84 I=4.3e+06  163.1117 rt=3.88 I=4.1e+06  167.0856 rt=4.29 I=4.0e+06  
223.0965 rt=3.90 I=3.9e+06  256.1698 rt=3.40 I=3.9e+06  563.4287 rt=6.89 I=3.8e+06  
502.2934 rt=5.00 I=3.6e+06  1367.3574 rt=3.76 I=3.3e+06  526.2934 rt=5.00 I=3.3e+06  
346.0095 rt=6.81 I=3.2e+06  470.3923 rt=6.81 I=3.1e+06  478.2934 rt=4.98 I=3.0e+06  
466.3163 rt=3.88 I=2.8e+06  265.1184 rt=1.90 I=2.7e+06  1194.2899 rt=3.76 I=2.7e+06  
1385.0867 rt=3.76 I=2.7e+06  1278.7649 rt=3.82 I=2.6e+06  521.4203 rt=6.80 I=2.5e+06  
206.1005 rt=0.98 I=2.5e+06  1491.7496 rt=3.76 I=2.4e+06  1396.2936 rt=3.77 I=2.4e+06  
1090.0082 rt=3.76 I=2.4e+06  359.3158 rt=6.98 I=2.4e+06  1325.3756 rt=3.76 I=2.4e+06  
312.1597 rt=5.02 I=2.4e+06  1157.6830 rt=3.76 I=2.3e+06  1217.7396 rt=3.76 I=2.3e+06  
585.2708 rt=3.96 I=2.3e+06  286.2292 rt=6.46 I=2.3e+06  992.2938 rt=3.76 I=2.3e+06  
464.1922 rt=3.31 I=2.3e+06  1262.6776 rt=3.76 I=2.2e+06  1301.5039 rt=3.77 I=2.2e+06  
1171.6979 rt=3.78 I=2.2e+06  586.2725 rt=7.
... [1089 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/chk3.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M2=[s for s in S if s['ms']==2]; M1=[s for s in S if s['ms']==1]
for mz,rt in [(271.0318,2.46),(239.0914,2.82),(183.1494,3.12),(195.1017,4.82),(251.1279,4.49),(163.1117,3.88),(464.1922,3.31),(357.2791,4.88),(265.1184,1.90),(223.0965,3.90),(502.2934,5.0)]:
    s1=min(M1,key=lambda s:abs(s['rt']-rt)); m,i=s1['mz'],s1['i']
    def g(x):
        sel=np.abs(m-x)<0.003; return i[sel].sum()
    b=g(mz); iso=[round(g(mz+d)/b*100,1) if b else 0 for d in (1.00336,1.99580,1.99704)]
    print(f"{mz} rt{rt} M1:{b:.1e} +1:{iso[0]} +2(34S/37Cl~1.9958/1.9970):{iso[1]}/{iso[2]}")
    for s in M2:
        if abs(s['pmz']-mz)<0.01 and abs(s['rt']-rt)<0.5:
            o=np.argsort(s['i'])[::-1][:8]; print('   MS2',round(s['rt'],2),[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in o]); break
EOF
.home/venv/bin/python .home/chk3.py
```
output:
```
271.0318 rt2.46 M1:1.9e+07 +1:10.4 +2(34S/37Cl~1.9958/1.9970):8.2/8.2
   MS2 2.32 [(156.0115, 100), (108.0449, 47), (92.0501, 18), (271.0323, 10), (110.0602, 6), (68.0501, 5), (116.0283, 3), (69.3909, 3)]
239.0914 rt2.82 M1:1.2e+07 +1:13.4 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 2.8 [(193.0862, 100), (179.0705, 90), (239.0916, 26), (221.0808, 9), (165.0545, 5), (147.0811, 3), (175.0762, 2), (105.0705, 2)]
183.1494 rt3.12 M1:6.1e+06 +1:11.2 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.09 [(72.0815, 100), (113.9641, 24), (131.9744, 8), (57.0707, 7), (155.9744, 5), (156.1387, 4), (141.9593, 4), (132.9592, 4)]
195.1017 rt4.82 M1:4.4e+06 +1:12.6 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.8 [(167.0705, 100), (95.0498, 97), (149.0599, 29), (123.0808, 12), (121.0287, 9), (195.1021, 5), (139.0392, 2), (167.0591, 1)]
251.1279 rt4.49 M1:4.6e+06 +1:15.1 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.05 [(205.1224, 100), (149.0599, 96), (233.1173, 72), (121.0289, 13), (269.0096, 6), (159.9347, 5), (131.7642, 5), (183.7222, 5)]
163.1117 rt3.88 M1:3.0e+06 +1:11.0 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.7 [(107.0497, 100), (135.0807, 47), (163.1123, 24), (105.034, 5), (84.702, 2)]
464.1922 rt3.31 M1:2.3e+06 +1:26.4 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.3 [(288.1598, 100), (203.0705, 93), (137.0599, 16), (112.0761, 3), (464.1903, 3), (175.0751, 2), (84.0814, 2), (143.0502, 2)]
357.2791 rt4.88 M1:1.8e+06 +1:27.5 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.59 [(275.2824, 100), (75.434,
... [685 more chars in r12.json]
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/chk4.py <<'EOF'
import pickle,numpy as np,itertools
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    x=np.array(out);k=x[:,1].argmax();return round(x[k,0],2),f"{x[k,1]:.1e}"
for n,mz in [('sulfamethizole',271.0318),('N4-acetylSMZ',313.0424),('SMZ gluc',447.0639),('SMZ-OH',287.0267),('aminothiadiazole',116.0277),('SMX',254.0594),('sulfanilamide',173.0379),('piperine',286.1438),('piperine-H2+gluc',464.1915),('demethylenylpiperine',274.1438),('demethylpiperine gluc',450.1758)]:
    print(n,mz,xic(mz))
# formula search
el=[('C',12.0),('H',1.0078250319),('N',14.0030740052),('O',15.9949146221),('S',31.97207069)]
for t in [239.0914,223.0965,195.1017,251.1279,163.1117,183.1494]:
    neu=t-1.00727646; hits=[]
    for c in range(1,25):
      for n in range(0,6):
        for o in range(0,8):
          for s in range(0,2):
            rest=neu-12*c-14.0030740052*n-15.9949146221*o-31.97207069*s
            h=round(rest/1.0078250319)
            if h<0: continue
            err=(rest-h*1.0078250319)/t*1e6
            dbe=c-h/2+n/2+1
            if abs(err)<3 and dbe>=0 and dbe==int(dbe): hits.append((abs(round(err,1)),f"C{c}H{h}N{n}O{o}S{s}",dbe))
    print(t,sorted(hits)[:5])
EOF
.home/venv/bin/python .home/chk4.py
```
output:
```
sulfamethizole 271.0318 (np.float64(2.46), '1.9e+07')
N4-acetylSMZ 313.0424 (np.float64(0.0), '0.0e+00')
SMZ gluc 447.0639 (np.float64(3.04), '2.6e+03')
SMZ-OH 287.0267 (np.float64(0.0), '0.0e+00')
aminothiadiazole 116.0277 (np.float64(0.0), '0.0e+00')
SMX 254.0594 (np.float64(8.5), '8.6e+02')
sulfanilamide 173.0379 (np.float64(6.52), '2.8e+03')
piperine 286.1438 (np.float64(4.61), '3.4e+07')
piperine-H2+gluc 464.1915 (np.float64(3.31), '2.3e+06')
demethylenylpiperine 274.1438 (np.float64(4.47), '1.3e+04')
demethylpiperine gluc 450.1758 (np.float64(3.23), '1.1e+04')
239.0914 [(0.0, 'C12H14N0O5S0', 6.0)]
223.0965 [(0.1, 'C12H14N0O4S0', 6.0)]
195.1017 [(0.7, 'C11H14N0O3S0', 5.0)]
251.1279 [(0.5, 'C14H18N0O4S0', 6.0)]
163.1117 [(0.3, 'C11H14N0O1S0', 5.0)]
183.1494 [(1.1, 'C10H18N2O1S0', 3.0)]
```
### r14 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls | head -50; ls | wc -l; echo $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE
```
output:
```
r1.json
r10.json
r11.json
r12.json
r13.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
13
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048
data_scrubbed.mzML
```
### r15 (ok=True)
```
ls $SHELDON_RETRIEVALS | head -50; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE
```
output:
```
r1.json
r10.json
r11.json
r12.json
r13.json
r14.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
14
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048
data_scrubbed.mzML
```
### r16 (ok=True)
```
ls $SHELDON_RETRIEVALS | head -50; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls $SHELDON_WORKSPACE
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
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
15
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048
data_scrubbed.mzML
```
### r17 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "
import json,sys
d=json.load(open('$f'))
print(str(d)[:1500])
"; done
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -c 3000 data_scrubbed.mzML'}, 'summary': 'total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  68 Nov  2 01:27 data_scrubbed.mzML -> /work/sheldon/data/biomysterybench/problems/hb048/data_scrubbed.mzML\n<?xml version="1.0" encoding="utf-8"?>\n<indexedmzML xmlns="UNK" xsi:schemaLocation="UNK">\n  <mzML xmlns="UNK" xmlns:xsi="UNK" xsi:schemaLocation="UNK" version="UNK">\n    <cvList count="2">\n      <cv id="MS" fullName="UNK" version="UNK" URI="UNK"/>\n      <cv id="UO" fullName="Unit Ontology" version="UNK" URI="UNK"/>\n    </cvList>\n    <fileDescription>\n      <fileContent>\n        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MS1 spectrum" value=""/>\n        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MSn spectrum" value=""/>\n      </fileContent>\n      <sourceFileList count="1">\n        <sourceFile id="RAW1" name="UNK.raw" location="UNK">\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo nativeID format" value=""/>\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo RAW format" value=""/>\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="SHA-1" value="0000000000000000000000000000000000000000"/>\n        </sourceFile>\n      </sourceFileList>\n    </fileDescription>\n    
... [19159 more chars in r17.json]
```
### r18 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{1..14}.json; do echo "== $f"; python3 -c "
import json,sys
d=json.load(open('$f'))
print(json.dumps(d)[:1500])
"; done
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -c 3000 data_scrubbed.mzML"}, "summary": "total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  68 Nov  2 01:27 data_scrubbed.mzML -> /work/sheldon/data/biomysterybench/problems/hb048/data_scrubbed.mzML\n<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<indexedmzML xmlns=\"UNK\" xsi:schemaLocation=\"UNK\">\n  <mzML xmlns=\"UNK\" xmlns:xsi=\"UNK\" xsi:schemaLocation=\"UNK\" version=\"UNK\">\n    <cvList count=\"2\">\n      <cv id=\"MS\" fullName=\"UNK\" version=\"UNK\" URI=\"UNK\"/>\n      <cv id=\"UO\" fullName=\"Unit Ontology\" version=\"UNK\" URI=\"UNK\"/>\n    </cvList>\n    <fileDescription>\n      <fileContent>\n        <cvParam cvRef=\"MS\" accession=\"MS:XXXXXXX\" name=\"MS1 spectrum\" value=\"\"/>\n        <cvParam cvRef=\"MS\" accession=\"MS:XXXXXXX\" name=\"MSn spectrum\" value=\"\"/>\n      </fileContent>\n      <sourceFileList count=\"1\">\n        <sourceFile id=\"RAW1\" name=\"UNK.raw\" location=\"UNK\">\n          <cvParam cvRef=\"MS\" accession=\"MS:XXXXXXX\" name=\"Thermo nativeID format\" value=\"\"/>\n          <cvParam cvRef=\"MS\" accession=\"MS:XXXXXXX\" name=\"Thermo RAW format\" value=\"\"/>\n          <cvParam cvRef=\"MS\" accession=\"MS:XXXXXXX\" name=\"SHA-1\" value=\"0000000000000000000000000000000000000000
... [17891 more chars in r18.json]
```
### r19 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{1..15}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(str(d)[:1500])"; done
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; head -c 3000 data_scrubbed.mzML'}, 'summary': 'total 0\ndrwxr-xr-x 4 root root 128 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  68 Nov  2 01:27 data_scrubbed.mzML -> /work/sheldon/data/biomysterybench/problems/hb048/data_scrubbed.mzML\n<?xml version="1.0" encoding="utf-8"?>\n<indexedmzML xmlns="UNK" xsi:schemaLocation="UNK">\n  <mzML xmlns="UNK" xmlns:xsi="UNK" xsi:schemaLocation="UNK" version="UNK">\n    <cvList count="2">\n      <cv id="MS" fullName="UNK" version="UNK" URI="UNK"/>\n      <cv id="UO" fullName="Unit Ontology" version="UNK" URI="UNK"/>\n    </cvList>\n    <fileDescription>\n      <fileContent>\n        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MS1 spectrum" value=""/>\n        <cvParam cvRef="MS" accession="MS:XXXXXXX" name="MSn spectrum" value=""/>\n      </fileContent>\n      <sourceFileList count="1">\n        <sourceFile id="RAW1" name="UNK.raw" location="UNK">\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo nativeID format" value=""/>\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="Thermo RAW format" value=""/>\n          <cvParam cvRef="MS" accession="MS:XXXXXXX" name="SHA-1" value="0000000000000000000000000000000000000000"/>\n        </sourceFile>\n      </sourceFileList>\n    </fileDescription>\n    
... [18502 more chars in r19.json]
```
### r20 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2 r3 r4 r5 r6 r7 r8 r9 r10 r11 r12 r13; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f.json'))
print(d['summary'][:3000])
"; done
```
output:
```
== r2
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'pyteomics'
4212
   4212 ms level" value="1"
   1009 ms level" value="2"
name="scan start time" value="11.001452"
== r3
[notice] A new release of pip is available: 25.0.1 -> 26.2.2
[notice] To update, run: python3 -m pip install --upgrade pip
   4212 positive scan
name="selected ion m/z" value="346.00977622669"
name="selected ion m/z" value="158.961533549848"
name="selected ion m/z" value="391.284798822524"
== r4
[stderr]
Traceback (most recent call last):
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/ms2.py", line 4, in <module>
    for s in mzml.MzML('data_scrubbed.mzML'):
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/mzml.py", line 139, in __init__
    super(MzML, self).__init__(*args, **kwargs)
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/auxiliary/utils.py", line 147, in __init__
    super(ArrayConversionMixin, self).__init__(*args, **kwargs)
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/pyteomics/xml.py", line 782, in __init__
    raise PyteomicsError('Parsing PSI formats requir
... [16185 more chars in r20.json]
```
### r21 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{6..14}.json; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f'))
print(d['arguments']['command'][-600:]); print('---'); print(d['summary'][:5000])
"; done
```
output:
```
== r6.json
cd $SHELDON_WORKSPACE; cat > .home/ms2.py <<'EOF'
import pickle,numpy as np,collections
S=pickle.load(open('.home/spec.pkl','rb'))
rows=[s for s in S if s['ms']==2]
g=collections.defaultdict(list)
for r in rows: g[round(r['pmz'],2)].append(r)
for k,v in sorted(g.items(), key=lambda kv:-max(x['pint'] for x in kv[1]))[:70]:
    b=max(v,key=lambda x:x['pint'])
    o=np.argsort(b['i'])[::-1][:5]
    print(f"{b['pmz']:.4f} n={len(v)} rt={b['rt']:.2f} I={b['pint']:.1e} ",[(round(float(b['mz'][j]),3),int(b['i'][j]/b['i'][o[0]]*100)) for j in o])
EOF
.home/venv/bin/python .home/ms2.py
---
286.1439 n=1 rt=4.62 I=4.2e+07  [(201.055, 100), (286.144, 75), (135.044, 18), (112.076, 6), (171.044, 5)]
293.0979 n=18 rt=0.47 I=3.1e+07  [(160.061, 100), (132.066, 75), (86.061, 8), (293.098, 7), (114.055, 7)]
162.1125 n=1 rt=0.30 I=1.7e+07  [(162.113, 100), (103.039, 28), (60.082, 20), (102.092, 7), (85.029, 7)]
188.0706 n=4 rt=0.97 I=1.4e+07  [(146.06, 100), (118.065, 24), (188.071, 22), (144.081, 18), (170.06, 6)]
346.0100 n=32 rt=10.27 I=1.4e+07  [(112.1, 100), (302.02, 28), (70.066, 18), (217.027, 16), (172.03, 9)]
203.0528 n=3 rt=0.23 I=1.2e+07  [(203.053, 100), (82.946, 3), (80.949, 2), (143.032, 0), (221.064, 0)]
205.0972 n=3 rt=0.95 I=1.2e+07  [(188.071, 100), (146.06, 94), (144.081, 15), (118.065, 11), (159.092, 9)]
204.1232 n=1 rt=0.35 I=1.0e+07  [(85.029, 100), (204.123, 34), (60.082, 14), (145.05, 12), (144.102, 3)]
182.9854 n=19 rt=10.37 I=1.0e+07  [(113.964, 100), (131.9
... [21237 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{6..15}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][-600:]);print('---');print(d['summary'][:3500])"; done
```
output:
```
== r6.json
cd $SHELDON_WORKSPACE; cat > .home/ms2.py <<'EOF'
import pickle,numpy as np,collections
S=pickle.load(open('.home/spec.pkl','rb'))
rows=[s for s in S if s['ms']==2]
g=collections.defaultdict(list)
for r in rows: g[round(r['pmz'],2)].append(r)
for k,v in sorted(g.items(), key=lambda kv:-max(x['pint'] for x in kv[1]))[:70]:
    b=max(v,key=lambda x:x['pint'])
    o=np.argsort(b['i'])[::-1][:5]
    print(f"{b['pmz']:.4f} n={len(v)} rt={b['rt']:.2f} I={b['pint']:.1e} ",[(round(float(b['mz'][j]),3),int(b['i'][j]/b['i'][o[0]]*100)) for j in o])
EOF
.home/venv/bin/python .home/ms2.py
---
286.1439 n=1 rt=4.62 I=4.2e+07  [(201.055, 100), (286.144, 75), (135.044, 18), (112.076, 6), (171.044, 5)]
293.0979 n=18 rt=0.47 I=3.1e+07  [(160.061, 100), (132.066, 75), (86.061, 8), (293.098, 7), (114.055, 7)]
162.1125 n=1 rt=0.30 I=1.7e+07  [(162.113, 100), (103.039, 28), (60.082, 20), (102.092, 7), (85.029, 7)]
188.0706 n=4 rt=0.97 I=1.4e+07  [(146.06, 100), (118.065, 24), (188.071, 22), (144.081, 18), (170.06, 6)]
346.0100 n=32 rt=10.27 I=1.4e+07  [(112.1, 100), (302.02, 28), (70.066, 18), (217.027, 16), (172.03, 9)]
203.0528 n=3 rt=0.23 I=1.2e+07  [(203.053, 100), (82.946, 3), (80.949, 2), (143.032, 0), (221.064, 0)]
205.0972 n=3 rt=0.95 I=1.2e+07  [(188.071, 100), (146.06, 94), (144.081, 15), (118.065, 11), (159.092, 9)]
204.1232 n=1 rt=0.35 I=1.0e+07  [(85.029, 100), (204.123, 34), (60.082, 14), (145.05, 12), (144.102, 3)]
182.9854 n=19 rt=10.37 I=1.0e+07  [(113.964, 100), (131.9
... [20092 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r9 r10 r12 r13; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f.json'))
print(d['summary'][:5000])
"; done
```
output:
```
== r9
fexo 502.2952 apex 5.0 3.57e+06
   MS2 rt 4.96 [(361.2755, 100), (81.0703, 42), (95.0863, 38), (460.0728, 38), (224.9212, 37), (168.8389, 37), (490.9181, 37), (179.4306, 33)]
terfenadine 472.321 apex 0.0 0.00e+00
fexo-H2O 484.2846 apex 5.01 1.56e+04
dph 256.1696 apex 3.4 3.86e+06
   MS2 rt 3.42 [(167.0858, 100), (165.0704, 2), (152.0623, 1), (166.0786, 0), (112.2905, 0), (133.1149, 0), (53.6732, 0), (52.7885, 0)]
dphNO 272.1645 apex 3.55 1.67e+06
   MS2 rt 3.56 [(167.0858, 100), (88.0763, 15), (183.0811, 2), (155.0854, 2), (88.0812, 1), (272.1649, 1), (216.3868, 1), (165.0705, 1)]
nordph 242.1539 apex 3.33 5.04e+05
   MS2 rt 2.76 [(91.0548, 100), (242.1546, 38), (251.0732, 12), (102.9949, 12), (188.5431, 11), (75.5373, 10), (87.8919, 9), (83.2447, 9)]
   MS2 rt 3.35 [(167.0859, 100), (167.0717, 4), (138.366, 3), (54.0714, 3), (165.0705, 3), (109.1316, 3), (178.5478, 3), (81.2956, 3)]
dph+O 272.1645 apex 3.55 1.67e+06
   MS2 rt 3.56 [(167.0858, 100), (88.0763, 15), (183.0811, 2), (155.0854, 2), (88.0812, 1), (272.1649, 1), (216.3868, 1), (165.0705, 1)]
chlorotheo 215.033 apex 0.0 0.00e+00
hydrocortisone 363.2166 apex 3.43 8.18e+05
   MS2 rt 3.44 [(363.2153, 100), (121.0653, 78), (345.2069, 34), (97.0657, 32), (119.0861, 28), (343.058, 23), (205.5217, 21), (107.6278, 21)]
--- spectra containing 167.0855 fragment
418.2231 3.19 2.8e+05
432.2024 3.19 1.1e+06
167.0858 3.35 1.1e+06
242.1542 3.35 3.5e+05
256.1699 3.42 4.4e+06
167.1545 3.48 3.6e+05
272.1646 3.56 8.1e+05
167.0857
... [5213 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{9..15}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][-900:]);print('---');print(d['summary'][:3000])"; done
```
output:
```
== r9.json
z*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
for name,mz in [('fexo',502.2952),('terfenadine',472.3210),('fexo-H2O',484.2846),('dph',256.1696),('dphNO',272.1645),('nordph',242.1539),('dph+O',272.1645),('chlorotheo',215.0330),('hydrocortisone',363.2166)]:
    x=xic(mz); k=x[:,1].argmax(); print(name,mz,'apex',round(x[k,0],2),f"{x[k,1]:.2e}")
    for s in M2:
        if abs(s['pmz']-mz)<0.01:
            o=np.argsort(s['i'])[::-1][:8]; print('   MS2 rt',round(s['rt'],2),[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in o])
# all MS2 with 167.086 fragment
print('--- spectra containing 167.0855 fragment')
for s in M2:
    m=s['mz'];i=s['i']
    sel=np.abs(m-167.0855)<0.003
    if sel.any() and i[sel].max()>0.2*i.max(): print(round(s['pmz'],4),round(s['rt'],2),f"{s['pint']:.1e}")
EOF
.home/venv/bin/python .home/chk.py
---
fexo 502.2952 apex 5.0 3.57e+06
   MS2 rt 4.96 [(361.2755, 100), (81.0703, 42), (95.0863, 38), (460.0728, 38), (224.9212, 37), (168.8389, 37), (490.9181, 37), (179.4306, 33)]
terfenadine 472.321 apex 0.0 0.00e+00
fexo-H2O 484.2846 apex 5.01 1.56e+04
dph 256.1696 apex 3.4 3.86e+06
   MS2 rt 3.42 [(167.0858, 100), (165.0704, 2), (152.0623, 1), (166.0786, 0), (112.2905, 0), (133.1149, 0), (53.6732, 0), (52.7885, 0)]
dphNO 272.1645 apex 3.55 1.67e+06
   MS2 rt 3.56 [(167.0858, 100), (88.0763, 15), (183.0811, 2), (155.0854, 2), (88.0812, 1), (272.1649, 1), (216.3868, 1), (165.0705, 
... [12875 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{8..14}.json; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f'))
print(d['arguments']['command'][-1500:]); print('---'); print(d['summary'][:6000])
"; done
```
output:
```
== r8.json
cd $SHELDON_WORKSPACE; sed -i 's/ lithium:Li//' .home/drugs.txt; .home/venv/bin/python .home/screen.py
---
3.41e+07 piperine C17H19NO3 286.1438 4.61 18
3.41e+07 morphine C17H19NO3 286.1438 4.61 18
3.86e+06 diphenhydramine C17H21NO 256.1696 3.4 12
3.57e+06 fexofenadine C32H39NO4 502.2952 5.0 7
1.67e+06 diphenhydramineNoxide C17H21NO2 272.1645 3.55 16
8.18e+05 hydrocortisone C21H30O5 363.2166 3.43 9
8.13e+05 cyclosporine C62H111N11O12 1202.8486 3.79 3
7.82e+05 vancomycin C66H75Cl2N9O24 1448.4375 3.78 3
5.63e+05 levothyroxine C15H11I4NO4 777.694 3.88 7
5.04e+05 nordiphenhydramine C16H19NO 242.1539 3.33 18
3.67e+05 pregabalin C8H17NO2 160.1332 0.25 45
3.17e+05 cotinine C10H12N2O 177.1022 0.46 23
2.26e+05 propofol C12H18O 179.143 7.14 63
2.21e+05 prednisolone C21H28O5 361.201 3.47 8
1.51e+05 nordiazepam C15H11ClN2O 271.0633 2.46 40
1.51e+05 hydroxyhydrochloro C18H26ClN3O2 352.1786 6.4 9
1.45e+05 theophylline C7H8N4O2 181.072 0.64 140
1.45e+05 paraxanthine C7H8N4O2 181.072 0.64 140
1.37e+05 ibuprofen C13H18O2 207.138 3.59 34
1.20e+05 MDMA C11H15NO2 194.1176 4.61 438
8.10e+04 naloxone C19H21NO4 328.1543 4.02 28
7.26e+04 methamphetamine C10H15N 150.1277 10.2 6
6.61e+04 metronidazole C6H9N3O3 172.0717 7.14 1590
6.42e+04 nicotine C10H14N2 163.123 10.2 5
6.29e+04 guaifenesin C10H14O4 199.0965 2.84 103
5.39e+04 chlorpheniramine C16H19ClN2 275.131 4.92 14
5.33e+04 aspirin C9H8O4 181.0495 6.43 5
5.30e+04 oxypurinol C5H4N4O2 153.0407 0.34 3
5.27e+04 zidovudine C10H13N5O4 268.104 
... [16792 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{11..15}.json; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][-1200:]);print('---');print(d['summary'][-3500:])"; done
```
output:
```
== r11.json
cd $SHELDON_WORKSPACE; cat > .home/feat.py <<'EOF'
import pickle,numpy as np,collections
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
best={}
for s in M1:
    if not (0.8<s['rt']<9.5): continue
    m,i=s['mz'],s['i']
    sel=i>2e5
    for mz,it in zip(m[sel],i[sel]):
        k=round(mz,3)
        if k not in best or best[k][0]<it: best[k]=(it,s['rt'],mz)
# merge
items=sorted(best.values(),reverse=True)
seen=[]
for it,rt,mz in items:
    if any(abs(mz-m2)<0.005 and abs(rt-r2)<0.3 for m2,r2 in seen): continue
    seen.append((mz,rt))
    if len(seen)>90: break
    print(f"{mz:.4f} rt={rt:.2f} I={it:.1e}")
EOF
.home/venv/bin/python .home/feat.py | awk '{printf "%s  ", $0; if(NR%3==0) print ""}'
---
286.1439 rt=4.61 I=3.4e+07  205.0971 rt=0.98 I=2.1e+07  271.0318 rt=2.46 I=1.9e+07  
188.0706 rt=0.98 I=1.7e+07  239.0914 rt=2.82 I=1.2e+07  293.0979 rt=0.84 I=1.2e+07  
469.3891 rt=6.81 I=1.0e+07  584.2633 rt=7.28 I=9.3e+06  585.2691 rt=7.28 I=7.3e+06  
183.1494 rt=3.12 I=6.6e+06  287.1472 rt=4.61 I=6.5e+06  346.0099 rt=6.21 I=6.3e+06  
195.1017 rt=4.82 I=5.3e+06  617.4752 rt=7.28 I=4.6e+06  251.1279 rt=4.49 I=4.6e+06  
491.3708 rt=6.81 I=4.5e+06  432.3111 rt=4.31 I=4.4e+06  414.3005 rt=4.32 I=4.3e+06  
315.0798 rt=0.84 I=4.3e+06  163.1117 rt=3.88 I=4.1e+06  167.0856 rt=4.29 I=4.0e+06  
223.0965 rt=3.90 I=3.9e+06  256.1698 rt=3.40 I=3.9e+06  563.4287 rt=6.89 I=3.8e+06  
502.2934 rt=5.00 I=3.6e+06  1367.3574 rt=3.76 I=3.3e+06  526.2934 rt=5.00
... [7704 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{10..14}.json; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f'))
print(d['arguments']['command'][-1200:]); print('---'); print(d['summary'][-5000:])
"; done
```
output:
```
== r10.json
home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
H=1.00727646;Na=22.98922
for name,mz in [('modafinil H',274.0896),('modafinil Na',296.0716),('modafinilacid H',275.0736),('modafinilacid Na',297.0556),('modafinil sulfone',290.0845),('benzhydrol H',185.0961),('benzhydrol Na',207.0780),('benzophenone',183.0804),('cyclizine',267.1856),('norcyclizine',253.1699),('DPMAA Na',265.0835),('DPMAA H',243.1016),('dphGluc',432.2017),('dph+hex',418.2224),('NformylnorDPH',270.1489),('dph-OH',272.1645),('chlorotheoNa',237.0150),('orphenadrine',270.1852),('ion167.0855',167.0855),('ion167.1545',167.1545),('dphNa',278.1515),('hydroxyDPH gluc',448.1966),('nordph gluc',418.1860),('DPMAA gluc',419.1337),('DPMAA glycine',300.1230)]:
    x=xic(mz); k=x[:,1].argmax()
    peaks=[(round(x[j,0],2),f"{x[j,1]:.1e}") for j in range(1,len(x)-1) if x[j,1]>max(x[k,1]*0.1,1e4) and x[j,1]>=x[j-1,1] and x[j,1]>=x[j+1,1]]
    print(name,mz,'apex',round(x[k,0],2),f"{x[k,1]:.2e}",peaks[:6])
EOF
.home/venv/bin/python .home/chk2.py
---
modafinil H 274.0896 apex 3.83 4.32e+04 [(np.float64(3.83), '4.3e+04'), (np.float64(3.88), '3.2e+04')]
modafinil Na 296.0716 apex 2.79 3.04e+03 []
modafinilacid H 275.0736 apex 5.99 3.74e+03 []
modafinilacid Na 297.0556 apex 7.2 2.00e+03 []
modafinil sulfone 290.0845 apex 4.7 1.02e+
... [10715 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r13 r14 r15; do echo "== $f"; python3 -c "import json,sys;d=json.load(open('$f.json'));print(d['arguments']['command'][-1500:]);print('---');print(d['summary'][-3000:])"; done
```
output:
```
== r13
cd $SHELDON_WORKSPACE; cat > .home/chk4.py <<'EOF'
import pickle,numpy as np,itertools
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    x=np.array(out);k=x[:,1].argmax();return round(x[k,0],2),f"{x[k,1]:.1e}"
for n,mz in [('sulfamethizole',271.0318),('N4-acetylSMZ',313.0424),('SMZ gluc',447.0639),('SMZ-OH',287.0267),('aminothiadiazole',116.0277),('SMX',254.0594),('sulfanilamide',173.0379),('piperine',286.1438),('piperine-H2+gluc',464.1915),('demethylenylpiperine',274.1438),('demethylpiperine gluc',450.1758)]:
    print(n,mz,xic(mz))
# formula search
el=[('C',12.0),('H',1.0078250319),('N',14.0030740052),('O',15.9949146221),('S',31.97207069)]
for t in [239.0914,223.0965,195.1017,251.1279,163.1117,183.1494]:
    neu=t-1.00727646; hits=[]
    for c in range(1,25):
      for n in range(0,6):
        for o in range(0,8):
          for s in range(0,2):
            rest=neu-12*c-14.0030740052*n-15.9949146221*o-31.97207069*s
            h=round(rest/1.0078250319)
            if h<0: continue
            err=(rest-h*1.0078250319)/t*1e6
            dbe=c-h/2+n/2+1
            if abs(err)<3 and dbe>=0 and dbe==int(dbe): hits.append((abs(round(err,1)),f"C{c}H{h}N{n}O{o}S{s}",dbe))
    print(t,sorted(hits)[:5])
EOF
.home/venv/bin/python .home/chk4.py
---
sulfamethizole 271.0318 (np.float64(
... [1439 more chars in r28.json]
```
### r29 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
print(json.load(open('r12.json'))['summary'])"; for f in r13 r14; do echo "== $f"; python3 -c "
import json
d=json.load(open('$f.json'))
print(d['arguments']['command'][-2500:]); print('---'); print(d['summary'][-6000:])
"; done
```
output:
```
271.0318 rt2.46 M1:1.9e+07 +1:10.4 +2(34S/37Cl~1.9958/1.9970):8.2/8.2
   MS2 2.32 [(156.0115, 100), (108.0449, 47), (92.0501, 18), (271.0323, 10), (110.0602, 6), (68.0501, 5), (116.0283, 3), (69.3909, 3)]
239.0914 rt2.82 M1:1.2e+07 +1:13.4 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 2.8 [(193.0862, 100), (179.0705, 90), (239.0916, 26), (221.0808, 9), (165.0545, 5), (147.0811, 3), (175.0762, 2), (105.0705, 2)]
183.1494 rt3.12 M1:6.1e+06 +1:11.2 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.09 [(72.0815, 100), (113.9641, 24), (131.9744, 8), (57.0707, 7), (155.9744, 5), (156.1387, 4), (141.9593, 4), (132.9592, 4)]
195.1017 rt4.82 M1:4.4e+06 +1:12.6 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.8 [(167.0705, 100), (95.0498, 97), (149.0599, 29), (123.0808, 12), (121.0287, 9), (195.1021, 5), (139.0392, 2), (167.0591, 1)]
251.1279 rt4.49 M1:4.6e+06 +1:15.1 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.05 [(205.1224, 100), (149.0599, 96), (233.1173, 72), (121.0289, 13), (269.0096, 6), (159.9347, 5), (131.7642, 5), (183.7222, 5)]
163.1117 rt3.88 M1:3.0e+06 +1:11.0 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.7 [(107.0497, 100), (135.0807, 47), (163.1123, 24), (105.034, 5), (84.702, 2)]
464.1922 rt3.31 M1:2.3e+06 +1:26.4 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 3.3 [(288.1598, 100), (203.0705, 93), (137.0599, 16), (112.0761, 3), (464.1903, 3), (175.0751, 2), (84.0814, 2), (143.0502, 2)]
357.2791 rt4.88 M1:1.8e+06 +1:27.5 +2(34S/37Cl~1.9958/1.9970):0.0/0.0
   MS2 4.59 [(275.2824, 100), (75.434,
... [3275 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; ls .home; cat > .home/h2a.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
def iso(mz,rt,nC):
    s1=min(M1,key=lambda s:abs(s['rt']-rt)); m,i=s1['mz'],s1['i']
    g=lambda x:i[np.abs(m-x)<0.003].sum()
    b=g(mz); j=np.argmin(np.abs(m-mz)) if len(m) else 0
    return f"mono={b:.2e} obs_mz={m[np.abs(m-mz)<0.005][0] if b else 0:.4f} M+1={g(mz+1.00336)/b*100 if b else 0:.1f}% (exp~{nC*1.08:.1f}) M+2={g(mz+2.0067)/b*100 if b else 0:.1f}%"
for n,mz,rt,nC in [('DPH',256.1696,3.40,17),('DPH-NO',272.1645,3.55,17),('norDPH',242.1539,3.35,16),('DPH-Ngluc',432.2017,3.18,23),('418',418.2224,3.18,22),('DPMAA Na',265.0835,4.29,15),('SMZ',271.0318,2.46,9),('fexo',502.2952,5.0,32),('piperine',286.1438,4.61,17)]:
    x=xic(mz); k=x[:,1].argmax(); sel=x[:,1]>x[k,1]*0.5
    print(n,mz,'apex',round(x[k,0],3),f"{x[k,1]:.2e}",'FWHM~',round(x[sel,0].max()-x[sel,0].min(),3), iso(mz,x[k,0],nC))
for mz,rt in [(432.2017,3.18),(418.2224,3.18),(256.1696,3.40),(270.1489,4.35),(265.0835,4.29),(243.1016,3.66)]:
    hits=[s for s in M2 if abs(s['pmz']-mz)<0.01 and abs(s['rt']-rt)<0.4]
    print('MS2',mz,len(hits))
    for s in hits[:2]:
        o=np.argsort(s['i'])[::-1][:10]; print('   ',round(s['rt'],2),[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in o])
EOF
.home/venv/bin/python .home/h2a.py
```
output:
```
R
chk.py
chk2.py
chk3.py
chk4.py
drugs.txt
feat.py
ms2.py
parse.py
screen.py
spec.pkl
venv
DPH 256.1696 apex 3.403 3.86e+06 FWHM~ 0.012 mono=3.86e+06 obs_mz=256.1698 M+1=19.2% (exp~18.4) M+2=1.8%
DPH-NO 272.1645 apex 3.55 1.67e+06 FWHM~ 0.016 mono=1.67e+06 obs_mz=272.1647 M+1=18.0% (exp~18.4) M+2=1.7%
norDPH 242.1539 apex 3.326 5.04e+05 FWHM~ 0.018 mono=5.04e+05 obs_mz=242.1542 M+1=16.8% (exp~17.3) M+2=1.7%
DPH-Ngluc 432.2017 apex 3.18 1.06e+06 FWHM~ 0.017 mono=1.06e+06 obs_mz=432.2024 M+1=25.0% (exp~24.8) M+2=4.7%
418 418.2224 apex 3.175 4.24e+05 FWHM~ 0.019 mono=4.24e+05 obs_mz=418.2230 M+1=25.6% (exp~23.8) M+2=4.1%
DPMAA Na 265.0835 apex 4.286 1.13e+05 FWHM~ 0.0 mono=1.13e+05 obs_mz=265.0836 M+1=16.6% (exp~16.2) M+2=0.0%
SMZ 271.0318 apex 2.46 1.94e+07 FWHM~ 0.03 mono=1.94e+07 obs_mz=271.0318 M+1=10.4% (exp~9.7) M+2=0.0%
fexo 502.2952 apex 4.997 3.57e+06 FWHM~ 0.015 mono=3.57e+06 obs_mz=502.2934 M+1=29.8% (exp~34.6) M+2=5.0%
piperine 286.1438 apex 4.613 3.41e+07 FWHM~ 0.009 mono=3.41e+07 obs_mz=286.1439 M+1=19.1% (exp~18.4) M+2=1.8%
MS2 432.2017 1
    3.19 [(167.0858, 100), (256.1697, 4), (167.0712, 3), (131.0343, 2), (85.029, 2), (131.5529, 2), (202.1678, 2), (250.4337, 1), (68.7092, 1), (136.6951, 1)]
MS2 418.2224 1
    3.19 [(167.0858, 100), (91.9527, 7), (393.5159, 6), (399.7514, 6), (84.4784, 6), (74.591, 6), (59.0433, 5), (119.4398, 5), (77.7856, 5), (81.9895, 5)]
MS2 256.1696 1
    3.42 [(167.0858, 100), (165.0704, 2), (152.0623, 1), (166.0786, 0), (112.2905, 0), (1
... [277 more chars in r30.json]
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h1a.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
e={'C':12.0,'H':1.00782503,'N':14.00307401,'O':15.99491462,'S':31.97207069}
th=9*e['C']+10*e['H']+4*e['N']+2*e['O']+2*e['S']+1.00727646
print('theor MH',th)
# apex scan
def near(s,x,tol):
    m,i=s['mz'],s['i'];sel=np.abs(m-x)<tol
    return (m[sel][i[sel].argmax()],i[sel].max()) if sel.any() else (None,0)
xs=[(s['rt'],near(s,th,0.005)[1]) for s in M1]
k=int(np.argmax([x[1] for x in xs])); s=M1[k]
print('apex rt',s['rt'],'I',xs[k][1])
# peak width
I=np.array([x[1] for x in xs]); rts=np.array([x[0] for x in xs]); half=I>I[k]/2
print('FWHM range', rts[half].min(), rts[half].max())
# sum over 5 scans around apex for isotopes with narrow windows
offs={'M':0,'13C':1.003355,'15N':0.997035,'33S':0.999387,'34S':1.995796,'13C2':2.00671,'37Cl':1.997050,'18O':2.004246,'13C34S':2.999151}
tot={}
for j in range(k-3,k+4):
    for n,o in offs.items():
        mz,it=near(M1[j],th+o,0.0015); tot[n]=tot.get(n,0)+it
        if j==k: print(n, mz, f"{it:.2e}", None if mz is None else round((mz-th-o)/th*1e6,1),'ppm')
print({n:round(v/tot['M']*100,2) for n,v in tot.items()})
# Na, K adducts, dimer
for n,x in [('Na',th-1.00727646+22.98922),('K',th-1.00727646+38.96316),('2M+H',2*(th-1.00727646)+1.00727646),('in-source156',156.01138)]:
    mz,it=near(s,x,0.003); print(n,x,mz,f"{it:.2e}")
print('--- all MS2 of 271.03')
for t in M2:
    if abs(t['pmz']-th)<0.01:
        o=np.argsort(t['i'])[::-1][:12]
        print(round(t['rt'],2),f"{t['pint']:.1e}",[(round(float(t['mz'][j]),4),round(100*t['i'][j]/t['i'][o[0]],1)) for j in o])
EOF
.home/venv/bin/python .home/h1a.py
```
output:
```
theor MH 271.03179342000004
apex rt 2.4600742 I 19358800.0
FWHM range 2.4409787 2.470672
M 271.0318298339844 1.94e+07 0.1 ppm
13C 272.0348205566406 2.01e+06 -1.2 ppm
15N None 0.00e+00 None ppm
33S None 0.00e+00 None ppm
34S 273.0269470214844 1.59e+06 -2.4 ppm
13C2 None 0.00e+00 None ppm
37Cl None 0.00e+00 None ppm
18O None 0.00e+00 None ppm
13C34S 274.0307312011719 1.58e+05 -0.8 ppm
{'M': np.float64(100.0), '13C': np.float64(10.37), '15N': np.float64(0.0), '33S': np.float64(0.0), '34S': np.float64(8.46), '13C2': np.float64(0.0), '37Cl': np.float64(0.0), '18O': np.float64(0.0), '13C34S': np.float64(0.84)}
Na 293.01373696 293.013671875 1.21e+06
K 308.98767696000004 308.9876708984375 2.59e+05
2M+H 541.05631038 541.0567016601562 3.70e+05
in-source156 156.01138 156.01104736328125 3.19e+05
--- all MS2 of 271.03
2.32 3.9e+05 [(156.0115, np.float64(100.0)), (108.0449, np.float64(47.1)), (92.0501, np.float64(18.5)), (271.0323, np.float64(10.1)), (110.0602, np.float64(6.6)), (68.0501, np.float64(5.8)), (116.0283, np.float64(3.9)), (69.3909, np.float64(3.2)), (280.3293, np.float64(3.1)), (115.6902, np.float64(3.0)), (66.856, np.float64(3.0)), (69.3793, np.float64(3.0))]
2.57 1.6e+05 [(156.0116, np.float64(100.0)), (108.0449, np.float64(32.3)), (92.05, np.float64(16.4)), (212.7316, np.float64(11.7)), (62.9076, np.float64(9.5)), (68.6499, np.float64(9.4)), (142.5326, np.float64(9.2)), (85.9368, np.float64(9.1)), (128.0258, np.float64(9.0)), (61.596, np.float64(8.5)), (67.3331, np.float64(
... [34 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE; ls .home; cat > .home/pip1.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
def peaks(x):
    mx=x[:,1].max()
    return [(round(x[j,0],2),f"{x[j,1]:.1e}") for j in range(2,len(x)-2) if x[j,1]>max(mx*0.02,3e4) and x[j,1]==x[j-2:j+3,1].max()]
L=[('piperine/isomers C17H19NO3',286.1438),('piperine Na',308.1257),('piperine 2M+H',571.2803),('piperine 13C',287.1472),
('piperanine/methylcatechol C17H21NO3',288.1594),('piperettine C19H21NO3',312.1594),('piperyline C16H17NO3',272.1281),('piperlonguminine/demethylenyl C16H19NO3',274.1438),
('pellitorine C14H25NO',224.2009),('guineensine C24H33NO3',384.2533),('pipernonaline C21H27NO3',342.2064),('piperolein B C21H29NO3',344.2220),('retrofractamideA C20H25NO3',328.1907),('dehydropipernonaline C21H25NO3',340.1907),('piperoleinA C19H25NO3',316.1907),
('piperic acid C12H10O4',219.0652),('piperonal',151.0390),('piperonylic acid',167.0339),('OH-piperine C17H19NO4',302.1387),('piperine+gluc(catechol)',450.1758),('methylcatechol-piperine gluc',464.1915),('catechol piperine sulfate',354.1006),('methylcatechol sulfate',368.1162),('dihydro-gluc 466',466.2071),('piperine carboxylic (piperidine ring oxid) C17H17NO4',300.1230),('C17H19NO5 diOH',318.1336),
('piperoyl glycine C14H13NO5',276.0866),('5-(3,4-methylenedioxyphenyl)pentanoic',223.0965),('vanillic/ferul?',195.0652)]
for n,mz in L:
    x=xic(mz); k=x[:,1].argmax(); print(f"{n:45s} {mz:.4f} apex {x[k,0]:.2f} {x[k,1]:.2e}", peaks(x)[:6])
EOF
.home/venv/bin/python .home/pip1.py
```
output:
```
R
chk.py
chk2.py
chk3.py
chk4.py
drugs.txt
feat.py
h1a.py
h2a.py
ms2.py
parse.py
screen.py
spec.pkl
venv
piperine/isomers C17H19NO3                    286.1438 apex 4.61 3.41e+07 [(np.float64(4.61), '3.4e+07'), (np.float64(4.65), '1.1e+07')]
piperine Na                                   308.1257 apex 4.60 1.29e+06 [(np.float64(4.6), '1.3e+06'), (np.float64(4.65), '6.3e+05')]
piperine 2M+H                                 571.2803 apex 4.61 5.05e+05 [(np.float64(4.61), '5.1e+05'), (np.float64(4.65), '1.3e+05')]
piperine 13C                                  287.1472 apex 4.61 6.49e+06 [(np.float64(4.61), '6.5e+06'), (np.float64(4.65), '2.0e+06')]
piperanine/methylcatechol C17H21NO3           288.1594 apex 4.59 1.21e+05 [(np.float64(3.31), '6.1e+04'), (np.float64(3.4), '6.4e+04'), (np.float64(4.01), '5.0e+04'), (np.float64(4.02), '5.3e+04'), (np.float64(4.03), '3.3e+04'), (np.float64(4.59), '1.2e+05')]
piperettine C19H21NO3                         312.1594 apex 5.02 2.36e+06 [(np.float64(4.99), '2.1e+06'), (np.float64(5.02), '2.4e+06')]
piperyline C16H17NO3                          272.1281 apex 4.26 2.89e+05 [(np.float64(3.88), '3.2e+04'), (np.float64(4.26), '2.9e+05'), (np.float64(4.34), '6.5e+04')]
piperlonguminine/demethylenyl C16H19NO3       274.1438 apex 4.47 1.28e+04 []
pellitorine C14H25NO                          224.2009 apex 5.18 5.87e+03 []
guineensine C24H33NO3                         384.2533 apex 5.86 1.50e+04 []
pipernonaline C21H27NO3                       342.20
... [2109 more chars in r32.json]
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/mat.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
for n,mz in [('creatinine',114.0662),('hippurate',180.0655),('LPC16:0',496.3398),('LPC18:2',520.3398),('PC34:2',758.5694),('carnitine',162.1125),('Trp',205.0972),('Phe',166.0863),('cortisol',363.2166),('bilirubin',585.2708),('GCDCA',450.3214),('indoxylsulfate(+)',214.0168),('p-cresol sulfate NH4',206.0481),('uric acid',169.0356),('TMAO',76.0757),('PAG',265.1183),('urobilin',591.3177),('cholesterol-H2O',369.3516),('sphingosine1P',380.2560),('albumin? no',0)][:-1]:
    x=xic(mz); k=x[:,1].argmax(); print(f"{n:16s} {mz:.4f} {x[k,0]:.2f} {x[k,1]:.2e}")
tic=np.array([s['i'].sum() for s in M1]); print('TIC max',tic.max(), 'median',np.median(tic))
EOF
.home/venv/bin/python .home/mat.py
```
output:
```
creatinine       114.0662 0.00 0.00e+00
hippurate        180.0655 1.61 3.18e+05
LPC16:0          496.3398 5.19 6.82e+05
LPC18:2          520.3398 5.03 5.13e+05
PC34:2           758.5694 6.89 8.63e+03
carnitine        162.1125 0.25 2.43e+07
Trp              205.0972 0.98 2.10e+07
Phe              166.0863 0.49 5.71e+07
cortisol         363.2166 3.43 8.18e+05
bilirubin        585.2708 7.28 7.26e+06
GCDCA            450.3214 4.37 1.57e+06
indoxylsulfate(+) 214.0168 0.73 1.32e+04
p-cresol sulfate NH4 206.0481 0.34 3.59e+04
uric acid        169.0356 0.34 5.30e+06
TMAO             76.0757 0.00 0.00e+00
PAG              265.1183 1.90 2.71e+06
urobilin         591.3177 4.30 1.66e+04
cholesterol-H2O  369.3516 6.91 2.22e+04
sphingosine1P    380.2560 4.67 3.13e+05
TIC max 994482267.4375 median 8999493.956665039
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h1b.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].max() if hi>lo else 0))
    x=np.array(out);k=x[:,1].argmax()
    pk=[(round(x[j,0],2),f"{x[j,1]:.1e}") for j in range(1,len(x)-1) if x[j,1]>max(x[k,1]*0.05,3e3) and x[j,1]>=x[j-1,1] and x[j,1]>x[j+1,1]]
    return round(x[k,0],2),f"{x[k,1]:.1e}",pk[:5]
P=271.0317934; H=1.00727646
cands={'N4-acetyl':P+42.010565,'N1/N4-gluc':P+176.032088,'+O (OH)':P+15.994915,'+O gluc':P+15.994915+176.032088,'+O sulfate':P+15.994915+79.956815,'N4-sulfate':P+79.956815,'N4-formyl':P+27.994915,'desamino/-NH+O':P-15.010899+15.994915-0.0,'hydroxymethyl (CH3->CH2OH)':P+15.994915,'COOH (CH3->COOH)':P+29.974179,'N4-acetyl+OH':P+42.010565+15.994915,'aminomethylthiadiazole':116.027744,'sulfanilic acid':174.021878,'N4-glucoside':P+162.052824,'N4-acetyl Na':P+42.010565-H+22.98922,
'Trp':205.097154,'creatinine':114.066188,'hippurate':180.065520,'phenylalanine':166.086255,'carnitine':162.112455,'kynurenine':209.092068,'indoxyl sulfate(+H)':214.017215,'cortisol':363.216600}
for n,mz in cands.items(): print(n,round(mz,4),xic(mz))
for n,mz in [('acetyl',P+42.010565),('gluc',P+176.032088),('OH',P+15.994915)]:
    for t in M2:
        if abs(t['pmz']-mz)<0.01: print('MS2',n,round(t['rt'],2))
# any MS2 containing 156.0114 & 108.0444 (sulfanilyl) other than parent
print('--- spectra with 156.011 fragment')
for t in M2:
    m,i=t['mz'],t['i']; a=np.abs(m-156.0114)<0.003; b=np.abs(m-92.0495)<0.003
    if a.any() and i[a].max()>0.1*i.max(): print(round(t['pmz'],4),round(t['rt'],2),f"{t['pint']:.1e}", 'has92' if b.any() else '')
print('--- spectra with 198.022 (N4-acetylsulfanilyl)')
for t in M2:
    m,i=t['mz'],t['i']; a=np.abs(m-198.0219)<0.003
    if a.any() and i[a].max()>0.1*i.max(): print(round(t['pmz'],4),round(t['rt'],2))
EOF
.home/venv/bin/python .home/h1b.py
```
output:
```
N4-acetyl 313.0424 (np.float64(0.0), '0.0e+00', [])
N1/N4-gluc 447.0639 (np.float64(3.04), '2.6e+03', [])
+O (OH) 287.0267 (np.float64(0.0), '0.0e+00', [])
+O gluc 463.0588 (np.float64(0.0), '0.0e+00', [])
+O sulfate 366.9835 (np.float64(0.0), '0.0e+00', [])
N4-sulfate 350.9886 (np.float64(4.56), '3.1e+03', [(np.float64(4.56), '3.1e+03')])
N4-formyl 299.0267 (np.float64(2.66), '1.2e+05', [(np.float64(2.6), '4.5e+04'), (np.float64(2.6), '4.7e+04'), (np.float64(2.61), '5.9e+04'), (np.float64(2.63), '6.4e+04'), (np.float64(2.64), '7.8e+04')])
desamino/-NH+O 272.0158 (np.float64(0.23), '9.0e+03', [(np.float64(0.23), '9.0e+03')])
hydroxymethyl (CH3->CH2OH) 287.0267 (np.float64(0.0), '0.0e+00', [])
COOH (CH3->COOH) 301.006 (np.float64(0.0), '0.0e+00', [])
N4-acetyl+OH 329.0373 (np.float64(0.0), '0.0e+00', [])
aminomethylthiadiazole 116.0277 (np.float64(0.0), '0.0e+00', [])
sulfanilic acid 174.0219 (np.float64(1.17), '3.1e+04', [(np.float64(0.59), '3.5e+03'), (np.float64(0.69), '5.6e+03'), (np.float64(0.71), '4.0e+03'), (np.float64(0.73), '8.8e+03'), (np.float64(0.73), '1.1e+04')])
N4-glucoside 433.0846 (np.float64(0.0), '0.0e+00', [])
N4-acetyl Na 335.0243 (np.float64(0.0), '0.0e+00', [])
Trp 205.0972 (np.float64(0.98), '2.1e+07', [(np.float64(0.73), '6.1e+06'), (np.float64(0.74), '9.5e+06'), (np.float64(0.75), '1.0e+07'), (np.float64(0.76), '8.3e+06'), (np.float64(0.76), '9.0e+06')])
creatinine 114.0662 (np.float64(0.0), '0.0e+00', [])
hippurate 180.0655 (np.float64(1.61), '3.2e+0
... [1203 more chars in r34.json]
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/pip2.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M2=[s for s in S if s['ms']==2]
def has(s,f,frac=0.05):
    sel=np.abs(s['mz']-f)<0.003
    return sel.any() and s['i'][sel].max()>frac*s['i'].max()
for tag,fr in [('135.0441 MDP-benzyl',135.0441),('201.0546 piperoyl',201.0546),('112.0757 piperidinyl-CO',112.0757),('203.0703 dihydro/methoxy-hydroxy',203.0703),('137.0597 vanillyl',137.0597),('227.0703 piperettoyl',227.0703),('189.0546 C11H9O3?',189.0546),('84.0808 piperidinium',84.0808)]:
    print('##',tag)
    for s in M2:
        if has(s,fr):
            o=np.argsort(s['i'])[::-1][:6]
            print(f"   {s['pmz']:.4f} rt{s['rt']:.2f} I{s['pint']:.1e}",[(round(float(s['mz'][j]),3),int(100*s['i'][j]/s['i'][o[0]])) for j in o])
lo=min(s['mz'].min() for s in S if s['ms']==1 and len(s['mz'])); print('min mz MS1',lo)
EOF
.home/venv/bin/python .home/pip2.py
```
output:
```
## 135.0441 MDP-benzyl
   302.1389 rt3.62 I4.5e+05 [(201.055, 100), (302.139, 46), (135.044, 9), (171.045, 6), (201.073, 6), (143.05, 4)]
   209.1174 rt4.49 I1.7e+06 [(209.117, 100), (153.055, 59), (139.039, 38), (135.044, 17), (209.06, 17), (150.066, 9)]
   194.1177 rt4.61 I2.2e+05 [(194.118, 100), (166.087, 55), (179.095, 18), (151.063, 16), (99.711, 11), (135.044, 11)]
   286.1439 rt4.62 I4.2e+07 [(201.055, 100), (286.144, 75), (135.044, 18), (112.076, 6), (171.044, 5), (143.049, 5)]
   284.1283 rt4.85 I1.3e+06 [(201.055, 100), (284.128, 69), (135.044, 62), (110.061, 11), (171.045, 6), (201.074, 4)]
## 201.0546 piperoyl
   302.1389 rt3.62 I4.5e+05 [(201.055, 100), (302.139, 46), (135.044, 9), (171.045, 6), (201.073, 6), (143.05, 4)]
   316.2482 rt4.06 I1.4e+05 [(85.029, 100), (316.248, 42), (201.055, 29), (257.174, 16), (197.061, 14), (261.449, 13)]
   201.0547 rt4.08 I2.3e+05 [(201.055, 100), (115.055, 92), (131.975, 64), (171.044, 61), (143.05, 51), (115.98, 23)]
   286.1439 rt4.62 I4.2e+07 [(201.055, 100), (286.144, 75), (135.044, 18), (112.076, 6), (171.044, 5), (143.049, 5)]
   284.1283 rt4.85 I1.3e+06 [(201.055, 100), (284.128, 69), (135.044, 62), (110.061, 11), (171.045, 6), (201.074, 4)]
## 112.0757 piperidinyl-CO
   476.1923 rt3.53 I2.1e+05 [(215.071, 100), (300.159, 88), (112.076, 74), (352.276, 44), (169.065, 41), (211.638, 37)]
   490.2077 rt3.62 I1.7e+05 [(229.087, 100), (112.076, 84), (314.176, 58), (375.026, 46), (163.885, 44), (68.58, 40)]
   197.1647 rt4.0
... [1647 more chars in r35.json]
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h1c.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M2=[s for s in S if s['ms']==2]
e={'C':12.0,'H':1.00782503,'N':14.00307401,'O':15.99491462,'S':31.97207069,'34S':33.96786701}
def m(f):
    import re
    return sum(e[a]*(int(n) if n else 1) for a,n in re.findall(r'(34S|[A-Z][a-z]?)(\d*)',f))-0.00054858
fr={'C6H6NO2S+ sulfanilyl':'C6H6NO2S','C6H6NO+':'C6H6NO','C6H6N+':'C6H6N','C3H6N3S+ aminomethylthiadiazole':'C3H6N3S','C6H8NO+':'C6H8NO','C3H4N2+? ':'C3H4N2','C2H4N2? ':'C3H6N','MH-SO2 C9H11N4S':'C9H11N4S','C6H6NO2[34S] ':'C6H6NO234S','C3H6N3[34S]':'C3H6N334S'}
sp=[t for t in M2 if abs(t['pmz']-271.032)<0.01][0]
def find(t,x):
    mm,ii=t['mz'],t['i'];sel=np.abs(mm-x)<0.005
    return (round(float(mm[sel][ii[sel].argmax()]),4), round(100*ii[sel].max()/ii.max(),1)) if sel.any() else None
for n,f in fr.items():
    x=m(f); h=find(sp,x); print(n,round(x,4),h, None if not h else round((h[0]-x)/x*1e6,1))
print('--- 274.03 isotopologue MS2 (isolation includes 273.027 34S?)')
for t in M2:
    if abs(t['pmz']-274.0309)<0.01:
        print('pmz',t['pmz'],'rt',t['rt'])
        for x in [156.0114,158.0072,108.0444,92.0495,116.0277,118.0235,271.0318,273.0276,274.031]:
            print('  ',x,find(t,x))
EOF
.home/venv/bin/python .home/h1c.py
```
output:
```
C6H6NO2S+ sulfanilyl 156.0114 (156.0115, np.float64(100.0)) 0.8
C6H6NO+ 108.0444 (108.0449, np.float64(47.1)) 4.7
C6H6N+ 92.0495 (92.0501, np.float64(18.5)) 6.8
C3H6N3S+ aminomethylthiadiazole 116.0277 (116.0283, np.float64(3.9)) 5.2
C6H8NO+ 110.06 (110.0602, np.float64(6.6)) 1.5
C3H4N2+?  68.0369 None None
C2H4N2?  56.0495 None None
MH-SO2 C9H11N4S 207.0699 None None
C6H6NO2[34S]  3866.8316 None None
C3H6N3[34S] 4751.0452 None None
--- 274.03 isotopologue MS2 (isolation includes 273.027 34S?)
pmz 274.030883789063 rt 2.4461124
   156.0114 (156.0123, np.float64(43.3))
   158.0072 (158.0072, np.float64(74.9))
   108.0444 (108.0449, np.float64(57.3))
   92.0495 None
   116.0277 None
   118.0235 None
   271.0318 None
   273.0276 None
   274.031 None
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/pip3.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M2=[s for s in S if s['ms']==2]
for mz,rt in [(239.0914,2.82),(223.0965,3.9),(195.1017,4.82),(251.1279,4.49),(209.1174,4.49),(284.1283,4.85),(476.1923,3.53),(490.2077,3.62),(194.1177,4.61)]:
    c=[s for s in M2 if abs(s['pmz']-mz)<0.01 and abs(s['rt']-rt)<0.6]
    if not c: print(mz,'none'); continue
    s=max(c,key=lambda s:s['pint'])
    o=np.argsort(s['i'])[::-1][:14]
    print(mz,rt,[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in sorted(o,key=lambda j:-s['mz'][j])])
EOF
.home/venv/bin/python .home/pip3.py
```
output:
```
239.0914 2.82 [(239.0916, 26), (221.0808, 9), (203.0707, 1), (193.0862, 100), (179.0705, 90), (177.0913, 1), (175.0762, 2), (165.0545, 5), (161.06, 1), (149.0965, 1), (147.0811, 3), (133.065, 1), (105.0705, 2), (55.0187, 1)]
223.0965 3.9 [(223.0972, 0), (195.1018, 0), (181.1186, 0), (181.0862, 100), (181.0533, 0), (177.0909, 0), (163.0754, 4), (153.0548, 3), (148.7893, 0), (139.0391, 2), (135.0801, 0), (121.0288, 0), (113.023, 0), (71.0498, 0)]
195.1017 4.82 [(195.1021, 5), (167.0705, 100), (167.0591, 1), (154.8948, 0), (149.0599, 29), (144.5829, 0), (139.0392, 2), (135.5007, 0), (123.0808, 12), (121.0287, 9), (111.3898, 0), (99.56, 0), (95.0498, 97), (54.8702, 0)]
251.1279 4.49 [(209.1174, 100), (209.1018, 0), (202.705, 0), (153.0548, 13), (139.0392, 8), (135.0443, 2), (113.3173, 0), (102.0044, 1), (99.3414, 0), (67.3597, 1), (65.5554, 0), (58.4266, 0), (57.0708, 1), (52.4693, 0)]
209.1174 4.49 [(209.1375, 5), (209.1174, 100), (209.0602, 17), (196.6017, 2), (167.8939, 3), (153.0548, 59), (150.0661, 9), (139.039, 38), (135.0443, 17), (121.0287, 5), (107.8036, 2), (82.4109, 2), (78.9391, 2), (57.0705, 6)]
284.1283 4.85 [(284.1599, 3), (284.1285, 69), (259.2138, 2), (259.1841, 2), (201.0735, 4), (201.0549, 100), (173.0602, 3), (171.0445, 6), (164.6511, 2), (149.0838, 2), (143.0493, 4), (135.0444, 62), (115.0545, 3), (110.0607, 11)]
476.1923 3.53 [(352.2756, 44), (316.1986, 35), (300.1592, 88), (215.0707, 100), (211.6382, 37), (211.4869, 33), (169.0651, 41), (112.076, 74), (86.0
... [481 more chars in r37.json]
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h1d.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]
def prof(mz,ppm):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)])
        out.append((s['rt'],(m[lo:hi][s['i'][lo:hi].argmax()] if hi>lo else 0),(s['i'][lo:hi].max() if hi>lo else 0)))
    return out
for n,mz in [('N4-acetylSMZ',313.0424),('N4-acetyl Na',335.0243),('N4-formyl?',299.0267)]:
    x=prof(mz,20); k=max(range(len(x)),key=lambda j:x[j][2])
    print(n,mz,'max',round(x[k][0],2),x[k][1],f"{x[k][2]:.1e}")
# N4-formyl check isotope at apex
x=prof(299.0267,5);k=max(range(len(x)),key=lambda j:x[j][2]); s=M1[k]
m,i=s['mz'],s['i']
for d in [0,1.003355,1.995796]:
    sel=np.abs(m-(299.0267+d))<0.0015; print(' 299 iso',d,(m[sel],i[sel]))
# how many scans with SMZ > 1e6 (peak duration)
x=prof(271.0318,5); print('scans>1e6',sum(1 for r in x if r[2]>1e6), 'range',min(r[0] for r in x if r[2]>1e5),max(r[0] for r in x if r[2]>1e5))
EOF
.home/venv/bin/python .home/h1d.py
```
output:
```
N4-acetylSMZ 313.0424 max 5.25 313.04522705078125 3.5e+03
N4-acetyl Na 335.0243 max 1.57 335.0186767578125 3.4e+03
N4-formyl? 299.0267 max 2.66 299.0270080566406 1.2e+05
 299 iso 0 (array([299.02700806]), array([119314.1796875]))
 299 iso 1.003355 (array([300.03018188]), array([15871.09667969]))
 299 iso 1.995796 (array([301.02249146]), array([13273.64550781]))
scans>1e6 45 range 2.311013 2.5818109
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/pip4.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
rts=np.array([s['rt'] for s in M1])
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append(s['i'][lo:hi].sum())
    return np.array(out)
def area(mz,rt,w=0.15):
    x=xic(mz); sel=np.abs(rts-rt)<w; return np.trapz(x[sel],rts[sel]) if sel.sum()>1 else 0, x[sel].max() if sel.any() else 0
for n,mz,rt in [('piperine',286.1438,4.61),('piperine iso 4.65?',286.1438,4.66),('piperettine',312.1594,5.0),('piperyline',272.1281,4.26),('dehydropiperine',284.1281,4.85),('OH-piperine',302.1387,3.62),('MeCatPip-gluc',464.1915,3.31),('CatPiperettine-gluc',476.1915,3.53),('MeCatPiperettine-gluc',490.2071,3.62),
 ('sulfamethizole',271.0318,2.46),('diphenhydramine',256.1696,3.40),('DPH-Noxide',272.1645,3.55),('DPH-Ngluc',432.2017,3.18),('fexofenadine',502.2952,5.0)]:
    a,m=area(mz,rt); print(f"{n:24s} {mz:.4f} rt{rt} area {a:.2e} max {m:.2e}")
print('--- curcuminoids/supplement co-ingredients')
for n,mz in [('curcumin',369.1333),('demethoxycurcumin',339.1227),('bisdemethoxy',309.1121),('THC-curcumin',373.1646),('hexahydrocurcumin',375.1802),('curcumin gluc',545.1654),('THcurc gluc',549.1967),('ferulic',195.0652),('resveratrol',229.0859),('quercetin',303.0499),('gingerol6',295.1904),('shogaol6',277.1798),('boswellicAKBA',513.3575),('capsaicin',306.2064),('CoQ10',863.6912),('genistein',271.0601),('berberine',336.1230),('silibinin',483.1286)]:
    x=xic(mz); k=x.argmax(); print(f"{n:18s} {mz:.4f} {rts[k]:.2f} {x[k]:.1e}")
for s in M2:
    if abs(s['pmz']-286.1438)<0.01 or abs(s['pmz']-312.1594)<0.01: print('ms2',round(s['pmz'],4),round(s['rt'],2),f"{s['pint']:.1e}")
EOF
.home/venv/bin/python .home/pip4.py 2>&1 | grep -v Warn
```
output:
```
Traceback (most recent call last):
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/pip4.py", line 14, in <module>
    a,m=area(mz,rt); print(f"{n:24s} {mz:.4f} rt{rt} area {a:.2e} max {m:.2e}")
        ^^^^^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/pip4.py", line 11, in area
    x=xic(mz); sel=np.abs(rts-rt)<w; return np.trapz(x[sel],rts[sel]) if sel.sum()>1 else 0, x[sel].max() if sel.any() else 0
                                            ^^^^^^^^
  File "/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb048/.home/venv/lib/python3.12/site-packages/numpy/__init__.py", line 769, in __getattr__
    raise AttributeError(f"module {__name__!r} has no attribute {attr!r}")
AttributeError: module 'numpy' has no attribute 'trapz'. Did you mean: 'trace'?
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE; sed -i 's/np.trapz/np.trapezoid/' .home/pip4.py; .home/venv/bin/python .home/pip4.py 2>&1 | grep -v Warn
```
output:
```
piperine                 286.1438 rt4.61 area 1.11e+06 max 3.41e+07
piperine iso 4.65?       286.1438 rt4.66 area 1.11e+06 max 3.41e+07
piperettine              312.1594 rt5.0 area 1.56e+05 max 2.36e+06
piperyline               272.1281 rt4.26 area 9.07e+03 max 2.89e+05
dehydropiperine          284.1281 rt4.85 area 3.77e+04 max 1.53e+06
OH-piperine              302.1387 rt3.62 area 1.17e+04 max 3.95e+05
MeCatPip-gluc            464.1915 rt3.31 area 5.92e+04 max 2.26e+06
CatPiperettine-gluc      476.1915 rt3.53 area 7.37e+03 max 1.56e+05
MeCatPiperettine-gluc    490.2071 rt3.62 area 1.23e+04 max 4.53e+05
sulfamethizole           271.0318 rt2.46 area 1.21e+06 max 1.94e+07
diphenhydramine          256.1696 rt3.4 area 1.04e+05 max 3.86e+06
DPH-Noxide               272.1645 rt3.55 area 3.55e+04 max 1.67e+06
DPH-Ngluc                432.2017 rt3.18 area 2.51e+04 max 1.06e+06
fexofenadine             502.2952 rt5.0 area 9.42e+04 max 3.57e+06
--- curcuminoids/supplement co-ingredients
curcumin           369.1333 4.74 2.6e+03
demethoxycurcumin  339.1227 5.12 9.6e+03
bisdemethoxy       309.1121 4.64 5.9e+03
THC-curcumin       373.1646 3.39 6.8e+03
hexahydrocurcumin  375.1802 4.40 8.2e+03
curcumin gluc      545.1654 0.00 0.0e+00
THcurc gluc        549.1967 2.41 2.1e+03
ferulic            195.0652 3.47 1.7e+04
resveratrol        229.0859 5.02 3.0e+04
quercetin          303.0499 0.00 0.0e+00
gingerol6          295.1904 4.70 4.9e+04
shogaol6           277.1798 5.51 3.8e+04
boswellicAKBA   
... [281 more chars in r40.json]
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE; cat > .home/h2b.py <<'EOF'
import pickle,numpy as np
S=pickle.load(open('.home/spec.pkl','rb'))
M1=[s for s in S if s['ms']==1]; M2=[s for s in S if s['ms']==2]
def xic(mz,ppm=5):
    out=[]
    for s in M1:
        m=s['mz'];lo,hi=np.searchsorted(m,[mz*(1-ppm*1e-6),mz*(1+ppm*1e-6)]);out.append((s['rt'],s['i'][lo:hi].sum()))
    return np.array(out)
ref=xic(167.0855); rts=ref[:,0]
w=(rts>4.1)&(rts<4.5); r=ref[w,1]
# correlate all ions in window with 167 profile
idx=np.where(w)[0]
cand={}
for j in idx:
    s=M1[j]
    for mz,it in zip(s['mz'],s['i']):
        if it>3e4: cand.setdefault(round(mz,3),0); cand[round(mz,3)]=max(cand[round(mz,3)],it)
res=[]
for k,v in cand.items():
    x=xic(k,8)[w,1]
    if x.std()>0:
        c=np.corrcoef(x,r)[0,1]
        if c>0.8: res.append((v,k,round(c,3),round(rts[idx][x.argmax()],3)))
for t in sorted(res,reverse=True)[:30]: print(t)
print('---MS2 at 4.2-4.4 with 167 fragment')
for s in M2:
    if 4.15<s['rt']<4.45 and len(s['mz']):
        sel=np.abs(s['mz']-167.0855)<0.003
        if sel.any() and s['i'][sel].max()>0.3*s['i'].max():
            o=np.argsort(s['i'])[::-1][:6]; print(round(s['rt'],2),round(s['pmz'],4),[(round(float(s['mz'][j]),4),int(100*s['i'][j]/s['i'][o[0]])) for j in o])
for n,mz in [('didesmethylDPH',228.1383),('DPMAA NH4',260.1281),('DPMAA K',281.0575),('DPMAA glutamine',371.1601),('DPMAA glycine',300.1230),('OH-DPH gluc',448.1966),('DPMAA+2Na-H',287.0655),('benzhydrol in-source',167.0855)]:
    x=xic(mz); k=x[:,1].argmax(); print(n,mz,round(x[k,0],2),f"{x[k,1]:.1e}")
EOF
.home/venv/bin/python .home/h2b.py
```
output:
```
(np.float64(3980683.5), np.float64(167.086), np.float64(1.0), np.float64(4.286))
(np.float64(604393.3125), np.float64(168.089), np.float64(0.999), np.float64(4.286))
(np.float64(184757.515625), np.float64(289.216), np.float64(0.993), np.float64(4.286))
(np.float64(113236.0390625), np.float64(265.084), np.float64(0.987), np.float64(4.286))
(np.float64(105680.1875), np.float64(289.217), np.float64(0.993), np.float64(4.286))
(np.float64(82065.59375), np.float64(445.295), np.float64(0.875), np.float64(4.302))
(np.float64(74139.5), np.float64(633.256), np.float64(0.958), np.float64(4.286))
(np.float64(65848.3203125), np.float64(498.343), np.float64(0.864), np.float64(4.295))
(np.float64(55761.2578125), np.float64(265.083), np.float64(0.987), np.float64(4.286))
(np.float64(54890.20703125), np.float64(1294.862), np.float64(0.847), np.float64(4.295))
(np.float64(51965.54296875), np.float64(230.248), np.float64(0.949), np.float64(4.286))
(np.float64(50368.828125), np.float64(1083.149), np.float64(0.912), np.float64(4.286))
(np.float64(45301.9609375), np.float64(167.085), np.float64(1.0), np.float64(4.286))
(np.float64(39851.76953125), np.float64(445.296), np.float64(0.875), np.float64(4.302))
(np.float64(39484.921875), np.float64(290.219), np.float64(0.974), np.float64(4.286))
(np.float64(38779.86328125), np.float64(427.285), np.float64(0.909), np.float64(4.286))
(np.float64(33990.03125), np.float64(169.092), np.float64(0.985), np.float64(4.286))
(np.float64(32962.67578125), np.float6
... [753 more chars in r41.json]
```
### r42 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
print(json.load(open('r11.json'))['summary'])
print(json.load(open('r8.json'))['summary'][3000:6000])
print(json.load(open('r6.json'))['summary'][3000:7000])
"
```
output:
```
286.1439 rt=4.61 I=3.4e+07  205.0971 rt=0.98 I=2.1e+07  271.0318 rt=2.46 I=1.9e+07  
188.0706 rt=0.98 I=1.7e+07  239.0914 rt=2.82 I=1.2e+07  293.0979 rt=0.84 I=1.2e+07  
469.3891 rt=6.81 I=1.0e+07  584.2633 rt=7.28 I=9.3e+06  585.2691 rt=7.28 I=7.3e+06  
183.1494 rt=3.12 I=6.6e+06  287.1472 rt=4.61 I=6.5e+06  346.0099 rt=6.21 I=6.3e+06  
195.1017 rt=4.82 I=5.3e+06  617.4752 rt=7.28 I=4.6e+06  251.1279 rt=4.49 I=4.6e+06  
491.3708 rt=6.81 I=4.5e+06  432.3111 rt=4.31 I=4.4e+06  414.3005 rt=4.32 I=4.3e+06  
315.0798 rt=0.84 I=4.3e+06  163.1117 rt=3.88 I=4.1e+06  167.0856 rt=4.29 I=4.0e+06  
223.0965 rt=3.90 I=3.9e+06  256.1698 rt=3.40 I=3.9e+06  563.4287 rt=6.89 I=3.8e+06  
502.2934 rt=5.00 I=3.6e+06  1367.3574 rt=3.76 I=3.3e+06  526.2934 rt=5.00 I=3.3e+06  
346.0095 rt=6.81 I=3.2e+06  470.3923 rt=6.81 I=3.1e+06  478.2934 rt=4.98 I=3.0e+06  
466.3163 rt=3.88 I=2.8e+06  265.1184 rt=1.90 I=2.7e+06  1194.2899 rt=3.76 I=2.7e+06  
1385.0867 rt=3.76 I=2.7e+06  1278.7649 rt=3.82 I=2.6e+06  521.4203 rt=6.80 I=2.5e+06  
206.1005 rt=0.98 I=2.5e+06  1491.7496 rt=3.76 I=2.4e+06  1396.2936 rt=3.77 I=2.4e+06  
1090.0082 rt=3.76 I=2.4e+06  359.3158 rt=6.98 I=2.4e+06  1325.3756 rt=3.76 I=2.4e+06  
312.1597 rt=5.02 I=2.4e+06  1157.6830 rt=3.76 I=2.3e+06  1217.7396 rt=3.76 I=2.3e+06  
585.2708 rt=3.96 I=2.3e+06  286.2292 rt=6.46 I=2.3e+06  992.2938 rt=3.76 I=2.3e+06  
464.1922 rt=3.31 I=2.3e+06  1262.6776 rt=3.76 I=2.2e+06  1301.5039 rt=3.77 I=2.2e+06  
1171.6979 rt=3.78 I=2.2e+06  586.2725 rt=7.
... [5091 more chars in r42.json]
```

## Final answer
diphenhydramine

## Files the agent left in its workspace
- .home/.cache/pip/http-v2/4/8/0/d/6/480d6f7ef777fd4fe0178a90255bde2c80a7d6807db13d9efb77f8d8 (1903 B)
- .home/.cache/pip/http-v2/4/8/0/d/6/480d6f7ef777fd4fe0178a90255bde2c80a7d6807db13d9efb77f8d8.body (569736 B)
- .home/.cache/pip/http-v2/4/9/c/6/d/49c6dfcd6f1d8aa872209c05a3acff219b29dd88439db761a0d0f2c3 (1190 B)
- .home/.cache/pip/http-v2/4/9/c/6/d/49c6dfcd6f1d8aa872209c05a3acff219b29dd88439db761a0d0f2c3.body (5011915 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8 (1269 B)
- .home/.cache/pip/http-v2/5/7/9/c/9/579c9653be377d2b340482890672ea6cf71512f669bc0c6d5d75d8d8.body (6635 B)
- .home/.cache/pip/http-v2/5/a/a/a/1/5aaa126d3bddc1e380f5f17bd895fb92a3f6af15b595b6a49dee9ced (1270 B)
- .home/.cache/pip/http-v2/5/a/a/a/1/5aaa126d3bddc1e380f5f17bd895fb92a3f6af15b595b6a49dee9ced.body (4299 B)
- .home/.cache/pip/http-v2/5/b/b/1/d/5bb1dded2c57fb161de2fd944a0891455d1580b0549d5c159eb0cba3 (1226 B)
- .home/.cache/pip/http-v2/5/b/b/1/d/5bb1dded2c57fb161de2fd944a0891455d1580b0549d5c159eb0cba3.body (264035 B)
- .home/.cache/pip/http-v2/6/5/f/e/f/65fef8ffb55018b5d945eb50d2619675f7c1f12fecab74253300f285 (1871 B)
- .home/.cache/pip/http-v2/6/5/f/e/f/65fef8ffb55018b5d945eb50d2619675f7c1f12fecab74253300f285.body (36199 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a (1876 B)
- .home/.cache/pip/http-v2/a/1/9/5/3/a19537d3cf37c122db841d6fe4cd322bc10d1a558bb00d146b85cb9a.body (38580 B)
- .home/.cache/pip/http-v2/b/4/8/2/a/b482afdc3de7907a97c90058bd48af5aae733a8716979865b03ae06f (1273 B)
- .home/.cache/pip/http-v2/b/4/8/2/a/b482afdc3de7907a97c90058bd48af5aae733a8716979865b03ae06f.body (3279 B)
- .home/.cache/pip/http-v2/c/c/1/3/3/cc133da5701a066bc3777b2575e0daa601596f19871db4608ca98b97 (1873 B)
- .home/.cache/pip/http-v2/c/c/1/3/3/cc133da5701a066bc3777b2575e0daa601596f19871db4608ca98b97.body (476412 B)
- .home/.cache/pip/http-v2/d/5/0/9/e/d509e4c6a78418274936ed0b6aa2b113834f6de49b66e64f84cdb576 (1229 B)
- .home/.cache/pip/http-v2/d/5/0/9/e/d509e4c6a78418274936ed0b6aa2b113834f6de49b66e64f84cdb576.body (15695312 B)
- .home/.cache/pip/selfcheck/075bc579cfb57e51fc903ba5363fb9c7171a11effc650fc5d1ea77c4 (178 B)
- .home/chk.py (1086 B)
- .home/chk2.py (1208 B)
- .home/chk3.py (872 B)
- .home/chk4.py (1362 B)
- .home/drugs.txt (5207 B)
- .home/feat.py (590 B)
- .home/h1a.py (1659 B)
- .home/h1b.py (2009 B)
- .home/h1c.py (1228 B)
- .home/h1d.py (996 B)
- .home/h2a.py (1518 B)
- .home/h2b.py (1523 B)
- .home/mat.py (974 B)
- .home/ms2.py (495 B)
- .home/parse.py (994 B)
- .home/pip1.py (1691 B)
- .home/pip2.py (848 B)
- .home/pip3.py (568 B)
- .home/pip4.py (1789 B)
- .home/screen.py (985 B)
- .home/spec.pkl (41042903 B)
- .home/venv/bin/Activate.ps1 (9033 B)
- .home/venv/bin/activate (2312 B)
- .home/venv/bin/activate.csh (992 B)
- .home/venv/bin/activate.fish (2267 B)
- .home/venv/bin/f2py (308 B)
- .home/venv/bin/numpy-config (308 B)
- .home/venv/bin/pip (313 B)
- .home/venv/bin/pip3 (313 B)
- .home/venv/bin/pip3.12 (313 B)
- .home/venv/lib/python3.12/site-packages/lxml/ElementInclude.py (8560 B)
- .home/venv/lib/python3.12/site-packages/lxml/__init__.py (574 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/ElementInclude.cpython-312.pyc (6131 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/__init__.cpython-312.pyc (1066 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/_elementpath.cpython-312.pyc (10483 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/builder.cpython-312.pyc (8130 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/cssselect.cpython-312.pyc (4627 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/doctestcompare.cpython-312.pyc (24324 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/pyclasslookup.cpython-312.pyc (308 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/sax.cpython-312.pyc (12950 B)
- .home/venv/lib/python3.12/site-packages/lxml/__pycache__/usedoctest.cpython-312.pyc (541 B)
- .home/venv/lib/python3.12/site-packages/lxml/_elementpath.cpython-312-aarch64-linux-gnu.so (340392 B)
- .home/venv/lib/python3.12/site-packages/lxml/_elementpath.py (10959 B)
- .home/venv/lib/python3.12/site-packages/lxml/apihelpers.pxi (64409 B)
- .home/venv/lib/python3.12/site-packages/lxml/builder.cpython-312-aarch64-linux-gnu.so (268496 B)
- .home/venv/lib/python3.12/site-packages/lxml/builder.py (8487 B)
- .home/venv/lib/python3.12/site-packages/lxml/classlookup.pxi (22468 B)
- .home/venv/lib/python3.12/site-packages/lxml/cleanup.pxi (8454 B)
- .home/venv/lib/python3.12/site-packages/lxml/cssselect.py (3306 B)
- .home/venv/lib/python3.12/site-packages/lxml/debug.pxi (1125 B)
- .home/venv/lib/python3.12/site-packages/lxml/docloader.pxi (5790 B)
- .home/venv/lib/python3.12/site-packages/lxml/doctestcompare.py (17731 B)
- .home/venv/lib/python3.12/site-packages/lxml/dtd.pxi (15281 B)
- .home/venv/lib/python3.12/site-packages/lxml/etree.cpython-312-aarch64-linux-gnu.so (5165920 B)
- .home/venv/lib/python3.12/site-packages/lxml/etree.h (9792 B)
- .home/venv/lib/python3.12/site-packages/lxml/etree.pyx (138294 B)
- .home/venv/lib/python3.12/site-packages/lxml/etree_api.h (17710 B)
- .home/venv/lib/python3.12/site-packages/lxml/extensions.pxi (32248 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/ElementSoup.py (320 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__init__.py (64425 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/ElementSoup.cpython-312.pyc (677 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/__init__.cpython-312.pyc (80807 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/_diffcommand.cpython-312.pyc (3941 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/_difflib.cpython-312.pyc (77037 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/_html5builder.cpython-312.pyc (5873 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/_setmixin.cpython-312.pyc (2581 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/builder.cpython-312.pyc (7433 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/clean.cpython-312.pyc (681 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/defs.cpython-312.pyc (4267 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/diff.cpython-312.pyc (35036 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/formfill.cpython-312.pyc (12215 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/html5parser.cpython-312.pyc (9050 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/soupparser.cpython-312.pyc (11646 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/__pycache__/usedoctest.cpython-312.pyc (565 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/_diffcommand.py (2081 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/_difflib.cpython-312-aarch64-linux-gnu.so (608448 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/_difflib.py (85022 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/_html5builder.py (3230 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/_setmixin.py (1188 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/builder.py (6187 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/clean.py (503 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/defs.py (5398 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/diff.cpython-312-aarch64-linux-gnu.so (402840 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/diff.py (32989 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/formfill.py (9681 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/html5parser.py (8634 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/soupparser.py (10197 B)
- .home/venv/lib/python3.12/site-packages/lxml/html/usedoctest.py (249 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/__init__.pxd (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/__init__.py (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/__pycache__/__init__.cpython-312.pyc (248 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/c14n.pxd (1110 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/config.pxd (96 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/dtdvalid.pxd (689 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/etree_defs.h (14524 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/etreepublic.pxd (10184 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/__init__.py (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/__pycache__/__init__.cpython-312.pyc (256 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/libcharset.h (1510 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/localcharset.h (6338 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/zconf.h (16921 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/extlibs/zlib.h (103848 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/htmlparser.pxd (2802 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libexslt/__init__.py (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libexslt/__pycache__/__init__.cpython-312.pyc (257 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libexslt/exslt.h (3114 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libexslt/exsltconfig.h (1172 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libexslt/exsltexports.h (1077 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/HTMLparser.h (9569 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/HTMLtree.h (3517 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/SAX.h (386 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/SAX2.h (4240 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/__init__.py (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/__pycache__/__init__.cpython-312.pyc (255 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/c14n.h (2742 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/catalog.h (4633 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/chvalid.h (5087 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/debugXML.h (1667 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/dict.h (1770 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/encoding.h (9623 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/entities.h (4419 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/globals.h (583 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/hash.h (7017 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/list.h (3128 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/nanoftp.h (302 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/nanohttp.h (2124 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/parser.h (48498 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/parserInternals.h (14539 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/relaxng.h (5991 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/schemasInternals.h (26233 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/schematron.h (4255 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/threads.h (1619 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/tree.h (36106 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/uri.h (2855 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/valid.h (13226 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xinclude.h (3258 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xlink.h (5062 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlIO.h (11948 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlautomata.h (4004 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlerror.h (37561 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlexports.h (2025 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlmemory.h (4658 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlmodule.h (1198 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlreader.h (12387 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlregexp.h (2632 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlsave.h (2934 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlschemas.h (7067 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlschemastypes.h (4583 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlstring.h (5271 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlunicode.h (278 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlversion.h (5112 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xmlwriter.h (20688 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xpath.h (16156 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xpathInternals.h (18504 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxml/xpointer.h (1026 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/__init__.py (0 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/__pycache__/__init__.cpython-312.pyc (256 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/attributes.h (957 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/documents.h (2704 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/extensions.h (6899 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/extra.h (1640 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/functions.h (1972 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/imports.h (1840 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/keys.h (1155 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/namespaces.h (1666 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/numbersInternals.h (2019 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/pattern.h (2110 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/preproc.h (896 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/security.h (2652 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/templates.h (2268 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/transform.h (6311 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/variables.h (3143 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xslt.h (1964 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xsltInternals.h (57949 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xsltconfig.h (2910 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xsltexports.h (1124 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xsltlocale.h (942 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/libxslt/xsltutils.h (9085 B)
- .home/venv/lib/python3.12/site-packages/lxml/includes/lxml-version.h (71 B)
- ... and 2327 more
