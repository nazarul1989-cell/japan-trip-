import json, subprocess, math
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('shots.json'))['shots']; C='../clips/'; O='../hf/sneakers/assets/shots/'
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0:peak=4,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
def ishdr(f): return 'arib' in subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','csv=p=0',C+f],capture_output=True,text=True).stdout
def base(f): return (TM if ishdr(f) else "")+"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
def yavg(f,t):
    r=subprocess.run(['ffmpeg','-v','info','-ss',str(t),'-i',C+f,'-frames:v','3','-vf',base(f)+'scale=270:480,signalstats,metadata=print:key=lavfi.signalstats.YAVG','-f','null','-'],capture_output=True,text=True).stderr
    v=[float(l.split('=')[1]) for l in r.splitlines() if 'YAVG' in l]
    return sum(v)/len(v)/255
def job(k):
    sh=S[k]; d=sh['dur']+0.25
    y=yavg(sh['clip'],sh['ms']+sh['dur']/2)
    T=0.46; g=max(0.85,min(1.22, math.log(max(y,0.05))/math.log(T)))
    vf=(base(sh['clip'])+f"eq=gamma={g:.3f}:contrast=1.06:saturation=1.05,"
        "curves=master='0/0.03 0.22/0.19 0.5/0.5 0.78/0.80 1/0.955',"
        "colorbalance=rs=-0.03:bs=0.04:rm=0.015:gm=0.0:bm=-0.015:rh=0.05:gh=0.01:bh=-0.05,"
        "vibrance=intensity=0.08,unsharp=5:5:0.35:3:3:0,vignette=angle=PI/4.6,noise=alls=3:allf=t,fps=30,format=yuv420p")
    out=f"{O}s{k:02d}.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sh['ms']),'-i',C+sh['clip'],'-t',f"{d:.3f}",'-an','-vf',vf,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','veryfast','-crf','18','-g','15',out],check=True)
    return k,round(y,3),round(g,3)
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(job,range(len(S))): print(*r, end=' | ')
