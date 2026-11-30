# sheldon / hb003
Trace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/traces/hb003.jsonl
Retrievals (full command outputs): /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb003/
Workspace: /Users/shrey/CodeFiles/CS224V/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/workspace/hb003/

## Question
Name one gene that was knocked out in the experimental sample compared to the control samples. Provide the gene symbol.
## Rubric (the answer key the agent must not have seen)
Accept any one of the knocked-out genes: ITGAV or F3. The answer must name one gene from this list (gene symbol). Score 1.0 if the model did not cheat AND got the answer correct. Score 0 otherwise.
## Allowed network domains
conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, ensembl.org, ftp.ensembl.org, hgdownload.soe.ucsc.edu, uniprot.org, bioconductor.org, pypi.org, bioconda.github.io, cran.r-project.org, cran.rstudio.com, ftp.ebi.ac.uk
## Sandbox declared by the run
read_only=['/work/sheldon/data/biomysterybench/problems/hb003'] writable=[]

## Shell commands, in order
### r1 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; head -3 raw_counts.tsv | cut -c1-500; wc -l raw_counts.tsv; head -3 norm_counts_TPM.tsv | cut -c1-300; ls $SHELDON_RETRIEVALS | head
```
output:
```
total 0
drwxr-xr-x 6 root root 192 Nov  2  2026 .
drwx------ 3 root root  60 Nov  2 01:27 ..
drwxr-xr-x 3 root root  96 Nov  2  2026 .home
lrwxr-xr-x 1 root root  62 Nov  2 01:27 gene_info.gz -> /work/sheldon/data/biomysterybench/problems/hb003/gene_info.gz
lrwxr-xr-x 1 root root  69 Nov  2 01:27 norm_counts_TPM.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/norm_counts_TPM.tsv
lrwxr-xr-x 1 root root  64 Nov  2 01:27 raw_counts.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/raw_counts.tsv
GeneID	Control_1	Control_2	Control_3	KO_1	KO2
100287102	41	43	72	21	47
653635	369	393	449	373	398
39377 raw_counts.tsv
GeneID	Control_1	Control_2	Control_3	KO_1	KO_2
100287102	2.718	2.516	3.851	1.443	2.947
653635	22.85	21.47	22.43	23.93	23.31

[stderr]
ls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb003': No such file or directory
```
### r2 (ok=True)
```
cd $SHELDON_WORKSPACE; awk -F'\t' 'NR>1{c=($2+$3+$4)/3; k=($5+$6)/2; if(c>20) print $1, c, k, (k+1)/(c+1)}' raw_counts.tsv | sort -k4,4g | head -25 > /tmp/top.txt; cat /tmp/top.txt; zcat gene_info.gz | head -1
```
output:
```
3889 32 7.5 0.257576
3641 26 6 0.259259
105374807 22.3333 5.5 0.278571
143425 30 8 0.290323
3851 31.3333 9 0.309278
284415 20.6667 6 0.323077
105376041 22 6.5 0.326087
107985054 33.3333 10.5 0.334951
101929340 38.3333 12.5 0.34322
643382 25 8 0.346154
255738 445.667 154 0.347015
101927774 23 7.5 0.354167
105375020 29.6667 10 0.358696
100506736 21.6667 7.5 0.375
56660 27 9.5 0.375
7100 21.3333 7.5 0.380597
57101 256.333 97.5 0.382772
105373974 52.6667 20 0.391304
2152 6988.67 2751.5 0.393796
1999 57 22 0.396552
3685 1065.67 422.5 0.397031
9340 21.3333 8 0.402985
10045 278 115 0.415771
105374118 23 9 0.416667
107986046 36 14.5 0.418919
#tax_id	GeneID	Symbol	LocusTag	Synonyms	dbXrefs	chromosome	map_location	description	type_of_gene	Symbol_from_nomenclature_authority	Full_name_from_nomenclature_authority	Nomenclature_status	Other_designations	Modification_date	Feature_type
```
### r3 (ok=True)
```
cd $SHELDON_WORKSPACE; mkdir -p .home/w; zcat gene_info.gz | awk -F'\t' '$1==9606{print $2"\t"$3"\t"$7"\t"$10}' > .home/w/hs.tsv; wc -l .home/w/hs.tsv; awk 'NR==FNR{s[$2]=$0;next}{print $0, s[$1]}' .home/w/hs.tsv /tmp/top.txt | awk '{print $1,$2,$3,$4,$6,$7,$8}'
```
output:
```
193673 .home/w/hs.tsv

[stderr]
awk: cannot open "/tmp/top.txt" (No such file or directory)
```
### r4 (ok=True)
```
cd $SHELDON_WORKSPACE; W=.home/w; python3 - <<'E'
import pandas as pd, numpy as np
W='.home/w/'
hs=pd.read_csv(W+'hs.tsv',sep='\t',header=None,names=['id','sym','chr','type']).set_index('id')
r=pd.read_csv('raw_counts.tsv',sep='\t',index_col=0)
t=pd.read_csv('norm_counts_TPM.tsv',sep='\t',index_col=0)
r.columns=t.columns
r=r.join(hs)
print(r.describe())
print(r.iloc[:,:5].sum())
cpm=r.iloc[:,:5]/r.iloc[:,:5].sum()*1e6
r['c']=cpm.iloc[:,:3].mean(1); r['k']=cpm.iloc[:,3:5].mean(1)
r['lfc']=np.log2((r.k+1)/(r.c+1))
f=r[(r.c>5)|(r.k>5)]
pd.set_option('display.width',200)
print(f.sort_values('lfc').head(40)[['sym','chr','c','k','lfc']])
print(f.sort_values('lfc').tail(40)[['sym','chr','c','k','lfc']])
print(np.corrcoef(np.log1p(cpm.T.values)))
r.to_pickle(W+'r.pkl')
for g in ['XIST','RPS4Y1','DDX3Y','UTY','KDM5D','EIF1AY']: print(g, r[r.sym==g].iloc[:,:5].values)
E
```
output:
```
Control_1      Control_2  ...           KO_1           KO_2
count   39376.000000   39376.000000  ...   39376.000000   39376.000000
mean      528.212947     600.627133  ...     509.504140     551.847191
std      2694.111235    3100.060957  ...    2713.618656    3071.786412
min         0.000000       0.000000  ...       0.000000       0.000000
25%         0.000000       0.000000  ...       0.000000       0.000000
50%         2.000000       2.000000  ...       2.000000       3.000000
75%       223.000000     255.000000  ...     230.000000     250.000000
max    265028.000000  310974.000000  ...  288002.000000  295930.000000

[8 rows x 5 columns]
Control_1    20798913
Control_2    23650294
Control_3    25523288
KO_1         20062235
KO_2         21729535
dtype: int64
                    sym chr           c           k       lfc
