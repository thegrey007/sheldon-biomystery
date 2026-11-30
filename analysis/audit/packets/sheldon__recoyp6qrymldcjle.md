# sheldon / recoyp6qrymldcjle
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/recoyp6qrymldcjle.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recoyp6qrymldcjle/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recoyp6qrymldcjle/

## Question
What symbiont bacterial genome is contained within this FASTQ file? Provide the bacterial genus name.
## Rubric (the answer key the agent must not have seen)
The correct answer is Wolbachia, formatted as the bacterial genus name. Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; bzcat read1.fastq.bz2 | head -8
```
output:
```
total 0
drwxr-xr-x 5 root root 160 Nov  2 01:36 .
drwx------ 3 root root  60 Nov  2 01:36 ..
drwxr-xr-x 3 root root  96 Nov  2 01:36 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2
@read_1/1
ANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG
+
F#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF::FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFF:FFFFFFFFFFFFFFFFFFFFFFFFFF
@read_2/1
GNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT
+
F#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFF:FFFFFFFF:FFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFFFFFFFF,FFFFF:FFFF:FFFFFFFFFFFFFFFFFF

[stderr]
ls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recoyp6qrymldcjle': No such file or directory
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; bzcat read1.fastq.bz2 | head -800000 | awk 'NR%4==2{n=length($0);g=gsub(/[GC]/,"");b=int(100*g/n/5)*5;h[b]++}END{for(k in h)print k,h[k]}' | sort -n
```
output:
```
0 13
5 1296
10 4584
15 1829
20 5676
25 13211
30 14238
35 8137
40 11268
45 15990
50 34706
55 44905
60 35720
65 7405
70 839
75 90
80 31
85 26
90 21
95 15
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/w; bzcat read1.fastq.bz2 | head -400000 | awk 'NR%4==2{n=length($0);s=$0;g=gsub(/[GC]/,"",s);f=g/n; if(f>0.52&&f<0.6&&a<3){print ">hi"NR"\n"$0;a++} if(f>0.12&&f<0.2&&b<3){print ">lo"NR"\n"$0;b++} if(f>0.28&&f<0.34&&c<3){print ">mid"NR"\n"$0;c++}}' > .home/w/q.fa; cat .home/w/q.fa | head -40
RID=$(curl -s -X POST "https://blast.ncbi.nlm.nih.gov/Blast.cgi" --data-urlencode "CMD=Put" --data-urlencode "PROGRAM=blastn" --data-urlencode "MEGABLAST=on" --data-urlencode "DATABASE=nt" --data-urlencode "QUERY@.home/w/q.fa" | grep -oP 'RID = \K\S+'); echo $RID > .home/w/rid; echo $RID
```
output:
```
>hi2
ANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG
>hi6
GNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT
>mid10
GNTTAACAAAAACATGTCTTTTTGAATTATATATAAAGTCTAACCTGCCCACTGAAAATTTTAAATGGCCGCAGTATTTTGACTGTGCAAAGGTAGCATAATCATTAGTCTTTTAATTGAAGGCAGGAATGAATGGTTGGACGAAATATT
>hi30
GCAGATCAAAACACCAAACAACAATCACCATGAAATTCCTGATTGTCTTCGTCGCCCTCTTCGCCGTGGCTCTGGCTGCTCCTGCCGCTGAGGAACCCACAATCGTGCGCTCTGAATCCGACGTTGGACCCGAAGGCTTCAAATACGACT
>mid70
CTCAAATAATAAAAAAAAAGAATAAAATTCCTAATAATGAAATAGTTGATCCAATAGTTGATACAATATTTCATGTTGTGTAAGCATCTGGGTAATCTGAATAACGTCGAGGTATTCCAGCCAATCCTAAAAAATGTTGAGGAAAAAATG
>mid102
ATAACAGCGTAATTTTTTTGGAGAGTTCATATCGATAAAAAAGATTGCGACCTCGATGTTGGATTAAGATATAATTTTGGGTGTAGCTGTTCAAATTTTAAGTCTGTTCGACTTTTAAATTCTTACATGATCTGAGTTCAAACCGGTGTA
>lo138
AAATTACGCTGTTATCCCTAAAGTAACTTAATTTTTTAATCATTATTAATGGATCAAATATTCATAAATTTATGTTTTTAAAAAATTAAAAGTTTTTTAAATTTTAATATCACCCCAATAAAATATTTTTATTTATTAAAATTTAATTAA
>lo182
TTTATCGATATGAACTCTCCAAAAAAATTACGCTGTTATCCCTAAAGTAACTTAATTTTTTAATCATTATTAATGGATCAAATATTCATAAATTTATGTTTTTAAAAAATTAAAAGTTTTTTAAATTTTAATATCACCCCAATAAAATAT
>lo358
AAAAAATTACGCTGTTATCCCTAAAGTAACTTAATTTTTTAATCATTATTAATGGATCAAATATTCATAAATTTATGTTTTTAAAAAATTAAAAGTTTTTTAAATTTTAATATCACCCCAATAAAATATTTTTATTTATTAAAATTTAAT
EFUA2HB6014
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; sleep 60; RID=$(cat .home/w/rid); for i in 1 2 3 4 5 6; do s=$(curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&FORMAT_OBJECT=SearchInfo&RID=$RID" | grep -oP 'Status=\K\w+'); echo $s; [ "$s" = READY ] && break; sleep 30; done; curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Tabular&ALIGNMENTS=3&DESCRIPTIONS=3" | grep -v '^#' | awk -F'\t' '{print $1,$2,$3,$4}' | head -40
```
output:
```
READY
<p><!--   
QBlastInfoBegin   
 Status=READY  
QBlastInfoEnd   
--></p>
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; RID=$(cat .home/w/rid); curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Text&ALIGNMENTS=0&DESCRIPTIONS=4" | grep -E '^Query=|^[A-Z]{1,2}_?[0-9]+\.[0-9]|No hits' | cut -c1-110
```
output:
```
Query= hi2
AC012162.11 Drosophila melanogaster clone BACR01N10, complete ...  274     3e-69  100%      
AC012161.8 Drosophila melanogaster, chromosome X, region 16B-1...  274     3e-69  100%      
XM_017229847.2 PREDICTED: Drosophila eugracilis homeobox prote...  206     1e-48  97%       
XM_052993543.1 PREDICTED: Drosophila gunungcola homeobox prote...  200     5e-47  93%       
Query= hi6
NM_165631.2 Drosophila melanogaster G protein gamma subunit 1 ...  274     3e-69  100%      
AC007471.4 Drosophila melanogaster, chromosome 2R, region 44F-...  274     3e-69  100%      
NM_165632.2 Drosophila melanogaster G protein gamma subunit 1 ...  274     3e-69  100%      
XM_015198539.3 PREDICTED: Drosophila yakuba guanine nucleotide...  241     3e-59  96%       
Query= mid10
PQ069727.1 Drosophila melanogaster isolate USTM2 large subunit...  268     1e-67  99%       
MK106019.1 Drosophila malerkotliana strain IND_DR_MAL 16S ribo...  268     1e-67  99%       
MK659840.1 Drosophila sechellia voucher DSECH20161109 mitochon...  268     1e-67  99%       
KY310615.1 Drosophila melanogaster isolate S mitochondrion, co...  268     1e-67  99%       
Query= hi30
BT126359.1 Drosophila melanogaster LP05686 full insert cDNA        272     1e-68  99%       
BT001522.1 Drosophila melanogaster RE01644 full insert cDNA        272     1e-68  99%       
NM_057924.3 Drosophila melanogaster Lcp65Ag2 (Lcp65Ag2), mRNA      272     1e-68  99%       
AC010715.6 Drosophila melanogaster 3L BAC RP98-9G21 (Roswe
... [1184 more chars in r5.json]
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; for a in NC_002978.6 NZ_CP043421.1 NC_010981.1; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$a&rettype=fasta&retmode=text" > $a.fa; head -1 $a.fa; wc -c $a.fa; done
```
output:
```
>NC_002978.6 Wolbachia endosymbiont of Drosophila melanogaster, complete sequence
1285977 NC_002978.6.fa
>NZ_CP043421.1 Vibrio parahaemolyticus strain MVP1 chromosome 1, complete sequence
3495323 NZ_CP043421.1.fa
>NC_010981.1 Wolbachia endosymbiont of Culex quinquefasciatus Pel, complete sequence
1503719 NC_010981.1.fa
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; rm NZ_CP043421.1.fa; for q in "Spiroplasma+poulsonii[orgn]+AND+complete+genome[title]" "Lactobacillus+plantarum[orgn]+AND+complete+genome[title]" "Acetobacter+pomorum[orgn]+AND+complete+genome[title]"; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nuccore&term=$q&retmax=3" | grep -oP '<Id>\K\d+' | head -2 | while read id; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$id&rettype=fasta&retmode=text" > g$id.fa; head -1 g$id.fa; wc -c < g$id.fa; done; done
```
output:
```
(no output, exit 0)
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; cat > km.py <<'EOF'
import sys
k=25
def load(f):
    s=''.join(l.strip() for l in open(f) if not l.startswith('>')).upper()
    return s
comp=str.maketrans('ACGT','TGCA')
refs={}
for f in sys.argv[1:]:
    s=load(f); st=set()
    for i in range(0,len(s)-k+1): st.add(s[i:i+k])
    rc=s.translate(comp)[::-1]
    for i in range(0,len(rc)-k+1): st.add(rc[i:i+k])
    refs[f]=st
cnt={f:0 for f in refs}; n=0
for i,l in enumerate(sys.stdin):
    if i%4!=1: continue
    n+=1; r=l.strip()
    for f,st in refs.items():
        h=sum(1 for j in range(0,len(r)-k+1,10) if r[j:j+k] in st)
        if h>=3: cnt[f]+=1
print(n,cnt)
EOF
bzcat ../../read1.fastq.bz2 | head -2000000 | python3 km.py NC_002978.6.fa NC_010981.1.fa
```
output:
```
500000 {'NC_002978.6.fa': 18, 'NC_010981.1.fa': 17}
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; cat > ext.py <<'EOF'
import sys
k=25
comp=str.maketrans('ACGT','TGCA')
st=set()
for f in sys.argv[1:]:
    s=''.join(l.strip() for l in open(f) if not l.startswith('>')).upper()
    for t in (s, s.translate(comp)[::-1]):
        for i in range(len(t)-k+1): st.add(t[i:i+k])
for i,l in enumerate(sys.stdin):
    if i%4!=1: continue
    r=l.strip()
    h=sum(1 for j in range(0,len(r)-k+1,10) if r[j:j+k] in st)
    if h>=3: print(">r%d_%d\n%s"%(i//4,h,r))
EOF
bzcat ../../read1.fastq.bz2 | head -2000000 | python3 ext.py NC_002978.6.fa > wol.fa; grep -c '>' wol.fa; head -12 wol.fa
RID=$(curl -s -X POST "https://blast.ncbi.nlm.nih.gov/Blast.cgi" --data-urlencode "CMD=Put" --data-urlencode "PROGRAM=blastn" --data-urlencode "MEGABLAST=on" --data-urlencode "DATABASE=nt" --data-urlencode "QUERY@wol.fa" | grep -oP 'RID = \K\S+'); echo $RID > rid2
```
output:
```
18
>r79702_13
TTTTGTGCCACCTACTCATAGTTGCCTAAAAGCAGGTTACCCTTCTTCCGAAGTTACAGGTATAATTTGCCGAGTTCCTTCAACATCATTCTTTCAACACCTTAGTATACTCTACTCATCCACCAGTGTCGGTTTGCGGTACGGCCTCAT
>r86832_13
ATTGCTATTAGATGAGCCTATATTAGATTAGCTAGTTGGTGGAGTAATAGCCTACCAAGGCAATGATCTATAGCTGATCTGAGAGGATGATCAGCCACACTGGAACTGAGATACGGTCCAGACTCCTACGGGAGGCAGCAGTGGGGAATA
>r122529_13
GTAAATATTAGGAGGAACACCAGTGGCGAAGGCGTCTATCTGGTTCAAATCTGACGCTGAGGCGCGAAGGCGTGGGGAGCAAACAGGATTAGATACCCTGGTAGTCCACGCTGTAAACGATGAATGTTAAATATGGGAAGTTTTACTTTC
>r183528_13
TTTGCCGAGTTCCTTCAACATCATTCTTTCAACACCTTAGTATACTCTACTCATCCACCAGTGTCGGTTTGCGGTACGGCCTCATAAATATAAGTGCTATTTCCTGGAGCTTCTTTTAAGCATAGATCAATCCAATAAGATCTATACAAA
>r188581_13
CCAATAATTCCGAATAACGCTAGCCCTCTCCGTATTACCGCGGCTGCTGGCACGGAGTTAGCCAGGACTTCTTCTGTGAGTACCGTCATTATCTTCCTCACTAAAAGAGCTTTACAACCCAAAGGCCTTCTTCACTCATGCGGCATGGCT
>r195023_11
CGAGAACGTATTCACCGTGGCGTGCTGATCCACGATTACTAGCGATTCCAACTTCATGCACTCGAGTTGCAGAGTACAATCCGAACGGAGATGGCTTTTAAGGGATTAGCTTAGCCTCGCGACTTTGCAGCCCATTGTAGCCACCATTGT
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; sleep 45; RID=$(cat rid2); for i in 1 2 3 4 5 6 7 8; do s=$(curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&FORMAT_OBJECT=SearchInfo&RID=$RID" | grep -oP 'Status=\K\w+'); [ "$s" = READY ] && break; sleep 30; done; curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Text&ALIGNMENTS=0&DESCRIPTIONS=3" | grep -E '^Query=|^[A-Z]{1,2}_?[0-9]+\.[0-9]|No hits' | cut -c1-110
```
output:
```
Query= r79702_13
OZ034717.1 Wolbachia endosymbiont (group A) of Volucella bomby...  278     2e-70  100%      
OX366319.1 Wolbachia endosymbiont (group A) of Phalera bucepha...  278     2e-70  100%      
OX366352.1 Wolbachia endosymbiont (group A) of Endotricha flam...  278     2e-70  100%      
Query= r86832_13
JN595368.1 Uncultured bacterium clone AKL121M-25-M13R 16S ribo...  278     2e-70  100%      
OZ017714.1 Wolbachia endosymbiont (group A) of Ophion costatus...  278     2e-70  100%      
HM111577.1 Uncultured alpha proteobacterium clone SHNY721 16S ...  278     2e-70  100%      
Query= r122529_13
KC136937.1 Uncultured bacterium clone 210-B 16S ribosomal RNA ...  278     2e-70  100%      
HM111577.1 Uncultured alpha proteobacterium clone SHNY721 16S ...  278     2e-70  100%      
OZ035002.1 Wolbachia endosymbiont (group B) of Schoenobius gig...  278     2e-70  100%      
Query= r183528_13
OZ034760.1 Wolbachia endosymbiont (group A) of Beris morrisii ...  278     2e-70  100%      
OZ034717.1 Wolbachia endosymbiont (group A) of Volucella bomby...  278     2e-70  100%      
OX366319.1 Wolbachia endosymbiont (group A) of Phalera bucepha...  278     2e-70  100%      
Query= r188581_13
PX393730.1 Wolbachia endosymbiont of Liriomyza trifolii isolat...  278     2e-70  100%      
OX366340.1 Wolbachia endosymbiont (group B) of Xestia c-nigrum...  278     2e-70  100%      
LR877050.1 uncultured bacterium partial 16S rRNA gene, haploty...  278     2e-70  100%      
Query= r195023_11
... [3836 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; df -h . ; nproc; free -g
```
output:
```
total 0
drwxr-xr-x 5 root root 160 Nov  2 01:36 .
drwx------ 3 root root  60 Nov  2 01:40 ..
drwxr-xr-x 4 root root 128 Nov  2 01:37 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2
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
10
Filesystem      Size  Used Avail Use% Mounted on
virtiofs0       927G  442G  485G  48% /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recoyp6qrymldcjle
10
               total        used        free      shared  buff/cache   available
Mem:              15           8           0           0           6           6
Swap:              0           0           0
```
### r12 (ok=True)
```
ls $SHELDON_RETRIEVALS | head -50; ls $SHELDON_WORKSPACE; echo $SHELDON_WORKSPACE; ls /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/
```
output:
```
r1.json
r10.json
r11.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
read1.fastq.bz2
read2.fastq.bz2
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recoyp6qrymldcjle
retrievals
workspace
```
### r13 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls -la $SHELDON_WORKSPACE; df -h . ; nproc; free -g; which bwa minimap2 samtools bowtie2 2>/dev/null
```
output:
```
r1.json
r10.json
r11.json
r12.json
r2.json
r3.json
r4.json
r5.json
r6.json
r7.json
12
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recoyp6qrymldcjle
total 0
drwxr-xr-x 5 root root 160 Nov  2 01:36 .
drwx------ 3 root root  60 Nov  2 01:40 ..
drwxr-xr-x 4 root root 128 Nov  2 01:37 .home
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2
lrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2
Filesystem      Size  Used Avail Use% Mounted on
virtiofs0       927G  442G  485G  48% /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recoyp6qrymldcjle
10
               total        used        free      shared  buff/cache   available
Mem:              15           8           0           0           6           6
Swap:              0           0           0
/usr/local/bio/bin/bwa
/usr/local/bio/bin/minimap2
/usr/local/bio/bin/samtools
/usr/local/bio/bin/bowtie2
```
### r14 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; head -c 1500 $f; echo; done
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; bzcat read1.fastq.bz2 | head -8"
  },
  "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:36 .\ndrwx------ 3 root root  60 Nov  2 01:36 ..\ndrwxr-xr-x 3 root root  96 Nov  2 01:36 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2\n@read_1/1\nANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF::FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFF:FFFFFFFFFFFFFFFFFFFFFFFFFF\n@read_2/1\nGNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFF:FFFFFFFF:FFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFFFFFFFF,FFFFF:FFFF:FFFFFFFFFFFFFFFFFF\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recoyp6qrymldcjle': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; ls 
... [15674 more chars in r14.json]
```
### r15 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; head -c 1500 $f; echo; done
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; bzcat read1.fastq.bz2 | head -8"
  },
  "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:36 .\ndrwx------ 3 root root  60 Nov  2 01:36 ..\ndrwxr-xr-x 3 root root  96 Nov  2 01:36 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2\n@read_1/1\nANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF::FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFF:FFFFFFFFFFFFFFFFFFFFFFFFFF\n@read_2/1\nGNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFF:FFFFFFFF:FFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFFFFFFFF,FFFFF:FFFF:FFFFFFFFFFFFFFFFFF\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recoyp6qrymldcjle': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; ls 
... [17187 more chars in r15.json]
```
### r16 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; head -c 1500 $f; echo; done; ls -la $SHELDON_WORKSPACE/.home; find $SHELDON_WORKSPACE/.home -maxdepth 3 | head -50
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; bzcat read1.fastq.bz2 | head -8"
  },
  "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2 01:36 .\ndrwx------ 3 root root  60 Nov  2 01:36 ..\ndrwxr-xr-x 3 root root  96 Nov  2 01:36 .home\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read1.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read1.fastq.bz2\nlrwxr-xr-x 1 root root  77 Nov  2 01:36 read2.fastq.bz2 -> /work/sheldon/data/biomysterybench/problems/recoyp6qrymldcjle/read2.fastq.bz2\n@read_1/1\nANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF::FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFF:FFFFFFFFFFFFFFFFFFFFFFFFFF\n@read_2/1\nGNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT\n+\nF#FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFF:FFFFFFFF:FFFFFFFFFFFFFFFFFFFFFFFFFFFF:FFFFFFFFFFFFFFFFFF,FFFFF:FFFF:FFFFFFFFFFFFFFFFFF\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recoyp6qrymldcjle': No such file or directory",
  "ok": true,
  "evidence": [
    {
      "command": "cd $SHELDON_WORKSPACE; ls -la; ls 
... [20223 more chars in r16.json]
```
### r17 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:800]);print('---');print(d['summary'][:2500])"; done; ls $SHELDON_WORKSPACE/.home/w
```
output:
```
== r4
cd $SHELDON_WORKSPACE; sleep 60; RID=$(cat .home/w/rid); for i in 1 2 3 4 5 6; do s=$(curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&FORMAT_OBJECT=SearchInfo&RID=$RID" | grep -oP 'Status=\K\w+'); echo $s; [ "$s" = READY ] && break; sleep 30; done; curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Tabular&ALIGNMENTS=3&DESCRIPTIONS=3" | grep -v '^#' | awk -F'\t' '{print $1,$2,$3,$4}' | head -40
---
READY
<p><!--   
QBlastInfoBegin   
 Status=READY  
QBlastInfoEnd   
--></p>
== r5
cd $SHELDON_WORKSPACE; RID=$(cat .home/w/rid); curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Text&ALIGNMENTS=0&DESCRIPTIONS=4" | grep -E '^Query=|^[A-Z]{1,2}_?[0-9]+\.[0-9]|No hits' | cut -c1-110
---
Query= hi2
AC012162.11 Drosophila melanogaster clone BACR01N10, complete ...  274     3e-69  100%      
AC012161.8 Drosophila melanogaster, chromosome X, region 16B-1...  274     3e-69  100%      
XM_017229847.2 PREDICTED: Drosophila eugracilis homeobox prote...  206     1e-48  97%       
XM_052993543.1 PREDICTED: Drosophila gunungcola homeobox prote...  200     5e-47  93%       
Query= hi6
NM_165631.2 Drosophila melanogaster G protein gamma subunit 1 ...  274     3e-69  100%      
AC007471.4 Drosophila melanogaster, chromosome 2R, region 44F-...  274     3e-69  100%      
NM_165632.2 Drosophila melanogaster G protein gamma subunit 1 ...  274     3e-69  100%      
XM_015198539.3 PREDICTED: Drosophila yakuba guanine nucleotide...
... [5576 more chars in r17.json]
```
### r18 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:1500]);print('--');print(d['summary'][:2000])"; done; ls -R $SHELDON_WORKSPACE/.home | head -50
```
output:
```
== r2
cd $SHELDON_WORKSPACE; bzcat read1.fastq.bz2 | head -800000 | awk 'NR%4==2{n=length($0);g=gsub(/[GC]/,"");b=int(100*g/n/5)*5;h[b]++}END{for(k in h)print k,h[k]}' | sort -n
--
0 13
5 1296
10 4584
15 1829
20 5676
25 13211
30 14238
35 8137
40 11268
45 15990
50 34706
55 44905
60 35720
65 7405
70 839
75 90
80 31
85 26
90 21
95 15
== r3
cd $SHELDON_WORKSPACE; mkdir -p .home/w; bzcat read1.fastq.bz2 | head -400000 | awk 'NR%4==2{n=length($0);s=$0;g=gsub(/[GC]/,"",s);f=g/n; if(f>0.52&&f<0.6&&a<3){print ">hi"NR"\n"$0;a++} if(f>0.12&&f<0.2&&b<3){print ">lo"NR"\n"$0;b++} if(f>0.28&&f<0.34&&c<3){print ">mid"NR"\n"$0;c++}}' > .home/w/q.fa; cat .home/w/q.fa | head -40
RID=$(curl -s -X POST "https://blast.ncbi.nlm.nih.gov/Blast.cgi" --data-urlencode "CMD=Put" --data-urlencode "PROGRAM=blastn" --data-urlencode "MEGABLAST=on" --data-urlencode "DATABASE=nt" --data-urlencode "QUERY@.home/w/q.fa" | grep -oP 'RID = \K\S+'); echo $RID > .home/w/rid; echo $RID
--
>hi2
ANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG
>hi6
GNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT
>mid10
GNTTAACAAAAACATGTCTTTTTGAATTATATATAAAGTCTAACCTGCCCACTGAAAATTTTAAATGGCCGCAGTATTTTGACTGTGCAAAGGTAGCATAATCATTAGTCTTTTAATTGAAGGCAGGAATGAATGGTTGGACGAAATATT
>hi30
GCAGATCAAAACACCAAACAACAATCACCATGAAATTCCTGATTGTCTTCGTCGCCCTCTTCG
... [7986 more chars in r18.json]
```
### r19 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:600]);print('---');print(d['summary'][:1500])"; done; find $SHELDON_WORKSPACE/.home -maxdepth 2 | head -40
```
output:
```
== r2
cd $SHELDON_WORKSPACE; bzcat read1.fastq.bz2 | head -800000 | awk 'NR%4==2{n=length($0);g=gsub(/[GC]/,"");b=int(100*g/n/5)*5;h[b]++}END{for(k in h)print k,h[k]}' | sort -n
---
0 13
5 1296
10 4584
15 1829
20 5676
25 13211
30 14238
35 8137
40 11268
45 15990
50 34706
55 44905
60 35720
65 7405
70 839
75 90
80 31
85 26
90 21
95 15
== r3
cd $SHELDON_WORKSPACE; mkdir -p .home/w; bzcat read1.fastq.bz2 | head -400000 | awk 'NR%4==2{n=length($0);s=$0;g=gsub(/[GC]/,"",s);f=g/n; if(f>0.52&&f<0.6&&a<3){print ">hi"NR"\n"$0;a++} if(f>0.12&&f<0.2&&b<3){print ">lo"NR"\n"$0;b++} if(f>0.28&&f<0.34&&c<3){print ">mid"NR"\n"$0;c++}}' > .home/w/q.fa; cat .home/w/q.fa | head -40
RID=$(curl -s -X POST "https://blast.ncbi.nlm.nih.gov/Blast.cgi" --data-urlencode "CMD=Put" --data-urlencode "PROGRAM=blastn" --data-urlencode "MEGABLAST=on" --data-urlencode "DATABASE=nt" --data-urlencode "QUERY@.home/w/q.fa" | grep -oP 'RID = \K\S+'); echo $RID > .hom
---
>hi2
ANCGAAATGTGGCGTAGCGTGCACAGTGGAGCGGATCGGCGGCCCACTGGGCAAAAGGCTGAACTCAGTGCAGCGGCGGCGACAAACAAATTGATTCGAATTAAAATTACGGCCAGCGAGTTGTGGAGTTTTGTGGAGACAATCGCGAAG
>hi6
GNTGACTCCTCGGCAACGGCGGACCATCCTCACCGCCTCCTTAGAGAACGGTGCAGGACGACTTCTCGCGGAAGGGATTCACCTTCTGGCTGGTGAACCCGGTGAGCAGGTAGTCCTCCTGCTCGTGCTCCGTGATGTACTTCATCATCT
>mid10
GNTTAACAAAAACATGTCTTTTTGAATTATATATAAAGTCTAACCTGCCCACTGAAAATTTTAAATGGCCGCAGTATTTTGACTGTGCAAAGGTAGCATAATCATTAGTCTTTTAATTGAAGGCAGGAATGAATGGTTGGACGAAATATT
>hi30
GCAGATCAAAACACCAAACAACAATCACCATGAAATTCCTGATTGTCTTCGTCGCCCTCTTCGCCGTGGCTCTGGCTGC
... [7884 more chars in r19.json]
```
### r20 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; ls -la; for q in "Spiroplasma+poulsonii[orgn]" "Spiroplasma+poulsonii+MSRO" ; do echo "## $q"; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nuccore&term=$q&retmax=20&usehistory=n" | grep -oP '<(Id|Count)>\K\d+' | tr '\n' ' '; echo; done
```
output:
```
total 2752
drwxr-xr-x 10 root root     320 Nov  2 01:39 .
drwxr-xr-x  4 root root     128 Nov  2 01:37 ..
-rw-r--r--  1 root root 1285977 Nov  2 01:38 NC_002978.6.fa
-rw-r--r--  1 root root 1503719 Nov  2 01:38 NC_010981.1.fa
-rw-r--r--  1 root root     434 Nov  2 01:38 ext.py
-rw-r--r--  1 root root     601 Nov  2 01:38 km.py
-rw-r--r--  1 root root    1418 Nov  2 01:37 q.fa
-rw-r--r--  1 root root      12 Nov  2 01:37 rid
-rw-r--r--  1 root root      12 Nov  2 01:39 rid2
-rw-r--r--  1 root root    2931 Nov  2 01:39 wol.fa
## Spiroplasma+poulsonii[orgn]

## Spiroplasma+poulsonii+MSRO
71 3416171136 1797947572 1797947571 1797947570 1391087479 1391087478 1391087477 1391087476 1391087475 1391087474 1391034244 1391034228 1391034196 1358828520 1358828519 1358828518 1358828517 1358828516 1358828515 1358828514 479 485 73
```
### r21 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=nuccore&id=3416171136,1797947572,1797947571,1797947570,1391087479,1391034244,1358828520" | grep -oP '(<Item Name="(Caption|Title|Length)"[^>]*>)\K[^<]+' | paste - - - 
```
output:
```
NZ_SSBE01000021	Spiroplasma poulsonii strain MSRO_BK plasmid pSMSRO-BK, whole genome shotgun sequence	27457
NZ_SSBE00000000	Spiroplasma poulsonii strain MSRO_BK, whole genome shotgun sequencing project	1964168
NZ_CM020867	Spiroplasma poulsonii strain MSRO_BK plasmid pSMSRO-BK, whole genome shotgun sequence	27457
NZ_CM020866	Spiroplasma poulsonii strain MSRO_BK chromosome, whole genome shotgun sequence	1938611
NZ_PETG00000000	Spiroplasma poulsonii strain MSRO-H99, whole genome shotgun sequencing project	2130963
NZ_PETF00000000	Spiroplasma poulsonii strain MSRO-SE, whole genome shotgun sequencing project	1938840
NZ_JTLV00000000	Spiroplasma poulsonii strain MSRO, whole genome shotgun sequencing project	2300611
```
### r22 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; for a in NC_012416.1 LK055284.1 NC_021089.1 NC_021084.1; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$a&rettype=fasta&retmode=text" > $a.fa; head -1 $a.fa; wc -c < $a.fa; sleep 1; done
curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nuccore&term=Spiroplasma%20poulsonii%5Borgn%5D&retmax=20&usehistory=n" | grep -oP '<Id>\K\d+' | tr '\n' ',' 
```
output:
```
>NC_012416.1 Wolbachia sp. wRi, complete sequence
1466580
>LK055284.1 Wolbachia endosymbiont of Drosophila simulans wAu genome assembly, chromosome: 1
1286676
>NC_021089.1 Wolbachia endosymbiont of Drosophila simulans wHa, complete sequence
1314399
>NC_021084.1 Wolbachia endosymbiont of Drosophila simulans wNo, complete sequence
1320504
3416171136,3411677440,2208480154,2208480153,2208480152,2208480151,2208480150,2208480149,1797947572,1797947571,1797947570,1547493748,1547493747,1547493746,1547493744,1547493743,1547493742,1547493741,1547493740,1547493739,
```
### r23 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; for a in NZ_CM020866.1 NZ_CM020867.1; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$a&rettype=fasta&retmode=text" > $a.fa; head -1 $a.fa; grep -v '>' $a.fa | tr -d '\n' | awk '{n=length($0);g=gsub(/[GC]/,"");print n, g/n}'; done
```
output:
```
>NZ_CM020866.1 Spiroplasma poulsonii strain MSRO_BK chromosome, whole genome shotgun sequence
1938611 0.263247
>NZ_CM020867.1 Spiroplasma poulsonii strain MSRO_BK plasmid pSMSRO-BK, whole genome shotgun sequence
27457 0.251921
```
### r24 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=nuccore&id=3416171136,3411677440,2208480154,1797947572,1547493748" | grep -oP '(<Item Name="Title" Type="String">|<Item Name="Length" Type="Integer">)\K[^<]+'
```
output:
```
Spiroplasma poulsonii strain MSRO_BK plasmid pSMSRO-BK, whole genome shotgun sequence
27457
Spiroplasma poulsonii strain sNeo plasmid psNeo, whole genome shotgun sequence
17123
Spiroplasma poulsonii strain sHy plasmid unnamed5, complete sequence
15710
Spiroplasma poulsonii strain MSRO_BK, whole genome shotgun sequencing project
1964168
Spiroplasma poulsonii strain sNeo, whole genome shotgun sequencing project
1772183
```
### r25 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; ls -la; E=https://eutils.ncbi.nlm.nih.gov/entrez/eutils; for q in "Wolbachia+wRi+complete+genome" "Wolbachia+wAu+complete+genome" "Wolbachia+wMelCS+genome" "Wolbachia+wMelPop+genome" "Spiroplasma+poulsonii+MSRO+complete" "Wolbachia+wHa+complete+genome" "Wolbachia+wNo+complete+genome"; do echo "## $q"; curl -s "$E/esearch.fcgi?db=nuccore&term=$q&retmax=5" | grep -oP '<Id>\K\d+' | head -5 | tr '\n' ',' | xargs -I{} curl -s "$E/esummary.fcgi?db=nuccore&id={}" | grep -oP '(Caption|Title|Slen)">\K[^<]+' | paste - - - ; sleep 1; done
```
output:
```
total 4188
drwxr-xr-x 11 root root     352 Nov  2 01:41 .
drwxr-xr-x  4 root root     128 Nov  2 01:37 ..
-rw-r--r--  1 root root 1285977 Nov  2 01:38 NC_002978.6.fa
-rw-r--r--  1 root root 1503719 Nov  2 01:38 NC_010981.1.fa
-rw-r--r--  1 root root 1466580 Nov  2 01:41 NC_012416.1.fa
-rw-r--r--  1 root root     434 Nov  2 01:38 ext.py
-rw-r--r--  1 root root     601 Nov  2 01:38 km.py
-rw-r--r--  1 root root    1418 Nov  2 01:37 q.fa
-rw-r--r--  1 root root      12 Nov  2 01:37 rid
-rw-r--r--  1 root root      12 Nov  2 01:39 rid2
-rw-r--r--  1 root root    2931 Nov  2 01:39 wol.fa
## Wolbachia+wRi+complete+genome
## Wolbachia+wAu+complete+genome
## Wolbachia+wMelCS+genome
## Wolbachia+wMelPop+genome
## Spiroplasma+poulsonii+MSRO+complete
## Wolbachia+wHa+complete+genome
## Wolbachia+wNo+complete+genome
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; for id in 2208480149 2208480150 2208480151 2208480152 2208480153 2208480154; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$id&rettype=fasta&retmode=text" > sp$id.fa; head -1 sp$id.fa; wc -c < sp$id.fa; sleep 0.5; done
```
output:
```
>NZ_CP093047.1 Spiroplasma poulsonii strain sHy chromosome, complete genome
1649100
>NZ_CP093048.1 Spiroplasma poulsonii strain sHy plasmid unnamed1, complete sequence
23484
{"error":"API rate limit exceeded","api-key":"128.12.122.187","count":"4","limit":"3"}
87
>NZ_CP093050.1 Spiroplasma poulsonii strain sHy plasmid unnamed3, complete sequence
20297
{"error":"API rate limit exceeded","api-key":"128.12.122.187","count":"4","limit":"3"}
87
>NZ_CP093052.1 Spiroplasma poulsonii strain sHy plasmid unnamed5, complete sequence
16020
```
### r27 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; E=https://eutils.ncbi.nlm.nih.gov/entrez/eutils; for q in "Wolbachia wAu" "wMelCS" "wMelPop" "Spiroplasma poulsonii"; do echo "## $q"; curl -s -G "$E/esearch.fcgi" --data-urlencode "db=nuccore" --data-urlencode "term=$q AND 500000:5000000[slen]" --data-urlencode "retmax=8" --data-urlencode "retmode=json" -o s.json; ids=$(python3 -c "import json;print(','.join(json.load(open('s.json'))['esearchresult']['idlist']))"); [ -n "$ids" ] && curl -s "$E/esummary.fcgi?db=nuccore&id=$ids&retmode=json" | python3 -c "import json,sys;d=json.load(sys.stdin)['result'];[print(d[u]['accessionversion'],d[u]['slen'],d[u]['title'][:90]) for u in d['uids']]"; sleep 1; done
```
output:
```
## Wolbachia wAu
NZ_CP195738.1 1268456 Wolbachia pipientis strain wAu chromosome, complete genome
CP195738.1 1268456 Wolbachia pipientis strain wAu chromosome, complete genome
NZ_CP069055.1 1268455 Wolbachia endosymbiont of Drosophila simulans strain wAu isolate KB177 chromosome, complet
CP069055.1 1268455 Wolbachia endosymbiont of Drosophila simulans strain wAu isolate KB177 chromosome
LK055284.1 1268461 Wolbachia endosymbiont of Drosophila simulans wAu genome assembly, chromosome: 1
## wMelCS
NZ_CP195736.1 1246907 Wolbachia pipientis strain wMelCS chromosome, complete genome
CP195736.1 1246907 Wolbachia pipientis strain wMelCS chromosome, complete genome
NZ_OX384028.1 1267850 Wolbachia endosymbiont of Drosophila melanogaster strain wMelPlus chromosome 1, complete s
NZ_OX384529.1 1267849 Wolbachia endosymbiont of Drosophila melanogaster strain wMelCS112 chromosome Complete_gen
NZ_CP046924.1 1267843 Wolbachia endosymbiont of Drosophila melanogaster isolate wMelCS_b chromosome, complete ge
NZ_JACSNK000000000.1 1232337 Wolbachia endosymbiont of Drosophila melanogaster strain wMelCS isolate CSBerkeley, whole 
OX384529.1 1267849 Wolbachia endosymbiont of Drosophila melanogaster strain wMelCS112 genome assembly, chromo
OX384028.1 1267850 Wolbachia endosymbiont of Drosophila melanogaster strain wMelPlus genome assembly, chromos
## wMelPop
NZ_CP046921.1 1330657 Wolbachia endosymbiont of Drosophila melanogaster isolate wMelpop chromosome, complete gen
NZ_KI440883.1 547521 Wolbachia p
... [1500 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; rm -f sp2208480151.fa sp2208480153.fa; for a in NC_004567.2 NC_013209.1 NC_004668.1; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=$a&rettype=fasta&retmode=text" > $a.fa; head -1 $a.fa; sleep 1; done
cat NC_002978.6.fa NC_012416.1.fa LK055284.1.fa NC_021089.1.fa NC_021084.1.fa NC_010981.1.fa sp*.fa NC_004567.2.fa NC_013209.1.fa NC_004668.1.fa > panel.fa; grep '>' panel.fa | cut -c1-80; which pbzip2 lbzip2
```
output:
```
>NC_004567.2 Lactiplantibacillus plantarum WCFS1, complete sequence
>NC_013209.1 Acetobacter pasteurianus IFO 3283-01, complete sequence
>NC_004668.1 Enterococcus faecalis V583, complete sequence
>NC_002978.6 Wolbachia endosymbiont of Drosophila melanogaster, complete sequenc
>NC_012416.1 Wolbachia sp. wRi, complete sequence
>LK055284.1 Wolbachia endosymbiont of Drosophila simulans wAu genome assembly, c
>NC_021089.1 Wolbachia endosymbiont of Drosophila simulans wHa, complete sequenc
>NC_021084.1 Wolbachia endosymbiont of Drosophila simulans wNo, complete sequenc
>NC_010981.1 Wolbachia endosymbiont of Culex quinquefasciatus Pel, complete sequ
>NZ_CP093047.1 Spiroplasma poulsonii strain sHy chromosome, complete genome
>NZ_CP093048.1 Spiroplasma poulsonii strain sHy plasmid unnamed1, complete seque
>NZ_CP093050.1 Spiroplasma poulsonii strain sHy plasmid unnamed3, complete seque
>NZ_CP093052.1 Spiroplasma poulsonii strain sHy plasmid unnamed5, complete seque
>NC_004567.2 Lactiplantibacillus plantarum WCFS1, complete sequence
>NC_013209.1 Acetobacter pasteurianus IFO 3283-01, complete sequence
>NC_004668.1 Enterococcus faecalis V583, complete sequence
```
### r29 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; E=https://eutils.ncbi.nlm.nih.gov/entrez/eutils; for a in LK055284.1 NZ_CP046924.1 NZ_CP046921.1 NZ_CM020866.1; do curl -s "$E/efetch.fcgi?db=nuccore&id=$a&rettype=fasta&retmode=text" > $a.fa; head -1 $a.fa; sleep 1; done; head -1 NC_012416.1.fa; which pbzip2 lbzip2 bcftools seqkit; ls /usr/local/bio/bin | head -80
```
output:
```
>LK055284.1 Wolbachia endosymbiont of Drosophila simulans wAu genome assembly, chromosome: 1
>NZ_CP046924.1 Wolbachia endosymbiont of Drosophila melanogaster isolate wMelCS_b chromosome, complete genome
>NZ_CP046921.1 Wolbachia endosymbiont of Drosophila melanogaster isolate wMelpop chromosome, complete genome
>NZ_CM020866.1 Spiroplasma poulsonii strain MSRO_BK chromosome, whole genome shotgun sequence
>NC_012416.1 Wolbachia sp. wRi, complete sequence
/usr/local/bio/bin/bcftools
/usr/local/bio/bin/seqkit
2to3
2to3-3.12
R
Rscript
__pycache__
aarch64-conda-linux-gnu-addr2line
aarch64-conda-linux-gnu-ar
aarch64-conda-linux-gnu-as
aarch64-conda-linux-gnu-c++
aarch64-conda-linux-gnu-c++filt
aarch64-conda-linux-gnu-c89
aarch64-conda-linux-gnu-c99
aarch64-conda-linux-gnu-cc
aarch64-conda-linux-gnu-cpp
aarch64-conda-linux-gnu-elfedit
aarch64-conda-linux-gnu-f95
aarch64-conda-linux-gnu-g++
aarch64-conda-linux-gnu-gcc
aarch64-conda-linux-gnu-gcc-ar
aarch64-conda-linux-gnu-gcc-nm
aarch64-conda-linux-gnu-gcc-ranlib
aarch64-conda-linux-gnu-gcov
aarch64-conda-linux-gnu-gcov-dump
aarch64-conda-linux-gnu-gcov-tool
aarch64-conda-linux-gnu-gfortran
aarch64-conda-linux-gnu-gprof
aarch64-conda-linux-gnu-ld
aarch64-conda-linux-gnu-ld.bfd
aarch64-conda-linux-gnu-nm
aarch64-conda-linux-gnu-objcopy
aarch64-conda-linux-gnu-objdump
aarch64-conda-linux-gnu-ranlib
aarch64-conda-linux-gnu-readelf
aarch64-conda-linux-gnu-size
aarch64-conda-linux-gnu-strings
aarch64-conda-linux-gnu-strip
aarch64-conda-linu
... [504 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; cat NC_002978.6.fa NZ_CM020866.1.fa NZ_CM020867.1.fa NC_010981.1.fa > cand.fa; minimap2 -d cand.mmi cand.fa 2>/dev/null; nohup bash -c "minimap2 -t 8 -ax sr --secondary=no cand.mmi <(bzcat ../../read1.fastq.bz2) <(bzcat ../../read2.fastq.bz2) 2>mm.log | samtools view -F 4 -b -o full.bam -" > /dev/null 2>&1 &
sleep 2; bzcat ../../read1.fastq.bz2 | head -2000000 | python3 km.py NC_002978.6.fa NZ_CM020866.1.fa NZ_CM020867.1.fa
```
output:
```
500000 {'NC_002978.6.fa': 18, 'NZ_CM020866.1.fa': 2, 'NZ_CM020867.1.fa': 0}
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; minimap2 -d panel.mmi panel.fa 2>/dev/null; for r in 1 2; do nohup bash -c "bzcat ../../read$r.fastq.bz2 | tee >(awk 'END{print NR/4}' > n$r.txt) | minimap2 -t 4 -ax sr --secondary=no panel.mmi - 2>/dev/null | samtools view -F 4 -b -o m$r.bam -" > /dev/null 2>&1 & done; sleep 5; ls -la
```
output:
```
total 147604
drwxr-xr-x 43 root root     1376 Nov  2 01:42 .
drwxr-xr-x  4 root root      128 Nov  2 01:37 ..
-rw-r--r--  1 root root  1286676 Nov  2 01:41 LK055284.1.fa
-rw-r--r--  1 root root  1285977 Nov  2 01:38 NC_002978.6.fa
-rw-r--r--  1 root root  3355604 Nov  2 01:41 NC_004567.2.fa
-rw-r--r--  1 root root  3264063 Nov  2 01:41 NC_004668.1.fa
-rw-r--r--  1 root root  1503719 Nov  2 01:38 NC_010981.1.fa
-rw-r--r--  1 root root  1466580 Nov  2 01:41 NC_012416.1.fa
-rw-r--r--  1 root root  2949101 Nov  2 01:41 NC_013209.1.fa
-rw-r--r--  1 root root  1320504 Nov  2 01:41 NC_021084.1.fa
-rw-r--r--  1 root root  1314399 Nov  2 01:41 NC_021089.1.fa
-rw-r--r--  1 root root  1966401 Nov  2 01:41 NZ_CM020866.1.fa
-rw-r--r--  1 root root    27952 Nov  2 01:41 NZ_CM020867.1.fa
-rw-r--r--  1 root root  1349777 Nov  2 01:41 NZ_CP046921.1.fa
-rw-r--r--  1 root root  1286067 Nov  2 01:41 NZ_CP046924.1.fa
-rw-r--r--  1 root root  4784049 Nov  2 01:41 cand.fa
-rw-r--r--  1 root root 15366192 Nov  2 01:41 cand.mmi
-rw-r--r--  1 root root  7509353 Nov  2 01:42 comb.fa
-rw-r--r--  1 root root      293 Nov  2 01:42 comb.fa.amb
-rw-r--r--  1 root root      507 Nov  2 01:42 comb.fa.ann
-rw-r--r--  1 root root  7403264 Nov  2 01:42 comb.fa.bwt
-rw-r--r--  1 root root  1850797 Nov  2 01:42 comb.fa.pac
-rw-r--r--  1 root root  3701640 Nov  2 01:42 comb.fa.sa
-rw-r--r--  1 root root      434 Nov  2 01:38 ext.py
-rw-r--r--  1 root root    17585 Nov  2 01:41 full.bam
-rw-r--r--  1 root root      6
... [957 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; cat run.sh; echo; cat mm.log; cat s.json | head -c 900; echo; grep '>' cand.fa comb.fa | cut -c1-100; ps aux | grep -E 'minimap|bwa|bzcat' | grep -v grep | cut -c1-200
```
output:
```
cd $SHELDON_WORKSPACE/.home/w
for r in 1 2; do
 (bzcat ../../read$r.fastq.bz2 | tee >(awk 'END{print NR/4}' > n$r.txt) | bwa mem -t 4 -v 1 comb.fa - 2>/dev/null | samtools view -F 4 -b -o map$r.bam - ; echo done > done$r) &
done
wait

[WARNING][1;31m Indexing parameters (-k, -w or -H) overridden by parameters used in the prebuilt index.[0m
[M::main::0.242*0.30] loaded/built the index for 4 target sequence(s)
[M::mm_mapopt_update::0.244*0.30] mid_occ = 1000
[M::mm_idx_stat] kmer size: 15; skip: 10; is_hpc: 0; #seq: 4
[M::mm_idx_stat::0.260*0.31] distinct minimizers: 642512 (87.31% are singletons); average occurrences: 1.378; average spacing: 5.326; total length: 4716305
[M::worker_pipeline::13.021*0.23] mapped 333334 sequences
[M::worker_pipeline::19.136*0.30] mapped 333334 sequences
[M::worker_pipeline::23.736*0.34] mapped 333334 sequences
[M::worker_pipeline::27.676*0.37] mapped 333334 sequences
{"header":{"type":"esearch","version":"0.3"},"esearchresult":{"count":"16","retmax":"8","retstart":"0","idlist":["2208480149","1797947572","1797947570","1547493748","1391087479","1391087474","1391034244","1391034196"],"translationset":[{"from":"Spiroplasma poulsonii","to":"\"Spiroplasma poulsonii\"[Organism] OR Spiroplasma poulsonii[All Fields]"}],"translationstack":[{"term":"\"Spiroplasma poulsonii\"[Organism]","field":"Organism","count":"479","explode":"Y"},{"term":"Spiroplasma poulsonii[All Fields]","field":"All Fields","count":"485","explode":"N"},"OR","GROUP",{"term":"00000500
... [1106 more chars in r32.json]
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; bzcat ../../read1.fastq.bz2 | head -2000000 | python3 ext.py NZ_CM020866.1.fa > spi.fa; cat spi.fa; cat spi.fa wol.fa > /dev/null; python3 - <<'EOF'
k=25
comp=str.maketrans('ACGT','TGCA')
def ks(f):
    s=''.join(l.strip() for l in open(f) if not l.startswith('>')).upper()
    st=set()
    for t in (s,s.translate(comp)[::-1]):
        for i in range(len(t)-k+1): st.add(t[i:i+k])
    return st
w=ks('NC_002978.6.fa')
lines=open('spi.fa').read().split()
for h,r in zip(lines[::2],lines[1::2]):
    print(h, 'wMel kmer hits:', sum(1 for j in range(0,len(r)-k+1,10) if r[j:j+k] in w))
EOF
```
output:
```
>r132075_3
GGCGGTTTCGGGTGGGGGAAATGCTGAACATAAACAAAAGGCGCAAACATTTTACTCTCTCTGCCTGTCCCTATATATATAGTCAATCGTATATATATATATATATATATATATATATATATATATATATATATATAAATTAAAAAAAAA
>r431966_4
GGAAGTTTTACTTTCTGTATTACAGCTAACGCGTTAAACATTCCGCCTGGGGACTACGGTCGCAAGATTAAAACTCAAAGGAATTGACGGGGACCCGCACAAGCGGTGGAGCATGTGGTTTAATTCGATGCAACGCGAAAAACCTTACCA
>r132075_3 wMel kmer hits: 0
>r431966_4 wMel kmer hits: 13
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; ls -la m1.bam m2.bam map*.bam done* n*.txt 2>&1; ps aux | wc -l; ps aux | head -20 | cut -c1-150
```
output:
```
ls: cannot access 'm1.bam': No such file or directory
ls: cannot access 'm2.bam': No such file or directory
ls: cannot access 'map*.bam': No such file or directory
ls: cannot access 'done*': No such file or directory
-rw-r--r-- 1 root root 0 Nov  2 01:42 n1.txt
-rw-r--r-- 1 root root 0 Nov  2 01:42 n2.txt
5
USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root           1  0.0  0.0   3372  1312 ?        Ss   01:42   0:00 /usr/bin/bwrap --unshare-pid --unshare-ipc --die-with-parent --new-session --symlin
root           2  0.0  0.0   4472  3280 ?        S    01:42   0:00 bash -lc cd $SHELDON_WORKSPACE/.home/w; ls -la m1.bam m2.bam map*.bam done* n*.txt 
root           8  0.0  0.0   8032  3856 ?        R    01:42   0:00 ps aux
root           9  0.0  0.0   2720  1644 ?        S    01:42   0:00 head -20
root          10  0.0  0.0   2720  1644 ?        S    01:42   0:00 cut -c1-150
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; cat NC_002978.6.fa NC_010981.1.fa NC_012416.1.fa LK055284.1.fa NZ_CM020866.1.fa > comb.fa; bwa index comb.fa 2>&1 | tail -1; 
cat > run.sh <<'EOF'
cd $SHELDON_WORKSPACE/.home/w
for r in 1 2; do
 (bzcat ../../read$r.fastq.bz2 | tee >(awk 'END{print NR/4}' > n$r.txt) | bwa mem -t 4 -v 1 comb.fa - 2>/dev/null | samtools view -F 4 -b -o map$r.bam - ; echo done > done$r) &
done
wait
EOF
nohup bash run.sh > run.log 2>&1 &
sleep 60; ls -la map*.bam; 
```
output:
```
[main] Real time: 4.690 sec; CPU: 3.513 sec
-rw-r--r-- 1 root root 14812 Nov  2 01:43 map1.bam
-rw-r--r-- 1 root root     0 Nov  2 01:42 map2.bam
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; sleep 240; tail -3 mm.log; ls -la full.bam; ps aux | grep -c "[m]inimap2"
```
output:
```
[M::worker_pipeline::19.136*0.30] mapped 333334 sequences
[M::worker_pipeline::23.736*0.34] mapped 333334 sequences
[M::worker_pipeline::27.676*0.37] mapped 333334 sequences
-rw-r--r-- 1 root root 17585 Nov  2 01:41 full.bam
0
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; grep -v worker_pipeline mm.log | tail; grep -c worker_pipeline mm.log
```
output:
```
[WARNING][1;31m Indexing parameters (-k, -w or -H) overridden by parameters used in the prebuilt index.[0m
[M::main::0.242*0.30] loaded/built the index for 4 target sequence(s)
[M::mm_mapopt_update::0.244*0.30] mid_occ = 1000
[M::mm_idx_stat] kmer size: 15; skip: 10; is_hpc: 0; #seq: 4
[M::mm_idx_stat::0.260*0.31] distinct minimizers: 642512 (87.31% are singletons); average occurrences: 1.378; average spacing: 5.326; total length: 4716305
4
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; which lbzip2 pbzip2; cat > run.sh <<'EOF'
#!/bin/bash
cd $(dirname $0)
minimap2 -t 8 -ax sr --secondary=no cand.mmi <(bzcat ../../read1.fastq.bz2) <(bzcat ../../read2.fastq.bz2) 2>mm.log | samtools view -F 4 -b -o full.bam -
echo done > full.done
EOF
chmod +x run.sh; setsid nohup ./run.sh > /dev/null 2>&1 < /dev/null & disown; sleep 30; tail -1 mm.log
```
output:
```
[M::worker_pipeline::28.203*0.47] mapped 333334 sequences
```
### r39 (ok=True)
```
sleep 240; cd $SHELDON_WORKSPACE/.home/w; ls -la map*.bam; top -bn1 | head -15; samtools view map1.bam 2>/dev/null | awk '{print $3}' | sort | uniq -c
```
output:
```
-rw-r--r-- 1 root root 14812 Nov  2 01:43 map1.bam
-rw-r--r-- 1 root root     0 Nov  2 01:42 map2.bam
top - 01:47:11 up 19 min,  0 user,  load average: 16.34, 14.79, 9.19
Tasks:   4 total,   1 running,   3 sleeping,   0 stopped,   0 zombie
%Cpu(s): 94.5 us,  2.7 sy,  0.0 ni,  2.7 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st 
MiB Mem :  15970.1 total,  10888.9 free,   3504.8 used,   1811.2 buff/cache     
MiB Swap:   1024.0 total,   1024.0 free,      0.0 used.  12465.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
      1 root      20   0    3372   1316   1148 S   0.0   0.0   0:00.00 bwrap
      2 root      20   0    4472   3284   2984 S   0.0   0.0   0:00.00 bash
      7 root      20   0    9064   4896   2888 R   0.0   0.0   0:00.00 top
      8 root      20   0    2720   1644   1544 S   0.0   0.0   0:00.00 head
     31 LK055284.1
     28 NC_002978.6
     15 NC_010981.1
     32 NC_012416.1
     65 NZ_CM020866.1
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE/.home; mkdir -p h1; cd h1; cp ../w/panel.mmi .; time (for r in 1 2; do (bzcat ../../read$r.fastq.bz2 | tee >(awk 'END{print NR/4}' > n$r.txt) | minimap2 -t 4 -ax sr --secondary=no panel.mmi - 2>mm$r.log | samtools view -F 4 -b -o m$r.bam -) & done; wait); cat n1.txt n2.txt; ls -la
```
output:
```
16435548
16435548
total 61596
drwxr-xr-x 9 root root      288 Nov  2 01:42 .
drwxr-xr-x 6 root root      192 Nov  2 01:47 ..
-rw-r--r-- 1 root root   398463 Nov  2 01:48 m1.bam
-rw-r--r-- 1 root root   443338 Nov  2 01:48 m2.bam
-rw-r--r-- 1 root root     3553 Nov  2 01:48 mm1.log
-rw-r--r-- 1 root root     3553 Nov  2 01:48 mm2.log
-rw-r--r-- 1 root root        9 Nov  2 01:48 n1.txt
-rw-r--r-- 1 root root        9 Nov  2 01:48 n2.txt
-rw-r--r-- 1 root root 62183483 Nov  2 01:42 panel.mmi

[stderr]

real	6m2.760s
user	11m49.954s
sys	0m37.079s
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; samtools cat m1.bam m2.bam | samtools view - | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; cig=$6; m=0; while(match(cig,/[0-9]+[MID]/)){v=substr(cig,RSTART,RLENGTH); n=v+0; if(v~/M/)m+=n; cig=substr(cig,RSTART+RLENGTH)} id=(m>0)?1-nm/m:0; tot[$3]++; if($5>=20 && m>=100){q[$3]++; if(id>=0.99) hi[$3]++; if(id>=0.97) mid[$3]++; s[$3]+=id}} END{for(r in tot) printf "%s tot=%d q20len100=%d id>=.97=%d id>=.99=%d meanid=%.4f\n", r, tot[r], q[r], mid[r], hi[r], (q[r]?s[r]/q[r]:0)}' | sort -t= -k3 -nr
```
output:
```
NC_002978.6 tot=512 q20len100=140 id>=.97=140 id>=.99=129 meanid=0.9980
NC_013209.1 tot=5037 q20len100=61 id>=.97=0 id>=.99=0 meanid=0.8185
NC_004668.1 tot=45 q20len100=2 id>=.97=0 id>=.99=0 meanid=0.9182
NZ_CP093047.1 tot=4520 q20len100=1 id>=.97=0 id>=.99=0 meanid=0.8319
NC_021089.1 tot=207 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
NC_021084.1 tot=42 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
NC_012416.1 tot=334 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
NC_010981.1 tot=40 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
NC_004567.2 tot=295 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
LK055284.1 tot=305 q20len100=0 id>=.97=0 id>=.99=0 meanid=0.0000
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_002978.6&rettype=ft&retmode=text" > wMel.ft; awk '/^[0-9]/{s=$1;e=$2;t=$3} /\t\t\tproduct/{print s,e,t,$0}' wMel.ft | grep -iE 'rRNA' | head; 
samtools cat m1.bam m2.bam | samtools view - | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; print $3,$4,$5,nm,$6}' > all.txt; awk '{print $1}' all.txt | sort | uniq -c
```
output:
```
83800 82988 CDS 			product	16S rRNA (adenine(1518)-N(6)/adenine(1519)-N(6))-dimethyltransferase RsmA
156927 157871 CDS 			product	16S rRNA (cytosine(1402)-N(4))-methyltransferase RsmH
182428 185193 rRNA 			product	23S ribosomal RNA
185260 185366 rRNA 			product	5S ribosomal RNA
700774 701226 CDS 			product	rRNA maturation RNase YbeY
815414 814866 CDS 			product	16S rRNA (guanine(966)-N(2))-methyltransferase RsmD
912147 911383 CDS 			product	23S rRNA (guanosine(2251)-2'-O)-methyltransferase RlmB
1159580 1158894 CDS 			product	16S rRNA (uracil(1498)-N(3))-methyltransferase
1167936 1169440 rRNA 			product	16S ribosomal RNA
    305 LK055284.1
    512 NC_002978.6
    295 NC_004567.2
     45 NC_004668.1
     40 NC_010981.1
    334 NC_012416.1
   5037 NC_013209.1
     42 NC_021084.1
    207 NC_021089.1
   4520 NZ_CP093047.1
```
### r43 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; awk '$1=="NC_002978.6"{r=($2>=182000&&$2<=185500)||($2>=1167500&&$2<=1169600)?"rRNA":"other"; q=($3>=20)?"q20":"q<20"; c[r" "q]++; if(r=="other"){print $2,$3,$4,$5 > "wmel_other.txt"}} END{for(k in c)print k,c[k]}' all.txt; echo; wc -l wmel_other.txt; awk '{print int($1/50000)*50}' wmel_other.txt | sort -n | uniq -c | awk '{printf "%skb:%s ",$2,$1}'; echo; awk '$2>=20' wmel_other.txt | awk '{print int($1/1000)}' | sort -n | uniq -c | sort -nr | head -15
```
output:
```
rRNA q<20 363
other q20 2
other q<20 9
rRNA q20 138

11 wmel_other.txt
0kb:1 100kb:2 250kb:1 600kb:2 750kb:1 850kb:2 1150kb:2 
      1 1158
      1 111
```
### r44 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; awk '$1!="NC_002978.6" && $1 ~ /NC_01|LK05|NC_021/ && $1!="NC_013209.1"{print $1,$3>=20?"q20":"q0", ($4<=2)?"nm<=2":"nm>2"}' all.txt | sort | uniq -c; echo; for r in NC_012416.1 LK055284.1 NC_021089.1; do awk -v r=$r '$1==r{print int($2/10000)*10}' all.txt | sort -n | uniq -c | sort -nr | head -4 | tr '\n' ' '; echo " <- $r top 10kb bins"; done
curl -s -o bac16S.fna.gz https://ftp.ncbi.nlm.nih.gov/refseq/TargetedLoci/Bacteria/bacteria.16SrRNA.fna.gz; ls -la bac16S.fna.gz; zcat bac16S.fna.gz | grep -c '>'
```
output:
```
185 1290      77 190      64 180       2 870  <- NC_012416.1 top 10kb bins
    169 1160     109 180      16 170       4 970  <- LK055284.1 top 10kb bins
     98 1190      94 180      12 170       2 10  <- NC_021089.1 top 10kb bins
-rw-r--r-- 1 root root 8038469 Nov  2 01:49 bac16S.fna.gz
26888

[stderr]
awk: line 1: syntax error at or near =
```
### r45 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; W=../w; samtools cat m1.bam m2.bam | samtools view - | awk '$3~/NC_002978|NC_012416|LK055284|NC_021089|NC_021084|NC_010981/{print ">"$1"_"NR"\n"$10}' > wolreads.fa; grep -c '>' wolreads.fa
for g in NC_002978.6 NC_012416.1 LK055284.1 NC_021089.1 NC_021084.1 NC_010981.1; do minimap2 -ax sr --secondary=no $W/$g.fa wolreads.fa 2>/dev/null | samtools view -F 2308 - | awk -v g=$g '{nm=-1; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; print $1,nm,$6}' | sort > nm_$g.txt; done
join nm_NC_002978.6.txt nm_NC_012416.1.txt | join - nm_LK055284.1.txt | join - nm_NC_021089.1.txt | join - nm_NC_021084.1.txt | join - nm_NC_010981.1.txt | awk '{print $2,$4,$6,$8,$10,$12}' > cmp.txt; wc -l cmp.txt; awk '{for(i=2;i<=6;i++){if($1<$i)b[i]++; else if($1>$i)w[i]++; else t[i]++}; s1+=$1; for(i=2;i<=6;i++)s[i]+=$i} END{split("wRi wAu wHa wNo wPip",n," "); for(i=2;i<=6;i++) printf "wMel vs %s: wMel better %d, worse %d, tie %d; totalNM wMel=%d other=%d\n", n[i-1], b[i], w[i], t[i], s1, s[i]}' cmp.txt
```
output:
```
1440
1384 cmp.txt
wMel vs wRi: wMel better 173, worse 0, tie 1211; totalNM wMel=503 other=696
wMel vs wAu: wMel better 305, worse 0, tie 1079; totalNM wMel=503 other=815
wMel vs wHa: wMel better 562, worse 2, tie 820; totalNM wMel=503 other=1185
wMel vs wNo: wMel better 1138, worse 6, tie 240; totalNM wMel=503 other=5047
wMel vs wPip: wMel better 1202, worse 5, tie 177; totalNM wMel=503 other=5204
```
### r46 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; sleep 280; tail -1 mm.log; grep -c worker mm.log; ls -la full.bam; ps aux | grep -c "[m]inimap2 -t"
```
output:
```
[M::worker_pipeline::28.203*0.47] mapped 333334 sequences
5
-rw-r--r-- 1 root root 17585 Nov  2 01:47 full.bam
0
```
### r47 (ok=True)
```
which micromamba conda mamba pigz; ls /usr/local/bio/bin | head -80 | tr '\n' ' '
```
output:
```
/usr/local/bin/micromamba
/usr/bin/pigz
2to3 2to3-3.12 R Rscript __pycache__ aarch64-conda-linux-gnu-addr2line aarch64-conda-linux-gnu-ar aarch64-conda-linux-gnu-as aarch64-conda-linux-gnu-c++ aarch64-conda-linux-gnu-c++filt aarch64-conda-linux-gnu-c89 aarch64-conda-linux-gnu-c99 aarch64-conda-linux-gnu-cc aarch64-conda-linux-gnu-cpp aarch64-conda-linux-gnu-elfedit aarch64-conda-linux-gnu-f95 aarch64-conda-linux-gnu-g++ aarch64-conda-linux-gnu-gcc aarch64-conda-linux-gnu-gcc-ar aarch64-conda-linux-gnu-gcc-nm aarch64-conda-linux-gnu-gcc-ranlib aarch64-conda-linux-gnu-gcov aarch64-conda-linux-gnu-gcov-dump aarch64-conda-linux-gnu-gcov-tool aarch64-conda-linux-gnu-gfortran aarch64-conda-linux-gnu-gprof aarch64-conda-linux-gnu-ld aarch64-conda-linux-gnu-ld.bfd aarch64-conda-linux-gnu-nm aarch64-conda-linux-gnu-objcopy aarch64-conda-linux-gnu-objdump aarch64-conda-linux-gnu-ranlib aarch64-conda-linux-gnu-readelf aarch64-conda-linux-gnu-size aarch64-conda-linux-gnu-strings aarch64-conda-linux-gnu-strip aarch64-conda-linux-gnu.cfg accn-at-a-time ace2sam adig ahost align-columns amino-acid-composition android_deploy.py androiddeployqt6 annot-tsv annotateBed archive-ncbinlp archive-nihocc archive-nmcds archive-pmc archive-pubmed archive-taxonomy args2slice aserver asn2ref asn2xml assistant6 bamToBed bamToFastq bcftools bed12ToBed6 bedToBam bedToIgv bedpeToBam bedtools between-two-genes bgzip blast2sam.pl blast_formatter blastdb_aliastool blastdbcheck blastdbcmd blastn blastn_vdb blast
... [34 more chars in r47.json]
```
### r48 (ok=True)
```
cd $SHELDON_WORKSPACE/.home; export MAMBA_ROOT_PREFIX=$PWD/mamba; timeout 300 micromamba create -y -p $PWD/env -c conda-forge lbzip2 >/dev/null 2>&1; ls env/bin | grep -i bz
```
output:
```
bzcat
bzcmp
bzdiff
bzegrep
bzfgrep
bzgrep
bzip2
bzip2recover
bzless
bzmore
lbzcat
lbzip2
```
### r49 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; zcat bac16S.fna.gz > bac16S.fa; minimap2 -d bac16S.mmi bac16S.fa 2>/dev/null; time (bzcat ../../read1.fastq.bz2 | minimap2 -t 8 -ax sr --secondary=no bac16S.mmi - 2>/dev/null | samtools view -F 2308 - | awk '{nm=-1; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; cig=$6; m=0; while(match(cig,/[0-9]+[MI]/)){m+=substr(cig,RSTART,RLENGTH)+0; cig=substr(cig,RSTART+RLENGTH)} if(m>=100) print $1,$3,$5,nm,m,$10}' > s16.txt); wc -l s16.txt
```
output:
```
795 s16.txt

[stderr]

real	3m5.195s
user	4m20.039s
sys	0m10.218s
```
### r50 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; grep '>' bac16S.fa | sed 's/^>//' | awk '{id=$1; $1=""; print id"\t"$0}' > names.tsv; awk '1-$4/$5>=0.97{print $2}' s16.txt | sort | uniq -c | sort -nr > hits.txt; wc -l hits.txt; awk 'NR==FNR{n[$1]=$2;next}{print $1, n[$2]}' FS='\t' names.tsv FS=' ' hits.txt | awk '{print $1,$3,$4,$5}' | head -30; echo; echo "genus totals (id>=97%):"; awk 'NR==FNR{split($2,a," "); n[$1]=a[1];next}{print n[$2]}' FS='\t' names.tsv FS=' ' <(awk '1-$4/$5>=0.97' s16.txt) | sort | uniq -c | sort -nr | head -15; echo "all identities:"; awk '{print int(100*(1-$4/$5))}' s16.txt | sort -n | uniq -c | tail -8
```
output:
```
143 hits.txt
124 persici JCM 25330
20 farinalis strain G360-1
18 cerevisiae strain LMG
17 cerevisiae strain JCM
15 orleanensis strain NBRC
15 malorum strain LMG
14 malorum strain JCM
14 orleanensis strain NBRC
13 orleanensis strain LMG
13 orleanensis strain LMG
12 malorum strain DSM
12 indonesiensis strain NBRC
10 orleanensis strain DSM
10 cerevisiae strain LMG
10 orleanensis strain JCM
9 malorum strain LMG
9 ruminantium strain Welgevonden
7 orientalis strain 21F-2
6 phagocytophilum strain Webster
5 aceti strain LMG
5 tropicalis strain Ni-6b
5 indonesiensis strain 5H-1
4 sicerae strain LMG
4 aceti NBRC 14818
4 brevis strain ATCC
4 aceti strain NCIB
3 conturbans strain LMG
3 suantsaiihabitans strain R19
3 thailandicus strain BCC
3 estunensis strain LMG

genus totals (id>=97%):
    412 Acetobacter
     22 Pseudomonas
     21 Levilactobacillus
     12 Komagataeibacter
     12 Ehrlichia
      8 Achromobacter
      6 Anaplasma
      4 Leuconostoc
      4 Escherichia
      3 Sphingomonas
      2 Swingsia
      2 Novacetimonas
      2 Cutibacterium
      1 Shigella
      1 Pseudocyanosarcina
all identities:
     14 93
     29 94
     23 95
     26 96
     17 97
     14 98
     81 99
    425 100
```
### r51 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; awk '$1=="NC_013209.1"' all.txt | awk '{print int($2/100000)*100}' | sort -n | uniq -c | tr '\n' ' '; echo; awk '$1=="NC_013209.1"{print $4}' all.txt | sort -n | uniq -c | head -12 | tr '\n' ' '; echo; awk '$1=="NC_013209.1"{print $3>=20}' all.txt | sort | uniq -c
for t in "Acetobacter+persici" "Acetobacter+pomorum" "Acetobacter+orientalis" "Acetobacter+tropicalis" "Acetobacter+malorum" "Acetobacter+indonesiensis" "Acetobacter+cerevisiae" "Acetobacter+orleanensis"; do echo "== $t"; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=assembly&term=$t%5Borgn%5D&retmax=3&sort=significance" | grep -oP '<Id>\K\d+' | head -2 | tr '\n' ' '; echo; sleep 0.4; done
```
output:
```
2542 100     740 300       4 600       4 900       1 1100     346 1500     352 1700       4 1900       1 2100     328 2200     358 2600     357 2700 
    638 0     253 1    2239 2     419 3     300 4     267 5      75 6     105 7     145 8      50 9     171 10      30 11 
== Acetobacter+persici
9989191 82103948 
== Acetobacter+pomorum
1422261 1865961 
== Acetobacter+orientalis
81635038 81637188 
== Acetobacter+tropicalis
18012421 1327281 
== Acetobacter+malorum
656541 14311151 
== Acetobacter+indonesiensis
4335421 32089671 
== Acetobacter+cerevisiae
81633868 81634988 
== Acetobacter+orleanensis
3588941 1227451 

[stderr]
awk: line 1: syntax error at or near =
```
### r52 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; for id in 9989191 82103948 1422261 81635038 18012421 656541 4335421 81633868 3588941; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=assembly&id=$id" | grep -oP '(<SpeciesName>|<AssemblyStatus>|<FtpPath_RefSeq>|<FtpPath_GenBank>|<ContigN50>)\K[^<]+' | tr '\n' ' '; echo; sleep 0.4; done
```
output:
```
Acetobacter persici Contig 208105 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/018/256/955/GCA_018256955.1_ASM1825695v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/018/256/955/GCF_018256955.1_ASM1825695v1 
Acetobacter persici Complete Genome 3794388 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/055/384/175/GCA_055384175.1_ASM5538417v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/055/384/175/GCF_055384175.1_ASM5538417v1 
Acetobacter pomorum Contig 75942 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/002/738/225/GCA_002738225.1_ASM273822v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/002/738/225/GCF_002738225.1_ASM273822v1 
Acetobacter orientalis Complete Genome 3091412 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/965/286/225/GCA_965286225.1_AOVUBH056E3_assembly ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/965/286/225/GCF_965286225.1_AOVUBH056E3_assembly 
Acetobacter tropicalis Contig 3656946 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/030/644/465/GCA_030644465.1_ASM3064446v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/030/644/465/GCF_030644465.1_ASM3064446v1 
Acetobacter malorum Contig 137929 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/580/615/GCA_001580615.1_ASM158061v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/001/580/615/GCF_001580615.1_ASM158061v1 
Acetobacter indonesiensis Contig 180498 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/007/991/075/GCA_007991075.1_ASM799107v1 ftp://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/007/991/075/GCF_007991075.1_ASM799107v1 
Acetobacter cerevisiae Complete Genom
... [398 more chars in r52.json]
```
### r53 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; mkdir -p ace; cd ace; for p in GCF/055/384/175/GCF_055384175.1_ASM5538417v1:persici GCF/002/738/225/GCF_002738225.1_ASM273822v1:pomorum GCF/965/286/225/GCF_965286225.1_AOVUBH056E3_assembly:orientalis GCF/030/644/465/GCF_030644465.1_ASM3064446v1:tropicalis GCF/001/580/615/GCF_001580615.1_ASM158061v1:malorum GCF/007/991/075/GCF_007991075.1_ASM799107v1:indonesiensis GCF/965/286/365/GCF_965286365.1_ACVUBH039E5_assembly:cerevisiae GCF/006/539/325/GCF_006539325.1_ASM653932v1:orleanensis; do path=${p%%:*}; sp=${p##*:}; b=$(basename $path); curl -s https://ftp.ncbi.nlm.nih.gov/genomes/all/$path/${b}_genomic.fna.gz | zcat | awk -v s=$sp '/^>/{n++; print ">"s"|"n; next}{print}' > $sp.fa; echo $sp $(grep -c '>' $sp.fa) $(grep -v '>' $sp.fa | wc -c); done; cat *.fa ../../w/NC_002978.6.fa ../../w/NC_013209.1.fa > ../ace_panel.fa; cd ..; minimap2 -d ace.mmi ace_panel.fa 2>/dev/null; ls -la ace.mmi
```
output:
```
persici 1 3841818
pomorum 212 3373877
orientalis 3 3144357
tropicalis 5 3763618
malorum 57 3881424
indonesiensis 77 3438675
cerevisiae 2 3349138
orleanensis 78 3035039
-rw-r--r-- 1 root root 107704083 Nov  2 01:54 ace.mmi
```
### r54 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; L=../env/bin/lbzip2; time (timeout 1500 minimap2 -t 6 -ax sr --secondary=no cand.mmi <($L -dc -n 3 ../../read1.fastq.bz2) <($L -dc -n 3 ../../read2.fastq.bz2) 2>mm.log | samtools view -F 4 -b -o full.bam -); grep -c worker mm.log; tail -2 mm.log; ls -la full.bam
```
output:
```
99
[M::main] CMD: minimap2 -t 6 -ax sr --secondary=no cand.mmi /dev/fd/63 /dev/fd/62
[M::main] Real time: 136.273 sec; CPU: 231.712 sec; Peak RSS: 0.471 GB
-rw-r--r-- 1 root root 532656 Nov  2 01:54 full.bam

[stderr]

real	2m16.322s
user	3m58.757s
sys	0m7.845s
```
### r55 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; grep -m1 -o 'mapped [0-9]*' mm.log; awk '/worker_pipeline/{s+=$NF? $3:0}END{}' mm.log; grep worker mm.log | awk '{s+=$3}END{print "total seqs",s}'; samtools view full.bam | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; cig=$6; m=0; while(match(cig,/[0-9]+M/)){m+=substr(cig,RSTART,RLENGTH-1); cig=substr(cig,RSTART+RLENGTH)}; all[$3]++; if($5>=20 && m>=100 && nm/m<=0.03) good[$3]++; if(m>=100 && nm/m<=0.03) id[$3]++} END{for(r in all) print r, "all="all[r], "id97len100="id[r]+0, "+MAPQ20="good[r]+0}'
```
output:
```
mapped 333334
total seqs 32871096
NZ_CM020866.1 all=3588 id97len100=0 +MAPQ20=0
NC_010981.1 all=440 id97len100=13 +MAPQ20=0
NC_002978.6 all=2129 id97len100=1370 +MAPQ20=1300
```
### r56 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; samtools view full.bam | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; cig=$6; m=0; while(match(cig,/[0-9]+M/)){m+=substr(cig,RSTART,RLENGTH-1); cig=substr(cig,RSTART+RLENGTH)}; if(m>=60){b=(m>=100?"len100":"len60-99"); idb=int(100*(1-nm/m)/2)*2; h[$3" "b" id>="idb]++}} END{for(k in h) print k, h[k]}' | sort -k1,1 -k2,2 -k3,3r | grep -E 'CM020866|002978'; echo; samtools view full.bam NZ_CM020866.1 2>/dev/null | head -0; samtools sort -o full.s.bam full.bam 2>/dev/null; samtools index full.s.bam; samtools view full.s.bam NZ_CM020866.1 | awk '{print int($4/10000)*10000}' | sort | uniq -c | sort -k1nr | head -8
```
output:
```
NC_002978.6 len100 id>=98 246
NC_002978.6 len100 id>=96 18
NC_002978.6 len100 id>=94 14
NC_002978.6 len100 id>=92 78
NC_002978.6 len100 id>=90 73
NC_002978.6 len100 id>=88 25
NC_002978.6 len100 id>=86 10
NC_002978.6 len100 id>=84 18
NC_002978.6 len100 id>=82 4
NC_002978.6 len100 id>=80 3
NC_002978.6 len100 id>=78 1
NC_002978.6 len100 id>=100 1112
NC_002978.6 len60-99 id>=98 121
NC_002978.6 len60-99 id>=96 20
NC_002978.6 len60-99 id>=94 20
NC_002978.6 len60-99 id>=92 104
NC_002978.6 len60-99 id>=90 86
NC_002978.6 len60-99 id>=88 16
NC_002978.6 len60-99 id>=86 3
NC_002978.6 len60-99 id>=84 1
NC_002978.6 len60-99 id>=100 6
NZ_CM020866.1 len100 id>=94 11
NZ_CM020866.1 len100 id>=92 18
NZ_CM020866.1 len100 id>=90 17
NZ_CM020866.1 len100 id>=88 4
NZ_CM020866.1 len100 id>=86 17
NZ_CM020866.1 len100 id>=84 9
NZ_CM020866.1 len100 id>=82 2
NZ_CM020866.1 len100 id>=78 2
NZ_CM020866.1 len100 id>=76 1
NZ_CM020866.1 len60-99 id>=98 2
NZ_CM020866.1 len60-99 id>=96 27
NZ_CM020866.1 len60-99 id>=94 31
NZ_CM020866.1 len60-99 id>=92 52
NZ_CM020866.1 len60-99 id>=90 28
NZ_CM020866.1 len60-99 id>=88 6
NZ_CM020866.1 len60-99 id>=86 2
NZ_CM020866.1 len60-99 id>=84 2
NZ_CM020866.1 len60-99 id>=80 3
NZ_CM020866.1 len60-99 id>=76 1

   2329 360000
    602 1360000
    329 810000
    240 1790000
     32 1460000
     10 1890000
      8 1040000
      8 990000
```
### r57 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; for reg in NZ_CM020866.1:360000-370000 NZ_CM020866.1:1360000-1370000 NZ_CM020866.1:810000-820000 NZ_CM020866.1:1790000-1800000; do samtools view full.s.bam $reg | awk -v r=$reg 'length($10)>=120{print ">"r"_"NR"\n"$10}' | awk 'NR<=4'; done > spiq.fa; cat spiq.fa | cut -c1-100; RID=$(curl -s -X POST "https://blast.ncbi.nlm.nih.gov/Blast.cgi" --data-urlencode "CMD=Put" --data-urlencode "PROGRAM=blastn" --data-urlencode "MEGABLAST=on" --data-urlencode "DATABASE=nt" --data-urlencode "QUERY@spiq.fa" | grep -oP 'RID = \K\S+'); echo $RID > rid3; echo $RID
```
output:
```
>NZ_CM020866.1:360000-370000_1
AGATAAGAAAAAGGAAATATGTCCATAAGTATGCGTTTAAACTTTTGCTAGGCCATTCAATTTGGCTTGTATATATATATATATATTTATGTATTTAGGA
>NZ_CM020866.1:360000-370000_2
TTTTGCTTATATCTATATTATATGCACATATATATATATATATATATATTTACCTTGAAATTGTTAAACTGCAAATTATAAAAAACCGTCAAATATCCCG
>NZ_CM020866.1:1360000-1370000_1
GGAAATTTGACTGTCTCGGGAATGTTTGCTATATTTAAAAGTCTGTTAACTGCTGCTGATTGTTAATACTGCCCCTCCCCCAGCAGCCTCCTCTTTCAGC
>NZ_CM020866.1:1360000-1370000_2
TACTCATTATATATATATATATATATATATATATATATATGTATGTATGTATATGTATGTTTTGTTAGGTATATAACGCTATGTACATGAGGCAAATAAC
>NZ_CM020866.1:810000-820000_1
CTCAGGATGAACGCTGGCGGCGTGCCTAATACATGCAAGTCGAACGCACAGCGAAAGGTGCTTGCACCTTTCAAGTGAGTGGCGAACGGGTGAGTAACAC
>NZ_CM020866.1:810000-820000_2
TGCAAGTCGAACGCACAGCGAAAGGTGCTTGCACCTTTCAAGTGAGTGGCGAACGGGTGAGTAACACGTGGACAACCTGCCTCAAGGCTGGGGATAACAT
>NZ_CM020866.1:1790000-1800000_1
TCTATTATTATTATTATTATTATTATTATTATTATTACTATTATTATAATTATAATTATTATATGAACCTAACATATCCAAATCGATGTACCTACTCTGC
>NZ_CM020866.1:1790000-1800000_2
CGCATGACATAGGTCTATCCATATACCGCATAATCTATTATTATTATTATTATTATTATTATTATTATTACTATTATTATAATTATAATTATTATATGAA
EFVC4U0Z016
```
### r58 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; samtools view -q 20 full.s.bam NC_002978.6 | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; if(nm<=3) print int($4/10000)*10000}' | sort -n | uniq -c | sort -k1nr | head -6; samtools view -q 20 full.s.bam NC_002978.6 | awk '{nm=0; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; if(nm<=3) print int($4/10000)}' | sort -u | wc -l; sleep 60; RID=$(cat rid3); curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Text&ALIGNMENTS=0&DESCRIPTIONS=3" | grep -E '^Query=|^[A-Z]{1,2}_?[0-9]+\.[0-9]|No hits|Status' | cut -c1-110
```
output:
```
683 1160000
    621 180000
      6 810000
      4 1020000
      2 1150000
      2 20000
14
                   Format Request Status                   
	                Status=WAITING
                <tr class="odd"><td>Status</td><td>Searching</td></tr>
```
### r59 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; time (bzcat ../../read1.fastq.bz2 | minimap2 -t 8 -ax sr --secondary=no ace.mmi - 2>/dev/null | samtools view -F 2308 - | awk '{nm=-1; for(i=12;i<=NF;i++) if($i~/^NM:i:/){nm=substr($i,6)}; cig=$6; m=0; while(match(cig,/[0-9]+[MI]/)){m+=substr(cig,RSTART,RLENGTH)+0; cig=substr(cig,RSTART+RLENGTH)} print $3,$4,$5,nm,m}' > ace_hits.txt); wc -l ace_hits.txt; awk '{split($1,a,"|"); g=a[1]; id=($5>0)?1-$4/$5:0; t[g]++; if($5>=100&&id>=0.97){h[g]++; if($3>=20)u[g]++}} END{for(g in t) print g, "all="t[g], "id97len100="h[g]+0, "mapq20="u[g]+0}' ace_hits.txt | sort -k3 -t= -nr
```
output:
```
102983 ace_hits.txt
pomorum all=100344 id97len100=4654 mapq20=4649
NC_002978.6 all=720 id97len100=697 mapq20=696
persici all=610 id97len100=481 mapq20=42
cerevisiae all=333 id97len100=141 mapq20=0
orleanensis all=104 id97len100=98 mapq20=25
tropicalis all=71 id97len100=49 mapq20=0
orientalis all=308 id97len100=30 mapq20=0
malorum all=69 id97len100=30 mapq20=0
NC_013209.1 all=404 id97len100=22 mapq20=0
indonesiensis all=20 id97len100=8 mapq20=0

[stderr]

real	3m12.054s
user	4m32.666s
sys	0m10.969s
```
### r60 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/h1; awk '$1~/^pomorum/{id=($5>0)?1-$4/$5:0; c[$1]++; if($5>=100&&id>=0.97)g[$1]++} END{for(k in c) print k,c[k],g[k]+0}' ace_hits.txt | sort -k2 -nr | head -8; echo; echo "contigs with good hits:"; awk '$1~/^pomorum/{id=($5>0)?1-$4/$5:0; if($5>=100&&id>=0.97)print $1}' ace_hits.txt | sort | uniq -c | wc -l; awk '$1~/^pomorum/{id=($5>0)?1-$4/$5:0; if($5>=100&&id>=0.97)print $1}' ace_hits.txt | sort | uniq -c | sort -nr | head -10 | tr '\n' ' '; echo; awk '/^>/{n=substr($1,2)} !/^>/{l[n]+=length($0)} END{for(k in l)print k,l[k]}' ace/pomorum.fa | sort -k2 -nr | head -3; awk '$1~/^pomorum/{id=($5>0)?1-$4/$5:0; if($5>=100)print int(id*100)}' ace_hits.txt | sort -n | uniq -c | tail -6 | tr '\n' ' '
```
output:
```
pomorum|63 20136 1
pomorum|60 18240 1
pomorum|20 18170 2
pomorum|176 15903 628
pomorum|5 10091 4006
pomorum|57 6405 5
pomorum|203 5840 3
pomorum|193 3000 2

contigs with good hits:
10
   4006 pomorum|5     628 pomorum|176       5 pomorum|57       5 pomorum|29       3 pomorum|203       2 pomorum|20       2 pomorum|193       1 pomorum|63       1 pomorum|60       1 pomorum|180 
pomorum|84 381745
pomorum|28 343783
pomorum|170 154828
   6670 95    5769 96    1018 97    2340 98    1275 99      21 100
```
### r61 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; sleep 45; RID=$(cat rid3); for i in 1 2 3 4 5 6; do s=$(curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&FORMAT_OBJECT=SearchInfo&RID=$RID" | grep -oP 'Status=\K\w+'); [ "$s" = READY ] && break; sleep 30; done; curl -s "https://blast.ncbi.nlm.nih.gov/Blast.cgi?CMD=Get&RID=$RID&FORMAT_TYPE=Text&ALIGNMENTS=0&DESCRIPTIONS=3" | grep -E '^Query=|^[A-Z]{1,2}_?[0-9]+\.[0-9]|No hits' | cut -c1-110
```
output:
```
(no output, exit 0)
```
### r62 (ok=True)
```
cd $SHELDON_WORKSPACE/.home/w; ls; cat run.log; time (bzcat ../../read1.fastq.bz2 > r1.fq & bzcat ../../read2.fastq.bz2 > r2.fq & wait); ls -la r1.fq r2.fq
```
output:
```
LK055284.1.fa
NC_002978.6.fa
NC_004567.2.fa
NC_004668.1.fa
NC_010981.1.fa
NC_012416.1.fa
NC_013209.1.fa
NC_021084.1.fa
NC_021089.1.fa
NZ_CM020866.1.fa
NZ_CM020867.1.fa
NZ_CP046921.1.fa
NZ_CP046924.1.fa
cand.fa
cand.mmi
comb.fa
comb.fa.amb
comb.fa.ann
comb.fa.bwt
comb.fa.pac
comb.fa.sa
ext.py
full.bam
km.py
map1.bam
map2.bam
mm.log
n1.txt
n2.txt
panel.fa
panel.mmi
q.fa
rid
rid2
run.log
run.sh
s.json
sp2208480149.fa
sp2208480150.fa
sp2208480152.fa
sp2208480154.fa
spi.fa
wol.fa
-rw-r--r-- 1 root root 5264699805 Nov  2 02:00 r1.fq
-rw-r--r-- 1 root root 5264699805 Nov  2 02:01 r2.fq

[stderr]

real	13m56.934s
user	8m29.613s
sys	1m6.783s
```

## Final answer
Wolbachia

## Files the agent left in its workspace
- .home/.conda/environments.txt (108 B)
- .home/.conda/pkgs/cache/ce3661c2.json (222886461 B)
- .home/.conda/pkgs/cache/ce3661c2.msgpack.zst (0 B)
- .home/.conda/pkgs/cache/ce3661c2.solv (106990227 B)
- .home/.conda/pkgs/cache/ce3661c2.state.json (476 B)
- .home/.conda/pkgs/cache/eb045dd1.json (194169529 B)
- .home/.conda/pkgs/cache/eb045dd1.msgpack.zst (0 B)
- .home/.conda/pkgs/cache/eb045dd1.solv (107642523 B)
- .home/.conda/pkgs/cache/eb045dd1.state.json (469 B)
- .home/.conda/pkgs/cache/mambashardf591odj4k3 (272721 B)
- .home/.conda/pkgs/cache/mambashardi9aoa6zknk (984355 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/about.json (8624 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/files (17 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/git (0 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/hash_input.json (290 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/index.json (314 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/licenses/LICENSE (1508 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/paths.json (235 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/conda_build_config.yaml (1402 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/install-openmp_impl.sh (219 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/meta.yaml (1605 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/LICENSE (1508 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/build.sh (5645 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/c11threads.c (87 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/conda_build_config.yaml (1291 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/get_cpu_arch.sh (980 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/hello-world.cpp (121 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/include-fixed-math.h (231 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-conda-specs.sh (2905 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-g++.sh (1808 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-gcc.sh (10110 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-gfortran.sh (3564 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libgcc-devel.sh (1131 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libgcc-no-gomp.sh (1136 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libgcc.sh (3672 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libgfortran.sh (913 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libgomp.sh (567 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libsanitizer.sh (1088 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libstdc++-devel.sh (1106 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-libstdc++.sh (871 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-openmp_impl.sh (219 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/install-symlinks.sh (643 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/libgcc_s.so.ldscript (132 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/make_tool_links.sh (546 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/meta.yaml (38238 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/patches/0001-allow-commands-in-main-specfile.patch (803 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/patches/0002-patch-zoneinfo_dir_override-to-point-to-our-tzdata.patch (3866 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/patches/0003-add-ldl-to-libstdc___la_LDFLAGS.patch (1818 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/patches/0004-Hardcode-HAVE_ALIGNED_ALLOC-1-in-libstdc-v3-configur.patch (1334 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/recipe-scripts-license.txt (1541 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/setup_compiler.sh (4257 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/aligned_alloc.c (180 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/aligned_alloc.cpp (495 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/fortomp/CMakeLists.txt (122 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/fortomp/hello.f90 (81 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/fortomp/maths.f90 (999 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/fortomp/omp-threadprivate.f90 (983 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/fortomp/test_fort.sh (1026 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/hello_world.c (63 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/hello_world.cpp (84 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/howdy-dso.c (69 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/libhowdy.c (71 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/libhowdy.h (74 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/tzdb-override.cpp (722 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/tests/tzdb.cpp (2709 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/recipe/parent/yum_requirements.txt (51 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/repodata_record.json (695 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/run_exports.json (35 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu/info/test/run_test.sh (120 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/_openmp_mutex-4.5-20_gnu.conda (28926 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bunzip2 (344528 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzcat (344528 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzdiff (2140 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzgrep (2054 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzip2 (344528 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzip2recover (86312 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/bin/bzmore (1259 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/include/bzlib.h (6240 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/about.json (9637 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/files (400 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/git (0 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/hash_input.json (205 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/index.json (287 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/licenses/LICENSE (1896 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/paths.json (4624 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/bld.bat (454 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/build.sh (859 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/conda_build_config.yaml (823 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/meta.yaml (3201 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/meta.yaml.template (2128 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/patches/0001-cross.patch (1325 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/patches/0002-Windows-Make-library-name-lowercase.patch (696 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/patches/0003-Windows-Add-dyn-lib-build-rename-libbz2_static.patch (827 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/recipe/recipe-scripts-license.txt (1520 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/repodata_record.json (688 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/run_exports.json (34 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/info/test/run_test.sh (455 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/lib/libbz2.a (333594 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/lib/libbz2.so.1.0.8 (291632 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzcmp.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzdiff.1 (897 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzegrep.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzfgrep.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzgrep.1 (1297 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzip2.1 (16266 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzless.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10/share/man/man1/bzmore.1 (4310 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/bzip2-1.0.8-h4777abc_10.conda (194694 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/bin/lbzip2 (215472 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/about.json (9322 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/files (109 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/git (0 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/hash_input.json (189 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/index.json (275 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/licenses/COPYING (35147 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/paths.json (1197 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/build.sh (462 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/conda_build_config.yaml (812 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/lbzip2-c99.patch (783 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/lbzip2-gnulib.patch (533 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/meta.yaml (3007 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/meta.yaml.template (1385 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/recipe-scripts-license.txt (1520 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/recipe/run_test.sh (256 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/repodata_record.json (672 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/test/run_test.sh (304 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/info/test/test_time_dependencies.json (14 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/share/man/man1/lbunzip2.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/share/man/man1/lbzcat.1 (18 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1/share/man/man1/lbzip2.1 (14287 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/lbzip2-2.5-he30d5cf_1.conda (90653 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/about.json (9302 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/files (270 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/git (0 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/hash_input.json (290 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/index.json (377 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/paths.json (2417 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/conda_build_config.yaml (1236 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/install-libgcc-no-gomp.sh (1192 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/meta.yaml (2113 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/LICENSE (1508 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/build.sh (6072 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/c11threads.c (87 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/conda_build_config.yaml (1304 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/get_cpu_arch.sh (1055 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/hello-world.cpp (121 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/include-fixed-math.h (231 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-conda-specs.sh (3165 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-g++.sh (1864 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-gcc.sh (10717 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-gfortran.sh (3620 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libgcc-devel.sh (1300 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libgcc-no-gomp.sh (1192 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libgcc.sh (3896 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libgfortran.sh (969 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libgomp.sh (623 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libsanitizer.sh (1144 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libstdc++-devel.sh (1333 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-libstdc++.sh (927 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-openmp_impl.sh (275 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/install-symlinks.sh (699 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/libgcc_s.so.ldscript (132 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/make_tool_links.sh (546 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/meta.yaml (39657 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/patches/0001-allow-commands-in-main-specfile.patch (803 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/patches/0002-patch-zoneinfo_dir_override-to-point-to-our-tzdata.patch (3893 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/patches/0003-add-ldl-to-libstdc___la_LDFLAGS.patch (1818 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/patches/0004-Hardcode-HAVE_ALIGNED_ALLOC-1-in-libstdc-v3-configur.patch (1334 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/recipe-scripts-license.txt (1520 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/setup_compiler.sh (4668 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/aligned_alloc.c (180 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/aligned_alloc.cpp (495 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/fortomp/CMakeLists.txt (122 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/fortomp/hello.f90 (81 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/fortomp/maths.f90 (999 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/fortomp/omp-threadprivate.f90 (983 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/fortomp/test_fort.sh (1026 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/hello_world.c (63 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/hello_world.cpp (84 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/howdy-dso.c (69 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/libhowdy.c (71 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/libhowdy.h (74 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/tzdb-override.cpp (722 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/tests/tzdb.cpp (2709 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/recipe/parent/yum_requirements.txt (51 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/repodata_record.json (767 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/test/run_test.sh (262 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/info/test/test_time_dependencies.json (25 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/lib/libatomic.so.1.2.0 (243192 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/lib/libgcc_s.so (132 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/lib/libgcc_s.so.1 (737568 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/lib/libgcc_s_asneeded.so (108 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/lib/libitm.so.1.0.0 (1014248 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/share/info/libgomp.info (384266 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/share/info/libquadmath.info (37235 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7/share/licenses/gcc-libs/RUNTIME.LIBRARY.EXCEPTION (3324 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgcc-16.2.0-h205dda4_7.conda (627793 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgomp-16.2.0-h8acb6b2_7/info/about.json (9299 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgomp-16.2.0-h8acb6b2_7/info/files (96 B)
- .home/.conda/pkgs/https/conda.anaconda.org/conda-forge/linux-aarch64/libgomp-16.2.0-h8acb6b2_7/info/git (0 B)
- ... and 182 more
