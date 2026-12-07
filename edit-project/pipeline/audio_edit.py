import json, subprocess, numpy as np, sys
SR=48000
src="../vo/take2.mp3"
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.float32).copy()
N=len(a); dur=N/SR
# frame RMS
hop=int(0.01*SR); fr=np.array([np.sqrt(np.mean(a[i:i+hop]**2)+1e-12) for i in range(0,N-hop,hop)])
db=20*np.log10(fr)
sil=db<-42
# silent runs
runs=[];i=0
while i<len(sil):
    if sil[i]:
        j=i
        while j<len(sil) and sil[j]: j+=1
        runs.append((i*0.01,j*0.01)); i=j
    else: i+=1
print("silences>0.2:",[(round(s,2),round(e-s,2)) for s,e in runs if e-s>0.2])
# energy boundary around hook: find silence nearest to 12.7 and 15.4
def nearest_sil(t):
    best=min([r for r in runs if r[1]-r[0]>=0.2],key=lambda r:abs((r[0]+r[1])/2-t)); return best
h0=nearest_sil(12.3); h1=nearest_sil(15.4)
HOOK=( (h0[0]+h0[1])/2, (h1[0]+h1[1])/2 )
print("hook src", HOOK)
HOOK=(12.86,15.38)
blocks=[HOOK,(0,12.5),(HOOK[1],dur)]
KEEP_PAD=0.07   # keep this much silence each side of a long pause
MINSIL=0.22
out=[]; mapping=[]  # (src_s,src_e,dst_s)
t=0.0
def add(s,e,gap_after=0.0):
    global t
    seg=a[int(s*SR):int(e*SR)].copy()
    f=int(0.006*SR)
    if len(seg)>2*f:
        seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    mapping.append((s,e,t)); out.append(seg); t+=len(seg)/SR
    if gap_after>0: out.append(np.zeros(int(gap_after*SR),np.float32)); t+=gap_after
for bi,(bs,be) in enumerate(blocks):
    inner=[r for r in runs if r[1]-r[0]>=MINSIL and r[0]>bs+0.01 and r[1]<be-0.01]
    cur=bs
    for (s,e) in inner:
        add(cur,s+KEEP_PAD); cur=e-KEEP_PAD
    add(cur,be, gap_after=(0.30 if bi==0 else 0))
y=np.concatenate(out)
# trim trailing silence
y=y[:int((mapping[-1][2]+ (mapping[-1][1]-mapping[-1][0]))*SR)]
open("vo_cut.f32","wb").write(y.astype(np.float32).tobytes())
json.dump(mapping,open("cutmap.json","w"))
print("orig",round(dur,2),"-> cut",round(len(y)/SR,2))