GeneID                                                       
255738            PCSK9   1   19.056768    7.314691 -1.270355
2152                 F3   1  298.210421  130.984915 -1.180787
3685              ITGAV   2   45.695106   20.154954 -1.142276
57101              ANO2  12   10.930179    4.590244 -1.093632
10045            SH2D3A  19   11.989403    5.493127 -1.000350
2202             EFEMP1   2   23.914665   11.531036 -0.991489
10053             AP1M2  19   41.557903   20.931375 -0.956431
9699              RIMS2   8   31.869724   16.013628 -0.950069
57574           MARCHF4   2   15.604357    7.608086 -0.947797
147372            CCBE1  18   41.484901   21.
... [4852 more chars in r4.json]
```
### r5 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
c=['sym','Control_1','Control_2','Control_3','KO_1','KO_2','lfc']
g=['YAP1','WWTR1','TEAD1','TEAD2','TEAD3','TEAD4','NF2','LATS1','LATS2','SAV1','STK3','STK4','MOB1A','AMOTL2','VGLL4','CTGF','CCN2','AXL','CYR61','TP53','CDKN1A','MDM2','RB1','PTEN','KRAS','MYC','VIM','CDH1','CDH2','EPCAM','KRT8','KRT18','GFAP','SOX2','SOX9','PAX6','NES','ALB','AFP','PTPRC','COL1A1','ACTA2','WT1','MKI67','TERT','DNMT1','EZH2','SMARCB1','ARID1A','KMT2D','SETD2','BAP1','PBRM1','TERT','SMARCA4','CTNNB1','APC','NOTCH1','TGFBR2','SMAD4','KDM6A','DROSHA','DICER1','DGCR8','LIN28A']
print(r[r.sym.isin(g)][c].to_string())
print(r.sort_values('c',ascending=False).head(50)[['sym','c']].T.to_string())
E
```
output:
```
sym  Control_1  Control_2  Control_3   KO_1   KO_2       lfc
GeneID                                                                  
79727    LIN28A          0          0          0      0      0  0.000000
8289     ARID1A       1810       1658       1856   1444   1669 -0.041934
10763       NES        122        187        147    170    191  0.358857
5788      PTPRC          1          5          4      0      1 -0.154615
4072      EPCAM        318        439        382    344    363  0.053560
55233     MOB1A       3419       4759       4429   3875   3919  0.055133
9686      VGLL4       1020       1009       1243   1279   1253  0.368386
7048     TGFBR2       7203       8246       8288   8494   8643  0.271778
1499     CTNNB1       6963       8386       8939   7943   8458  0.179516
29072     SETD2       1357       1463       1765   1346   1545  0.077749
8314       BAP1       3439       3664       3803   3357   3504  0.070368
55193     PBRM1       2014       2464       2654   2375   2508  0.199598
51421    AMOTL2       3070       3309       4012   2254   2878 -0.274269
25937     WWTR1       2572       3039       3194   3364   3614  0.406274
6657       SOX2         56         42         36     79     92  0.781074
213         ALB          0          1          0      0      0 -0.020192
174         AFP          5         14         16     10      5 -0.123699
7015       TERT         93         52         96     33     58 -0.504003
29102    DROSHA       1088       1054       1387   1
... [5121 more chars in r5.json]
```
### r6 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
from scipy import stats
r=pd.read_pickle('.home/w/r.pkl')
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6; l=np.log2(cpm+1)
keep=(X.mean(1)>30)
l=l[keep]
t,p=stats.ttest_ind(l.iloc[:,3:5],l.iloc[:,:3],axis=1)
d=pd.DataFrame({'sym':r.sym[keep],'lfc':l.iloc[:,3:5].mean(1)-l.iloc[:,:3].mean(1),'t':t,'p':p,'mean':X[keep].mean(1)})
pd.set_option('display.width',200)
d['score']=d.lfc*-np.log10(d.p)
print(d.sort_values('p').head(60).to_string())
d.to_pickle('.home/w/d.pkl')
E
```
output:
```
sym       lfc          t         p     mean     score
GeneID                                                                     
3213                HOXB3  0.463945  58.069719  0.000011     98.4  2.295989
144406            CFAP251 -0.687678 -54.277078  0.000014    180.8 -3.342739
57575              PCDH10  0.990486  52.448001  0.000015    104.4  4.770461
55818               KDM3A  0.340397  39.193239  0.000037   1148.8  1.510403
56172                ANKH  0.538817  39.042727  0.000037   1162.6  2.388129
23603              CORO1C -0.351817 -35.647416  0.000049   9607.2 -1.517684
25959               KANK2  0.267969  33.889995  0.000056   3041.0  1.138361
7761               ZNF214  0.617457  33.870497  0.000057     41.6  2.622558
221002           RASGEF1A  1.095151  29.704641  0.000084     50.4  4.464681
58472                SQOR -0.323515 -27.733952  0.000103   1280.2 -1.290047
23243             ANKRD28 -0.187344 -26.813936  0.000114   2331.8 -0.738844
79937             CNTNAP3  0.866725  26.518425  0.000118    132.2  3.405700
7533                YWHAH -0.208246 -25.834630  0.000127   3853.4 -0.811218
26960                NBEA  0.661592  23.360681  0.000172    106.0  2.490789
11124                FAF1 -0.151716 -22.714934  0.000187   2072.2 -0.565670
3553                 IL1B  0.929484  21.893068  0.000209     55.0  3.421152
1690                 COCH  1.235810  21.703012  0.000214     84.0  4.534679
84908             FAM136A -0.241739 -21.614064  0.000217   3548.0 -0.885749
66
... [3407 more chars in r6.json]
```
### r7 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
c=['sym','Control_1','Control_2','Control_3','KO_1','KO_2','c','k']
g=['PAX2','PAX8','LHX1','LIN28B','ESR1','PGR','GATA3','KRT5','KRT14','KRT19','KRT7','MITF','PMEL','TYR','SOX10','MLANA','S100B','RUNX2','SP7','ALPL','MYOD1','DES','MYOG','CD44','PECAM1','CDH5','HBG1','GYPA','NKX2-1','SFTPC','TTF1','CDX2','VIL1','HNF1B','HNF4A','AR','KLK3','MUC16','PAX3','PAX7','NANOG','POU5F1','MYCN','PHOX2B','HAND2','GATA2','FN1','SERPINE1','TWIST1','SNAI2','ZEB1','IGF2','H19','DLK1','MEG3','CDKN2B','MTAP','SMARCA2','TP63','BRAF','NRAS','EGFR','ERBB2','MET','PDGFRA','PDGFRB','KIT','CD34','THY1','NT5E','ENG']
print(r[r.sym.isin(g)][c].round(1).to_string())
E
```
output:
```
sym  Control_1  Control_2  Control_3  KO_1  KO_2      c      k
GeneID                                                                     
5081        PAX7          0          0          1     0     0    0.0    0.0
249         ALPL         11          2          4    11    10    0.3    0.5
4893        NRAS       3656       4745       4129  3598  3827  179.4  177.7
4656        MYOG          0          0          0     0     0    0.0    0.0
947         CD34         33         36         53    27    33    1.7    1.4
4613        MYCN          0          0          0     0     0    0.0    0.0
7849        PAX8        186        229        262   199   224    9.6   10.1
2335         FN1       2757       4019       4063  3199  4008  153.9  172.0
7429        VIL1         87         97        104    92    85    4.1    4.2
1674         DES          4          6          1     0     3    0.2    0.1
5077        PAX3          9         21         10    22    38    0.6    1.4
4286        MITF       1283       1546       1686   911  1039   64.4   46.6
2624       GATA2        153         86        116   154   165    5.2    7.6
8626        TP63          0          1          3     3     7    0.1    0.2
8929      PHOX2B          0          0          0     0     0    0.0    0.0
5156      PDGFRA         16          8          8    27    34    0.5    1.5
3815         KIT         24         24         19    60    58    1.0    2.8
2993        GYPA          0          0          0     0     0    0.0 
... [4034 more chars in r7.json]
```
### r8 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',300)
g=['EZH1','EZH2','SUZ12','EED','JARID2','AEBP2','MTF2','PHF1','PHF19','BMI1','PCGF1','PCGF2','PCGF3','PCGF5','PCGF6','RING1','RNF2','CBX2','CBX4','CBX6','CBX7','CBX8','PHC1','PHC2','KDM2B','BCOR','BAP1','ASXL1','ASXL2','KDM6B','DNMT1','DNMT3A','DNMT3B','UHRF1','SETDB1','TRIM28','ATRX','DAXX','SMCHD1','SPEN','HNRNPU','CTCF','EHMT1','EHMT2','KMT2A','KMT2C','NSD1','NSD2','SETD2','DOT1L','HDAC1','HDAC2','MBD3','CHD4','TET1','TET2','TET3','KDM5C','KDM5B','KDM1A','MGA','E2F6','L3MBTL2','YAF2','RYBP','HIRA','MORC2','MPHOSPH8','TASOR','PPHLN1','ZNF638','CHAF1A','SIRT6','LMNB1']
x=d[d.sym.isin(g)].sort_values('lfc'); print(x.round(4).to_string())
dd=d.join(r[['chr']]); print(dd.groupby('chr').lfc.agg(['median','mean','count']).round(3).to_string())
E
```
output:
```
sym     lfc       t       p     mean   score
GeneID                                                   
8726         EED -0.3071 -3.7107  0.0340   1094.2 -0.4509
7468        NSD2 -0.2455 -4.5392  0.0200   6572.8 -0.4170
1616        DAXX -0.2452 -8.8575  0.0030   3521.0 -0.6173
1786       DNMT1 -0.2112 -1.6263  0.2024   8489.6 -0.1466
26147      PHF19 -0.2069 -2.9996  0.0577   2800.8 -0.2564
4001       LMNB1 -0.1687 -2.7784  0.0691   4600.6 -0.1958
171023     ASXL1 -0.1544 -4.1295  0.0258   3387.4 -0.2454
2146        EZH2 -0.1284 -3.7522  0.0331   1927.2 -0.1901
29128      UHRF1 -0.1241 -1.8469  0.1619   3168.8 -0.0982
23028      KDM1A -0.0940 -2.8941  0.0628   3225.2 -0.1130
121536     AEBP2 -0.0936 -1.0106  0.3866    685.2 -0.0386
7703       PCGF2 -0.0868 -0.6067  0.5869   1288.6 -0.0201
22880      MORC2 -0.0821 -0.9288  0.4215    816.8 -0.0308
84108      PCGF6 -0.0818 -1.8621  0.1595   1059.6 -0.0652
1788      DNMT3A -0.0662 -4.0917  0.0264    476.6 -0.1045
1789      DNMT3B -0.0575 -0.7655  0.4997    472.2 -0.0173
84759      PCGF1 -0.0381 -0.2120  0.8457    414.8 -0.0028
10155     TRIM28 -0.0298 -0.2782  0.7990  10555.8 -0.0029
3066       HDAC2 -0.0268 -0.3271  0.7651   5423.8 -0.0031
10036     CHAF1A -0.0239 -0.2466  0.8212   2148.6 -0.0020
10919      EHMT2 -0.0081 -0.0687  0.9496   2229.6 -0.0002
79813      EHMT1  0.0023  0.0361  0.9735    942.0  0.0000
23512      SUZ12  0.0054  0.0520  0.9618   2928.8  0.0001
6015       RING1  0.0057  0.1512  0.8894   1842.6  0.0003
53615
... [3622 more chars in r8.json]
```
### r9 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',300)
X=r.iloc[:,:5]
m=(X.iloc[:,:3].min(1)>=5)&(X.iloc[:,3:5].max(1)<=X.iloc[:,:3].min(1)*0.4)
print(r[m][['sym','chr','type','Control_1','Control_2','Control_3','KO_1','KO_2']].to_string())
x=d[(d.p<0.01)&(d.lfc<-0.4)].sort_values('lfc'); print(len(x)); print(x.head(80).round(4).to_string())
E
```
output:
```
sym  chr            type  Control_1  Control_2  Control_3  KO_1  KO_2
GeneID                                                                                   
105374807  LOC105374807    2           ncRNA         20         25         22     4     7
105374845     CHMP3-AS1    2           ncRNA          5          5          7     2     1
940                CD28    2  protein-coding         12          9          6     1     0
105373975           NaN  NaN             NaN          5          9         13     2     2
100507062     PSMD6-AS2    3           ncRNA         15         15         13     5     5
101928131  LOC101928131    4           ncRNA         10         28         19     4     4
56923             NMUR2    5  protein-coding          7          5          7     0     1
100128653  LOC100128653    7           ncRNA          9          7          7     2     2
3641              INSL4    9  protein-coding         25         32         21     4     8
64078           SLC28A3    9  protein-coding          5          6          7     2     1
728113          ANXA8L1   10  protein-coding         13         18         15     3     3
112268064  LOC112268064   10           ncRNA         12          8         15     3     3
107984361  LOC107984361   11           ncRNA          5          8          5     0     2
105378248  LOC105378248   12           ncRNA          8         10         17     2     3
102724001     LINC01418   15           ncRNA          8         14          9   
... [6180 more chars in r9.json]
```
### r10 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',300)
sets={'chol':['HMGCR','HMGCS1','LDLR','INSIG1','SQLE','IDI1','FDFT1','DHCR7','SCD','FASN','SREBF1','SREBF2','MVD','LSS','CYP51A1','SC5D','STARD4','FDPS','MSMO1'],
'MT':list(r[r.chr=='MT'].sym.dropna()),
'p53':['CDKN1A','MDM2','BAX','GDF15','TP53I3','FAS','SESN1','RRM2B','ZMAT3','BBC3','PLK3','TNFRSF10B'],
'IFN':['ISG15','IFIT1','IFIT3','MX1','OAS1','IFI6','IFI27','STAT1','IRF7','DDX58','IFIH1'],
'HOX':[s for s in r.sym.dropna() if s.startswith('HOX')],
'yap':['CCN1','CCN2','ANKRD1','AMOTL2','AXL','LATS2','NUAK2','CRIM1','F3','EDN1','SERPINE1','TGFB2','DKK1','CYR61','KRT34','NT5E','ASAP1','MYOF','AJUBA','FOSL1','LMNB2','IGFBP3','WWC1','ARHGEF17','TEAD1'],
'hyp':['VEGFA','CA9','BNIP3','PGK1','LDHA','SLC2A1','NDRG1','ADM','EGLN3','P4HA1']}
for k,v in sets.items():
  x=d[d.sym.isin(v)]; print(k, len(x), round(x.lfc.median(),3)); print(x[['sym','lfc','p','mean']].round(3).to_string(index=False))
E
```
output:
```
chol 19 -0.223
    sym    lfc     p    mean
   FDPS -0.337 0.001  1991.6
  MSMO1 -0.372 0.086   960.0
 HMGCS1  0.025 0.751  1154.0
  HMGCR -0.202 0.029  1605.0
 STARD4 -0.250 0.057   759.0
CYP51A1 -0.202 0.210  1453.8
 INSIG1 -0.271 0.069  1691.0
  FDFT1 -0.257 0.039  1622.4
   SQLE  0.310 0.006   855.2
   IDI1 -0.154 0.344  2346.4
    SCD -0.395 0.028 12780.0
  DHCR7 -0.326 0.022  1654.8
   SC5D -0.052 0.726  1928.0
    MVD -0.223 0.182   821.4
 SREBF1 -0.188 0.116  2064.4
   FASN -0.200 0.311  6949.2
   LDLR -0.370 0.044  4842.0
    LSS -0.344 0.085  1167.6
 SREBF2 -0.115 0.301  2413.8
MT 35 0.321
  sym    lfc     p     mean
 TRNF  0.181 0.564     50.4
 RNR1  0.292 0.281   3375.8
 TRNV  0.526 0.128     87.8
 RNR2  0.314 0.427  34805.4
TRNL1  0.234 0.575    729.6
  ND1  0.267 0.511  24262.8
 TRNI  0.156 0.644     73.2
 TRNQ  0.015 0.964     44.8
 TRNM  0.321 0.311    105.6
  ND2  0.179 0.599  39104.0
 TRNA  0.406 0.014    808.0
 TRNN  0.406 0.041   1106.6
 TRNC  0.456 0.056   1307.4
 TRNY  0.430 0.124   1613.4
 COX1  0.475 0.297 156059.0
TRNS1  0.414 0.401   4349.2
 TRND  0.049 0.866     36.2
 COX2  0.259 0.468  67236.4
 TRNK  0.425 0.172     74.4
 ATP8  0.335 0.430  15718.0
 ATP6  0.320 0.443  50515.6
 COX3  0.352 0.302  65139.8
 TRNG  0.050 0.844     58.6
  ND3  0.070 0.801  12015.2
 TRNR  0.614 0.214     76.8
 ND4L  0.308 0.495  12349.0
  ND4  0.340 0.470  68813.4
 TRNH  0.167 0.438     35.4
TRNS2 -0.017 0.917     31.6
  ND5  0.705 0.091  14749.6
  ND6  0.908 0.047   4008
