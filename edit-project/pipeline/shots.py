import json, subprocess, math, os, sys
T=json.load(open('timing.json')); sent=T['sent']; TOTAL=T['total']; END=TOTAL+2.3
C='../clips/'
# sentence -> list of (clip, media_start, weight)
P={
0:[('IMG_2095.MOV',1.0,1),('IMG_2154.MOV',1.5,1)],
1:[('IMG_2086.MOV',1.0,1)],
2:[('IMG_1870.MOV',4.0,1),('IMG_2094.MOV',3.5,1)],
3:[('IMG_2094.MOV',1.0,1),('IMG_1990.MOV',2.0,1)],
4:[('IMG_2030.MOV',0.8,1)],
5:[('IMG_1870.MOV',1.0,1)],
6:[('IMG_1997.MOV',1.0,1)],
7:[('IMG_1989.MOV',0.0,1),('IMG_2154.MOV',3.5,1)],
8:[('IMG_1992.MOV',8.0,1)],
9:[('IMG_2091.MOV',0.5,1)],
10:[('IMG_2095.MOV',3.5,1)],
11:[('IMG_2088.MOV',1.0,1)],
12:[('IMG_1990.MOV',4.5,1)],
13:[('IMG_2049.MOV',0.5,1)],
14:[('IMG_1990.MOV',0.0,1),('IMG_1985.MOV',1.0,1)],
15:[('IMG_2031.MOV',1.0,1)],
16:[('IMG_1984.MOV',0.8,1)],
17:[('IMG_2085.MOV',2.0,1),('IMG_2084.MOV',1.5,1)],
18:[('IMG_1992.MOV',16.0,1)],
19:[('IMG_2168.MOV',0.0,1)],
20:[('IMG_2168.MOV',2.2,1)],
21:[('IMG_1991.MOV',1.5,1),('IMG_2042.MOV',0.6,1)],
22:[('IMG_2092.MOV',1.0,1)],
23:[('IMG_1997.MOV',4.0,1)],
24:[('IMG_1985.MOV',3.5,1),('IMG_1986.MOV',0.5,1)],
25:[('IMG_1971.MOV',1.5,1),('IMG_1964.MOV',1.5,1)],
26:[('IMG_2089.MOV',0.5,1),('IMG_2085.MOV',7.0,1)],
27:[('IMG_2090.MOV',0.5,1),('IMG_2044.MOV',0.5,1)],
}
shots=[]
for i,s in enumerate(sent):
    st=0 if i==0 else s['s']-0.06
    en=(sent[i+1]['s']-0.06) if i+1<len(sent) else END
    lst=P[i]; tw=sum(x[2] for x in lst); t=st
    for clip,ms,w in lst:
        d=(en-st)*w/tw
        shots.append({'clip':clip,'ms':ms,'start':round(t,3),'dur':round(d,3),'sent':i}); t+=d
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',C+f],capture_output=True,text=True).stdout)
for sh in shots:
    D=dur(sh['clip'])
    if sh['ms']+sh['dur']+0.1>D: sh['ms']=max(0,D-sh['dur']-0.15)
    if sh['dur']>D: print('WARN short clip',sh)
json.dump({'shots':shots,'end':END},open('shots.json','w'),indent=0)
for k,sh in enumerate(shots): print(k,sh)
