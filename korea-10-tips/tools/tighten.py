import json,subprocess,re
SRC='vo_raw.mp3'
log=subprocess.run(['ffmpeg','-nostdin','-i',SRC,'-af','silencedetect=noise=-38dB:d=0.22','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]
en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC],capture_output=True,text=True).stdout)
d=json.load(open('vo_tx.json'))['vo_raw.mp3']
words=[w for s in d['segments'] for w in s['w']]
sec_starts=[w[0] for w in words if w[2].strip().lower().startswith('nompo')]
keep=[];cur=0.0
for a,b in zip(st,en):
    if a<0.05: cur=b-0.05; continue
    nxt_sec=any(abs(b-s)<0.6 for s in sec_starts)
    target=0.38 if nxt_sec else 0.16
    gap=b-a
    if gap>target:
        cut_a=a+target/2; cut_b=b-target/2
        keep.append((cur,cut_a)); cur=cut_b
keep.append((cur,dur))
# map
def remap(t):
    out=0
    for a,b in keep:
        if t<=a: return out
        if t<=b: return out+(t-a)
        out+=b-a
    return out
total=sum(b-a for a,b in keep)
print('orig',round(dur,2),'tight',round(total,2),'cuts',len(keep)-1)
fc=''.join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008:.4f}:d=0.008[s{i}];" for i,(a,b) in enumerate(keep))
fc+=''.join(f"[s{i}]" for i in range(len(keep)))+f"concat=n={len(keep)}:v=0:a=1[out]"
open('tight_fc.txt','w').write(fc)
segs=[{"s":remap(s['s']),"e":remap(s['e']),"t":s['t'].strip(),"w":[[round(remap(w[0]),3),round(remap(w[1]),3),w[2].strip()] for w in s['w']]} for s in d['segments']]
json.dump(segs,open('vo_tight_words.json','w'),ensure_ascii=False,indent=1)