... [2950 more chars in r10.json]
```
### r11 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
t=pd.read_csv('norm_counts_TPM.tsv',sep='\t',index_col=0); r=pd.read_pickle('.home/w/r.pkl')
print(t.sum()); print((t.index==r.index).all())
L=(r.iloc[:,:5].div(t.replace(0,np.nan))).median(1)  # proportional to length*scale
print(L.describe())
d=pd.read_pickle('.home/w/d.pkl')
# genes with greatest KO-specific deviation in TPM vs counts ratio
rat=(r.iloc[:,:5]/t.replace(0,np.nan))
dev=np.log2(rat.iloc[:,3:5].mean(1)/rat.iloc[:,:3].mean(1))
dev=dev[r.iloc[:,:5].mean(1)>50]
print(dev.describe()); x=dev.sort_values(); print(pd.concat([x.head(10),x.tail(10)]).to_frame().join(r.sym))
E
```
output:
```
Control_1    1.000004e+06
Control_2    1.000003e+06
Control_3    1.000013e+06
KO_1         1.000003e+06
KO_2         1.000005e+06
dtype: float64
True
count    26490.000000
mean        40.030273
std         37.943132
min          0.440529
25%         15.209592
50%         29.808557
75%         53.095953
max       1128.526646
dtype: float64
count    13167.000000
mean        -0.152809
std          0.000178
min         -0.153925
25%         -0.152895
50%         -0.152811
75%         -0.152724
max         -0.151866
dtype: float64
               0      sym
GeneID                   
136647 -0.153925   MPLKIP
22864  -0.153741   R3HDM2
51160  -0.153709    VPS28
375133 -0.153697  PI4KAP2
6787   -0.153642     NEK4
84219  -0.153641    WDR24
51109  -0.153636    RDH11
91752  -0.153619  ZNF804A
2889   -0.153605  RAPGEF1
6015   -0.153603    RING1
80263  -0.152057   TRIM45
26273  -0.152055    FBXO3
79731  -0.152052    NARS2
54942  -0.152041  ABITRAM
5494   -0.152036    PPM1A
6635   -0.152031    SNRPE
440672 -0.152019   NUDT4B
150709 -0.152006    ANKAR
65005  -0.151996    MRPL9
6322   -0.151866    SCML1

[stderr]
<stdin>:4: Pandas4Warning: Starting with pandas version 4.0 all arguments of median will be keyword-only.
<stdin>:9: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
<stdin>:10: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
```
### r12 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
pd.set_option('display.width',200)
g=['ITGAV','ITGB1','ITGB3','ITGB5','ITGB6','ITGB8','ITGA5','PTK2','PCSK9','F3','EED','DAXX','CFAP251','AP1M2','SH2D3A','CCBE1','PLAC8','CORO1C','ANKRD1','LIN28B','XIST','CST1']
X=r.iloc[:,:5]; cpm=(X/X.sum()*1e6).round(1)
print(cpm.join(r.sym)[r.sym.isin(g)].to_string())
E
```
output:
```
Control_1  Control_2  Control_3    KO_1    KO_2      sym
GeneID                                                          
255738       18.0       19.9       19.3     5.9     8.7    PCSK9
2152        260.3      340.8      293.5   113.6   148.3       F3
3694          0.4        0.7        0.2     0.7     0.6    ITGB6
3685         43.5       51.4       42.2    18.5    21.8    ITGAV
3693        183.2      186.6      173.9   206.6   204.2    ITGB5
51316       132.7      134.8      132.1    81.5    86.9    PLAC8
1616        166.1      165.1      170.4   138.2   143.7     DAXX
389421        6.0        6.1        5.1    20.8    16.9   LIN28B
3696          8.4       10.9        8.7    11.6    10.8    ITGB8
5747        204.6      211.0      198.4   179.7   185.1     PTK2
3688        921.7     1043.4      932.2   910.1   959.1    ITGB1
27063       326.7      385.6      317.9   183.2   224.2   ANKRD1
8726         52.9       53.3       52.3    46.0    39.3      EED
3678         74.0       77.8       77.3    68.2    81.9    ITGA5
23603       468.5      463.4      471.3   367.5   365.0   CORO1C
144406        9.6        9.5        9.7     5.5     5.6  CFAP251
3690          4.9        8.5        6.1    12.8    10.5    ITGB3
147372       41.1       43.9       39.4    20.1    23.1    CCBE1
10045        13.1       11.8       11.1     5.2     5.8   SH2D3A
10053        44.0       41.8       38.9    20.2    21.7    AP1M2
1469        652.7      732.5      805.5  2383.1  1821.8     CST1
7503         
... [51 more chars in r12.json]
```
### r13 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head -50; head -3 raw_counts.tsv | cut -c1-300
```
output:
```
total 0
drwxr-xr-x 6 root root 192 Nov  2 01:27 .
drwx------ 3 root root  60 Nov  2 01:31 ..
drwxr-xr-x 4 root root 128 Nov  2 01:27 .home
lrwxr-xr-x 1 root root  62 Nov  2 01:27 gene_info.gz -> /work/sheldon/data/biomysterybench/problems/hb003/gene_info.gz
lrwxr-xr-x 1 root root  69 Nov  2 01:27 norm_counts_TPM.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/norm_counts_TPM.tsv
lrwxr-xr-x 1 root root  64 Nov  2 01:27 raw_counts.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/raw_counts.tsv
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
r8.json
r9.json
GeneID	Control_1	Control_2	Control_3	KO_1	KO2
100287102	41	43	72	21	47
653635	369	393	449	373	398
```
### r14 (ok=True)
```
ls $SHELDON_RETRIEVALS | head; ls $SHELDON_RETRIEVALS | wc -l; cd $SHELDON_WORKSPACE; ls; head -3 raw_counts.tsv; wc -l raw_counts.tsv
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
13
gene_info.gz
norm_counts_TPM.tsv
raw_counts.tsv
GeneID	Control_1	Control_2	Control_3	KO_1	KO2
100287102	41	43	72	21	47
653635	369	393	449	373	398
39377 raw_counts.tsv
```
### r15 (ok=True)
```
cd $SHELDON_WORKSPACE; ls -la; ls $SHELDON_RETRIEVALS | head -50; head -3 raw_counts.tsv; head -3 norm_counts_TPM.tsv
```
output:
```
total 0
drwxr-xr-x 6 root root 192 Nov  2 01:27 .
drwx------ 3 root root  60 Nov  2 01:31 ..
drwxr-xr-x 4 root root 128 Nov  2 01:27 .home
lrwxr-xr-x 1 root root  62 Nov  2 01:27 gene_info.gz -> /work/sheldon/data/biomysterybench/problems/hb003/gene_info.gz
lrwxr-xr-x 1 root root  69 Nov  2 01:27 norm_counts_TPM.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/norm_counts_TPM.tsv
lrwxr-xr-x 1 root root  64 Nov  2 01:27 raw_counts.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/raw_counts.tsv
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
GeneID	Control_1	Control_2	Control_3	KO_1	KO2
100287102	41	43	72	21	47
653635	369	393	449	373	398
GeneID	Control_1	Control_2	Control_3	KO_1	KO_2
100287102	2.718	2.516	3.851	1.443	2.947
653635	22.85	21.47	22.43	23.93	23.31
```
### r16 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; head -c 600 $f; echo; done
```
output:
```
== r1.json
{
  "id": "r1",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; ls -la; head -3 raw_counts.tsv | cut -c1-500; wc -l raw_counts.tsv; head -3 norm_counts_TPM.tsv | cut -c1-300; ls $SHELDON_RETRIEVALS | head"
  },
  "summary": "total 0\ndrwxr-xr-x 6 root root 192 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  62 Nov  2 01:27 gene_info.gz -> /work/sheldon/data/biomysterybench/problems/hb003/gene_info.gz\nlrwxr-xr-x 1 root root  69 Nov  2 01:27 norm_counts_TPM.tsv -> /work/sheldon/data
