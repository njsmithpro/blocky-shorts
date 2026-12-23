"""Makes words.json (when each word is spoken).  python3 words.py <project> [timings.json]
timings.json can be Fish Audio word segments ({"segments":[{"text","start","end"}]}) or an ElevenLabs alignment ({"characters":[...],"character_start_times_seconds":[...],...}).
Without it, a free speech model (faster-whisper) listens on this computer."""
import json, os, re, subprocess, sys
def spoken(W): # acting notes such as [speaks softly] are never captions, even across several words
    out=[];inside=False
    for x in W:
        t=""
        for c in x["w"]:
            if c=="[": inside=True
            elif c=="]": inside=False
            elif not inside: t+=c
        t=re.sub(r"</?(whisper|stress|emphasis|forceful|fast|soft|slow)>","",t).strip()
        if re.search(r"\w",t): out.append(dict(x,w=t))
    return out
P=sys.argv[1]; out=os.path.join(P,"words.json")
if len(sys.argv)>2:
    d=json.load(open(sys.argv[2],encoding="utf-8-sig")); d=d.get("alignment",d)
    if "characters" in d:
        W=[];w="";a=0
        for c,s,e in zip(d["characters"]+[" "],d["character_start_times_seconds"]+[0],d["character_end_times_seconds"]+[0]):
            if c.isspace():
                if w: W.append(dict(w=w,t=a,end=b))
                w=""
            else:
                if not w: a=s
                w+=c; b=e
    else: W=[dict(w=x["text"],t=x["start"],end=x["end"]) for x in d["segments"]]
else:
    v=json.load(open(os.path.join(P,"story.json"),encoding="utf-8-sig")).get("voice","voice.mp3") if os.path.exists(os.path.join(P,"story.json")) else "voice.mp3"
    if not os.path.exists(os.path.join(P,v)): sys.exit("%s is not in the project folder."%v)
    code="import sys,json,subprocess,numpy as np,imageio_ffmpeg as F;from faster_whisper import WhisperModel;A=np.frombuffer(subprocess.run([F.get_ffmpeg_exe(),'-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32);s,_=WhisperModel('small.en',compute_type='int8').transcribe(A,word_timestamps=True);print(json.dumps([dict(w=w.word.strip(),t=round(w.start,3),end=round(w.end,3)) for x in s for w in x.words]))"
    print("Listening to the voice. The first time also downloads the listening model (about 500 MB)...",flush=True)
    for go in(1,2,3): # a dropped download carries on where it stopped
        r=subprocess.run([sys.executable,"-c",code,os.path.join(P,v)],capture_output=True,text=True)
        if r.returncode==0: break
        print("Try %d of 3 didn't work: %s"%(go,(r.stderr.strip().splitlines() or ["no message"])[-1][:300]),flush=True)
    else: sys.exit("Couldn't listen to the voice. If it's the first time, check the internet and run this again.")
    W=json.loads(r.stdout.strip().splitlines()[-1])
W=spoken(W)
if not W: sys.exit("No spoken words were found.")
json.dump({"words":W},open(out,"w",encoding="utf-8"),indent=0); print("%d words, ends at %.2f s"%(len(W),W[-1]["end"]))
