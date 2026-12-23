"""The one command you need.
  python3 scripts/make.py words  <project> [timings.json]   when is each word spoken?
  python3 scripts/make.py board  <project> [code|blender|both]   storyboard: one still per shot
  python3 scripts/make.py world  <project>                  Blender only: build the town and cameras as film.blend
  python3 scripts/make.py render <project> code|blender|both     the finished film"""
import json, os, subprocess, sys, time, glob, shutil
S=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(S,"..",".venv","Scripts/python.exe" if os.name=="nt" else "bin/python"); PY=V if os.path.exists(V) else sys.executable
if len(sys.argv)<3 or sys.argv[1] not in("words","board","world","render"): sys.exit(__doc__)
job,P=sys.argv[1],os.path.abspath(sys.argv[2]); how=sys.argv[3] if len(sys.argv)>3 else "code"; ways=["code","blender"] if how=="both" else [how]
def run(*c):
    r=subprocess.run([str(x) for x in c],cwd=S)
    if r.returncode: sys.exit(r.returncode)
def blender(mode,*more):
    c=[os.environ.get("BLENDER",""),"/Applications/Blender.app/Contents/MacOS/Blender",*sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"),reverse=True),shutil.which("blender") or ""]
    b=next((x for x in c if x and os.path.exists(x)),None) or sys.exit("Blender was not found. Install it free from blender.org, or use method 1: code.")
    r=subprocess.run([b,"-b","--python-exit-code","1","--python",os.path.join(S,"render_blender.py"),"--",P,mode,*more],capture_output=True,text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("blender:")))
    if r.returncode: sys.exit("Blender stopped:\n"+(r.stdout+r.stderr)[-2500:])
if job=="words": run(PY,os.path.join(S,"words.py"),P,*map(os.path.abspath,sys.argv[3:])); sys.exit()
if ways[0] not in("code","blender"): sys.exit("Choose code, blender or both.")
for f,why in(("words.json","Run the words step first."),("story.json","Write the shot list first.")):
    if not os.path.exists(os.path.join(P,f)): sys.exit("%s is not in the project folder. %s"%(f,why))
run(PY,os.path.join(S,"compile.py"),P)
if job=="render": # stop now, not after drawing every frame
    voice=json.load(open(os.path.join(P,"story.json"),encoding="utf-8-sig")).get("voice","voice.mp3")
    if not os.path.exists(os.path.join(P,voice)): sys.exit("%s is not in the project folder. Add the voiceover, then render."%voice)
if job=="world": blender("build"); sys.exit()
for w in ways:
    t=time.time(); prev=job=="board"
    if w=="code": run("node",os.path.join(S,"render_code.mjs"),P,*(["preview"] if prev else []))
    else: blender("preview" if prev else "frames",*([] if prev else ["again"] if "--resume" not in sys.argv else []))
    run(PY,os.path.join(S,"finish.py"),P,w,*(["sheet"] if prev else [])); print("%s took %.1f minutes"%(w,(time.time()-t)/60))