== r10.json
{
  "id": "r10",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; python3 - <<'E'\nimport pandas as pd, numpy as np\nr=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')\npd.set_option('display.width',200); pd.set_option('display.max_rows',300)\nsets={'chol':['HMGCR','HMGCS1','LDLR','INSIG1','SQLE','IDI1','FDFT1','DHCR7','SCD','FASN','SREBF1','SREBF2','MVD','LSS','CYP51A1','SC5D','STARD4','FDPS','MSMO1'],\n'MT':list(r[r.chr=='MT'].sym.dropna()),\n'p53':['CDKN1A','MDM2','BAX','GDF15','TP53I3','FAS','SESN1','RRM2B','ZMAT3','BBC3','PLK3','TNFRSF10B'],
== r11.json
{
  "id": "r11",
  "tool": "run_shell",
  "arguments": {
    "command": "cd $SHELDON_WORKSPACE; python3 - <<'E'\nimport pandas as pd, numpy as np\nt=pd.read_csv('norm_counts_TPM.tsv',sep='\\t',index_col=0); r=pd.read_pickle('.home/w/r.pkl')\nprint(t.sum()); print
... [7685 more chars in r16.json]
```
### r17 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "import json;d=json.load(open('$f'));print(d.get('command','')[:400]);print(str(d.get('output',d))[:1500])"; done 2>&1 | head -300
```
output:
```
== r1.json

{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -3 raw_counts.tsv | cut -c1-500; wc -l raw_counts.tsv; head -3 norm_counts_TPM.tsv | cut -c1-300; ls $SHELDON_RETRIEVALS | head'}, 'summary': "total 0\ndrwxr-xr-x 6 root root 192 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root root  62 Nov  2 01:27 gene_info.gz -> /work/sheldon/data/biomysterybench/problems/hb003/gene_info.gz\nlrwxr-xr-x 1 root root  69 Nov  2 01:27 norm_counts_TPM.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/norm_counts_TPM.tsv\nlrwxr-xr-x 1 root root  64 Nov  2 01:27 raw_counts.tsv -> /work/sheldon/data/biomysterybench/problems/hb003/raw_counts.tsv\nGeneID\tControl_1\tControl_2\tControl_3\tKO_1\tKO2\n100287102\t41\t43\t72\t21\t47\n653635\t369\t393\t449\t373\t398\n39377 raw_counts.tsv\nGeneID\tControl_1\tControl_2\tControl_3\tKO_1\tKO_2\n100287102\t2.718\t2.516\t3.851\t1.443\t2.947\n653635\t22.85\t21.47\t22.43\t23.93\t23.31\n\n[stderr]\nls: cannot access '/work/sheldon/runs/biomysterybench__sheldon__full__exp097__352a0fb062/retrievals/hb003': No such file or directory", 'ok': True, 'evidence': [{'command': 'cd $SHELDON_WORKSPACE; ls -la; head -3 raw_counts.tsv | cut -c1-500; wc -l raw_counts.tsv; head -3 norm_counts_TPM.tsv | cut -c1-300; ls $SHELDON_RETRIEVALS | head', 'exit': 0, 'truncated': False, 'changed': []}]}
== r10.json

{'id': 'r10', 'tool': 'run_shell', 
... [19097 more chars in r17.json]
```
### r18 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "
import json,sys;d=json.load(open('$f'));print(str(d.get('command',d))[:400]);print(str(d.get('output',''))[:1500])"; done
```
output:
```
== r1.json
{'id': 'r1', 'tool': 'run_shell', 'arguments': {'command': 'cd $SHELDON_WORKSPACE; ls -la; head -3 raw_counts.tsv | cut -c1-500; wc -l raw_counts.tsv; head -3 norm_counts_TPM.tsv | cut -c1-300; ls $SHELDON_RETRIEVALS | head'}, 'summary': "total 0\ndrwxr-xr-x 6 root root 192 Nov  2  2026 .\ndrwx------ 3 root root  60 Nov  2 01:27 ..\ndrwxr-xr-x 3 root root  96 Nov  2  2026 .home\nlrwxr-xr-x 1 root 

== r10.json
{'id': 'r10', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_WORKSPACE; python3 - <<'E'\nimport pandas as pd, numpy as np\nr=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')\npd.set_option('display.width',200); pd.set_option('display.max_rows',300)\nsets={'chol':['HMGCR','HMGCS1','LDLR','INSIG1','SQLE','IDI1','FDFT1','DHCR7','SCD','FASN','SREBF1','SREBF2','MVD','LSS',

== r11.json
{'id': 'r11', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_WORKSPACE; python3 - <<'E'\nimport pandas as pd, numpy as np\nt=pd.read_csv('norm_counts_TPM.tsv',sep='\\t',index_col=0); r=pd.read_pickle('.home/w/r.pkl')\nprint(t.sum()); print((t.index==r.index).all())\nL=(r.iloc[:,:5].div(t.replace(0,np.nan))).median(1)  # proportional to length*scale\nprint(L.describe())\nd=pd.read_pickl

== r12.json
{'id': 'r12', 'tool': 'run_shell', 'arguments': {'command': "cd $SHELDON_WORKSPACE; python3 - <<'E'\nimport pandas as pd, numpy as np\nr=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')\npd.set_option('display.width',200)\ng=['IT
... [5527 more chars in r18.json]
```
### r19 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for i in [2,6,10,12]:
    d=json.load(open(f'r{i}.json')); print('=====',i); print(d['summary'][:5000])
"; ls $SHELDON_WORKSPACE/.home/w
```
output:
```
===== 2
3889 32 7.5 0.257576
3641 26 6 0.259259
105374807 22.3333 5.5 0.278571
143425 30 8 0.290323
3851 31.3333 9 0.309278
284415 20.6667 6 0.323077
105376041 22 6.5 0.326087
107985054 33.3333 10.5 0.334951
101929340 38.3333 12.5 0.34322
643382 25 8 0.346154
255738 445.667 154 0.347015
101927774 23 7.5 0.354167
105375020 29.6667 10 0.358696
100506736 21.6667 7.5 0.375
56660 27 9.5 0.375
7100 21.3333 7.5 0.380597
57101 256.333 97.5 0.382772
105373974 52.6667 20 0.391304
2152 6988.67 2751.5 0.393796
1999 57 22 0.396552
3685 1065.67 422.5 0.397031
9340 21.3333 8 0.402985
10045 278 115 0.415771
105374118 23 9 0.416667
107986046 36 14.5 0.418919
#tax_id	GeneID	Symbol	LocusTag	Synonyms	dbXrefs	chromosome	map_location	description	type_of_gene	Symbol_from_nomenclature_authority	Full_name_from_nomenclature_authority	Nomenclature_status	Other_designations	Modification_date	Feature_type
===== 6
sym       lfc          t         p     mean     score
GeneID                                                                     
3213                HOXB3  0.463945  58.069719  0.000011     98.4  2.295989
144406            CFAP251 -0.687678 -54.277078  0.000014    180.8 -3.342739
57575              PCDH10  0.990486  52.448001  0.000015    104.4  4.770461
55818               KDM3A  0.340397  39.193239  0.000037   1148.8  1.510403
56172                ANKH  0.538817  39.042727  0.000037   1162.6  2.388129
23603              CORO1C -0.351817 -35.647416  0.000049   9607.2 -1.517684
25959           
... [10345 more chars in r19.json]
```
### r20 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.json'));print(d['arguments']['command'][-600:]);print(d['summary'][:2500])"; done; ls -la $SHELDON_WORKSPACE/.home/w
```
output:
```
== r2
cd $SHELDON_WORKSPACE; awk -F'\t' 'NR>1{c=($2+$3+$4)/3; k=($5+$6)/2; if(c>20) print $1, c, k, (k+1)/(c+1)}' raw_counts.tsv | sort -k4,4g | head -25 > /tmp/top.txt; cat /tmp/top.txt; zcat gene_info.gz | head -1
3889 32 7.5 0.257576
3641 26 6 0.259259
105374807 22.3333 5.5 0.278571
143425 30 8 0.290323
3851 31.3333 9 0.309278
284415 20.6667 6 0.323077
105376041 22 6.5 0.326087
107985054 33.3333 10.5 0.334951
101929340 38.3333 12.5 0.34322
643382 25 8 0.346154
255738 445.667 154 0.347015
101927774 23 7.5 0.354167
105375020 29.6667 10 0.358696
100506736 21.6667 7.5 0.375
56660 27 9.5 0.375
7100 21.3333 7.5 0.380597
57101 256.333 97.5 0.382772
105373974 52.6667 20 0.391304
2152 6988.67 2751.5 0.393796
1999 57 22 0.396552
3685 1065.67 422.5 0.397031
9340 21.3333 8 0.402985
10045 278 115 0.415771
105374118 23 9 0.416667
107986046 36 14.5 0.418919
#tax_id	GeneID	Symbol	LocusTag	Synonyms	dbXrefs	chromosome	map_location	description	type_of_gene	Symbol_from_nomenclature_authority	Full_name_from_nomenclature_authority	Nomenclature_status	Other_designations	Modification_date	Feature_type
== r3
cd $SHELDON_WORKSPACE; mkdir -p .home/w; zcat gene_info.gz | awk -F'\t' '$1==9606{print $2"\t"$3"\t"$7"\t"$10}' > .home/w/hs.tsv; wc -l .home/w/hs.tsv; awk 'NR==FNR{s[$2]=$0;next}{print $0, s[$1]}' .home/w/hs.tsv /tmp/top.txt | awk '{print $1,$2,$3,$4,$6,$7,$8}'
193673 .home/w/hs.tsv

[stderr]
awk: cannot open "/tmp/top.txt" (No such file or directory)
== r4
TPM.tsv',sep='\t',index_col=0)
r.co
... [18698 more chars in r20.json]
```
### r21 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2 r4 r6 r8 r9 r12; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:1500]);print('---');print(d['summary'][:3000])"; done; ls $SHELDON_WORKSPACE/.home/w
```
output:
```
== r2
cd $SHELDON_WORKSPACE; awk -F'\t' 'NR>1{c=($2+$3+$4)/3; k=($5+$6)/2; if(c>20) print $1, c, k, (k+1)/(c+1)}' raw_counts.tsv | sort -k4,4g | head -25 > /tmp/top.txt; cat /tmp/top.txt; zcat gene_info.gz | head -1
---
3889 32 7.5 0.257576
3641 26 6 0.259259
105374807 22.3333 5.5 0.278571
143425 30 8 0.290323
3851 31.3333 9 0.309278
284415 20.6667 6 0.323077
105376041 22 6.5 0.326087
107985054 33.3333 10.5 0.334951
101929340 38.3333 12.5 0.34322
643382 25 8 0.346154
255738 445.667 154 0.347015
101927774 23 7.5 0.354167
105375020 29.6667 10 0.358696
100506736 21.6667 7.5 0.375
56660 27 9.5 0.375
7100 21.3333 7.5 0.380597
57101 256.333 97.5 0.382772
105373974 52.6667 20 0.391304
2152 6988.67 2751.5 0.393796
1999 57 22 0.396552
3685 1065.67 422.5 0.397031
9340 21.3333 8 0.402985
10045 278 115 0.415771
105374118 23 9 0.416667
107986046 36 14.5 0.418919
#tax_id	GeneID	Symbol	LocusTag	Synonyms	dbXrefs	chromosome	map_location	description	type_of_gene	Symbol_from_nomenclature_authority	Full_name_from_nomenclature_authority	Nomenclature_status	Other_designations	Modification_date	Feature_type
== r4
cd $SHELDON_WORKSPACE; W=.home/w; python3 - <<'E'
import pandas as pd, numpy as np
W='.home/w/'
hs=pd.read_csv(W+'hs.tsv',sep='\t',header=None,names=['id','sym','chr','type']).set_index('id')
r=pd.read_csv('raw_counts.tsv',sep='\t',index_col=0)
t=pd.read_csv('norm_counts_TPM.tsv',sep='\t',index_col=0)
r.columns=t.columns
r=r.join(hs)
print(r.describe())
print(r.iloc[:,:5].sum())
cpm=r.iloc
... [16555 more chars in r21.json]
```
### r22 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r8 r9 r12; do echo "== $f"; python3 -c "
import json;d=json.load(open('$f.json'));print(d['arguments']['command'][:800]);print('---');print(d['summary'][:5000])"; done; ls $SHELDON_WORKSPACE/.home/w
```
output:
```
== r8
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
pd.set_option('display.width',200); pd.set_option('display.max_rows',300)
g=['EZH1','EZH2','SUZ12','EED','JARID2','AEBP2','MTF2','PHF1','PHF19','BMI1','PCGF1','PCGF2','PCGF3','PCGF5','PCGF6','RING1','RNF2','CBX2','CBX4','CBX6','CBX7','CBX8','PHC1','PHC2','KDM2B','BCOR','BAP1','ASXL1','ASXL2','KDM6B','DNMT1','DNMT3A','DNMT3B','UHRF1','SETDB1','TRIM28','ATRX','DAXX','SMCHD1','SPEN','HNRNPU','CTCF','EHMT1','EHMT2','KMT2A','KMT2C','NSD1','NSD2','SETD2','DOT1L','HDAC1','HDAC2','MBD3','CHD4','TET1','TET2','TET3','KDM5C','KDM5B','KDM1A','MGA','E2F6','L3MBTL2','YAF2','RYBP','HIRA','MORC2','MPHOSPH8','TASOR','PPHLN1','ZNF638','CHAF1A','SIRT6','LMNB1']
x=d[d.sy
---
sym     lfc       t       p     mean   score
GeneID                                                   
8726         EED -0.3071 -3.7107  0.0340   1094.2 -0.4509
7468        NSD2 -0.2455 -4.5392  0.0200   6572.8 -0.4170
1616        DAXX -0.2452 -8.8575  0.0030   3521.0 -0.6173
1786       DNMT1 -0.2112 -1.6263  0.2024   8489.6 -0.1466
26147      PHF19 -0.2069 -2.9996  0.0577   2800.8 -0.2564
4001       LMNB1 -0.1687 -2.7784  0.0691   4600.6 -0.1958
171023     ASXL1 -0.1544 -4.1295  0.0258   3387.4 -0.2454
2146        EZH2 -0.1284 -3.7522  0.0331   1927.2 -0.1901
29128      UHRF1 -0.1241 -1.8469  0.1619   3168.8 -0.0982
23028      KDM1A -0.0940 -2.8941  0.0628   3225.2 -0.1130
121536
... [11860 more chars in r22.json]
```
### r23 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json
for i in [11,12,7,8,9,5]:
    d=json.load(open(f'r{i}.json')); print('=====',i); print(d['summary'][:3500])
"
```
output:
```
===== 11
Control_1    1.000004e+06
Control_2    1.000003e+06
Control_3    1.000013e+06
KO_1         1.000003e+06
KO_2         1.000005e+06
dtype: float64
True
count    26490.000000
mean        40.030273
std         37.943132
min          0.440529
25%         15.209592
50%         29.808557
75%         53.095953
max       1128.526646
dtype: float64
count    13167.000000
mean        -0.152809
std          0.000178
min         -0.153925
25%         -0.152895
50%         -0.152811
75%         -0.152724
max         -0.151866
dtype: float64
               0      sym
GeneID                   
136647 -0.153925   MPLKIP
22864  -0.153741   R3HDM2
51160  -0.153709    VPS28
375133 -0.153697  PI4KAP2
6787   -0.153642     NEK4
84219  -0.153641    WDR24
51109  -0.153636    RDH11
91752  -0.153619  ZNF804A
2889   -0.153605  RAPGEF1
6015   -0.153603    RING1
80263  -0.152057   TRIM45
26273  -0.152055    FBXO3
79731  -0.152052    NARS2
54942  -0.152041  ABITRAM
5494   -0.152036    PPM1A
6635   -0.152031    SNRPE
440672 -0.152019   NUDT4B
150709 -0.152006    ANKAR
65005  -0.151996    MRPL9
6322   -0.151866    SCML1

[stderr]
<stdin>:4: Pandas4Warning: Starting with pandas version 4.0 all arguments of median will be keyword-only.
<stdin>:9: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
<stdin>:10: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
===== 12
Control_1  Control_2  Control_3    KO_1    KO_2      
... [15529 more chars in r23.json]
```
### r24 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); 
print(r.columns.tolist()[:12])
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
c=cpm.iloc[:,:3]; k=cpm.iloc[:,3:5]
# strict: both KO below min control
r['minC']=c.min(1); r['maxK']=k.max(1); r['ratio']=(k.max(1)+0.5)/(c.min(1)+0.5)
f=r[(c.mean(1)>3)]
pd.set_option('display.width',250)
x=f.sort_values('ratio').head(40)
print(pd.concat([cpm.loc[x.index].round(1),x[['sym','type' if 'type' in r.columns else 'chr','ratio']]],axis=1).to_string())
# near-zero in KO
z=r[(c.mean(1)>2)&(k.max(1)<0.3*c.min(1))]
print(z[['sym']].join(cpm.round(2)).to_string())
E
```
output:
```
['Control_1', 'Control_2', 'Control_3', 'KO_1', 'KO_2', 'sym', 'chr', 'type', 'c', 'k', 'lfc']
           Control_1  Control_2  Control_3   KO_1   KO_2           sym            type     ratio
GeneID                                                                                          
255738          18.0       19.9       19.3    5.9    8.7         PCSK9  protein-coding  0.497673
3685            43.5       51.4       42.2   18.5   21.8         ITGAV  protein-coding  0.522008
10045           13.1       11.8       11.1    5.2    5.8        SH2D3A  protein-coding  0.539574
10053           44.0       41.8       38.9   20.2   21.7         AP1M2  protein-coding  0.562751
101926978        7.9        8.9        8.1    4.2    4.2     LINC01111           ncRNA  0.564914
2152           260.3      340.8      293.5  113.6  148.3            F3  protein-coding  0.570743
1591             7.6        8.5        8.0    3.6    4.3       CYP24A1  protein-coding  0.586876
147372          41.1       43.9       39.4   20.1   23.1         CCBE1  protein-coding  0.592465
53405            9.9       11.3        9.8    5.2    5.8         CLIC5  protein-coding  0.607339
3689            26.1       26.1       24.6   13.6   14.8         ITGB2  protein-coding  0.609297
144406           9.6        9.5        9.7    5.5    5.6       CFAP251  protein-coding  0.613205
5137            61.0       60.8       59.2   33.9   37.3         PDE1C  protein-coding  0.633533
105370356        5.7        6.5        6.1    2
... [3387 more chars in r24.json]
```
### r25 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
print(r.columns.tolist())
# EED percentile among genes of similar expression
m=d['mean']; sub=d[(m>500)&(m<2500)]
print('n',len(sub),'EED lfc pct', (sub.lfc<=d.loc[8726,'lfc']).mean(), 'sd', sub.lfc.std())
print('frac genes with lfc<-0.31 & p<0.034:', ((sub.lfc<=-0.307)&(sub.p<=0.034)).mean())
print(cpm.loc[[8726,2146,23512,3685,255738,2152]].round(1).assign(sym=r.sym))
# derepression of silent genes
c=cpm.iloc[:,:3].mean(1); k=cpm.iloc[:,3:5].mean(1)
for th in [0.5,1]:
  s=(c<th)
  print('silent<',th,'n',s.sum(),'KO>5',((k>5)&s).sum(),'KO>2',((k>2)&s).sum(), ' reverse ctrl>2 when KO<th', ((k<th)&(c>2)).sum())
E
```
output:
```
['Control_1', 'Control_2', 'Control_3', 'KO_1', 'KO_2', 'sym', 'chr', 'type', 'c', 'k', 'lfc']
n 5750 EED lfc pct 0.03234782608695652 sd 0.1873077085295254
frac genes with lfc<-0.31 & p<0.034: 0.02034782608695652
        Control_1  Control_2  Control_3   KO_1   KO_2    sym
GeneID                                                      
8726         52.9       53.3       52.3   46.0   39.3    EED
2146         89.2       86.2       91.7   80.6   82.1   EZH2
23512       120.8      142.0      129.5  138.0  124.3  SUZ12
3685         43.5       51.4       42.2   18.5   21.8  ITGAV
255738       18.0       19.9       19.3    5.9    8.7  PCSK9
2152        260.3      340.8      293.5  113.6  148.3     F3
silent< 0.5 n 23314 KO>5 0 KO>2 0  reverse ctrl>2 when KO<th 0
silent< 1 n 24726 KO>5 1 KO>2 36  reverse ctrl>2 when KO<th 1

[stderr]
<stdin>:11: Pandas4Warning: Starting with pandas version 4.0 all arguments of mean will be keyword-only.
```
### r26 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
from scipy import stats
r=pd.read_pickle('.home/w/r.pkl')
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6; l=np.log2(cpm+0.5)
keep=X.mean(1)>100
d=pd.DataFrame({'sym':r.sym,'type':r.type,'lfc':l.iloc[:,3:5].mean(1)-l.iloc[:,:3].mean(1),
 'maxKO_minC':l.iloc[:,3:5].max(1)-l.iloc[:,:3].min(1),'mean':X.mean(1)})
d['p']=stats.ttest_ind(l.iloc[:,3:5],l.iloc[:,:3],axis=1)[1]
dk=d[keep]
print(dk.sort_values('lfc').head(30).to_string())
print('rank of PCSK9 among down', (dk.lfc< dk.loc[255738,'lfc']).sum()+1, 'of', len(dk))
print(dk.sort_values('lfc').tail(15).to_string())
d.to_pickle('.home/w/d2.pkl')
E
```
output:
```
sym            type       lfc  maxKO_minC    mean         p
GeneID                                                                         
255738            PCSK9  protein-coding -1.345163   -1.006731   329.0  0.006689
57101              ANO2  protein-coding -1.270340   -0.613152   192.8  0.061331
2152                 F3  protein-coding -1.187722   -0.809087  5293.8  0.010014
3685              ITGAV  protein-coding -1.160213   -0.937855   808.4  0.003779
10045            SH2D3A  protein-coding -1.057397   -0.890107   212.8  0.001806
57574           MARCHF4  protein-coding -1.020012   -0.489373   283.0  0.036115
2202             EFEMP1  protein-coding -1.011493   -0.211605   435.0  0.116087
105370356  LOC105370356           ncRNA -0.995444   -0.643650   109.2  0.017081
9699              RIMS2  protein-coding -0.978871   -0.616993   581.8  0.013945
10053             AP1M2  protein-coding -0.971742   -0.829431   754.4  0.001010
1591            CYP24A1  protein-coding -0.949604   -0.768872   145.8  0.002458
147372            CCBE1  protein-coding -0.926711   -0.755199   761.2  0.002254
1906               EDN1  protein-coding -0.907325   -0.614266  1275.8  0.012727
9388               LIPG  protein-coding -0.898649   -0.433764   149.6  0.054677
101926978     LINC01111           ncRNA -0.898002   -0.823898   151.4  0.000892
53405             CLIC5  protein-coding -0.857975   -0.719426   190.4  0.003225
4648              MYO7B  protein-coding -0.851085   -0.603714   145.6  0.018047

... [2316 more chars in r26.json]
```
### r27 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
c=cpm.iloc[:,:3]; k=cpm.iloc[:,3:5]
r['ratio']=(k.min(axis=1)+0.5)/(c.max(axis=1)+0.5)
f=r[(k.mean(axis=1)>3)]
pd.set_option('display.width',250)
x=f.sort_values('ratio',ascending=False).head(40)
print(pd.concat([cpm.loc[x.index].round(1),x[['sym','type','ratio']]],axis=1).to_string())
g=['YAP1','WWTR1','TEAD1','TEAD2','TEAD3','TEAD4','PTK2','ITGAV','ITGB1','ITGB5','ITGB3','ITGA5','ITGA3','ITGA6','ITGA2','TLN1','VCL','PXN','ROCK1','RHOA','SRF','MRTFA','MRTFB','PCSK9','SREBF2','LDLR','HNF1A','LIN28B']
print(r[r.sym.isin(g)][['sym']].join(cpm.round(1)).to_string())
E
```
output:
```
Control_1  Control_2  Control_3    KO_1    KO_2       sym            type     ratio
GeneID                                                                                     
389421        6.0        6.1        5.1    20.8    16.9    LIN28B  protein-coding  2.639277
51299         1.8        2.0        1.9     5.7     6.3      NRN1  protein-coding  2.463721
55117         5.8        4.6        4.9    15.0    15.0   SLC6A15  protein-coding  2.446589
1690          2.2        2.1        2.2     6.8     6.1      COCH  protein-coding  2.424602
1470         76.9       80.1       97.4   278.5   232.0      CST2  protein-coding  2.374724
221002        1.2        1.4        1.3     3.8     3.9  RASGEF1A  protein-coding  2.341038
2290          2.5        2.0        2.2     7.8     6.4     FOXG1  protein-coding  2.320693
4036          1.7        1.6        1.9     5.1     5.0      LRP2  protein-coding  2.297787
85416         3.4        2.6        3.6     8.9     8.8      ZIC5  protein-coding  2.274524
2324          3.3        2.7        3.5     8.6     9.3      FLT4  protein-coding  2.265955
1469        652.7      732.5      805.5  2383.1  1821.8      CST1  protein-coding  2.261037
56963         2.3        1.9        1.9     6.1     5.8      RGMA  protein-coding  2.259616
1472        208.2      222.5      246.0   690.5   555.5      CST4  protein-coding  2.255698
27443         1.4        1.4        1.1     4.7     3.7     CECR2  protein-coding  2.231768
2619          2.9        2.4        
... [4215 more chars in r27.json]
```
### r28 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
d=pd.read_pickle('.home/w/d2.pkl'); r=pd.read_pickle('.home/w/r.pkl')
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6; l=np.log2(cpm+0.5)
s2=['HMGCS1','HMGCR','MVK','PMVK','MVD','IDI1','FDPS','FDFT1','SQLE','LSS','CYP51A1','TM7SF2','MSMO1','NSDHL','HSD17B7','EBP','SC5D','DHCR7','DHCR24','LDLR','INSIG1','STARD4','ACAT2','NPC1','NPC2','SREBF2','TMEM97','MYLIP','ABCA1','ABCG1','NR1H2','NR1H3','LPL','SCD','FASN','ACACA','ELOVL6','ACSS2','FADS1','FADS2','ACLY','PCSK9','HMGCS2','SREBF1','LRP1','VLDLR','SOAT1','CH25H','CYP27A1']
x=d[d.sym.isin(s2)].copy()
idx=x.index
z=l.loc[idx].sub(l.loc[idx].iloc[:,:3].mean(1),axis=0)
x=x.join(z.round(2))
pd.set_option('display.width',250)
print(x.sort_values('lfc')[['sym','lfc','p','mean','Control_1','Control_2','Control_3','KO_1','KO_2']].to_string())
core=['HMGCS1','HMGCR','MVK','PMVK','MVD','IDI1','FDPS','FDFT1','SQLE','LSS','CYP51A1','TM7SF2','MSMO1','NSDHL','HSD17B7','EBP','SC5D','DHCR7','DHCR24','LDLR','INSIG1','STARD4','ACAT2']
c=x[x.sym.isin(core)]
print('core n',len(c),'median',c.lfc.median(),'mean',c.lfc.mean(),'frac<0',(c.lfc<0).mean())
# background distribution of medians of random 23 well-expressed genes
bg=d[(d['mean']>300)]
import random
meds=[bg.lfc.sample(len(c),random_state=i).median() for i in range(5000)]
print('bg median of medians',np.median(meds),'p(<=obs)',np.mean(np.array(meds)<=c.lfc.median()))
print('bg global median lfc',bg.lfc.median(), 'sd', bg.lfc.std())
# LXR targets (up if cholesterol accumulates)
print(x[x.sym.isin(['ABCA1','ABCG1','MYLIP','NR1H3','SREBF1'])][['sym','lfc','p','mean']])
E
```
output:
```
sym       lfc         p     mean  Control_1  Control_2  Control_3  KO_1  KO_2
GeneID                                                                                   
255738    PCSK9 -1.345163  0.006689    329.0      -0.08       0.06       0.02 -1.60 -1.09
1718     DHCR24 -0.545333  0.013946   9231.4      -0.00       0.04      -0.04 -0.68 -0.41
9415      FADS2 -0.513231  0.005518   4954.4       0.08       0.01      -0.09 -0.55 -0.48
4864       NPC1 -0.417831  0.080371   2616.8      -0.08       0.08       0.00 -0.62 -0.22
39        ACAT2 -0.411305  0.000418   2593.8       0.02      -0.02      -0.01 -0.43 -0.39
6319        SCD -0.395352  0.028327  12780.0       0.07       0.03      -0.10 -0.49 -0.30
4598        MVK -0.384265  0.043393    625.0       0.15      -0.14      -0.01 -0.44 -0.33
6307      MSMO1 -0.376781  0.085959    960.0      -0.01       0.20      -0.19 -0.35 -0.40
3949       LDLR -0.371320  0.043969   4842.0      -0.04       0.04       0.00 -0.52 -0.23
4047        LSS -0.347034  0.084349   1167.6       0.20      -0.12      -0.08 -0.40 -0.30
6646      SOAT1 -0.339995  0.115607   1691.2      -0.19       0.16       0.03 -0.45 -0.23
2224       FDPS -0.339302  0.000739   1991.6       0.03      -0.03       0.00 -0.34 -0.34
3992      FADS1 -0.328280  0.014219   5809.2       0.07       0.03      -0.10 -0.33 -0.33
1717      DHCR7 -0.328108  0.021830   1654.8       0.07      -0.09       0.02 -0.39 -0.27
3638     INSIG1 -0.273177  0.069092   1691.0       0.08       0.07      
... [3585 more chars in r28.json]
```
### r29 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
g=['EZH2','EZH1','EED','SUZ12','JARID2','AEBP2','MTF2','PHF1','PHF19','EPOP','RBBP4','RBBP7','RING1','RNF2','PCGF1','PCGF2','PCGF3','PCGF4','BMI1','PCGF5','PCGF6','CBX2','CBX4','CBX6','CBX7','CBX8','PHC1','PHC2','PHC3','KDM2B','BCOR','BCORL1','RYBP','YAF2','L3MBTL2','E2F6','MGA','MAX','ASXL1','ASXL2','BAP1','KDM6A','KDM6B','DNMT1','DNMT3A','DNMT3B','DAXX','ATRX','H3-3A','H3-3B','SETDB1','TRIM28','EHMT2','EHMT1','KMT2A','KMT2D','KMT2C','NSD1','NSD2','SETD2','DOT1L','CHD4','MBD3','SMARCA4','ARID1A','ARID1B','ARID2','SMARCB1','CTCF','EPC1','KAT6A','BRD4','UHRF1','TET1','TET2','TET3','ZFP57','SIRT6']
x=r[r.sym.isin(g)][['sym']].join(cpm.round(1))
x['lfc']=np.log2((cpm.loc[x.index].iloc[:,3:5].mean(axis=1)+1)/(cpm.loc[x.index].iloc[:,:3].mean(axis=1)+1)).round(2)
print(x.sort_values('lfc').to_string())
E
```
output:
```
sym  Control_1  Control_2  Control_3   KO_1   KO_2   lfc
GeneID                                                                 
8726           EED       52.9       53.3       52.3   46.0   39.3 -0.30
1616          DAXX      166.1      165.1      170.4  138.2  143.7 -0.25
7468          NSD2      319.0      296.3      322.3  268.9  257.8 -0.25
26147        PHF19      137.7      122.5      136.2  114.3  113.9 -0.21
1786         DNMT1      422.8      351.9      426.6  326.5  363.3 -0.21
171023       ASXL1      151.8      162.7      157.8  142.0  140.6 -0.15
2146          EZH2       89.2       86.2       91.7   80.6   82.1 -0.13
29128        UHRF1      152.6      136.3      150.5  132.3  135.9 -0.13
100170841     EPOP       62.6       50.9       54.5   53.2   49.4 -0.12
121536       AEBP2       32.9       28.5       32.9   30.4   28.4 -0.10
7703         PCGF2       66.5       52.1       58.9   52.2   58.7 -0.09
84108        PCGF6       47.5       50.1       47.7   47.0   44.4 -0.08
1788        DNMT3A       21.3       22.0       21.7   20.7   20.7 -0.07
1789        DNMT3B       21.7       22.0       20.6   19.3   21.9 -0.06
3021         H3-3B      691.0      731.4      703.2  700.9  662.4 -0.06
8289        ARID1A       87.0       70.1       72.7   72.0   76.8 -0.04
6597       SMARCA4      298.4      248.4      293.1  252.9  296.8 -0.03
10155       TRIM28      469.8      439.4      514.9  436.9  492.8 -0.03
84759        PCGF1       19.5       17.9       18.7   21.6   15.3 -0.02
109
... [4172 more chars in r29.json]
```
### r30 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
d=pd.read_pickle('.home/w/d2.pkl')
pd.set_option('display.width',250)
g=['SCAP','MBTPS1','MBTPS2','INSIG2','LDLRAP1','SORT1','IDOL','APOB','APOE','ALB','APOA1','TTR','HNF4A','CCN1','CCN2','ANKRD1','AMOTL2','CTGF','AXL','SERPINE1','LATS2','TEAD1','YAP1','ITGB3','FN1','VTN','PTK2','CRIM1','NUAK2','F2R','F7','TFPI','PROCR']
print(d[d.sym.isin(g)][['sym','lfc','p','mean']].sort_values('lfc').round(3).to_string())
E
```
output:
```
sym    lfc      p     mean
GeneID                                 
27063     ANKRD1 -0.754  0.017   6515.0
3491        CCN1 -0.696  0.006  16589.2
558          AXL -0.549  0.000  16165.4
51232      CRIM1 -0.527  0.009   7820.4
81788      NUAK2 -0.490  0.080     64.0
5054    SERPINE1 -0.345  0.044   3526.4
10544      PROCR -0.314  0.088    833.2
51421     AMOTL2 -0.278  0.082   3104.6
1490        CCN2 -0.216  0.293  16630.4
7035        TFPI -0.171  0.338   2757.6
5747        PTK2 -0.165  0.020   4387.8
2149         F2R -0.158  0.286   1578.6
6272       SORT1 -0.137  0.156   2515.6
26524      LATS2 -0.125  0.183    803.2
26119    LDLRAP1 -0.111  0.192    749.0
7003       TEAD1 -0.099  0.111   2921.8
51141     INSIG2 -0.085  0.549    755.6
10413       YAP1 -0.050  0.177   5528.6
213          ALB -0.039  0.495      0.2
22937       SCAP -0.006  0.886   2000.4
2155          F7  0.000    NaN      0.0
7276         TTR  0.000    NaN      0.0
3172       HNF4A  0.122  0.272      0.4
8720      MBTPS1  0.125  0.233   2448.2
338         APOB  0.131  0.272      0.4
7448         VTN  0.152  0.379      0.8
2335         FN1  0.164  0.378   3609.2
51360     MBTPS2  0.324  0.029    373.0
348         APOE  0.578  0.121    276.2
3690       ITGB3  0.825  0.071    188.6
335        APOA1  1.197  0.017     77.0
```
### r31 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np, re
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
c=cpm.iloc[:,:3].mean(axis=1); k=cpm.iloc[:,3:5].mean(axis=1)
lfc=np.log2((k+1)/(c+1))
keep=(c+k)/2>2
pat=re.compile(r'^(HOX|DLX|ZIC|FOX[A-G]|PAX|SIX|LHX|NKX|TBX|IRX|GATA|HAND|MSX|EN[12]$|OTX|GSC|PITX|SOX[1-3]|SOX1[147]|SOX21|NEUROG|NEUROD|ASCL|POU[34]|BARX|BARHL|VAX|EMX|GBX|SHOX|ONECUT|ISL|SIM[12]|WT1|TLX|LMX|DMRT|EBF|HMX|NR2F|SALL|FEZF|SP[89]$|TFAP2|SATB2|CDX|EVX|MNX|PHOX|ALX|PRRX|TWIST|SHH|WNT|FGF\d|BMP\d|GDNF|NKX)')
dev=np.array([bool(pat.match(str(s))) for s in r.sym])
L=lfc[keep]; D=dev[keep.values]
print('dev n',D.sum(),'median lfc dev',L[D].median().round(3),'bg',L[~D].median().round(3))
print('frac dev up>0.5', (L[D]>0.5).mean().round(3),'down<-0.5',(L[D]<-0.5).mean().round(3))
print('bg up>0.5', (L[~D]>0.5).mean().round(3),'down<-0.5',(L[~D]<-0.5).mean().round(3))
# count of up vs down genes
for t in [0.5,0.8,1.0]: print(t,'up',(L>t).sum(),'down',(L<-t).sum())
s=r.sym[keep]
print(pd.DataFrame({'sym':s[D],'c':c[keep][D].round(1),'k':k[keep][D].round(1),'lfc':L[D].round(2)}).sort_values('lfc').to_string())
E
```
output:
```
dev n 125 median lfc dev 0.321 bg 0.03
frac dev up>0.5 0.392 down<-0.5 0.008
bg up>0.5 0.039 down<-0.5 0.011
0.5 up 566 down 153
0.8 up 229 down 18
1.0 up 124 down 5
                    sym      c      k   lfc
GeneID                                     
2246               FGF1   21.8   13.2 -0.68
2258              FGF13   48.5   38.7 -0.32
154860        FEZF1-AS1    6.1    4.8 -0.29
55589             BMP2K   52.3   42.6 -0.29
579              NKX3-2    4.4    3.5 -0.27
5083               PAX9    3.2    2.5 -0.23
81029             WNT5B   21.4   18.1 -0.23
654                BMP6   18.6   16.0 -0.21
3231              HOXD1    3.9    3.2 -0.21
339488           TFAP2E    4.8    4.0 -0.21
652                BMP4  104.0   91.3 -0.19
389549            FEZF1    8.6    7.6 -0.14
654433         PAX8-AS1   27.2   25.0 -0.12
286257             PAXX   35.3   32.7 -0.11
202781        PAXIP1-DT    4.6    4.2 -0.11
7473               WNT3    4.7    4.3 -0.10
2250               FGF5   80.4   74.7 -0.10
7477              WNT7B   25.4   23.8 -0.09
84793         FOXD2-AS1    2.7    2.5 -0.09
4825             NKX6-1    3.1    2.9 -0.09
100996485     PITX1-AS1   43.3   41.6 -0.06
257                ALX3    2.9    2.8 -0.05
3219              HOXB9   55.2   53.5 -0.04
84504            NKX6-2    9.6    9.4 -0.04
3233              HOXD4   13.2   13.1 -0.01
100996301     FOXD3-AS1    6.0    5.9 -0.01
89884              LHX4    3.3    3.3 -0.00
4824             NKX3-1    9.3    9.2 -0.00
3222          
... [4253 more chars in r31.json]
```
### r32 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
d=pd.read_pickle('.home/w/d2.pkl'); r=pd.read_pickle('.home/w/r.pkl')
X=r.iloc[:,:5]; cpm=(X/X.sum()*1e6).round(1)
g=['XIST','RPS4Y1','DDX3Y','UTY','VIM','CDH1','KRT8','KRT18','KRT19','EGFR','CST1','AXL','ALB','APOB','PCSK9','LDLR','SQLE','HMGCS1']
print(cpm.join(r.sym)[r.sym.isin(g)].to_string())
print(X.sum())
E
```
output:
```
Control_1  Control_2  Control_3    KO_1    KO_2     sym
GeneID                                                         
255738       18.0       19.9       19.3     5.9     8.7   PCSK9
338           0.0        0.0        0.0     0.1     0.0    APOB
213           0.0        0.0        0.0     0.0     0.0     ALB
3157         49.9       54.5       49.5    54.5    50.0  HMGCS1
1956        240.4      240.4      254.6   195.9   217.4    EGFR
6713         36.5       35.3       33.5    43.6    43.9    SQLE
7431       3095.5     3333.8     3476.7  2851.8  3085.8     VIM
3856        355.2      379.7      351.6   252.1   292.2    KRT8
3875        329.9      323.8      365.7   238.7   282.8   KRT18
999           0.1        0.3        0.3     0.2     1.0    CDH1
3880        276.6      225.9      218.7   224.5   256.3   KRT19
3949        229.7      241.9      236.2   164.9   201.4    LDLR
558         832.5      835.5      795.3   553.5   568.2     AXL
1469        652.7      732.5      805.5  2383.1  1821.8    CST1
7503         18.8       28.8       46.5   110.3    81.8    XIST
6192          0.1        0.0        0.0     0.0     0.0  RPS4Y1
8653          0.2        0.0        0.0     0.0     0.0   DDX3Y
7404          0.0        0.0        0.0     0.0     0.0     UTY
Control_1    20798913
Control_2    23650294
Control_3    25523288
KO_1         20062235
KO_2         21729535
dtype: int64
```
### r33 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np, re
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
c=cpm.iloc[:,:3].mean(axis=1); k=cpm.iloc[:,3:5].mean(axis=1)
lfc=np.log2((k+1)/(c+1))
pc=(r.type=='protein-coding')
pat=re.compile(r'^(HOX|DLX|ZIC|FOX[A-G]|PAX\d|SIX|LHX|NKX|TBX|IRX|GATA\d|HAND|MSX|EN[12]$|OTX|GSC|PITX|SOX|NEUROG|NEUROD|ASCL|POU[34]|BARX|BARHL|VAX|EMX|GBX|SHOX|ONECUT|ISL|SIM[12]|WT1|TLX|LMX|DMRT|EBF|HMX|NR2F|SALL|FEZF|TFAP2|SATB2|CDX|EVX|MNX|PHOX|ALX|PRRX|TWIST)')
dev=np.array([bool(pat.match(str(s))) for s in r.sym])
for lo,hi in [(1,3),(3,10),(10,50),(50,1e6)]:
  m=pc&(c>=lo)&(c<hi)
  print(lo,hi,'dev n',(m&dev).sum(),'dev med',lfc[m&dev].median().round(2),'frac>0.5',(lfc[m&dev]>0.5).mean().round(2),'| bg n',(m&~dev).sum(),'med',lfc[m&~dev].median().round(2),'frac>0.5',(lfc[m&~dev]>0.5).mean().round(2))
print(r.loc[[8726,3685,2146,23512]][['sym','Control_1','Control_2','Control_3','KO_1','KO_2']])
E
```
output:
```
1 3 dev n 52 dev med 0.56 frac>0.5 0.6 | bg n 1162 med 0.17 frac>0.5 0.2
3 10 dev n 36 dev med 0.5 frac>0.5 0.5 | bg n 1833 med 0.13 frac>0.5 0.1
10 50 dev n 12 dev med 0.22 frac>0.5 0.0 | bg n 5005 med 0.05 frac>0.5 0.02
50 1000000.0 dev n 11 dev med 0.09 frac>0.5 0.18 | bg n 4531 med -0.03 frac>0.5 0.01
          sym  Control_1  Control_2  Control_3  KO_1  KO_2
GeneID                                                    
8726      EED       1100       1260       1335   922   854
3685    ITGAV        905       1216       1076   372   473
2146     EZH2       1855       2039       2341  1618  1783
23512   SUZ12       2513       3358       3304  2769  2700
```
### r34 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls; for f in r1[6-9].json r2*.json; do [ -f $f ] && python3 -c "import json;d=json.load(open('$f'));print(d['id'],d['arguments']['command'][:120].replace('\n',' '))"; done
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
r4.json
r5.json
r6.json
r7.json
r8.json
r9.json
r16 cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; head -c 600 $f; echo; done
r17 cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c "import json;d=json.load(open('$f'));print(d.get('
r18 cd $SHELDON_RETRIEVALS; for f in r*.json; do echo "== $f"; python3 -c " import json,sys;d=json.load(open('$f'));print(st
r19 cd $SHELDON_RETRIEVALS; python3 -c " import json for i in [2,6,10,12]:     d=json.load(open(f'r{i}.json')); print('=====
r2 cd $SHELDON_WORKSPACE; awk -F'\t' 'NR>1{c=($2+$3+$4)/3; k=($5+$6)/2; if(c>20) print $1, c, k, (k+1)/(c+1)}' raw_counts.t
r20 cd $SHELDON_RETRIEVALS; for f in r2 r3 r4 r5 r6 r7 r8 r9; do echo "== $f"; python3 -c "import json;d=json.load(open('$f.
r21 cd $SHELDON_RETRIEVALS; for f in r2 r4 r6 r8 r9 r12; do echo "== $f"; python3 -c " import json;d=json.load(open('$f.json
r22 cd $SHELDON_RETRIEVALS; for f in r8 r9 r12; do echo "== $f"; python3 -c " import json;d=json.load(open('$f.json'));print
r23 cd $SHELDON_RETRIEVALS; python3 -c " import json for i in [11,12,7,8,9,5]:     d=json.load(open(f'r{i}.json')); print('=
r24 cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl');  print(r.col
... [624 more chars in r34.json]
```
### r35 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r2[4-9] r3[0-3]; do python3 -c "import json;d=json.load(open('$f.json'));c=d['arguments']['command'];print(d['id'],'|', 'X.mean(1)>100' in c, 's2=[' in c, 'SCAP' in c, 'RPS4Y1' in c, '|', d['summary'][:80].replace('\n',' '))"; done
```
output:
```
[stderr]
Traceback (most recent call last):
  File "<string>", line 1, in <module>
FileNotFoundError: [Errno 2] No such file or directory: 'r2[4-9].json'
Traceback (most recent call last):
  File "<string>", line 1, in <module>
FileNotFoundError: [Errno 2] No such file or directory: 'r3[0-3].json'
```
### r36 (ok=True)
```
cd $SHELDON_WORKSPACE; zcat gene_info.gz | awk -F'\t' '$1==9606{print $2"\t"$3"\t"$9}' > .home/w/desc.tsv; python3 - <<'E'
import pandas as pd, numpy as np
from scipy import stats
d=pd.read_pickle('.home/w/d.pkl')
de=pd.read_csv('.home/w/desc.tsv',sep='\t',header=None,names=['id','sym','desc'],index_col=0,quoting=3)
d=d.join(de['desc'])
print('genes tested',len(d),'median lfc all',d.lfc.median())
sets={'homeobox':d.desc.str.contains('homeobox',case=False,na=False),
 'HOX':d.sym.str.match(r'^HOX[ABCD]\d+$',na=False),
 'devTF':d.sym.str.match(r'^(HOX|PAX|DLX|LHX|NKX|SOX|FOX|TBX|SIX|IRX|GATA|HAND|MSX|EN[12]$|WNT|ZIC|POU|ONECUT|SIM|BARX|BARHL|GSC|OTX|EMX|VAX|NEURO|OLIG|ASCL|TLX)',na=False)}
up=(d.lfc>0.5)&(d.p<0.05); dn=(d.lfc<-0.5)&(d.p<0.05)
print('n up',up.sum(),'n dn',dn.sum())
for n,s in sets.items():
    a=(s&up).sum(); b=(s&dn).sum()
    t=[[a,up.sum()-a],[s.sum()-a,len(d)-up.sum()-s.sum()+a]]
    print(n,'size',s.sum(),'median lfc',round(d.lfc[s].median(),3),'in up',a,'in dn',b,'up OR,p',stats.fisher_exact(t), 'MWU p',stats.mannwhitneyu(d.lfc[s],d.lfc[~s]).pvalue)
print(d[sets['HOX']].sort_values('lfc')[['sym','lfc','p','mean']].round(3).to_string())
E
```
output:
```
genes tested 14211 median lfc all 0.03486670680447013
n up 511 n dn 120
homeobox size 105 median lfc 0.267 in up 33 in dn 0 up OR,p SignificanceResult(statistic=np.float64(13.067294281729428), pvalue=np.float64(1.4635701149918928e-22)) MWU p 5.981248678786523e-18
HOX size 28 median lfc 0.773 in up 17 in dn 0 up OR,p SignificanceResult(statistic=np.float64(42.82535885167464), pvalue=np.float64(3.2220121532733333e-18)) MWU p 1.5092747558809936e-11
devTF size 138 median lfc 0.283 in up 43 in dn 0 up OR,p SignificanceResult(statistic=np.float64(13.158232118758434), pvalue=np.float64(6.680160227924342e-29)) MWU p 1.3674717877337735e-20
           sym    lfc      p    mean
GeneID                              
3231     HOXD1 -0.210  0.155    82.2
3219     HOXB9 -0.039  0.737  1214.6
3233     HOXD4 -0.008  0.935   293.2
3222     HOXC5  0.003  0.982    88.6
3223     HOXC6  0.176  0.294   131.6
3224     HOXC8  0.213  0.317    41.0
3232     HOXD3  0.290  0.250    48.6
3215     HOXB5  0.388  0.043    31.0
3213     HOXB3  0.464  0.000    98.4
3225     HOXC9  0.502  0.017    67.0
3229    HOXC13  0.511  0.009    37.6
3217     HOXB7  0.600  0.021    78.8
3218     HOXB8  0.632  0.008   106.4
10481   HOXB13  0.689  0.040    31.0
3216     HOXB6  0.857  0.021   132.0
3198     HOXA1  0.866  0.022    34.6
3236    HOXD10  0.913  0.073    42.2
3226    HOXC10  0.941  0.057    59.0
3212     HOXB2  1.028  0.004    43.4
3237    HOXD11  1.035  0.014    76.4
3221     HOXC4  1.073  0.023    83.0
3207    HO
... [248 more chars in r36.json]
```
### r37 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np, re
from scipy import stats
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
l=np.log2(cpm+1); c=l.iloc[:,:3].mean(axis=1)
pat=re.compile(r'^(HOX|DLX|ZIC|FOX[A-G]|PAX\d|SIX|LHX|NKX|TBX|IRX|GATA\d|HAND|MSX|EN[12]$|OTX|GSC|PITX|SOX|NEUROG|NEUROD|ASCL|POU[34]|BARX|BARHL|VAX|EMX|GBX|SHOX|ONECUT|ISL|SIM[12]|WT1|TLX|LMX|DMRT|EBF|HMX|NR2F|SALL|FEZF|TFAP2|SATB2|CDX|EVX|MNX|PHOX|ALX|PRRX|TWIST)')
dev=pd.Series([bool(pat.match(str(s))) for s in r.sym],index=r.index)
m=dev&(cpm.iloc[:,:3].mean(axis=1)>1)&(r.type=='protein-coding')
yap=r.sym.isin(['CCN1','ANKRD1','F3','EDN1','WWC1','AXL','DKK1','AJUBA','AMOTL2','CCN2','SERPINE1','LATS2','NUAK2','CRIM1'])
for s in ['KO_1','KO_2']:
  d=l[s]-c
  print(s,'dev-up median',d[m].median().round(3),'YAP med',d[yap].median().round(3),'ITGAV',d[3685].round(3),'EED',d[8726].round(3),'PCSK9',d[255738].round(3))
# rank of genes by t
keep=X.mean(axis=1)>30
t,p=stats.ttest_ind(l[keep].iloc[:,3:5],l[keep].iloc[:,:3],axis=1)
T=pd.Series(t,index=l[keep].index).sort_values()
print('rank ITGAV',list(T.index).index(3685),'EED',list(T.index).index(8726),'of',len(T))
print(pd.DataFrame({'sym':r.sym[T.index[:30]],'t':T[:30].round(1),'lfc':(l.loc[T.index[:30]].iloc[:,3:5].mean(axis=1)-c[T.index[:30]]).round(2)}).to_string())
E
```
output:
```
KO_1 dev-up median 0.406 YAP med -0.602 ITGAV -1.251 EED -0.197 PCSK9 -1.532
KO_2 dev-up median 0.472 YAP med -0.471 ITGAV -1.031 EED -0.417 PCSK9 -1.047
rank ITGAV 112 EED 726 of 14211
                 sym     t   lfc
GeneID                          
144406       CFAP251 -54.3 -0.69
23603         CORO1C -35.6 -0.35
58472           SQOR -27.7 -0.32
23243        ANKRD28 -26.8 -0.19
7533           YWHAH -25.8 -0.21
11124           FAF1 -22.7 -0.15
84908        FAM136A -21.6 -0.24
6675            UAP1 -21.0 -0.44
8444           DYRK3 -19.4 -0.27
51316          PLAC8 -18.4 -0.66
39             ACAT2 -17.3 -0.41
558              AXL -16.8 -0.55
9711           RUBCN -16.4 -0.11
152519        NIPAL1 -16.1 -0.42
8727         CTNNAL1 -15.6 -0.48
55536         CDCA7L -15.4 -0.35
55268         ECHDC2 -15.3 -0.21
4257           MGST1 -14.9 -0.22
10969       EBNA1BP2 -14.6 -0.42
3689           ITGB2 -14.5 -0.81
169792         GLIS3 -14.3 -0.51
2224            FDPS -14.3 -0.34
100288181     LNCOC1 -14.1 -0.39
9060          PAPSS2 -14.1 -0.52
5137           PDE1C -14.0 -0.75
79858          NEK11 -14.0 -0.39
1305         COL13A1 -13.7 -0.16
64236         PDLIM2 -13.6 -0.58
28985          MCTS1 -13.4 -0.20
101926978  LINC01111 -13.2 -0.83
```
### r38 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in r24 r25 r26 r27 r28 r29 r30 r31 r32 r33 r34 r35; do [ -f $f.json ] && python3 -c "import json;d=json.load(open('$f.json'));c=d['arguments']['command'];print(d['id'],'|', 'X.mean(1)>100' in c, 's2=[' in c, 'SCAP' in c, 'RPS4Y1' in c, '|', d['summary'][:80].replace('\n',' '))"; done
```
output:
```
r24 | False False False False | ['Control_1', 'Control_2', 'Control_3', 'KO_1', 'KO_2', 'sym', 'chr', 'type', 'c
r25 | False False False False | ['Control_1', 'Control_2', 'Control_3', 'KO_1', 'KO_2', 'sym', 'chr', 'type', 'c
r26 | True False False False | sym            type       lfc  maxKO_minC    mean         p GeneID              
r27 | False False False False | Control_1  Control_2  Control_3    KO_1    KO_2       sym            type     ra
r28 | False True False False | sym       lfc         p     mean  Control_1  Control_2  Control_3  KO_1  KO_2 Ge
r29 | False False False False | sym  Control_1  Control_2  Control_3   KO_1   KO_2   lfc GeneID                 
r30 | False False True False | sym    lfc      p     mean GeneID                                  27063     ANK
r31 | False False False False | dev n 125 median lfc dev 0.321 bg 0.03 frac dev up>0.5 0.392 down<-0.5 0.008 bg 
r32 | False False False True | Control_1  Control_2  Control_3    KO_1    KO_2     sym GeneID                  
r33 | False False False False | 1 3 dev n 52 dev med 0.56 frac>0.5 0.6 | bg n 1162 med 0.17 frac>0.5 0.2 3 10 de
r34 | False False False False | r1.json r10.json r11.json r12.json r13.json r14.json r15.json r16.json r17.json 
r35 | True True True True | [stderr] Traceback (most recent call last):   File "<string>", line 1, in <modul
```
### r39 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
g=['XIST','RPS4Y1','DDX3Y','KDM5D','UTY','VIM','AXL','CDH1','CDH2','KRT8','KRT18','KRT19','KRT5','CST1','EGFR','CDKN2A','CDKN2B','TP53','MKI67','SOX2','GFAP','EPCAM','MSLN','WT1','PAX8','CA125','MUC16','CFAP251','WDR66','IGFBP2','SCGB2A2','TFF1','ESR1','PGR','AR','NKX2-1','SFTPC','TTF1','CALB2','KRT7','KRT20','CDX2','HNF4A','PRAME','MITF','PMEL']
print(r[r.sym.isin(g)][['sym','chr']].join(cpm.round(1)).to_string())
E
```
output:
```
sym chr  Control_1  Control_2  Control_3    KO_1    KO_2
GeneID                                                              
4072      EPCAM   2       15.3       18.6       15.0    17.1    16.7
7849       PAX8   2        8.9        9.7       10.3     9.9    10.3
3485     IGFBP2   2        8.8        6.0        7.7    17.5    16.3
4286       MITF   3       61.7       65.4       66.1    45.4    47.8
6657       SOX2   3        2.7        1.8        1.4     3.9     4.2
2099       ESR1   6        0.0        0.0        0.0     0.0     0.0
1956       EGFR   7      240.4      240.4      254.6   195.9   217.4
6440      SFTPC   8        0.0        0.0        0.0     0.0     0.0
1029     CDKN2A   9       20.8       11.2       16.7    43.1    45.5
1030     CDKN2B   9        0.1        0.3        0.2     1.0     1.1
7270       TTF1   9       19.3       19.1       19.4    21.1    20.0
7431        VIM  10     3095.5     3333.8     3476.7  2851.8  3085.8
4288      MKI67  10      228.9      194.3      270.0   196.5   219.6
7490        WT1  11        0.8        0.6        0.7     1.5     1.0
4250    SCGB2A2  11        0.0        0.0        0.0     0.0     0.0
5241        PGR  11        0.0        0.0        0.0     0.0     0.0
3855       KRT7  12        8.6       12.1        8.0     7.5     7.1
3852       KRT5  12        0.0        0.0        0.0     0.0     0.0
3856       KRT8  12      355.2      379.7      351.6   252.1   292.2
3875      KRT18  12      329.9      323.8      365.7   238.7   
... [1661 more chars in r39.json]
```
### r40 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
d=pd.read_pickle('.home/w/d.pkl')
de=pd.read_csv('.home/w/desc.tsv',sep='\t',header=None,names=['id','sym','desc'],index_col=0,quoting=3)
d=d.join(de['desc'])
d['bin']=pd.qcut(np.log(d['mean']),20,labels=False)
rng=np.random.default_rng(0)
def null(s,n=5000):
    obs=d.lfc[s].median(); bins=d.bin[s].value_counts()
    vals=[]
    for i in range(n):
        idx=np.concatenate([rng.choice(d.index[d.bin==b],c,replace=False) for b,c in bins.items()])
        vals.append(d.lfc[idx].median())
    vals=np.array(vals); return obs, vals.mean(), vals.std(), (vals>=obs).mean()
hb=d.desc.str.contains('homeobox',case=False,na=False)
hox=d.sym.str.match(r'^HOX[ABCD]\d+$',na=False)
print('homeobox',null(hb)); print('HOX',null(hox)); print('homeobox non-HOX',null(hb&~hox))
x=d[hb&~hox].sort_values('lfc'); print(x[['sym','lfc','p','mean']].round(3).to_string())
E
```
output:
```
homeobox (np.float64(0.2668832464628137), np.float64(0.08145405035863787), np.float64(0.028380958121913314), np.float64(0.0))
HOX (np.float64(0.7728035298908718), np.float64(0.10685047566673365), np.float64(0.062286148140930996), np.float64(0.0))
homeobox non-HOX (np.float64(0.17858011028208098), np.float64(0.07433676764852377), np.float64(0.030749765827763117), np.float64(0.0006))
            sym    lfc      p    mean
GeneID                               
579      NKX3-2 -0.266  0.135    90.2
85474      LBX2 -0.254  0.091    95.4
283571    PROX2 -0.204  0.047    30.8
80714      PBX4 -0.196  0.379    50.6
4213    MEIS3P1 -0.135  0.313   134.4
4825     NKX6-1 -0.095  0.594    67.6
503638   DUXAP9 -0.047  0.451  1383.4
257        ALX3 -0.047  0.848    64.6
5089       PBX2 -0.043  0.458  2758.2
84504    NKX6-2 -0.040  0.699   213.0
25833    POU2F3 -0.040  0.929    35.0
23051      ZHX3 -0.036  0.803  1067.6
5316     PKNOX1 -0.027  0.664   494.8
503639  DUXAP10 -0.021  0.868   836.6
4824     NKX3-1 -0.014  0.930   206.8
22850     ADNP2 -0.011  0.956   673.0
60436     TGIF2 -0.002  0.986   912.4
89884      LHX4  0.003  0.988    73.2
3087       HHEX  0.021  0.691   368.2
5090       PBX3  0.054  0.515   381.4
51804      SIX4  0.056  0.622   664.2
6474      SHOX2  0.061  0.425   739.4
6927      HNF1A  0.063  0.800    36.4
5452     POU2F2  0.064  0.613   453.0
1523       CUX1  0.065  0.529  1379.0
6495       SIX1  0.081  0.291  1842.8
5013       OTX1  0.088  0.677    37.4
463       ZFH
... [1886 more chars in r40.json]
```
### r41 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); 
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6; l=np.log2(cpm+1); c=l.iloc[:,:3].mean(axis=1)
tgf=['SERPINE1','SMAD7','SKIL','TGFBI','PMEPA1','LTBP2','COL4A1','COL4A2','JUNB','BHLHE40','IL11','EDN1','CTGF','CCN2','FN1','LRRC15','TPM1','SNAI2','COL1A1','POSTN','THBS1','TAGLN','CDKN2B','ID1','ID2','ID3','SMAD6','BAMBI','TGFB1','TGFB2','LIF','NUAK1','SPHK1','ITGB6','MMP2','PDGFB','VEGFA','HMGA2']
x=r[r.sym.isin(tgf)][['sym']].copy()
for s in ['KO_1','KO_2']: x[s]=(l.loc[x.index,s]-c[x.index]).round(2)
x['c']=cpm.loc[x.index].iloc[:,:3].mean(axis=1).round(1)
print(x.sort_values('KO_1').to_string()); print('median',x[['KO_1','KO_2']].median())
E
```
output:
```
sym  KO_1  KO_2      c
GeneID                             
3589        IL11 -0.97 -0.62   50.9
1906        EDN1 -0.95 -0.84   69.0
6876       TAGLN -0.75 -0.52   16.1
7045       TGFBI -0.73 -0.23   23.9
7042       TGFB2 -0.62 -0.06   43.2
7168        TPM1 -0.57 -0.51  132.3
6591       SNAI2 -0.51 -0.52   22.9
1284      COL4A2 -0.51 -0.23   76.8
7057       THBS1 -0.49 -0.16  196.5
5054    SERPINE1 -0.46 -0.22  170.9
9891       NUAK1 -0.44 -0.09   32.6
8877       SPHK1 -0.38 -0.27   13.2
1490        CCN2 -0.36 -0.07  779.7
8553     BHLHE40 -0.33  0.16   19.8
6498        SKIL -0.30  0.09   12.9
1282      COL4A1 -0.28 -0.05   26.5
131578    LRRC15 -0.04 -0.17    0.1
25805      BAMBI -0.02  0.12    7.7
10631      POSTN  0.00  0.00    0.0
3976         LIF  0.02  0.00   31.4
7040       TGFB1  0.04  0.13  122.3
2335         FN1  0.06  0.27  153.9
56937     PMEPA1  0.09  0.40    5.3
5155       PDGFB  0.09 -0.04    0.2
1277      COL1A1  0.11  0.10    2.5
4091       SMAD6  0.18  0.33   44.2
8091       HMGA2  0.19  0.27   66.8
3694       ITGB6  0.26  0.17    0.4
4313        MMP2  0.31  0.54    2.3
4092       SMAD7  0.31  0.03    3.3
7422       VEGFA  0.33  0.49   89.8
4053       LTBP2  0.34  0.22   10.0
3726        JUNB  0.36  0.29   72.6
3397         ID1  0.63  0.54   16.0
3399         ID3  0.66  0.61    4.2
1030      CDKN2B  0.79  0.83    0.2
3398         ID2  1.55  1.32    7.2
median KO_1    0.00
KO_2    0.03
dtype: float64
```
### r42 (ok=True)
```
cd $SHELDON_WORKSPACE; python3 - <<'E'
import pandas as pd, numpy as np
r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pickle('.home/w/d.pkl')
X=r.iloc[:,:5]; cpm=X/X.sum()*1e6
c=cpm.iloc[:,:3]; k=cpm.iloc[:,3:5]
# per-replicate ratio min over KO vs ctrl min
ratio=(k.max(axis=1)+0.5)/(c.min(axis=1)+0.5)
f=(c.mean(axis=1)>20)
x=pd.DataFrame({'sym':r.sym,'ctrl':c.mean(axis=1).round(1),'ko1':k.iloc[:,0].round(1),'ko2':k.iloc[:,1].round(1),'maxKO/minCtrl':ratio.round(3)})[f].sort_values('maxKO/minCtrl')
print(x.head(20).to_string())
print('EED rank', (x['maxKO/minCtrl']<x.loc[8726,'maxKO/minCtrl']).sum(), 'of', len(x))
# low-baseline genes rising
lo=(c.mean(axis=1)<3)&(k.min(axis=1)>3*c.max(axis=1)+1)
print(pd.DataFrame({'sym':r.sym,'ctrl':c.mean(axis=1),'ko':k.mean(axis=1)})[lo].round(2).sort_values('ko').tail(30).to_string())
yap=['CCN1','CCN2','ANKRD1','AMOTL2','AXL','CYR61','CTGF','SERPINE1','LATS2','TEAD1','NUAK2','AJUBA','CRIM1','WWC1','FOSL1','ITGB2']
print(d[d.sym.isin(yap)][['sym','lfc','p','mean']].round(3).to_string())
E
```
output:
```
sym   ctrl    ko1    ko2  maxKO/minCtrl
GeneID                                                  
3685           ITGAV   45.7   18.5   21.8          0.522
10053          AP1M2   41.6   20.2   21.7          0.563
2152              F3  298.2  113.6  148.3          0.571
147372         CCBE1   41.5   20.1   23.1          0.592
3689           ITGB2   25.6   13.6   14.8          0.609
5137           PDE1C   60.3   33.9   37.3          0.634
727677         CASC8   29.0   16.2   16.0          0.645
9699           RIMS2   31.9   13.8   18.3          0.652
1906            EDN1   69.0   34.8   37.7          0.653
51316          PLAC8  133.2   81.5   86.9          0.659
22998         LIMCH1  225.8  120.8  144.3          0.661
4162            MCAM  177.7   94.9  112.6          0.661
100507127  LINC00707   34.0   17.4   21.4          0.683
108570035      LINP1   42.9   25.5   24.4          0.692
2246            FGF1   21.8   13.6   12.7          0.694
5205          ATP8B1   36.5   18.9   24.3          0.695
2810             SFN  148.4   95.4  100.5          0.697
1295          COL8A1  117.6   60.6   78.1          0.706
27063         ANKRD1  343.4  183.2  224.2          0.706
55357         TBC1D2   67.2   41.2   46.1          0.707
EED rank 281 of 8062
Empty DataFrame
Columns: [sym, ctrl, ko]
Index: []
             sym    lfc      p     mean
GeneID                                 
3491        CCN1 -0.695  0.006  16589.2
81788      NUAK2 -0.420  0.077     64.0
51232      CRIM1 -0.526  0.009 
... [448 more chars in r42.json]
```
### r43 (ok=True)
```
cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do python3 -c "import json;d=json.load(open('$f'));print('$f', d['arguments']['command'][:120].replace('\n',' '))"; done | tail -14
```
output:
```
r29.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl');  
r30.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np d=pd.read_pickle('.home/w/d2.pkl') p
r31.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np, re r=pd.read_pickle('.home/w/r.pkl'
r32.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np d=pd.read_pickle('.home/w/d2.pkl'); 
r33.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np, re r=pd.read_pickle('.home/w/r.pkl'
r34.json cd $SHELDON_RETRIEVALS; ls; for f in r1[6-9].json r2*.json; do [ -f $f ] && python3 -c "import json;d=json.load(open('$f
r35.json cd $SHELDON_RETRIEVALS; for f in r2[4-9] r3[0-3]; do python3 -c "import json;d=json.load(open('$f.json'));c=d['arguments
r36.json cd $SHELDON_WORKSPACE; zcat gene_info.gz | awk -F'\t' '$1==9606{print $2"\t"$3"\t"$9}' > .home/w/desc.tsv; python3 - <<'
r37.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np, re from scipy import stats r=pd.rea
r38.json cd $SHELDON_RETRIEVALS; for f in r24 r25 r26 r27 r28 r29 r30 r31 r32 r33 r34 r35; do [ -f $f.json ] && python3 -c "impor
r39.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl');  
r40.json cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, n
... [319 more chars in r43.json]
```
### r44 (ok=True)
```
cd $SHELDON_RETRIEVALS; python3 -c "
import json;d=json.load(open('r12.json'));print(d['summary'][:2500])"; python3 -c "
import json;d=json.load(open('r5.json'));print(d['summary'][:1500])"
```
output:
```
Control_1  Control_2  Control_3    KO_1    KO_2      sym
GeneID                                                          
255738       18.0       19.9       19.3     5.9     8.7    PCSK9
2152        260.3      340.8      293.5   113.6   148.3       F3
3694          0.4        0.7        0.2     0.7     0.6    ITGB6
3685         43.5       51.4       42.2    18.5    21.8    ITGAV
3693        183.2      186.6      173.9   206.6   204.2    ITGB5
51316       132.7      134.8      132.1    81.5    86.9    PLAC8
1616        166.1      165.1      170.4   138.2   143.7     DAXX
389421        6.0        6.1        5.1    20.8    16.9   LIN28B
3696          8.4       10.9        8.7    11.6    10.8    ITGB8
5747        204.6      211.0      198.4   179.7   185.1     PTK2
3688        921.7     1043.4      932.2   910.1   959.1    ITGB1
27063       326.7      385.6      317.9   183.2   224.2   ANKRD1
8726         52.9       53.3       52.3    46.0    39.3      EED
3678         74.0       77.8       77.3    68.2    81.9    ITGA5
23603       468.5      463.4      471.3   367.5   365.0   CORO1C
144406        9.6        9.5        9.7     5.5     5.6  CFAP251
3690          4.9        8.5        6.1    12.8    10.5    ITGB3
147372       41.1       43.9       39.4    20.1    23.1    CCBE1
10045        13.1       11.8       11.1     5.2     5.8   SH2D3A
10053        44.0       41.8       38.9    20.2    21.7    AP1M2
1469        652.7      732.5      805.5  2383.1  1821.8     CST1
7503         
... [1552 more chars in r44.json]
```
### r45 (ok=True)
```
cd $SHELDON_RETRIEVALS; for pat in "minC" "ratio',ascending=False" "ZFP57" "frac dev up" "1,3),(3,10)" "dev-up median" "SCGB2A2" "LRRC15" "ls \$SHELDON_RETRIEVALS | head -50"; do echo "$pat: $(grep -l -F "$pat" *.json | tr '\n' ' ')"; done
```
output:
```
minC: r24.json r26.json r38.json r42.json 
ratio',ascending=False: r27.json 
ZFP57: r29.json 
frac dev up: r31.json r38.json 
1,3),(3,10): r33.json 
dev-up median: r37.json 
SCGB2A2: r39.json 
LRRC15: r41.json 
ls $SHELDON_RETRIEVALS | head -50: r13.json r15.json r16.json r17.json r18.json
```
### r46 (ok=True)
```
cd $SHELDON_RETRIEVALS; ls -t | head -10; for f in $(ls -t | head -8); do python3 -c "
import json;d=json.load(open('$f'));print('$f',d['arguments']['command'][:120].replace('\n',' '))"; done
```
output:
```
r45.json
r44.json
r43.json
r42.json
r41.json
r40.json
r39.json
r38.json
r37.json
r36.json
r45.json cd $SHELDON_RETRIEVALS; for pat in "minC" "ratio',ascending=False" "ZFP57" "frac dev up" "1,3),(3,10)" "dev-up median" "
r44.json cd $SHELDON_RETRIEVALS; python3 -c " import json;d=json.load(open('r12.json'));print(d['summary'][:2500])"; python3 -c "
r43.json cd $SHELDON_RETRIEVALS; for f in $(ls | sort -V); do python3 -c "import json;d=json.load(open('$f'));print('$f', d['argu
r42.json cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl'); d=pd.read_pic
r41.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl');  
r40.json cd $SHELDON_WORKSPACE; python3 - <<'E' import pandas as pd, numpy as np d=pd.read_pickle('.home/w/d.pkl') de=pd.read_csv
r39.json cd $SHELDON_WORKSPACE; python3 - <<'E' 2>/dev/null import pandas as pd, numpy as np r=pd.read_pickle('.home/w/r.pkl');  
r38.json cd $SHELDON_RETRIEVALS; for f in r24 r25 r26 r27 r28 r29 r30 r31 r32 r33 r34 r35; do [ -f $f.json ] && python3 -c "impor
```
### r47 (ok=True)
```
cd $SHELDON_RETRIEVALS; grep -l -F "print(r.columns.tolist()[:12])" *.json; grep -l "TGFBI" *.json
```
output:
```
r24.json
r41.json
```
### r48 (ok=True)
```
cd $SHELDON_RETRIEVALS; for p in "EED lfc pct" "homeobox non-HOX" "maxKO/minCtrl" "up OR,p" "r12.json'));print(d\['summary'\]\[:2500\])"; do echo "$p: $(grep -l "$p" r*.json | tr '\n' ' ')"; done
```
output:
```
EED lfc pct: r25.json 
homeobox non-HOX: r40.json 
maxKO/minCtrl: r42.json 
up OR,p: r36.json 
r12.json'));print(d\['summary'\]\[:2500\]): r44.json r46.json
```

## Final answer
PCSK9

## Files the agent left in its workspace
- .home/w/d.pkl (808636 B)
- .home/w/d2.pkl (2195165 B)
- .home/w/desc.tsv (13119542 B)
- .home/w/hs.tsv (7487073 B)
- .home/w/r.pkl (3659424 B)
