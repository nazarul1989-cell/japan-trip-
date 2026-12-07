import sys,json
from faster_whisper import WhisperModel
import wave,numpy as np,subprocess
def load(f):
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.int16).astype(np.float32)/32768
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=4)
lang=None if sys.argv[2]=="auto" else sys.argv[2]
out={}
for f in sys.argv[4:]:
    segs,info=m.transcribe(load(f),language=lang,word_timestamps=True,vad_filter=True)
    segs=list(segs)
    out[f]={"lang":info.language,"prob":info.language_probability,"segments":[{"s":s.start,"e":s.end,"t":s.text,"w":[[w.start,w.end,w.word] for w in s.words]} for s in segs]}
    print(f, info.language, round(info.language_probability,2), "|", " ".join(s.text for s in segs)[:200], flush=True)
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False,indent=1)
