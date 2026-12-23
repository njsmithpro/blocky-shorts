"""One-time setup and health check.  python3 scripts/setup.py"""
import glob, os, shutil, subprocess, sys, venv
H=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); WIN=os.name=="nt"; PY=os.path.join(H,".venv","Scripts/python.exe" if WIN else "bin/python"); bad=[]
def say(ok,name,fix=""): print(("OK    " if ok else "NEEDS ")+name+("" if ok else "  ->  "+fix)); ok or bad.append(name)
say(sys.version_info>=(3,9),"Python 3.9 or newer","install it from python.org")
node=shutil.which("node"); ver=int(subprocess.run([node,"-v"],capture_output=True,text=True).stdout.strip("v\n ").split(".")[0]) if node else 0
say(ver>=18,"Node 18 or newer","install it from nodejs.org")
if bad: sys.exit(1)
TEST=[PY,"-c","import PIL,faster_whisper,imageio_ffmpeg"]
works=lambda:os.path.exists(PY) and subprocess.run(TEST,capture_output=True).returncode==0
if not works():
    print("Making a private Python folder and adding the picture, listening and video tools (a few minutes, once)...")
    uv=shutil.which("uv")
    if not uv: # uv fetches Python 3.12 by itself, so it doesn't matter which version this computer has
        U=os.path.join(H,".uv"); venv.create(U,with_pip=True); b=os.path.join(U,"Scripts" if WIN else "bin"); subprocess.run([os.path.join(b,"python"),"-m","pip","install","-q","--disable-pip-version-check","uv"]); uv=os.path.join(b,"uv")
    subprocess.run([uv,"venv","-q","--clear","--python","3.12",os.path.join(H,".venv")]); subprocess.run([uv,"pip","install","-q","--only-binary",":all:","--python",PY,"pillow","faster-whisper","imageio-ffmpeg"])
say(works(),"Python tools","run setup again with the internet on")
if not os.path.isdir(os.path.join(H,"node_modules","three")): print("Adding the 3D tools..."); subprocess.run([shutil.which("npm") or "npm","install","--silent","--no-fund","--no-audit"],cwd=H,shell=WIN)
say(os.path.isdir(os.path.join(H,"node_modules","three")) and os.path.isdir(os.path.join(H,"node_modules","puppeteer-core")),"3D tools","run setup again with the internet on")
chrome=[os.environ.get("CHROME",""),"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","C:/Program Files/Google/Chrome/Application/chrome.exe","C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",os.path.join(os.environ.get("LOCALAPPDATA",""),"Google/Chrome/Application/chrome.exe"),"/usr/bin/google-chrome","/usr/bin/chromium"]
say(any(c and os.path.exists(c) for c in chrome),"Google Chrome (method 1, code)","install it from google.com/chrome")
def blender():
    c=[os.environ.get("BLENDER",""),"/Applications/Blender.app/Contents/MacOS/Blender",*sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"),reverse=True),shutil.which("blender") or ""]
    return next((x for x in c if x and os.path.exists(x)),None)
print("OK    Blender (method 2)" if blender() else "LATER Blender is not installed. Only method 2 needs it: free from blender.org")
print("\nReady." if not bad else "\nNot ready yet: "+", ".join(bad)); sys.exit(1 if bad else 0)
