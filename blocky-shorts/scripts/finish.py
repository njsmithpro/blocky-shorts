"""Frames + one-word captions + voice + sounds -> finished mp4.  python3 finish.py <project> code|blender     Also: ... sheet  (contact sheet of the preview stills)"""
import json, os, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
H=os.path.dirname(os.path.abspath(__file__)); P=os.path.abspath(sys.argv[1]); E=sys.argv[2]; B=os.path.join(P,"build"); D=json.load(open(B+"/scene.json",encoding="utf-8")); GB=glob.escape(B)
if len(sys.argv)>3:
    F=sorted(glob.glob(GB+"/preview_%s/*.jpg"%E)); I=[Image.open(f) for f in F]; w,h=270,480; c=5; S=Image.new("RGB",(w*c,h*((len(I)+c-1)//c)))
    for i,im in enumerate(I): im=im.resize((w,h)); ImageDraw.Draw(im).text((8,6),str(i+1),fill="white",stroke_width=2,stroke_fill="black",font=ImageFont.truetype(H+"/../assets/Poppins-Bold.ttf",26)); S.paste(im,(i%c*w,i//c*h))
    S.save(B+"/sheet_%s.jpg"%E,quality=90); print(B+"/sheet_%s.jpg"%E); sys.exit()
import shutil
FF=shutil.which("ffmpeg")
if not FF: import imageio_ffmpeg; FF=imageio_ffmpeg.get_ffmpeg_exe()
W,HH,fps,N=D["w"],D["h"],D["fps"],D["total"]; F=sorted(glob.glob(GB+"/frames_%s/*.jpg"%E))
if len(F)<N: sys.exit("Only %d of %d frames are rendered. Run the render again."%(len(F),N))
font=ImageFont.truetype(H+"/../assets/Poppins-Bold.ttf",round(HH*.047)); cache={}
def cap(w):
    if w not in cache:
        k=HH/1920; im=Image.new("RGBA",(W,round(HH*.1)),(0,0,0,0)); d=ImageDraw.Draw(im); y=im.height/2
        for dx,c in((5*k,(0,0,0,255)),(0,(255,255,255,255))): d.text((W/2+dx,y+dx),w,font=font,fill=c,anchor="mm",stroke_width=round(9*k),stroke_fill=(0,0,0,255))
        cache[w]=im
    return cache[w]
word=[None]*N; low=[.705]*N; C=D["captions"]
for i,c in enumerate(C):
    for f in range(c["f"],C[i+1]["f"] if i+1<len(C) else N): 
        if f<N: word[f]=c["w"]; low[f]=c.get("y",.705)
LUT=[round(255*(x+(x*x*(3-2*x)-x)*.45)) for x in(min(1,i/255*1.1) for i in range(256))]*3   # Blender's daylight comes out greyish: a little contrast and colour
def one(f):
    im=Image.open(F[f]).convert("RGB")
    if E=="blender": im=ImageEnhance.Color(im.point(LUT)).enhance(1.2)
    if word[f]: o=cap(word[f]); im.paste(o,(0,round(HH*(low[f]-.05))),o)
    return im.tobytes()
snd=[]; inp=["-i",os.path.join(P,D["voice"])]; fl=["[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=11[v]"]; mix="[v]"; k=2
for s in D["sounds"]:
    p=next((q for q in(os.path.join(P,"sfx",s["name"]+".wav"),os.path.join(H,"../assets/sfx",s["name"]+".wav")) if os.path.exists(q)),None)
    if not p: sys.exit("Sound not found: %s.wav (put it in the project's sfx folder)"%s["name"])
    inp+=(["-stream_loop","-1"] if s.get("dur") else [])+["-i",p]; ms=round(s["t"]*1000); fl.append("[%d:a]aresample=48000,%svolume=%sdB,adelay=%d:all=1[s%d]"%(k,"atrim=0:%.2f,afade=t=out:st=%.2f:d=0.3,"%(s["dur"],max(0,s["dur"]-.3)) if s.get("dur") else "",s["gain"],ms,k)); mix+="[s%d]"%k; k+=1
m=os.path.join(P,"music.mp3")
if os.path.exists(m): inp+=["-stream_loop","-1","-i",m]; fl.append("[%d:a]aresample=48000,volume=-20dB[s%d]"%(k,k)); mix+="[s%d]"%k; k+=1
fl.append(mix+"amix=inputs=%d:duration=longest:normalize=0,alimiter=limit=.8:level=0,atrim=0:%.3f[a]"%(k-1,N/fps)); out=os.path.join(P,os.path.basename(P)+"-%s%s.mp4"%(E,os.environ.get("NAME","")))
ff=subprocess.Popen([FF,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(W,HH),"-r",str(fps),"-i","-"]+inp+["-filter_complex",";".join(fl),"-map","0:v","-map","[a]","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-t","%.3f"%(N/fps),out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(6) as X:
    for i in range(0,N,24): [ff.stdin.write(b) for b in X.map(one,range(i,min(N,i+24)))]
ff.stdin.close(); sys.exit("ffmpeg failed") if ff.wait() else print(out)
