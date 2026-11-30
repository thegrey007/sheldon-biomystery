# sheldon / recn4p43tkgazjeqy
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/recn4p43tkgazjeqy.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recn4p43tkgazjeqy/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy/

## Question
At which codon position in the TP53 gene is there a truncating mutation?
## Rubric (the answer key the agent must not have seen)
Expected answer is 331, formatted as the codon position in TP53 where the truncating mutation occurs (e.g. 24, 50, 293). Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; zcat TP53_ANON_R1.fastq.gz | head -8; zcat TP53_ANON_R1.fastq.gz | head -400000 | awk 'NR%4==2{print length($0)}' | sort | uniq -c | sort -k1nr | head -3
```
output:
```
total 0
drwxr-xr-x 5 root root 160 Nov  2  2026 .
drwx------ 3 root root  60 Nov  2 01:27 ..
drwxr-xr-x 3 root root  96 Nov  2  2026 .home
lrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz
lrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz
@read_1
ACGTCATAGCGCATCAGAATCACTTGAAGGACTGGTTAAAACAGATTGCAGCGGTTAGGCACTGACGAAGACTTGGTCTGTTTCATAGACTTGGTCTGTTTCATACTGAGATGGTCAGTTTCAAGCCAGTCCTATGATGCTGTGTGATAT
+
4/22532242221262431222231014142/2/1311/1133422242135/2462/0424271032226321212322012123322/0320/2424435322.23122245203221134422152612132238321235246212
@read_2
CTTATATAACACAGCATCATAGGACTGGCTTGAAACTGACCATCTCAGGATGAAACAGACCAAGTCTATGAAACAGACCAAGTCTTGGTCAGTGCCTAACAGCTGCAATCTGTTTTAACCAGTCCTTCAAGTGATTCTGATGCTCTCTGA
+
232222014244252212322730123322513212243351212224/2432/*1213203124-26226222022222553323242462432222/2242182202116222/4./330132204642443522222/221221732
 100000 150

[stderr]
ls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/recn4p43tkgazjeqy': No such file or directory
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; zcat TP53_ANON_R1.fastq.gz | head -4000000 | awk 'NR%4==2' > /tmp/s.txt; wc -l /tmp/s.txt; for k in CATGACGGAGGTTGTGAGGCGC GCGCCTCACAACCTCCGTCATG TGGGTTGATTCCACACCCCCGC CCATGGCCATCTACAAGCAGTC GAGCGCTGCTCAGATAGCGATG; do echo $k $(grep -c $k /tmp/s.txt); done
```
output:
```
1000000 /tmp/s.txt
CATGACGGAGGTTGTGAGGCGC 0
GCGCCTCACAACCTCCGTCATG 0
TGGGTTGATTCCACACCCCCGC 0
CCATGGCCATCTACAAGCAGTC 0
GAGCGCTGCTCAGATAGCGATG 0
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; for k in GGCGGCATGAACCGGAGGCCCATC GATGGGCCTCCGGTTCATGCCGCC TGTGCCTGTCCTGGGAGAGACCGG CCGGTCTCTCCCAGGACAGGCACA GAAGAAACCACTGGATGGAGAATA TATTCTCCATCCAGTGGTTTCTTC ; do echo $k $(grep -c $k /tmp/s.txt); done; head -2000 /tmp/s.txt | tr -d '\n' | fold -w1 | sort | uniq -c; zcat TP53_ANON_R1.fastq.gz | head -400000| awk 'NR%4==1' | tail -2
```
output:
```
GGCGGCATGAACCGGAGGCCCATC
GATGGGCCTCCGGTTCATGCCGCC
TGTGCCTGTCCTGGGAGAGACCGG
CCGGTCTCTCCCAGGACAGGCACA
GAAGAAACCACTGGATGGAGAATA
TATTCTCCATCCAGTGGTTTCTTC
@read_99999
@read_100000

[stderr]
grep: /tmp/s.txt: No such file or directory
grep: /tmp/s.txt: No such file or directory
grep: /tmp/s.txt: No such file or directory
grep: /tmp/s.txt: No such file or directory
grep: /tmp/s.txt: No such file or directory
grep: /tmp/s.txt: No such file or directory
head: cannot open '/tmp/s.txt' for reading: No such file or directory
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p w && cd w && zcat ../TP53_ANON_R1.fastq.gz | head -4000000 | awk 'NR%4==2' > s.txt; for k in GGCGGCATGAACCGGAGGCCCATC GATGGGCCTCCGGTTCATGCCGCC TGTGCCTGTCCTGGGAGAGACCGG CCGGTCTCTCCCAGGACAGGCACA GAAGAAACCACTGGATGGAGAATA TATTCTCCATCCAGTGGTTTCTTC CATGACGGAGGTTGTGAGGCGC GCGCCTCACAACCTCCGTCATG; do echo $k $(grep -c $k s.txt); done; head -2000 s.txt | tr -d '\n' | fold -w1 | sort | uniq -c
```
output:
```
GGCGGCATGAACCGGAGGCCCATC 0
GATGGGCCTCCGGTTCATGCCGCC 0
TGTGCCTGTCCTGGGAGAGACCGG 0
CCGGTCTCTCCCAGGACAGGCACA 0
GAAGAAACCACTGGATGGAGAATA 0
TATTCTCCATCCAGTGGTTTCTTC 0
CATGACGGAGGTTGTGAGGCGC 0
GCGCCTCACAACCTCCGTCATG 0
  80800 A
  69258 C
  69625 G
  80317 T
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE/w; time (zcat ../TP53_ANON_R1.fastq.gz | awk 'NR%4==2' | grep -E 'CACATGACGGAGGT|ACCTCCGTCATGTG|GGCATGAACCGGAGGCC|GGCCTCCGGTTCATGCC|ATGGCCATCTACAAG|CTTGTAGATGGCCAT' > hits1.txt); wc -l hits1.txt; zcat ../TP53_ANON_R1.fastq.gz | wc -l
```
output:
```
59 hits1.txt
24000000

[stderr]

real	0m15.150s
user	0m20.152s
sys	0m1.644s
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -30 hits1.txt
```
output:
```
TGGAATGAGGTAATGAGGATGGCCCTAATTCAATCGGACTGATGTCCCTATAAGAAGAGATTAGGATGAAGGTGTTCACAGAGGGTCAACCATGTGAGGACACAGGGAGAAGATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACA
GACTGATGTCCTTATAAGAAGAGATTAGGATGCAGGTGTGCACAGAGGGTCAACCATGTGAGGACACAGGGATAAGATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACACCGTTTCCCAGGATCCCCGTGGCAGACTGATTGCAT
CTCTTCATCCTGGAAGTGATCAAATGCAATCAGTCTGCCACGGGGATCCTGGGAAACGGTGTCACCTCAGGCTTTTCCTTGACTTGTAGATGGCCATCTTCTCCCTGTGTCCTCACAAGATTGACCCTTTGTGCACTCCTACATCCTAAT
TGCACAGAGGGTCAACCATGTGAGGACACAGGGAGAAAATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACACCGTTTCCCAGGATCCCCGTGGCAGACAGATTGCATTTGATCACTTCCAGGATGAAGAGGGTAGCAAGATCTTC
GTCAACGATGTGAGGACACAGGGAGAAGATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACACCGTTTCCCAGGATCCCCGTGGCAGACTGATTGCATTTGATCACTCCCAGGATGAAGAGGGTAGCAAGATGTTCTCCCTGGAAG
GTGCCTCTTCCAGGGAGAACATCTTGCTACCCTCTTCATCCTGGAAGTGATCATATGCAATCAGTCTGCCACGGGGATCCTGGGAAACGGTGTCACCTAAGGCTTTTCCTTGGCTTGTAGATGGCCATCTTCTCCCTGTGTCCTCACATG
ACACAGGGAGAAGATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACACCGTTTCCCAGGATCCCCGTGGCAGACTGATTGCATTTGATCACTTCCAGGATGAAGAGGGTAGCAAGATGTTCTCCCTGGAAGAGGCACTTACTCTGA
GATGGCCATCTACAAGCCAAGGAAAAGCCTGAGGTGACACCGTTTCCCAGGATCCCCGTGGCAGACTGATTGCATTTGATCACTTCCAGGATGAAGAGGGTAGCAAGATGTTCTCCCTGGAAGAGGCACTTACTCTGAATATGGGCTTAT
GAACCCAACCACCACCCACACCAGAGGGAATGGGTATTCTTCAGTTCCCTCAAGGAAACACCAGGGATTGTGTCTTCATTTGCCCCTTGCCACCTCCGTCATGTGCTACTCGCCCCACACTCTCCCGTCCCCTCCACTTCTGGGTATCCT
GACTGGTGTCCTTATAGGAAGAGGATATTAGGGTACAGACACACAAGGAAGGAAAATGATGTGAAGATGAAGAAAGAAGATGGCCATCTACAAGCCACGAAGAGAGGCCCCAGGCGAAACCAACCCTGCCGATACCTTGAA
... [3029 more chars in r6.json]
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE/w; head -200000 s.txt | cut -c20-50 | sort | uniq -c | sort -k1nr | head -15; head -200000 s.txt | sort | uniq -d | wc -l
```
output:
```
8 TCCCAAAGTGCTGGGATTACAGGCGTGAGCC
      7 ATTCTCCTGCCTCAGCCTCCTGAGTAGCTGG
      6 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
      6 TCTCCTGCCTCAGCCTCCCGAGTAGCTGGGA
      6 TGGCTCACGCCTGTAATCCCAGCACTTTGGG
      5 CTCACACCTGTAATCCCAGCACTTTGGGAGG
      5 CTCACGCCTGTAATCCCAGCACTTTGGGAGG
      5 GCCTCCCAAAGTGCTGGGATTACAGGTGTGA
      5 GCGGTGGCTCACGCCTGTAATCCCAGCACTT
      5 GCTCAGGGATAACGCTGGGAGGAACTCAGGC
      5 GGGTTCACGCCATTCTCCTGCCTCAGCCTCC
      5 TGAAACCCCGTCTCTACTAAAAATACAAAAA
      4 ATATATATATATATATATATATATATATATA
      4 CCAACATGGTGAAACCCCATCTCTACTAAAA
      4 CCTCAGCCTCCCAAAGTGCTGGGATTACAGG
7
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_000017.11&seq_start=7661779&seq_stop=7687538&rettype=fasta" > tp53_g.fa; head -2 tp53_g.fa; grep -v '>' tp53_g.fa | tr -d '\n' | wc -c; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NM_000546.6&rettype=fasta" > nm.fa; head -1 nm.fa; which bwa minimap2 samtools python3
```
output:
```
>NC_000017.11:7661779-7687538 Homo sapiens chromosome 17, GRCh38.p14 Primary Assembly
GAGACAGAGTCTCACTCTGTTGCACAGGCTGGAGTGCAGTGGCACAATCTCTGCTCACTGCAACCTCCTC
25760
>NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA
/usr/local/bio/bin/bwa
/usr/local/bio/bin/minimap2
/usr/local/bio/bin/samtools
/usr/local/bio/bin/python3
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE/w; time (minimap2 -t 8 -ax sr tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 -q 20 - | samtools sort -o tp53.bam - && samtools index tp53.bam); samtools view -c tp53.bam; samtools depth -a tp53.bam | awk '{s+=$3; if($3>0)c++} END{print s/NR, c, NR}'
```
output:
```
117589
506.487 25760 25760

[stderr]

real	0m25.409s
user	2m25.661s
sys	0m3.620s
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools depth -a tp53.bam | awk '{b=int($2/1000); s[b]+=$3; n[b]++} END{for(i=0;i<26;i++) printf "%d:%d ", i, s[i]/n[i]; print ""}'; samtools view tp53.bam | awk '{for(i=12;i<=NF;i++) if($i~/^NM:i:/){split($i,a,":"); print a[3]}}' | sort -n | uniq -c | head -12
```
output:
```
0:42 1:602 2:775 3:1874 4:305 5:30 6:23 7:18 8:288 9:374 10:1328 11:258 12:256 13:26 14:20 15:55 16:396 17:1022 18:122 19:2501 20:1280 21:1254 22:58 23:90 24:22 25:18 
   5405 0
   5572 1
   5532 2
   5408 3
   5293 4
   5379 5
   5549 6
   6198 7
   6935 8
   7532 9
   8137 10
   8092 11
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools faidx tp53_g.fa; samtools view -h tp53.bam | awk 'BEGIN{OFS="\t"} /^@/{print;next} {for(i=12;i<=NF;i++) if($i~/^NM:i:/){split($i,a,":"); if(a[3]<=6) print}}' | samtools view -b -o f.bam - ; samtools index f.bam; samtools depth -a -r "NC_000017.11:7661779-7687538:14216-14494" f.bam | awk '{s+=$3}END{print s/NR}'; which bcftools; bcftools mpileup -f tp53_g.fa -a AD,DP -d 10000 f.bam 2>/dev/null | bcftools call -mv 2>/dev/null | grep -v '^##' | cut -f2,4,5,6,10 | head -60
```
output:
```
20.1505
/usr/local/bio/bin/bcftools
POS	REF	ALT	QUAL	f.bam
1089	T	A	16.0148	0/1:49,0,95:40:24,12
1568	T	C	23.0157	0/1:56,0,106:52:33,18
1616	G	C	18.8618	0/1:52,0,104:29:20,9
2044	C	T	72.4009	0/1:105,0,96:68:31,35
2236	C	T	30.9548	0/1:64,0,115:45:29,15
2353	G	A	76.8686	0/1:110,0,60:72:24,48
2565	T	A	9.2907	0/1:42,0,114:35:24,11
2715	T	A	60.0609	0/1:93,0,47:20:7,13
2913	T	C	47.4033	0/1:80,0,96:30:15,15
2914	C	T	61.3663	0/1:94,0,74:29:13,16
2922	T	C	6.27296	0/1:38,0,79:19:11,6
3028	T	A	80.9196	1/1:108,16,0:17:2,15
3064	T	A	47.3879	0/1:80,0,66:20:9,10
3144	A	T	119.415	1/1:149,51,0:17:0,17
3580	C	G	6.42448	0/1:38,0,84:22:12,9
3766	T	C	29.4046	0/1:62,0,98:42:22,20
3772	A	G	42.3715	0/1:75,0,93:41:19,22
3840	T	C	8.18856	0/1:41,0,105:49:35,14
3937	T	C	3.31447	0/1:34,0,108:45:32,13
3945	A	G	3.03012	0/1:33,0,111:42:27,15
4016	A	C	53.3706	0/1:86,0,74:21:9,12
5160	C	G	52.8385	0/1:86,0,23:16:5,11
5225	G	T	4.75412	0/1:36,0,83:14:9,5
6375	G	T	96.1209	1/1:123,26,0:15:1,14
8342	G	C	8.88131	0/1:41,0,95:30:16,11
8621	G	GT	132.815	0/1:166,0,49:27:13,14
8887	C	T	119.415	1/1:149,57,0:19:0,19
9746	T	TA	103.354	0/1:136,0,46:32:22,10
10404	A	G	5.84632	0/1:38,0,109:39:26,11
11759	G	A	116.415	1/1:146,48,0:16:0,16
12155	C	T	35.3738	0/1:68,0,69:19:10,9
12607	A	G	20.4425	0/1:53,0,89:52:26,25
14328	G	C	111.415	1/1:141,48,0:16:0,16
14602	A	T	132.42	1/1:162,63,0:22:0,21
15759	G	T	88.415	1/1:118,36,0:12:0,12
15789	A	C	21.3638	0/1:54,0,72:16:9,7
15973	C	T	57.3515	0/1:90,0,73:23:10,13
16893	T	C	37.3806	0/1:70,0,
... [835 more chars in r11.json]
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE/w; minimap2 -cx splice --cs tp53_g.fa nm.fa 2>/dev/null | cut -f1-12,13- | head; grep -v '>' nm.fa | tr -d '\n' | python3 -c "
import sys;s=sys.stdin.read();i=s.find('ATGGAGGAGCCGCAGTCAGATCC');print('cds start',i)"
```
output:
```
NM_000546.6	2512	0	2512	-	NC_000017.11:7661779-7687538	25760	6642	25712	2512	2512	60	NM:i:0	ms:i:2512	AS:i:2183	nn:i:0	ts:A:+	tp:A:P	cm:i:789	s1:i:2396	s2:i:43	de:f:0	rl:i:0	cg:Z:1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M	cs:Z::1270~ct918ac:107~ct2819ac:74~ct92ac:137~ct343ac:110~ct568ac:113~ct81ac:184~ct757ac:279~ct109ac:22~ct117ac:102~ct10754ac:114
cds start 142
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cat > map.py <<'EOF'
import re
cg="1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M"
tlen=2512; cds0=142  # 0-based mRNA index of ATG
g=6642; t=tlen  # walking genomic left->right, transcript index decreasing (minus strand)
m={}
for n,op in re.findall(r'(\d+)([MN])',cg):
    n=int(n)
    if op=='M':
        for k in range(n):
            t-=1; m[g+1]=t  # 1-based genomic offset -> 0-based mRNA idx
            g+=1
    else: g+=n
import pickle; pickle.dump(m,open('map.pkl','wb'))
c={v-cds0+1:k for k,v in m.items() if 0<=v-cds0<1182}
print(min(c.values()),max(c.values()))
open('cds.bed','w').write(''.join(f"NC_000017.11:7661779-7687538\t{k-1}\t{k}\n" for k in sorted(c.values())))
EOF
python3 map.py; samtools mpileup -f tp53_g.fa -l cds.bed -Q 0 -d 100000 f.bam 2>/dev/null | python3 -c "
import sys,re,pickle
m=pickle.load(open('map.pkl','rb'))
for l in sys.stdin:
    f=l.split('\t'); pos=int(f[1]); b=f[4]
    b2=re.sub(r'\^.','',b).replace('\$','')
    ind=re.findall(r'[+-]\d+[ACGTNacgtn]+',b2)
    b3=re.sub(r'[+-](\d+)', lambda x:'', b2)
    alts={x:b3.upper().count(x) for x in 'ACGT'}
    dp=int(f[3]); cpos=m[pos]-142+1
    tot=sum(alts.values())
    if tot>=2 or len(ind)>=2: print(pos,f[2],dp,'cds',cpos,'codon',(cpos-1)//3+1,alts,ind[:6])
"
```
output:
```
7831 14816
8833 G 19 cds 1098 codon 366 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
8843 C 23 cds 1088 codon 363 {'A': 0, 'C': 0, 'G': 1, 'T': 1} []
8887 C 19 cds 1044 codon 348 {'A': 0, 'C': 0, 'G': 0, 'T': 19} []
8888 A 19 cds 1043 codon 348 {'A': 0, 'C': 2, 'G': 0, 'T': 0} []
8891 G 18 cds 1040 codon 347 {'A': 0, 'C': 1, 'G': 0, 'T': 1} []
11759 G 16 cds 991 codon 331 {'A': 16, 'C': 0, 'G': 0, 'T': 0} []
11933 G 17 cds 909 codon 303 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
11935 T 16 cds 907 codon 303 {'A': 0, 'C': 1, 'G': 1, 'T': 0} []
11951 G 16 cds 891 codon 297 {'A': 0, 'C': 1, 'G': 0, 'T': 1} []
11954 G 16 cds 888 codon 296 {'A': 0, 'C': 1, 'G': 0, 'T': 1} []
11970 T 18 cds 872 codon 291 {'A': 0, 'C': 0, 'G': 2, 'T': 0} []
11979 T 20 cds 863 codon 288 {'A': 1, 'C': 0, 'G': 2, 'T': 0} []
11992 T 21 cds 850 codon 284 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
12027 A 22 cds 815 codon 272 {'A': 0, 'C': 1, 'G': 1, 'T': 0} []
12053 A 22 cds 789 codon 263 {'A': 0, 'C': 0, 'G': 2, 'T': 0} []
12403 C 16 cds 782 codon 261 {'A': 0, 'C': 0, 'G': 0, 'T': 2} []
12418 G 14 cds 767 codon 256 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
12420 G 14 cds 765 codon 255 {'A': 0, 'C': 2, 'G': 0, 'T': 0} []
12423 G 13 cds 762 codon 254 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
12438 C 13 cds 747 codon 249 {'A': 0, 'C': 0, 'G': 0, 'T': 2} []
12446 T 15 cds 739 codon 247 {'A': 1, 'C': 0, 'G': 1, 'T': 0} []
12455 C 15 cds 730 codon 244 {'A': 2, 'C': 0, 'G': 0, 'T': 0} []
12486 G 19 cds 699 codon 233 {'A': 1, 'C': 0, 'G': 0, 'T'
... [2198 more chars in r13.json]
```
### r14 (ok=True)
```
cd $SHELDON_WORKSPACE/w; grep -v '>' nm.fa | tr -d '\n' | python3 -c "
import sys;s=sys.stdin.read()[142:142+1182]
from itertools import product
cod={a+b+c:aa for (a,b,c),aa in zip(product('TCAG',repeat=3),'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG')}
for c,p,alt in [(1044,1044,'A'),(991,991,'T'),(263,263,'G')]:
  k=(c-1)//3; w=s[3*k:3*k+3]; i=(c-1)%3; m=w[:i]+alt+w[i+1:]
  print(c,k+1,w,cod[w],'->',m,cod[m])
"
```
output:
```
1044 348 TTG L -> TTA L
991 331 CAG Q -> TAG *
263 88 GCC A -> GGC G
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools mpileup -f tp53_g.fa -l cds.bed -Q 0 -d 100000 tp53.bam 2>/dev/null | awk '{n=gsub(/[+-][0-9]+/,"&",$5); if(n>=2) print $2,$4,n}' | head; samtools view f.bam "NC_000017.11:7661779-7687538:11700-11800" | awk '$6~/S/' | wc -l; samtools mpileup -f tp53_g.fa -r "NC_000017.11:7661779-7687538:11759-11759" -Q 0 tp53.bam 2>/dev/null | cut -f2-5
```
output:
```
0
11759	G	16	a$AAAAaAaAAaaaAaA
```
### r16 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; echo $SHELDON_WORKSPACE; ls -la $SHELDON_WORKSPACE; pwd; ls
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
15
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy
total 0
drwxr-xr-x  6 root root 192 Nov  2 01:28 .
drwx------  3 root root  60 Nov  2 01:31 ..
drwxr-xr-x  3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz
drwxr-xr-x 14 root root 448 Nov  2 01:30 w
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy
TP53_ANON_R1.fastq.gz
TP53_ANON_R2.fastq.gz
w
```
### r17 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls | head -50; ls | wc -l; echo $SHELDON_WORKSPACE; ls -la $SHELDON_WORKSPACE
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
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy
total 0
drwxr-xr-x  6 root root 192 Nov  2 01:28 .
drwx------  3 root root  60 Nov  2 01:31 ..
drwxr-xr-x  3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz
drwxr-xr-x 14 root root 448 Nov  2 01:30 w
```
### r18 (ok=True)
```
echo $SHELDON_WORKSPACE; ls -la $SHELDON_WORKSPACE; ls $SHELDON_RETRIEVALS | head -50; ls $SHELDON_RETRIEVALS | wc -l
```
output:
```
/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy
total 0
drwxr-xr-x  6 root root 192 Nov  2 01:28 .
drwx------  3 root root  60 Nov  2 01:31 ..
drwxr-xr-x  3 root root  96 Nov  2 01:27 .home
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz
lrwxr-xr-x  1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz
drwxr-xr-x 14 root root 448 Nov  2 01:30 w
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
17
```
### r19 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{1..15}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(json.dumps(d)[:1500])"; done; ls -la $SHELDON_WORKSPACE/w
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; zcat TP53_ANON_R1.fastq.gz | head -8; zcat TP53_ANON_R1.fastq.gz | head -400000 | awk 'NR%4==2{print length($0)}' | sort | uniq -c | sort -k1nr | head -3"}, "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz\n@read_1\nACGTCATAGCGCATCAGAATCACTTGAAGGACTGGTTAAAACAGATTGCAGCGGTTAGGCACTGACGAAGACTTGGTCTGTTTCATAGACTTGGTCTGTTTCATACTGAGATGGTCAGTTTCAAGCCAGTCCTATGATGCTGTGTGATAT\n+\n4/22532242221262431222231014142/2/1311/1133422242135/2462/0424271032226321212322012123322/0320/2424435322.23122245203221134422152612132238321235246212\n@read_2\nCTTATATAACACAGCATCATAGGACTGGCTTGAAACTGACCATCTCAGGATGAAACAGACCAAGTCTATGAAACAGACCAAGTCTTGGTCAGTGCCTAACAGCTGCAATCTGTTTTAACCAGTCCTTCAAGTGATTCTGATGCTCTCTGA\n+\n232222014244252212322730123322513212243351212224/2432/*1213203124-26226222022222553323242462432222/2242182202116222/4./330132204642443522222/221221732\n 100000 150\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrieval
... [17403 more chars in r19.json]
```
### r20 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do echo "== $f"; python3 -c "import json;d=json.load(open('$f'));print(json.dumps(d)[:1500])"; done; ls -la $SHELDON_WORKSPACE/w
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; zcat TP53_ANON_R1.fastq.gz | head -8; zcat TP53_ANON_R1.fastq.gz | head -400000 | awk 'NR%4==2{print length($0)}' | sort | uniq -c | sort -k1nr | head -3"}, "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz\n@read_1\nACGTCATAGCGCATCAGAATCACTTGAAGGACTGGTTAAAACAGATTGCAGCGGTTAGGCACTGACGAAGACTTGGTCTGTTTCATAGACTTGGTCTGTTTCATACTGAGATGGTCAGTTTCAAGCCAGTCCTATGATGCTGTGTGATAT\n+\n4/22532242221262431222231014142/2/1311/1133422242135/2462/0424271032226321212322012123322/0320/2424435322.23122245203221134422152612132238321235246212\n@read_2\nCTTATATAACACAGCATCATAGGACTGGCTTGAAACTGACCATCTCAGGATGAAACAGACCAAGTCTATGAAACAGACCAAGTCTTGGTCAGTGCCTAACAGCTGCAATCTGTTTTAACCAGTCCTTCAAGTGATTCTGATGCTCTCTGA\n+\n232222014244252212322730123322513212243351212224/2432/*1213203124-26226222022222553323242462432222/2242182202116222/4./330132204642443522222/221221732\n 100000 150\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrieval
... [22474 more chars in r20.json]
```
### r21 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{1..17}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(json.dumps(d)[:1500])"; done
```
output:
```
== r1.json
{"id": "r1", "tool": "run_shell", "arguments": {"command": "cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head; zcat TP53_ANON_R1.fastq.gz | head -8; zcat TP53_ANON_R1.fastq.gz | head -400000 | awk 'NR%4==2{print length($0)}' | sort | uniq -c | sort -k1nr | head -3"}, "summary": "total 0\ndrwxr-xr-x 5 root root 160 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R1.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R1.fastq.gz\nlrwxr-xr-x 1 root root  83 Nov  2 01:27 TP53_ANON_R2.fastq.gz -> /work/sheldon/data/biomysterybench/problems/recn4p43tkgazjeqy/TP53_ANON_R2.fastq.gz\n@read_1\nACGTCATAGCGCATCAGAATCACTTGAAGGACTGGTTAAAACAGATTGCAGCGGTTAGGCACTGACGAAGACTTGGTCTGTTTCATAGACTTGGTCTGTTTCATACTGAGATGGTCAGTTTCAAGCCAGTCCTATGATGCTGTGTGATAT\n+\n4/22532242221262431222231014142/2/1311/1133422242135/2462/0424271032226321212322012123322/0320/2424435322.23122245203221134422152612132238321235246212\n@read_2\nCTTATATAACACAGCATCATAGGACTGGCTTGAAACTGACCATCTCAGGATGAAACAGACCAAGTCTATGAAACAGACCAAGTCTTGGTCAGTGCCTAACAGCTGCAATCTGTTTTAACCAGTCCTTCAAGTGATTCTGATGCTCTCTGA\n+\n232222014244252212322730123322513212243351212224/2432/*1213203124-26226222022222553323242462432222/2242182202116222/4./330132204642443522222/221221732\n 100000 150\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrieval
... [19009 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{8..15}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][:1500]);print('--');print(d['summary'][:2500])"; done; ls -la $SHELDON_WORKSPACE/w
```
output:
```
== r8.json
cd $SHELDON_WORKSPACE/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_000017.11&seq_start=7661779&seq_stop=7687538&rettype=fasta" > tp53_g.fa; head -2 tp53_g.fa; grep -v '>' tp53_g.fa | tr -d '\n' | wc -c; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NM_000546.6&rettype=fasta" > nm.fa; head -1 nm.fa; which bwa minimap2 samtools python3
--
>NC_000017.11:7661779-7687538 Homo sapiens chromosome 17, GRCh38.p14 Primary Assembly
GAGACAGAGTCTCACTCTGTTGCACAGGCTGGAGTGCAGTGGCACAATCTCTGCTCACTGCAACCTCCTC
25760
>NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA
/usr/local/bio/bin/bwa
/usr/local/bio/bin/minimap2
/usr/local/bio/bin/samtools
/usr/local/bio/bin/python3
== r9.json
cd $SHELDON_WORKSPACE/w; time (minimap2 -t 8 -ax sr tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 -q 20 - | samtools sort -o tp53.bam - && samtools index tp53.bam); samtools view -c tp53.bam; samtools depth -a tp53.bam | awk '{s+=$3; if($3>0)c++} END{print s/NR, c, NR}'
--
117589
506.487 25760 25760

[stderr]

real	0m25.409s
user	2m25.661s
sys	0m3.620s
== r10.json
cd $SHELDON_WORKSPACE/w; samtools depth -a tp53.bam | awk '{b=int($2/1000); s[b]+=$3; n[b]++} END{for(i=0;i<26;i++) printf "%d:%d ", i, s[i]/n[i]; print ""}'; samtools view tp53.bam | awk '{for(i=12;i<=NF;i++) if($i~/^NM:i:/){split($i,a,":"); print a[3]}}' | sort -n | uniq -c | head -12
--
0:42 1
... [9364 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r8 r9 r10 r11 r12 r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:1500]);print('---');print(d['summary'][:2500])"; done; ls -la $SHELDON_WORKSPACE/w
```
output:
```
== r8
cd $SHELDON_WORKSPACE/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_000017.11&seq_start=7661779&seq_stop=7687538&rettype=fasta" > tp53_g.fa; head -2 tp53_g.fa; grep -v '>' tp53_g.fa | tr -d '\n' | wc -c; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NM_000546.6&rettype=fasta" > nm.fa; head -1 nm.fa; which bwa minimap2 samtools python3
---
>NC_000017.11:7661779-7687538 Homo sapiens chromosome 17, GRCh38.p14 Primary Assembly
GAGACAGAGTCTCACTCTGTTGCACAGGCTGGAGTGCAGTGGCACAATCTCTGCTCACTGCAACCTCCTC
25760
>NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA
/usr/local/bio/bin/bwa
/usr/local/bio/bin/minimap2
/usr/local/bio/bin/samtools
/usr/local/bio/bin/python3
== r9
cd $SHELDON_WORKSPACE/w; time (minimap2 -t 8 -ax sr tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 -q 20 - | samtools sort -o tp53.bam - && samtools index tp53.bam); samtools view -c tp53.bam; samtools depth -a tp53.bam | awk '{s+=$3; if($3>0)c++} END{print s/NR, c, NR}'
---
117589
506.487 25760 25760

[stderr]

real	0m25.409s
user	2m25.661s
sys	0m3.620s
== r10
cd $SHELDON_WORKSPACE/w; samtools depth -a tp53.bam | awk '{b=int($2/1000); s[b]+=$3; n[b]++} END{for(i=0;i<26;i++) printf "%d:%d ", i, s[i]/n[i]; print ""}'; samtools view tp53.bam | awk '{for(i=12;i<=NF;i++) if($i~/^NM:i:/){split($i,a,":"); print a[3]}}' | sort -n | uniq -c | head -12
---
0:42 1:602 2:775 3
... [10282 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{8..17}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][:800]);print('---');print(d['summary'][:2500])"; done; ls $SHELDON_WORKSPACE/w
```
output:
```
== r8.json
cd $SHELDON_WORKSPACE/w; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_000017.11&seq_start=7661779&seq_stop=7687538&rettype=fasta" > tp53_g.fa; head -2 tp53_g.fa; grep -v '>' tp53_g.fa | tr -d '\n' | wc -c; curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NM_000546.6&rettype=fasta" > nm.fa; head -1 nm.fa; which bwa minimap2 samtools python3
---
>NC_000017.11:7661779-7687538 Homo sapiens chromosome 17, GRCh38.p14 Primary Assembly
GAGACAGAGTCTCACTCTGTTGCACAGGCTGGAGTGCAGTGGCACAATCTCTGCTCACTGCAACCTCCTC
25760
>NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA
/usr/local/bio/bin/bwa
/usr/local/bio/bin/minimap2
/usr/local/bio/bin/samtools
/usr/local/bio/bin/python3
== r9.json
cd $SHELDON_WORKSPACE/w; time (minimap2 -t 8 -ax sr tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 -q 20 - | samtools sort -o tp53.bam - && samtools index tp53.bam); samtools view -c tp53.bam; samtools depth -a tp53.bam | awk '{s+=$3; if($3>0)c++} END{print s/NR, c, NR}'
---
117589
506.487 25760 25760

[stderr]

real	0m25.409s
user	2m25.661s
sys	0m3.620s
== r10.json
cd $SHELDON_WORKSPACE/w; samtools depth -a tp53.bam | awk '{b=int($2/1000); s[b]+=$3; n[b]++} END{for(i=0;i<26;i++) printf "%d:%d ", i, s[i]/n[i]; print ""}'; samtools view tp53.bam | awk '{for(i=12;i<=NF;i++) if($i~/^NM:i:/){split($i,a,":"); print a[3]}}' | sort -n | uniq -c | head -12
---
0:4
... [9969 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r13 r14 r15 r16; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][-1500:]);print('---');print(d['summary'][-3000:])"; done
```
output:
```
== r13
cd $SHELDON_WORKSPACE/w; cat > map.py <<'EOF'
import re
cg="1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M"
tlen=2512; cds0=142  # 0-based mRNA index of ATG
g=6642; t=tlen  # walking genomic left->right, transcript index decreasing (minus strand)
m={}
for n,op in re.findall(r'(\d+)([MN])',cg):
    n=int(n)
    if op=='M':
        for k in range(n):
            t-=1; m[g+1]=t  # 1-based genomic offset -> 0-based mRNA idx
            g+=1
    else: g+=n
import pickle; pickle.dump(m,open('map.pkl','wb'))
c={v-cds0+1:k for k,v in m.items() if 0<=v-cds0<1182}
print(min(c.values()),max(c.values()))
open('cds.bed','w').write(''.join(f"NC_000017.11:7661779-7687538\t{k-1}\t{k}\n" for k in sorted(c.values())))
EOF
python3 map.py; samtools mpileup -f tp53_g.fa -l cds.bed -Q 0 -d 100000 f.bam 2>/dev/null | python3 -c "
import sys,re,pickle
m=pickle.load(open('map.pkl','rb'))
for l in sys.stdin:
    f=l.split('\t'); pos=int(f[1]); b=f[4]
    b2=re.sub(r'\^.','',b).replace('\$','')
    ind=re.findall(r'[+-]\d+[ACGTNacgtn]+',b2)
    b3=re.sub(r'[+-](\d+)', lambda x:'', b2)
    alts={x:b3.upper().count(x) for x in 'ACGT'}
    dp=int(f[3]); cpos=m[pos]-142+1
    tot=sum(alts.values())
    if tot>=2 or len(ind)>=2: print(pos,f[2],dp,'cds',cpos,'codon',(cpos-1)//3+1,alts,ind[:6])
"
---
0, 'C': 0, 'G': 2, 'T': 0} []
11979 T 20 cds 863 codon 288 {'A': 1, 'C': 0, 'G': 2, 'T': 0} []
11992 T 21 cds 850 codon 284 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
12027 A
... [4716 more chars in r25.json]
```
### r26 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r13 r14 r15; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f.json'));print(d['arguments']['command'][-1500:]);print('--');print(d['summary'][-3000:])"; done
```
output:
```
== r13
cd $SHELDON_WORKSPACE/w; cat > map.py <<'EOF'
import re
cg="1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M"
tlen=2512; cds0=142  # 0-based mRNA index of ATG
g=6642; t=tlen  # walking genomic left->right, transcript index decreasing (minus strand)
m={}
for n,op in re.findall(r'(\d+)([MN])',cg):
    n=int(n)
    if op=='M':
        for k in range(n):
            t-=1; m[g+1]=t  # 1-based genomic offset -> 0-based mRNA idx
            g+=1
    else: g+=n
import pickle; pickle.dump(m,open('map.pkl','wb'))
c={v-cds0+1:k for k,v in m.items() if 0<=v-cds0<1182}
print(min(c.values()),max(c.values()))
open('cds.bed','w').write(''.join(f"NC_000017.11:7661779-7687538\t{k-1}\t{k}\n" for k in sorted(c.values())))
EOF
python3 map.py; samtools mpileup -f tp53_g.fa -l cds.bed -Q 0 -d 100000 f.bam 2>/dev/null | python3 -c "
import sys,re,pickle
m=pickle.load(open('map.pkl','rb'))
for l in sys.stdin:
    f=l.split('\t'); pos=int(f[1]); b=f[4]
    b2=re.sub(r'\^.','',b).replace('\$','')
    ind=re.findall(r'[+-]\d+[ACGTNacgtn]+',b2)
    b3=re.sub(r'[+-](\d+)', lambda x:'', b2)
    alts={x:b3.upper().count(x) for x in 'ACGT'}
    dp=int(f[3]); cpos=m[pos]-142+1
    tot=sum(alts.values())
    if tot>=2 or len(ind)>=2: print(pos,f[2],dp,'cds',cpos,'codon',(cpos-1)//3+1,alts,ind[:6])
"
--
0, 'C': 0, 'G': 2, 'T': 0} []
11979 T 20 cds 863 codon 288 {'A': 1, 'C': 0, 'G': 2, 'T': 0} []
11992 T 21 cds 850 codon 284 {'A': 1, 'C': 1, 'G': 0, 'T': 0} []
12027 A 
... [3763 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r{13..17}.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(d['arguments']['command'][-1500:]);print('---');print(d['summary'][-3500:])"; done
```
output:
```
== r13.json
cd $SHELDON_WORKSPACE/w; cat > map.py <<'EOF'
import re
cg="1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M"
tlen=2512; cds0=142  # 0-based mRNA index of ATG
g=6642; t=tlen  # walking genomic left->right, transcript index decreasing (minus strand)
m={}
for n,op in re.findall(r'(\d+)([MN])',cg):
    n=int(n)
    if op=='M':
        for k in range(n):
            t-=1; m[g+1]=t  # 1-based genomic offset -> 0-based mRNA idx
            g+=1
    else: g+=n
import pickle; pickle.dump(m,open('map.pkl','wb'))
c={v-cds0+1:k for k,v in m.items() if 0<=v-cds0<1182}
print(min(c.values()),max(c.values()))
open('cds.bed','w').write(''.join(f"NC_000017.11:7661779-7687538\t{k-1}\t{k}\n" for k in sorted(c.values())))
EOF
python3 map.py; samtools mpileup -f tp53_g.fa -l cds.bed -Q 0 -d 100000 f.bam 2>/dev/null | python3 -c "
import sys,re,pickle
m=pickle.load(open('map.pkl','rb'))
for l in sys.stdin:
    f=l.split('\t'); pos=int(f[1]); b=f[4]
    b2=re.sub(r'\^.','',b).replace('\$','')
    ind=re.findall(r'[+-]\d+[ACGTNacgtn]+',b2)
    b3=re.sub(r'[+-](\d+)', lambda x:'', b2)
    alts={x:b3.upper().count(x) for x in 'ACGT'}
    dp=int(f[3]); cpos=m[pos]-142+1
    tot=sum(alts.values())
    if tot>=2 or len(ind)>=2: print(pos,f[2],dp,'cds',cpos,'codon',(cpos-1)//3+1,alts,ind[:6])
"
---
: 19} []
8888 A 19 cds 1043 codon 348 {'A': 0, 'C': 2, 'G': 0, 'T': 0} []
8891 G 18 cds 1040 codon 347 {'A': 0, 'C': 1, 'G': 0, 'T': 1} []
11759 G 16 cds 991 codo
... [6075 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE/w; ls; python3 - <<'EOF'
import pickle
m=pickle.load(open('map.pkl','rb'))
pos=sorted(k for k,v in m.items() if 0<=v-142<1182)
ex=[];s=pos[0];p=pos[0]
for x in pos[1:]:
    if x!=p+1: ex.append((s,p)); s=x
    p=x
ex.append((s,p))
for a,b in ex: print(a,b,'cds',m[b]-141,m[a]-141)
open('cdsex.bed','w').write(''.join(f"NC_000017.11:7661779-7687538\t{a-1}\t{b}\n" for a,b in ex))
EOF
```
output:
```
calls.vcf
cds.bed
exons.bed
f.bam
f.bam.bai
hits1.txt
map.pkl
map.py
nm.fa
s.txt
splice.bed
tp53.bam
tp53.bam.bai
tp53_g.fa
tp53_g.fa.fai
7831 7912 cds 1101 1182
8831 8937 cds 994 1100
11757 11830 cds 920 993
11923 12059 cds 783 919
12403 12512 cds 673 782
13081 13193 cds 560 672
13275 13458 cds 376 559
14216 14494 cds 97 375
14604 14625 cds 75 96
14743 14816 cds 1 74
```
### r29 (ok=True)
```
cd $SHELDON_WORKSPACE/w; ls; python3 - <<'EOF'
import re
cg="1270M918N107M2819N74M92N137M343N110M568N113M81N184M757N279M109N22M117N102M10754N114M"
g=6642; ex=[]
for n,op in re.findall(r'(\d+)([MN])',cg):
    n=int(n)
    if op=='M': ex.append((g+1,g+n)); g+=n
    else: g+=n
# minus strand: exon numbering from right
ex=ex[::-1]
with open('exons.bed','w') as f:
  for i,(a,b) in enumerate(ex,1):
    print('exon',i,a,b,b-a+1); f.write(f"NC_000017.11:7661779-7687538\t{a-1}\t{b}\texon{i}\n")
with open('splice.bed','w') as f:
  for i,(a,b) in enumerate(ex,1):
    for p in (a-2,a-1,b+1,b+2) :
      f.write(f"NC_000017.11:7661779-7687538\t{p-1}\t{p}\tex{i}\n")
EOF
bcftools mpileup -f tp53_g.fa -a AD,DP -d 10000 f.bam 2>/dev/null | bcftools call -mv 2>/dev/null | grep -v '^#' > calls.vcf; wc -l calls.vcf
```
output:
```
cds.bed
f.bam
f.bam.bai
hits1.txt
map.pkl
map.py
nm.fa
s.txt
tp53.bam
tp53.bam.bai
tp53_g.fa
tp53_g.fa.fai
exon 1 25599 25712 114
exon 2 14743 14844 102
exon 3 14604 14625 22
exon 4 14216 14494 279
exon 5 13275 13458 184
exon 6 13081 13193 113
exon 7 12403 12512 110
exon 8 11923 12059 137
exon 9 11757 11830 74
exon 10 8831 8937 107
exon 11 6643 7912 1270
70 calls.vcf
```
### r30 (ok=True)
```
nproc; free -g; df -h $SHELDON_WORKSPACE | tail -1; cd $SHELDON_WORKSPACE/w; ls -la; samtools faidx tp53_g.fa "NC_000017.11:7661779-7687538:11739-11779"
```
output:
```
10
               total        used        free      shared  buff/cache   available
Mem:              15           1          11           0           3          14
Swap:              0           0           0
virtiofs0       927G  431G  496G  47% /work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/recn4p43tkgazjeqy
total 168440
drwxr-xr-x 18 root root       576 Nov  2 01:31 .
drwxr-xr-x  6 root root       192 Nov  2 01:28 ..
-rw-r--r--  1 root root     15132 Nov  2 01:31 calls.vcf
-rw-r--r--  1 root root     48084 Nov  2 01:30 cds.bed
-rw-r--r--  1 root root       406 Nov  2 01:31 cdsex.bed
-rw-r--r--  1 root root       515 Nov  2 01:31 exons.bed
-rw-r--r--  1 root root   4916207 Nov  2 01:30 f.bam
-rw-r--r--  1 root root       168 Nov  2 01:30 f.bam.bai
-rw-r--r--  1 root root      8909 Nov  2 01:28 hits1.txt
-rw-r--r--  1 root root     14836 Nov  2 01:30 map.pkl
-rw-r--r--  1 root root       702 Nov  2 01:30 map.py
-rw-r--r--  1 root root      2628 Nov  2 01:29 nm.fa
-rw-r--r--  1 root root 151000000 Nov  2 01:28 s.txt
-rw-r--r--  1 root root      1972 Nov  2 01:31 splice.bed
-rw-r--r--  1 root root  15164631 Nov  2 01:29 tp53.bam
-rw-r--r--  1 root root       296 Nov  2 01:29 tp53.bam.bai
-rw-r--r--  1 root root     26215 Nov  2 01:29 tp53_g.fa
-rw-r--r--  1 root root        44 Nov  2 01:30 tp53_g.fa.fai
>NC_000017.11:7661779-7687538:11739-11779
GGTCCCAAGACTTAGTACCTGAAGGGTGAAATATTCTCCAT
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE/w; echo "--splice dinucleotide pileup (f.bam, NM<=6)"; samtools mpileup -f tp53_g.fa -l splice.bed -Q 0 -d 100000 f.bam 2>/dev/null | cut -f2-5 | paste - <(cut -f4 splice.bed); echo "--calls in/near exons (±10)"; awk 'NR==FNR{a[NR]=$2;b[NR]=$3;n[NR]=$4;N=NR;next}{for(i=1;i<=N;i++) if($2>=a[i]-9 && $2<=b[i]+10) print n[i],$2,$4,$5,$6,$10}' exons.bed calls.vcf; echo "--per-exon depth tp53.bam / f.bam"; while read c s e n; do d1=$(samtools depth -a -r "$c:$((s+1))-$e" tp53.bam | awk '{t+=$3}END{printf "%.1f",t/NR}'); d2=$(samtools depth -a -r "$c:$((s+1))-$e" f.bam | awk '{t+=$3;if($3<m||NR==1)m=$3}END{printf "%.1f min%d",t/NR,m}'); echo $n $d1 $d2; done < exons.bed
```
output:
```
--splice dinucleotide pileup (f.bam, NM<=6)
6641	G	22	,,a.,.,.,,,.,.,.,,.,..	ex1
6642	G	23	,,,.,.,.,,,.,.,.,,.,..^].	ex1
7913	C	13	.$.,.,.,,....,	ex1
7914	T	12	.,.,.,,....,	ex1
8829	A	19	,,,..C....,,..,..,,	ex2
8830	C	19	,a,.G.....,,..,..,,	ex2
8938	C	20	,..,,.,.,,,..,..,.,,	ex2
8939	T	21	,..,,.,.,,,..,..,.,,^].	ex2
11755	A	17	.,....,.,..,,,.,.	ex3
11756	C	17	.$,....,.,..,,,.,.	ex3
11831	C	11	,,.,G,.T.,,	ex3
11832	T	11	,,.,.,...,,	ex3
11921	A	15	..,,,.,,.,,.,,,	ex4
11922	C	16	.$.,,,.,,.,,.,,,^],	ex4
12060	C	22	.,,,,...,..,.......,,.	ex4
12061	T	22	.,,,,...,..,.......,,.	ex4
12401	A	16	,,.,,,,,,.,,.,,.	ex5
12402	C	16	,,.,,,,,,.,,.,,.	ex5
12513	C	21	.,,.,,..,......,.,,.,	ex5
12514	T	21	.,,.,,..,......,.,,.,	ex5
13079	A	26	,...,,..,,,...,.,,,,.,,.T.	ex6
13080	C	26	,..Gt,T.,,,...,.,,,,.,,...	ex6
13194	C	19	.....,,,...,,,,,...	ex6
13195	T	20	.....,,,...,,,,,...^],	ex6
13273	A	22	..t,,,c...,.....,,.,..	ex7
13274	C	23	..,,,,,...,.....,,.,..^],	ex7
13459	C	23	,,.,,,..,,,,....,,,..,^],	ex7
13460	T	23	a,.,,,..,,c,....,,,..,,	ex7
14214	A	30	g,..,.,..,,,.,,..,..,.,.......	ex8
14215	C	30	,,..,.,..,,,.,,..,..,.,.......	ex8
14495	C	28	,.,,.,.,,,,.,..,..,,.,,,,,,^],	ex8
14496	T	28	,.,,.,.,,,,.,..,..,,.,,,,,,,	ex8
14602	A	22	TgtTtttttttTtTTtTttTtT	ex9
14603	C	23	.,,.,,,,,,,.,..,.,,.g.^].	ex9
14626	C	17	,$,,,,.,..,.,,.,..	ex9
14627	T	16	,,,,.,..,.,,.,..	ex9
14741	A	16	...,,,..,,,.,...	ex10
14742	C	17	...,t,..,t,.a...^],	ex10
14845	C	12	,G..,...,,.,	ex10
14846	T	12	,...,...,,.,	ex10
25597	A	5	,
... [565 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'EOF'
import pickle
m=pickle.load(open('map.pkl','rb'))
s=''.join(l.strip() for l in open('tp53_g.fa') if not l.startswith('>'))
comp={'A':'T','C':'G','G':'C','T':'A'}
rc=lambda x:''.join(comp[c] for c in reversed(x))
for p in (14603,14602,14604,14625,11757,11759,11756,11755):
    print(p, s[p-1], 'mRNA idx', m.get(p), 'c.', (m[p]-142+1) if p in m else None)
# exon3 with flanks, transcript orientation
print('exon3+flanks (tx orient):', rc(s[14604-1-10:14625+10]).lower()[:10]+rc(s[14604-1:14625])+rc(s[14593:14603]).lower())
print('exon9 end+intron (tx orient):', rc(s[11757-1:11770]) , '| intron', rc(s[11746:11756]).lower())
EOF
samtools view f.bam NC_000017.11:7661779-7687538:14602-14602 | awk '{print $4,$6,$5}' | head -30
```
output:
```
14603 C mRNA idx None c. None
14602 A mRNA idx None c. None
14604 C mRNA idx 237 c. 96
14625 T mRNA idx 216 c. 75
11757 C mRNA idx 1134 c. 993
11759 G mRNA idx 1132 c. 991
11756 C mRNA idx None c. None
11755 A mRNA idx None c. None
exon3+flanks (tx orient): tgtctttcagACTTCCTGAAAACAACGTTCTGgtaaggacaa
exon9 end+intron (tx orient): ATTTCACCCTTCAG | intron gtactaagtc
14459 150M 60
14459 150M 60
14463 150M 60
14465 150M 60
14468 150M 60
14468 150M 60
14477 150M 60
14480 150M 60
14493 150M 60
14494 150M 60
14495 150M 60
14502 150M 60
14504 150M 60
14526 150M 60
14528 150M 60
14536 150M 60
14548 150M 60
14555 150M 60
14558 150M 60
14574 150M 60
14582 150M 60
14590 150M 60
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'EOF' > kmers.txt
def rc(s): return s[::-1].translate(str.maketrans('ACGT','TGCA'))
ref="ACTTAGTACCTGAAGGGTGAAAT"; alt="ACTTAGTACCTAAAGGGTGAAAT"
for n,k in [('ref',ref),('alt',alt)]:
    print(n,k); print(n+'_rc',rc(k))
EOF
cat kmers.txt; P=$(awk '{print $2}' kmers.txt | paste -sd'|'); time (zcat ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz | awk 'NR%4==2' | grep -oE "$P" | sort | uniq -c)
```
output:
```
ref ACTTAGTACCTGAAGGGTGAAAT
ref_rc ATTTCACCCTTCAGGTACTAAGT
alt ACTTAGTACCTAAAGGGTGAAAT
alt_rc ATTTCACCCTTTAGGTACTAAGT
      4 ACTTAGTACCTAAAGGGTGAAAT
      4 ATTTCACCCTTTAGGTACTAAGT

[stderr]

real	0m39.966s
user	0m34.718s
sys	0m7.731s
```
### r34 (ok=True)
```
cd $SHELDON_WORKSPACE/w; echo "--soft-clip breakpoint clusters (MAPQ>=20, clip>=20bp)"; samtools view -q 20 tp53.bam | awk '{c=$6; p=$4; if(match(c,/^[0-9]+S/)){n=substr(c,1,RLENGTH-1); if(n>=20) print "L",p} ; if(match(c,/[0-9]+S$/)){n=substr(c,RSTART,RLENGTH-1); split(c,a,/[MIDNS=X]/); # compute end
 e=p; s=c; while(match(s,/^[0-9]+[MIDNS]/)){l=substr(s,1,RLENGTH-1)+0; o=substr(s,RLENGTH,1); if(o=="M"||o=="D"||o=="N") e+=l; s=substr(s,RLENGTH+1)}; if(n>=20) print "R",e}}' | sort | uniq -c | sort -k1nr | head -15; echo "--SA tags"; samtools view tp53.bam | grep -c 'SA:Z'; echo "--discordant (not proper pair, both mapped)"; samtools view -f 1 -F 2 -F 12 -q 20 tp53.bam | wc -l; samtools view -f1 -F 14 -q 20 tp53.bam | awk '{print int($4/500)*500, ($9<0?-$9:$9)}' | awk '$2>1500 || $2==0' | sort | uniq -c | sort -k1nr | head; echo "--insert size proper"; samtools view -f 2 -q 20 tp53.bam | awk '$9>0{s+=$9;n++}END{print s/n}'
```
output:
```
--soft-clip breakpoint clusters (MAPQ>=20, clip>=20bp)
   2285 R 19847
   1463 R 2077
    986 R 19849
    913 L 1916
    822 L 19725
    731 R 21743
    722 L 17181
    679 R 2565
    622 L 10342
    615 R 19837
    605 R 21744
    576 L 19719
    570 R 19775
    555 R 10478
    541 L 19720
--SA tags
8645
--discordant (not proper pair, both mapped)
10302
      5 10000 8007
      4 17000 4226
      4 17000 4705
      4 19500 19001
      4 21500 2017
      4 21500 9131
      4 3500 15905
      4 3500 6467
      3 10000 11249
      3 10000 6089
--insert size proper
373.352
```
### r35 (ok=True)
```
cd $SHELDON_WORKSPACE/w; while read c s e n; do r="$c:$((s-50))-$((e+50))"; tot=$(samtools view -c -q 20 tp53.bam "$r"); sc=$(samtools view -q 20 tp53.bam "$r" | awk '$6~/[0-9][0-9]S/' | wc -l); sa=$(samtools view -q 20 tp53.bam "$r" | grep -c 'SA:Z'); dis=$(samtools view -q 20 -f1 -F 14 tp53.bam "$r" | wc -l); echo "$n reads=$tot clip>=10=$sc SA=$sa discordant=$dis"; done < exons.bed; echo "-- clips listing near exon3/exon9"; for r in 14550-14680 11700-11880; do samtools view -q 20 tp53.bam "NC_000017.11:7661779-7687538:$r" | awk '$6~/S/{print $4,$6}' | head; done
```
output:
```
exon1 reads=37 clip>=10=8 SA=0 discordant=0
exon2 reads=41 clip>=10=0 SA=0 discordant=0
exon3 reads=40 clip>=10=0 SA=0 discordant=0
exon4 reads=86 clip>=10=0 SA=0 discordant=0
exon5 reads=65 clip>=10=0 SA=0 discordant=0
exon6 reads=56 clip>=10=0 SA=0 discordant=0
exon7 reads=43 clip>=10=0 SA=0 discordant=0
exon8 reads=44 clip>=10=0 SA=0 discordant=0
exon9 reads=34 clip>=10=0 SA=0 discordant=0
exon10 reads=51 clip>=10=0 SA=0 discordant=0
exon11 reads=212 clip>=10=11 SA=0 discordant=1
-- clips listing near exon3/exon9
14603 146M4S
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE/w; for q in 'TP53[gene] AND "c.96+2T>A"' 'TP53[gene] AND "c.991C>T"' 'TP53[gene] AND "c.263C>G"'; do echo "== $q"; ids=$(curl -s -G "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi" --data-urlencode "db=clinvar" --data-urlencode "term=$q" --data-urlencode "retmode=json" | python3 -c "import sys,json;print(','.join(json.load(sys.stdin)['esearchresult']['idlist'][:5]))"); echo ids=$ids; [ -n "$ids" ] && curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=clinvar&id=$ids&retmode=json" | python3 -c "
import sys,json;d=json.load(sys.stdin)['result']
for u in d['uids']:
  r=d[u]; print(r.get('title'), '|', r.get('germline_classification',{}).get('description'), '|', [v.get('cdna_change') for v in r.get('variation_set',[])][:1])"; sleep 1; done
```
output:
```
== TP53[gene] AND "c.96+2T>A"
ids=948068
NM_000546.6(TP53):c.96+2T>A | Pathogenic | ['NM_000546.6(TP53):c.96+2T>A']
== TP53[gene] AND "c.991C>T"
ids=922893
NM_000546.6(TP53):c.991C>T (p.Gln331Ter) | Pathogenic | ['c.991C>T']
== TP53[gene] AND "c.263C>G"
ids=1343497,219532
NM_000546.6(TP53):c.263C>G (p.Ala88Gly) | Uncertain significance | ['c.263C>G']
NM_000546.6(TP53):c.380C>G (p.Ser127Cys) | Likely pathogenic | ['c.380C>G']
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE/w; cat cdsex.bed; minimap2 -t 10 -ax sr tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 - | samtools sort -o all.bam - && samtools index all.bam; samtools view -c all.bam; samtools view -c -q 1 all.bam
```
output:
```
NC_000017.11:7661779-7687538	7830	7912
NC_000017.11:7661779-7687538	8830	8937
NC_000017.11:7661779-7687538	11756	11830
NC_000017.11:7661779-7687538	11922	12059
NC_000017.11:7661779-7687538	12402	12512
NC_000017.11:7661779-7687538	13080	13193
NC_000017.11:7661779-7687538	13274	13458
NC_000017.11:7661779-7687538	14215	14494
NC_000017.11:7661779-7687538	14603	14625
NC_000017.11:7661779-7687538	14742	14816
866087
840005
```
### r38 (ok=True)
```
cd $SHELDON_WORKSPACE/w; awk '$10~/^1\/1/{print $2,$4,$5,$6}' calls.vcf; echo; awk '$10~/^1\/1/{print $2,$4,$5}' calls.vcf | head -3 | while read p r a; do g=$((7661779+p-1)); echo -n "$p g=$g $r>$a : "; curl -s -m 20 "https://api.ncbi.nlm.nih.gov/variation/v0/spdi/NC_000017.11:$((g-1)):$r:$a/rsids"; echo; done
```
output:
```
3028 T A 80.9196
3144 A T 119.415
6375 G T 96.1209
8887 C T 119.415
11759 G A 116.415
14328 G C 111.415
14602 A T 132.42
15759 G T 88.415
18239 A T 126.416
19775 G C 47.6805

3028 g=7664806 T>A : {"error":{"code":404,"message":"SPDI 'NC_000017.11:7664805:T:A' does not match any RSID"}}
3144 g=7664922 A>T : {"error":{"code":404,"message":"SPDI 'NC_000017.11:7664921:A:T' does not match any RSID"}}
6375 g=7668153 G>T : {"error":{"code":404,"message":"SPDI 'NC_000017.11:7668152:G:T' does not match any RSID"}}
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE/w; awk 'BEGIN{OFS="\t"}{print $1,$2-15,$3+15}' cdsex.bed > cdspad.bed; samtools mpileup -f tp53_g.fa -l cdspad.bed -Q 0 -q 0 -d 100000 all.bam 2>/dev/null | python3 -c "
import sys,re
for l in sys.stdin:
    f=l.split('\t'); b=re.sub(r'\^.','',f[4])
    ind=re.findall(r'[+-](\d+)',b)
    ins=re.findall(r'([+-])(\d+)([ACGTNacgtn]+)',b)
    cnt={}
    for s,n,seq in ins:
        k=s+seq[:int(n)].upper(); cnt[k]=cnt.get(k,0)+1
    if any(v>=2 for v in cnt.values()): print(f[1],f[2],f[3],cnt)
"; echo ---softclips; samtools view -q 1 all.bam | awk '{pos=$4; cig=$6; if(cig~/^[0-9]+S/){split(cig,a,"S"); if(a[1]>=10) print "L",pos} n=split(cig,c,/[MIDNS]/); # right clip
 if(cig~/[0-9]+S$/){ s=cig; gsub(/[0-9]+[MD]/,"&\n",s); } }' | sort | uniq -c | awk '$1>=3' | sort -k3n | awk 'NR<=200' > lclips.txt; while read c t p; do awk -v p=$p '$2-15<=p && p<=$3+15{print "'"$c $t"'",p}' cdsex.bed; done < lclips.txt
```
output:
```
---softclips
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools view all.bam "NC_000017.11:7661779-7687538:7800-14850" | python3 -c "
import sys,re,collections
ex=[tuple(map(int,l.split()[1:3])) for l in open('cdspad.bed')]
inx=lambda p: any(a<=p<=b for a,b in ex)
c=collections.Counter(); dep=collections.Counter()
for l in sys.stdin:
    f=l.split('\t'); pos=int(f[3]); cig=re.findall(r'(\d+)([MIDNSH])',f[5])
    ref=pos
    if cig and cig[0][1]=='S' and int(cig[0][0])>=8: c[('L',pos)]+=1
    for n,o in cig:
        if o in 'MDN': ref+=int(n)
    if cig and cig[-1][1]=='S' and int(cig[-1][0])>=8: c[('R',ref)]+=1
for (s,p),n in sorted(c.items(), key=lambda x:x[0][1]):
    if n>=2 and inx(p): print(s,p,n)
"; echo; samtools depth -a -b cdsex.bed all.bam | awk '{print $3}' | sort -n | awk '{a[NR]=$1}END{print "min",a[1],"median",a[int(NR/2)],"max",a[NR]}'
```
output:
```
min 11 median 21 max 31
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE/w; for v in "8887 C T" "11759 G A" "14328 G C" "14602 A T" "15759 G T" "18239 A T" "19775 G C"; do set -- $v; g=$((7661779+$1-1)); echo -n "$1 g=$g $2>$3 : "; curl -s -m 20 "https://api.ncbi.nlm.nih.gov/variation/v0/spdi/NC_000017.11:$((g-1)):$2:$3/rsids"; echo; sleep 0.4; done; echo -n "control rs1042522 7676154 G>C: "; for a in C G; do curl -s "https://api.ncbi.nlm.nih.gov/variation/v0/spdi/NC_000017.11:7676153:G:$a/rsids"; done; python3 -c "
s=''.join(l.strip() for l in open('tp53_g.fa') if not l.startswith('>'));p=7676154-7661779+1;print('ref at c.215 pos',p,s[p-2:p+1])"
```
output:
```
8887 g=7670665 C>T : {"data":{"rsids":[2150994656]}}
11759 g=7673537 G>A : {"data":{"rsids":[1597359130]}}
14328 g=7676106 G>C : {"data":{"rsids":[1555526631]}}
14602 g=7676380 A>T : {"data":{"rsids":[2073505429]}}
15759 g=7677537 G>T : {"error":{"code":404,"message":"SPDI 'NC_000017.11:7677536:G:T' does not match any RSID"}}
18239 g=7680017 A>T : {"error":{"code":404,"message":"SPDI 'NC_000017.11:7680016:A:T' does not match any RSID"}}
19775 g=7681553 G>C : {"data":{"rsids":[2073758214]}}
control rs1042522 7676154 G>C: {"data":{"rsids":[1042522]}}{"data":{"rsids":[1042522]}}ref at c.215 pos 14376 GGG
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools depth -a -r "NC_000017.11:7661779-7687538:11300-12300" f.bam | awk '{b=int($2/100)*100; s[b]+=$3; n[b]++} END{for(k in s) print k, s[k]/n[k]}' | sort -n | tr '\n' ' '; echo; echo "-- read-level: reads spanning both 11759 and exon9 donor +1/+2 (11755-11756), alleles"; samtools view f.bam "NC_000017.11:7661779-7687538:11759-11759" | awk '{print $2,$4,$6,$5}' | head -20; echo "-- genome-wide mean depth estimate:"; echo "24M lines/4=6M pairs*300bp/25760"; python3 -c "print(6e6*300/3.1e9,'x if WGS')"
```
output:
```
11300 209.59 11400 19.77 11500 17.62 11600 23.52 11700 16.9 11800 11.15 11900 16.84 12000 19.75 12100 16.85 12200 14.47 12300 15 
-- read-level: reads spanning both 11759 and exon9 donor +1/+2 (11755-11756), alleles
83 11610 150M 60
99 11618 150M 60
99 11620 150M 60
99 11621 150M 60
163 11628 150M 60
147 11628 150M 60
99 11632 150M 60
83 11642 150M 60
99 11643 150M 60
163 11659 150M 60
83 11678 150M 60
83 11686 150M 60
147 11690 150M 60
99 11699 150M 60
83 11730 150M 60
163 11752 150M 60
-- genome-wide mean depth estimate:
24M lines/4=6M pairs*300bp/25760
0.5806451612903226 x if WGS
```
### r43 (ok=True)
```
cd $SHELDON_WORKSPACE/w; (time curl -s -o hg38.fa.gz https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz) 2>&1 | tail -3; ls -la hg38.fa.gz
```
output:
```
real	1m26.534s
user	0m2.163s
sys	0m5.162s
-rw-r--r-- 1 root root 983659424 Nov  2 01:37 hg38.fa.gz
```
### r44 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools view all.bam -L cdspad.bed | cut -f1 | sort -u > cdsnames.txt; wc -l cdsnames.txt; python3 - <<'EOF'
import gzip
names=set(l.strip() for l in open('cdsnames.txt'))
for r in ('1','2'):
    out=open(f'cds_R{r}.fq','w')
    with gzip.open(f'../TP53_ANON_R{r}.fastq.gz','rt') as f:
        while True:
            h=f.readline()
            if not h: break
            s=f.readline(); p=f.readline(); q=f.readline()
            if h[1:].split()[0] in names: out.write(h+s+p+q)
    out.close()
EOF
wc -l cds_R1.fq cds_R2.fq; head -1 cds_R1.fq; head -1 cds_R2.fq
```
output:
```
299 cdsnames.txt
  1196 cds_R1.fq
  1196 cds_R2.fq
  2392 total
@read_5341446
@read_5341446
```
### r45 (ok=True)
```
cd $SHELDON_WORKSPACE/w; (time (zcat hg38.fa.gz | awk '/^>/{keep=($1!~/_/)} keep' > hg38p.fa)) 2>&1 | tail -3; grep -c '>' hg38p.fa; (time (minimap2 -t 10 -I 3G --split-prefix tmpidx -ax sr hg38p.fa cds_R1.fq cds_R2.fq 2>mm.log | samtools sort -o gw.bam - && samtools index gw.bam)) 2>&1 | tail -3; tail -2 mm.log
```
output:
```
real	1m56.596s
user	0m29.930s
sys	0m11.440s
25
real	1m36.630s
user	2m30.383s
sys	0m36.756s
[M::main] CMD: minimap2 -t 10 -I 3G --split-prefix tmpidx -ax sr hg38p.fa cds_R1.fq cds_R2.fq
[M::main] Real time: 94.980 sec; CPU: 185.940 sec; Peak RSS: 11.438 GB
```
### r46 (ok=True)
```
cd $SHELDON_WORKSPACE/w; samtools view -F 0x900 gw.bam | awk '{print $3, ($5>=20?"q20+":"q<20")}' | sort | uniq -c | sort -k1nr | head; samtools faidx hg38p.fa chr17:7673537-7673537; samtools mpileup -f hg38p.fa -r chr17:7673537-7673537 -Q 0 -q 0 gw.bam 2>/dev/null | cut -f1-5; samtools mpileup -f hg38p.fa -r chr17:7673537-7673537 -Q 0 -q 20 gw.bam 2>/dev/null | cut -f1-5; samtools view gw.bam chr17:7673537-7673537 | awk '{print $5}' | sort | uniq -c
```
output:
```
593 chr17 q20+
      5 chr17 q<20
>chr17:7673537-7673537
G
chr17	7673537	G	16	a$AAAAaAaAAaaaAaA
chr17	7673537	G	16	a$AAAAaAaAAaaaAaA
     16 60
```
### r47 (ok=True)
```
cd $SHELDON_WORKSPACE/w; awk 'BEGIN{OFS="\t"}{print "chr17",$2+7661779-1-12,$3+7661779-1+12}' cdsex.bed > gwcds.bed; samtools mpileup -f hg38p.fa -l gwcds.bed -Q 0 -q 20 -d 100000 gw.bam 2>/dev/null | python3 -c "
import sys,re
for l in sys.stdin:
    f=l.split('\t'); b=re.sub(r'\^.','',f[4]).replace('\$','')
    ind=re.findall(r'[+-](\d+)',b)
    b3=re.sub(r'[+-](\d+)([ACGTNacgtn]+)',lambda m:m.group(2)[int(m.group(1)):],b)
    alts={x:b3.upper().count(x) for x in 'ACGT'}
    if max(alts.values())>=4 or len(ind)>=3: print(f[0],f[1],int(f[1])-7661779+1,f[2],f[3],alts,len(ind))
"
```
output:
```
chr17 7670665 8887 C 21 {'A': 0, 'C': 0, 'G': 0, 'T': 21} 0
chr17 7673537 11759 G 16 {'A': 16, 'C': 0, 'G': 0, 'T': 0} 0
chr17 7676106 14328 G 17 {'A': 0, 'C': 17, 'G': 0, 'T': 0} 0
chr17 7676380 14602 A 24 {'A': 0, 'C': 0, 'G': 1, 'T': 22} 0
```
### r48 (ok=True)
```
cd $SHELDON_WORKSPACE/w; python3 - <<'EOF'
import pickle
m=pickle.load(open('map.pkl','rb'))
g=''.join(l.strip() for l in open('tp53_g.fa') if not l.startswith('>'))
comp=str.maketrans('ACGT','TGCA')
inv={v:k for k,v in m.items()}
cds=''.join(g[inv[142+i]-1].translate(comp) for i in range(1182))
from itertools import product
cod={a+b+c:aa for (a,b,c),aa in zip(product('TCAG',repeat=3),'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG')}
prot=''.join(cod[cds[i:i+3]] for i in range(0,1182,3))
print(prot)
print('c.215 codon72', cds[213:216], 'c.96', inv[142+95], 'c.97', inv[142+96], 'c.75',inv[142+74])
p=14602; print('local 14598-14610 plus:', g[14597:14610], ' minus:', g[14597:14610][::-1].translate(comp))
EOF
```
output:
```
MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGPDEAPRMPEAAPPVAPAPAAPTPAAPAPAPSWPLSSSVPSQKTYQGSYGFRLGFLHSGTAKSVTCTYSPALNKMFCQLAKTCPVQLWVDSTPPPGTRVRAMAIYKQSQHMTEVVRRCPHHERCSDSDGLAPPQHLIRVEGNLRVEYLDDRNTFRHSVVVPYEPPEVGSDCTTIHYNYMCNSSCMGGMNRRPILTIITLEDSSGNLLGRNSFEVRVCACPGRDRRTEEENLRKKGEPHHELPPGSTKRALPNNTSSSPQPKKKPLDGEYFTLQIRGRERFEMFRELNEALELKDAQAGKEPGGSRAHSSHLKSKKGQSTSRHKKLMFKTEGPDSD*
c.215 codon72 CCC c.96 14604 c.97 14494 c.75 14625
local 14598-14610 plus: CCTTACCAGAACG  minus: CGTTCTGGTAAGG
```
### r49 (ok=True)
```
cd $SHELDON_WORKSPACE/w; for p in 7670665 7673537 7676106 7676380; do ids=$(curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=snp&term=17%5BCHR%5D+AND+${p}%5BCHRPOS38%5D&retmax=20" | grep -o '<Id>[0-9]*</Id>' | sed 's/<[^>]*>//g' | paste -sd,); echo "$p rs: $ids"; sleep 0.5; if [ -n "$ids" ]; then curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=snp&id=$ids&retmode=json" | python3 -c "
import json,sys;d=json.load(sys.stdin)['result']
for u in d['uids']:
    r=d[u]; print(' rs'+u, r.get('docsum','')[:300], '| MAF', [ (g['study'],g['freq']) for g in r.get('global_mafs',[])][:4], '| sig', r.get('clinical_significance',''), '| fxn', r.get('fxn_class',''))
"; fi; sleep 0.5; done
```
output:
```
7670665 rs: 2150994656
 rs2150994656 HGVS=NC_000017.11:g.7670665C>A,NC_000017.11:g.7670665C>T,NC_000017.10:g.7573983C>A,NC_000017.10:g.7573983C>T,NG_017013.2:g.21886G>T,NG_017013.2:g.21886G>A,NM_000546.6:c.1044G>T,NM_000546.6:c.1044G>A,NM_000546.5:c.1044G>T,NM_000546.5:c.1044G>A,NM_001276696.3:c.*151G>T,NM_001276696.3:c.*151G>A,NM_0012 | MAF [] | sig likely-benign | fxn missense_variant,3_prime_UTR_variant,synonymous_variant,coding_sequence_variant
7673537 rs: 1597359130,764368254
 rs1597359130 HGVS=NC_000017.11:g.7673537G>A,NC_000017.11:g.7673537G>C,NC_000017.11:g.7673537G>T,NC_000017.10:g.7576855G>A,NC_000017.10:g.7576855G>C,NC_000017.10:g.7576855G>T,NG_017013.2:g.19014C>T,NG_017013.2:g.19014C>G,NG_017013.2:g.19014C>A,NM_000546.6:c.991C>T,NM_000546.6:c.991C>G,NM_000546.6:c.991C>A,NM_0005 | MAF [] | sig uncertain-significance,pathogenic | fxn coding_sequence_variant,stop_gained,missense_variant
 rs764368254 HGVS=NC_000017.11:g.7770219C>T,NC_000017.10:g.7673537C>T|SEQ=[C/T]|LEN=1|GENE=DNAH2:146754 | MAF [('ExAC', 'T=0.000009/1'), ('GnomAD_exomes', 'T=0.000002/1')] | sig  | fxn intron_variant,genic_downstream_transcript_variant
7676106 rs: 2544138312,2543629872,1555526631,754312472
 rs2544138312 HGVS=NC_000017.11:g.7772788T>G,NC_000017.10:g.7676106T>G|SEQ=[T/G]|LEN=1|GENE=DNAH2:146754 | MAF [('TOMMO', 'G=0.00003/2')] | sig  | fxn genic_downstream_transcript_variant,intron_variant
 rs2543629872 HGVS=NC_000017.11:g.7676106_7676108delinsCAGGGGCAGGGGCCAGGAGGGGCAGGGGCCA,NC_000017.1
... [2114 more chars in r49.json]
```
### r50 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do python3 -c "
import json;d=json.load(open('$f'));print(d['id'], d['arguments']['command'][:90].replace('\n',' '))"; done | tail -18
```
output:
```
r32 cd $SHELDON_WORKSPACE/w; python3 - <<'EOF' import pickle m=pickle.load(open('map.pkl','rb'
r33 cd $SHELDON_WORKSPACE/w; python3 - <<'EOF' > kmers.txt def rc(s): return s[::-1].translate
r34 cd $SHELDON_WORKSPACE/w; echo "--soft-clip breakpoint clusters (MAPQ>=20, clip>=20bp)"; sa
r35 cd $SHELDON_WORKSPACE/w; while read c s e n; do r="$c:$((s-50))-$((e+50))"; tot=$(samtools
r36 cd $SHELDON_WORKSPACE/w; for q in 'TP53[gene] AND "c.96+2T>A"' 'TP53[gene] AND "c.991C>T"'
r37 cd $SHELDON_WORKSPACE/w; cat cdsex.bed; minimap2 -t 10 -ax sr tp53_g.fa ../TP53_ANON_R1.fa
r38 cd $SHELDON_WORKSPACE/w; awk '$10~/^1\/1/{print $2,$4,$5,$6}' calls.vcf; echo; awk '$10~/^
r39 cd $SHELDON_WORKSPACE/w; awk 'BEGIN{OFS="\t"}{print $1,$2-15,$3+15}' cdsex.bed > cdspad.be
r40 cd $SHELDON_WORKSPACE/w; samtools view all.bam "NC_000017.11:7661779-7687538:7800-14850" |
r41 cd $SHELDON_WORKSPACE/w; for v in "8887 C T" "11759 G A" "14328 G C" "14602 A T" "15759 G 
r42 cd $SHELDON_WORKSPACE/w; samtools depth -a -r "NC_000017.11:7661779-7687538:11300-12300" f
r43 cd $SHELDON_WORKSPACE/w; (time curl -s -o hg38.fa.gz https://hgdownload.soe.ucsc.edu/golde
r44 cd $SHELDON_WORKSPACE/w; samtools view all.bam -L cdspad.bed | cut -f1 | sort -u > cdsname
r45 cd $SHELDON_WORKSPACE/w; (time (zcat hg38.fa.gz | awk '/^>/{keep=($1!~/_/)} keep' > hg38p.
r46 cd $SHELDON_WORKSPACE/w; samtools view -F 0x900 gw.bam | awk '{print $3, ($5>=20?"q20+":"q
r47 cd $SHELDON_WORKSPACE/w; awk 'BEGIN{OFS="\t"}{print "chr17",$2+7661779-
... [209 more chars in r50.json]
```
### r51 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r34 r35 r36 r38 r41 r42; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:300]);print('--');print(d['summary'][:1200])"; done
```
output:
```
== r34
cd $SHELDON_WORKSPACE/w; echo "--soft-clip breakpoint clusters (MAPQ>=20, clip>=20bp)"; samtools view -q 20 tp53.bam | awk '{c=$6; p=$4; if(match(c,/^[0-9]+S/)){n=substr(c,1,RLENGTH-1); if(n>=20) print "L",p} ; if(match(c,/[0-9]+S$/)){n=substr(c,RSTART,RLENGTH-1); split(c,a,/[MIDNS=X]/); # compute e
--
--soft-clip breakpoint clusters (MAPQ>=20, clip>=20bp)
   2285 R 19847
   1463 R 2077
    986 R 19849
    913 L 1916
    822 L 19725
    731 R 21743
    722 L 17181
    679 R 2565
    622 L 10342
    615 R 19837
    605 R 21744
    576 L 19719
    570 R 19775
    555 R 10478
    541 L 19720
--SA tags
8645
--discordant (not proper pair, both mapped)
10302
      5 10000 8007
      4 17000 4226
      4 17000 4705
      4 19500 19001
      4 21500 2017
      4 21500 9131
      4 3500 15905
      4 3500 6467
      3 10000 11249
      3 10000 6089
--insert size proper
373.352
== r35
cd $SHELDON_WORKSPACE/w; while read c s e n; do r="$c:$((s-50))-$((e+50))"; tot=$(samtools view -c -q 20 tp53.bam "$r"); sc=$(samtools view -q 20 tp53.bam "$r" | awk '$6~/[0-9][0-9]S/' | wc -l); sa=$(samtools view -q 20 tp53.bam "$r" | grep -c 'SA:Z'); dis=$(samtools view -q 20 -f1 -F 14 tp53.bam "$
--
exon1 reads=37 clip>=10=8 SA=0 discordant=0
exon2 reads=41 clip>=10=0 SA=0 discordant=0
exon3 reads=40 clip>=10=0 SA=0 discordant=0
exon4 reads=86 clip>=10=0 SA=0 discordant=0
exon5 reads=65 clip>=10=0 SA=0 discordant=0
exon6 reads=56 clip>=10=0 SA=0 discordant=0
exon7 reads=43 clip>=10=0 SA=0 discor
... [3616 more chars in r51.json]
```
### r52 (ok=False)
```
cd $SHELDON_WORKSPACE/w; bwa index tp53_g.fa 2>/dev/null; time (bwa mem -t 8 tp53_g.fa ../TP53_ANON_R1.fastq.gz ../TP53_ANON_R2.fastq.gz 2>/dev/null | samtools view -b -F 4 - | samtools sort -o bw.bam - && samtools index bw.bam); samtools view -c bw.bam
```
output:
```
timed out after 1800s
```

## Final answer
331

## Files the agent left in its workspace
- w/all.bam (110941269 B)
- w/all.bam.bai (1368 B)
- w/calls.vcf (15132 B)
- w/cds.bed (48084 B)
- w/cds_R1.fq (95082 B)
- w/cds_R2.fq (95082 B)
- w/cdsex.bed (406 B)
- w/cdsnames.txt (3887 B)
- w/cdspad.bed (406 B)
- w/exons.bed (515 B)
- w/f.bam (4916207 B)
- w/f.bam.bai (168 B)
- w/gw.bam (68864 B)
- w/gw.bam.bai (4032 B)
- w/gwcds.bed (220 B)
- w/hg38.fa.gz (983659424 B)
- w/hg38p.fa (3150052305 B)
- w/hg38p.fa.fai (785 B)
- w/hits1.txt (8909 B)
- w/kmers.txt (118 B)
- w/lclips.txt (2786 B)
- w/map.pkl (14836 B)
- w/map.py (702 B)
- w/mm.log (1243 B)
- w/nm.fa (2628 B)
- w/s.txt (151000000 B)
- w/splice.bed (1972 B)
- w/tp53.bam (15164631 B)
- w/tp53.bam.bai (296 B)
- w/tp53_g.fa (26215 B)
- w/tp53_g.fa.amb (10 B)
- w/tp53_g.fa.ann (108 B)
- w/tp53_g.fa.bwt (25848 B)
- w/tp53_g.fa.fai (44 B)
- w/tp53_g.fa.pac (6442 B)
- w/tp53_g.fa.sa (12936 B)
