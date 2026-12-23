"""story.json + words.json -> build/scene.json. Both render methods read scene.json, so they show the same film.
usage: python3 compile.py <project folder>        Space: metres, x = right, y = away from the viewer, z = up."""
import json, math, os, re, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import textures as TX
P=os.path.abspath(sys.argv[1]); B=os.path.join(P,"build"); TEX=os.path.join(B,"tex"); os.makedirs(TEX,exist_ok=True)
st=json.load(open(os.path.join(P,"story.json"),encoding="utf-8-sig")); W=json.load(open(os.path.join(P,"words.json"),encoding="utf-8-sig"))["words"]
FPS=30; U=.36; norm=lambda w:re.sub(r"[^\w']","",w.replace("\u2019","'")).lower()
def die(m): sys.exit("STORY ERROR: "+m)
def frame(i): return round(W[i]["t"]*FPS)
def find(phrase,start,what):
    q=[norm(x) for x in phrase.split()]
    for i in range(start,len(W)-len(q)+1):
        if [norm(w["w"]) for w in W[i:i+len(q)]]==q: return i
    die('%s: the words "%s" are not in the voiceover after word %d'%(what,phrase,start))
SHOTS=st["shots"]; cues=[]; at=0
for s in SHOTS: at=find(s["says"],at,"shot "+s["id"]); cues.append(at); at+=1
starts=[frame(c) for c in cues]; starts[0]=0; total=round(W[-1]["end"]*FPS)+st.get("hold",30); ends=starts[1:]+[total]
for s,a,b in zip(SHOTS,starts,ends):
    if b-a<10: die("shot %s is only %d frames long; join it to its neighbour"%(s["id"],b-a))
class Nodes(list):
    def add(self,kind,size=(1,1,1),pos=(0,0,0),color="#ffffff",parent=None,**k):
        n=dict(id="n%d"%(len(ALL)),kind=kind,size=list(size),pos=list(pos),color=color,parent=parent,**k); ALL.append(n); self.append(n); return n["id"]
    def box(self,size,pos,color,**k): return self.add("box",size,pos,color,**k)      # pos = centre
    def light(self,pos,color,power,reach=14): return self.add("light",pos=pos,color=color,power=power,reach=reach)
ALL=[]
TEXTURES=("brick","stone","cobble","roof","grass","sand","wood","plaid","stripes","plaster")
def tex(name,color):
    if name not in TEXTURES: die("unknown texture %s. Known: %s"%(name,", ".join(TEXTURES)))
    return TX.texture(name,color,TEX)
# ---------------------------------------------------------------- sets
WALLS=["#ead9bd","#c9d8e6","#e9c6b8","#d3e2c4","#f1e3c6","#c8bcd8","#b9d5d3"]; ROOFS=["#b5472f","#4d6274","#8a5236","#a83b3b","#5d6f45"]
def house(n,x,y,face,i,lit,storeys):
    g=n.add("group",pos=(x,y,0),rot=(0,0,face)); w,d,H=8,6.6,3.1*storeys; wall,roof=WALLS[i%7],ROOFS[(i*3)%5]
    n.box((w,d,H),(0,0,H/2),wall,parent=g,tex=tex("brick" if i%3==0 else "plaster",wall),tile=2,bevel=.04)
    n.box((w+.3,d+.3,.5),(0,0,.25),"#9a9288",parent=g,tex=tex("stone","#9a9288"),tile=2)
    n.add("prism",(w+1,d+1.2,2.9),(0,0,H),roof,parent=g,tex=tex("roof",roof),tile=2)
    n.box((.9,.9,2.2),(w*.28,d*.15,H+2),"#8a4a38",parent=g,tex=tex("brick","#8a4a38"),tile=1.2)
    f=-d/2; n.box((1.7,.14,2.7),(-1.9,f-.03,1.35),"#f6f0e4",parent=g); n.box((1.3,.2,2.4),(-1.9,f-.06,1.2),["#7a2e2e","#2d5a4a","#2f4a78"][i%3],parent=g,tex=tex("wood",["#7a2e2e","#2d5a4a","#2f4a78"][i%3]),tile=1.3,bevel=.03)
    n.box((2.4,1.2,.2),(-1.9,f-.6,.1),"#a89f92",parent=g,bevel=.03); n.box((2.3,1.1,.14),(-1.9,f-.5,2.95),roof,parent=g,bevel=.03)
    k=0
    for s in range(storeys):
        for wx in ([.7,2.7] if s==0 else [-2.6,0,2.6]):
            z=1.75+s*3.1; on=lit and (i*7+k*3+s)%5<2; k+=1
            n.box((1.45,.12,1.55),(wx,f-.02,z),"#f6f0e4",parent=g,bevel=.02); n.box((1.2,.16,1.3),(wx,f-.03,z),"#ffd98a" if on else "#35506a",parent=g,glow=2.2 if on else 0,rough=.15)
            n.box((.08,.2,1.3),(wx,f-.03,z),"#f6f0e4",parent=g); n.box((1.2,.2,.08),(wx,f-.03,z),"#f6f0e4",parent=g)
def tree(n,x,y,h=6,c="#4f8a3a"):
    n.add("cyl",(.3,h*.5,.22),(x,y,h*.25),"#6a4a2e",tex=tex("wood","#6a4a2e"),tile=1)
    for dx,dy,dz,r in((0,0,.68,.27),(.18,.05,.56,.2),(-.17,-.08,.58,.21),(.02,.15,.84,.18)): n.add("sphere",(h*r,)*3,(x+dx*h,y+dy*h,dz*h),c,tex=tex("grass",c),tile=2)
def s_street(n,o,night):
    wd=o.get("width",11); n.box((400,400,.2),(0,0,-.12),"#6fa04a",tex=tex("grass","#6fa04a"),tile=6)
    n.box((wd,170,.2),(0,30,-.08),o.get("road","#c2ab8c"),tex=tex("cobble",o.get("road","#c2ab8c")),tile=3.4)
    for s in(-1,1):
        n.box((2.6,170,.3),(s*(wd/2+1.3),30,-.02),"#b9b2a8",tex=tex("stone","#b9b2a8"),tile=2.4,bevel=.04)
        for i in range(o.get("houses",7)):
            y=-20+i*10.6; k=i*2+(s>0); house(n,s*(wd/2+6.6),y,90*s*-1 if s<0 else 90*-s,k,night,2 if (i+(s>0))%2 and not (s<0 and i==o.get("low",-1)) else 1); tree(n,s*(wd/2+11.6),y+5.3,7.5)
        for y in(-15,4,24,44):
            x=s*(wd/2+.5); n.add("cyl",(.09,4.6,.07),(x,y,2.3),"#2b2e33"); n.box((.34,.34,.45),(x,y,4.75),"#ffdca0",glow=5 if night else 0,bevel=.04); n.box((.46,.46,.1),(x,y,5.03),"#2b2e33")
            if night and y<30: n.light((x-s*.5,y,4.4),"#ffb765",140,13)
def s_bedroom(n,o,night):
    n.box((6,6,.2),(0,0,-.1),"#a8744a",tex=tex("wood","#a8744a"),tile=2); wl=o.get("wall","#8fb0c8")
    n.box((6,.2,3.4),(0,3,1.7),wl,tex=tex("plaster",wl),tile=3); n.box((.2,6,3.4),(-3,0,1.7),wl,tex=tex("plaster",wl),tile=3); n.box((.2,6,3.4),(3,0,1.7),wl)
    n.box((6,.1,.25),(0,2.88,.12),"#f4efe4"); n.box((1.9,.12,1.6),(1.7,2.88,1.95),"#f4efe4",bevel=.02); n.box((1.65,.16,1.35),(1.7,2.87,1.95),"#8fb4ff" if night else "#bfe4ff",glow=1.4)
    n.box((.08,.2,1.35),(1.7,2.86,1.95),"#f4efe4"); n.box((1.65,.2,.08),(1.7,2.86,1.95),"#f4efe4")
    n.box((1.8,2.6,.45),(-.3,1.35,.23),"#8a5a36",tex=tex("wood","#8a5a36"),tile=1.4,bevel=.03); n.box((1.7,2.5,.25),(-.3,1.35,.57),"#f7f4ee",bevel=.08); n.box((1.78,1.6,.2),(-.3,.85,.7),"#3d6bff",tex=tex("stripes","#3d6bff"),tile=1.5,bevel=.08)
    n.box((1.8,.14,1.3),(-.3,2.7,.65),"#7a4e2e",tex=tex("wood","#7a4e2e"),tile=1.4,bevel=.03); n.box((1,.45,.2),(-.3,2.35,.78),"#ffffff",bevel=.09)
    n.box((.7,.6,.7),(-1.75,2.45,.35),"#8a5a36",tex=tex("wood","#8a5a36"),tile=1,bevel=.03); n.add("cyl",(.05,.35,.05),(-1.75,2.45,.87),"#d8b060"); n.add("cyl",(.2,.3,.13),(-1.75,2.45,1.15),"#ffd9a0",glow=2.5)
    n.light((-1.75,2.1,1.25),"#ffb870",45,5); n.light((1.5,-1.2,2.7),"#b9ccff" if night else "#fff2dc",70 if night else 200,8)
def s_field(n,o,night):
    n.box((400,400,.2),(0,0,-.1),o.get("ground","#6fa04a"),tex=tex("grass",o.get("ground","#6fa04a")),tile=6)
    for i in range(26): a=i*2.399; r=22+i*1.9; tree(n,math.cos(a)*r,math.sin(a)*r+8,6+i%4)
def s_beach(n,o,night):
    n.box((400,60,.3),(0,-20,-.15),"#ecd6a2",tex=tex("sand","#ecd6a2"),tile=6); n.box((400,300,.2),(0,155,-.2),"#2f8fc4",rough=.08)
    for i in range(7): n.box((14+i*3,1.2,.12),(-30+i*10,10.5+(i%3),-.05),"#ffffff",bevel=.05)
def s_empty(n,o,night): n.box((400,400,.2),(0,0,-.1),o.get("ground","#cfc6b8"))
SETS=dict(street=s_street,bedroom=s_bedroom,field=s_field,beach=s_beach,empty=s_empty)
# ---------------------------------------------------------------- characters
R=lambda f,o=0,y=0:(-f,o,y)      # raise a limb forward f degrees, out to the side o
POSE={"stand":{},"point":{"armR":R(92)},"point_up":{"armR":R(165)},"hands_up":{"armL":R(0,150),"armR":R(0,-150)},"shrug":{"armL":R(35,38),"armR":R(35,-38),"head":(0,8,0)},
 "wave":{"armR":R(0,-145)},"scared":{"armL":R(70,0,12),"armR":R(70,0,-12),"head":(6,0,0)},"hips":{"armL":R(12,34),"armR":R(12,-34)},"carry":{"armL":R(75),"armR":R(75)},"look_up":{"head":(-28,0,0)},
 "look_down":{"head":(24,0,0)},"sit":{"legL":R(90),"legR":R(90),"armL":R(25),"armR":R(25)},"crossed":{"armL":R(62,0,62),"armR":R(74,0,-62)},"lie":{}}
def actor(n,c,name,a):
    d=st["cast"][name]; w=d.get("wide",1); sh=d.get("shirt","#3d6bff"); pn=d.get("pants","#2b3a67"); so=d.get("shoes","#22242c"); sk=d.get("skin","#e8b48c")
    pat=d.get("pattern"); shk=dict(tex=tex(pat,sh),tile=U*2.2,local=1) if pat else {}
    root=n.add("group"); hip=n.add("group",pos=(0,0,2*U),parent=root); J={"root":root,"hip":hip}
    n.box((2*U*w,U,2*U),(0,0,U),sh,parent=hip,bevel=.02,**shk)
    for s,k in((-1,"L"),(1,"R")):   # L/R as the viewer sees them when face = 0
        lg=J["leg"+k]=n.add("group",pos=(s*.5*U*w,0,0),parent=hip); n.box((.97*U*w,U,1.6*U),(0,0,-.8*U),pn,parent=lg,bevel=.016); n.box((U*w,1.06*U,.4*U),(0,-.02*U,-1.8*U),so,parent=lg,bevel=.02)
        ar=J["arm"+k]=n.add("group",pos=(s*(w+.5)*U,0,1.8*U),parent=hip); L=d.get("sleeve",.5)
        n.box((U,1.02*U,2*U*L),(0,0,.2*U-U*L),sh,parent=ar,bevel=.02,**shk); n.box((.96*U,.96*U,2*U*(1-L)),(0,0,.2*U-2*U*L-U*(1-L)),sk,parent=ar,bevel=.02)
    hd=J["head"]=n.add("group",pos=(0,0,2*U),parent=hip); hs=d.get("head",1.0); n.add("head",(.63*U*hs,1.25*U*hs),(0,0,0),sk,parent=hd)
    hair(n,hd,d,hs); 
    for x in d.get("wears",[]): wear(n,hip,hd,x,hs,d)
    J["_hs"]=hs; return J
def hair(n,p,d,hs):
    s=d.get("hair","messy"); c=d.get("hair_color","#4a2a18"); r=.63*U*hs; t=1.25*U*hs
    known=("messy","spiky","long","ponytail","puff","beanie","bald")
    if s not in known: die("unknown hair %s. Known: %s"%(s,", ".join(known)))
    if s=="bald": return
    cap=lambda k=1.05,h=.36,z=.99:n.add("cyl",(r*k,t*h,r*k*.86),(0,.02,t*z),c,parent=p,bevel=.05)
    if s=="beanie": n.add("cyl",(r*1.1,t*.5,r*.88),(0,0,t*.98),c,parent=p,bevel=.06); n.add("cyl",(r*1.16,t*.17,r*1.16),(0,0,t*.77),c,parent=p,bevel=.03); return
    if s=="puff":
        for x,y,z,q in((0,.02,1.05,.85),(-.7,.02,.9,.5),(.7,.02,.9,.5),(0,.6,.8,.7)): n.add("sphere",(r*q,)*3,(x*r,y*r,z*t),c,parent=p)
        return
    cap(); n.box((r*1.9,r*.6,t*.62),(0,r*.72,t*.68),c,parent=p,bevel=.05)
    if s=="messy":
        for i,(x,y,z,a) in enumerate([(-.7,-.62,.93,20),(-.25,-.8,.96,-14),(.25,-.78,.93,16),(.7,-.6,.96,-20),(-.55,0,1.16,25),(.1,-.2,1.2,-10),(.6,.1,1.14,-25),(-.95,-.1,.86,8),(.95,-.1,.86,-8),(0,.5,1.14,12)]): n.box((r*.56,r*.56,t*.24),(x*r,y*r,z*t),c,parent=p,rot=(a*.6,a,a),bevel=.03)
    if s=="spiky":
        for i in range(9): a=i*40; k=.62 if i else 0; n.add("cyl",(r*.3,t*.42,.004),(k*r*math.cos(math.radians(a)),k*r*math.sin(math.radians(a)),t*1.2),c,parent=p,rot=(-math.sin(math.radians(a))*28*(i>0),math.cos(math.radians(a))*28*(i>0),0))
        n.box((r*1.5,r*.26,t*.16),(0,-r*.86,t*.94),c,parent=p,bevel=.03)
    if s in("long","ponytail"):
        n.box((r*1.6,r*.3,t*.2),(0,-r*.82,t*.95),c,parent=p,bevel=.04)
        if s=="long": n.box((r*2.1,r*.55,t*1.3),(0,r*.8,t*.35),c,parent=p,bevel=.06); [n.box((r*.3,r*1.1,t*.95),(q*r*1.02,r*.15,t*.5),c,parent=p,bevel=.04) for q in(-1,1)]
        else: n.box((r*.5,r*.5,t*.95),(0,r*1.25,t*.45),c,parent=p,bevel=.05)
def wear(n,hip,hd,x,hs,d):
    r=.63*U*hs; t=1.25*U*hs
    if x=="chain": n.add("cyl",(U*.55,U*.1,U*.55),(0,-U*.1,U*1.97),"#e0b040",parent=hip,rough=.3); n.add("cyl",(U*.24,U*.08,U*.24),(0,-U*.56,U*1.35),"#e0b040",parent=hip,rot=(90,0,0),rough=.3)
    elif x=="hat": n.add("cyl",(r*1.5,t*.08,r*1.5),(0,0,t*1.1),"#241a20",parent=hd); n.add("cyl",(r*.95,t*.8,r*.95),(0,0,t*1.5),"#241a20",parent=hd,bevel=.02)
    elif x=="crown": n.add("cyl",(r*1.02,t*.3,r*1.02),(0,0,t*1.15),"#f0bf3c",parent=hd,rough=.25); [n.add("cyl",(r*.2,t*.3,.003),(r*.9*math.cos(i*1.047),r*.9*math.sin(i*1.047),t*1.4),"#f0bf3c",parent=hd,rough=.25) for i in range(6)]
    elif x=="moustache": n.box((r*1.1,r*.28,t*.12),(0,-r*1.0,t*.43),d.get("hair_color","#e8e4dc"),parent=hd,bevel=.03)
    elif x=="backpack": n.box((U*1.5,U*.7,U*1.6),(0,U*.85,U*1.05),"#2f4a78",parent=hip,bevel=.05)
    else: die("unknown thing to wear: %s (chain, hat, crown, moustache, backpack)"%x)
ez=lambda u:u*u*(3-2*u)
lerp=lambda a,b,u:[x+(y-x)*u for x,y in zip(a,b)]
def when(v,i,s): # a word phrase inside the shot, or seconds from its start -> local frame
    if v is None: return 0
    if isinstance(v,(int,float)): return round(v*FPS)
    return frame(find(v,cues[i],"shot "+s["id"]))-starts[i]
MOODS=("day","sunset","night","storm")
sets,out,sounds,used={},[],[],[]
for i,s in enumerate(SHOTS):
    f0,f1=starts[i],ends[i]; N=f1-f0; mood=s.get("mood",st.get("mood","day")); so=s.get("set",st.get("set","street"))
    if isinstance(so,str): so={"name":so}
    if so["name"] not in SETS: die("shot %s: unknown set %s. Known: %s"%(s["id"],so["name"],", ".join(SETS)))
    if mood not in MOODS: die("shot %s: unknown mood %s. Known: %s"%(s["id"],mood,", ".join(MOODS)))
    night=mood in("night","storm"); key=json.dumps(so,sort_keys=True)+str(night)
    if key not in sets: n=Nodes(); SETS[so["name"]](n,so,night); sets[key]={"id":"set%d"%len(sets),"nodes":n,"indoor":so["name"]=="bedroom"}
    n=Nodes(); anim={}; places={}
    for p in s.get("props",[]):
        if p.get("kind") not in("box","cyl","sphere","light"): die("shot %s: unknown prop kind %s. Known: box, cyl, sphere, light"%(s["id"],p.get("kind")))
        k={q:p[q] for q in("glow","bevel","rot","rough","tile") if q in p}; c=p.get("color","#ffffff")
        if "texture" in p: k["tex"]=tex(p["texture"],c); k.setdefault("tile",1.5)
        if p["kind"]=="light": n.light(p["pos"],c,p.get("power",100),p.get("reach",12))
        else: n.add(p["kind"],p["size"],p["pos"],c,**k)
    for ai,a in enumerate(s.get("actors",[])):
        nm=a["who"]
        if nm not in st["cast"]: die("shot %s: %s is not in the cast"%(s["id"],nm))
        for q in a.get("faces",[a.get("face","neutral")]):
            q=q if isinstance(q,str) else q["face"]
            if q not in TX.FACES: die("shot %s: unknown face %s. Known: %s"%(s["id"],q,", ".join(TX.FACES)))
        J=actor(n,None,nm,a); size=st["cast"][nm].get("size",1)*a.get("size",1); hs=J["_hs"]
        x,y=a["at"][:2]; z0=a["at"][2] if len(a["at"])>2 else 0; to=a.get("to"); fc=a.get("turn",0); go=a.get("go","run" if to else None)
        lie=a.get("pose")=="lie" or any(isinstance(p,dict) and p["pose"]=="lie" for p in a.get("poses",[]))
        poses=[{"pose":a["pose"]}] if "pose" in a else a.get("poses",[{"pose":"stand"}])
        for p in poses:
            if p["pose"] not in POSE: die("shot %s: unknown pose %s. Known: %s"%(s["id"],p["pose"],", ".join(POSE)))
        poses=sorted(((when(p.get("on"),i,s) if "on" in p else -99,p["pose"]) for p in poses)); 
        if poses[0][0]>0: poses.insert(0,(-99,"stand"))
        faces=[{"face":a.get("face","neutral")}] if "faces" not in a else a["faces"]; faces=sorted(((when(q.get("on"),i,s) if "on" in q else -99,q["face"]) for q in faces)); 
        talk=a.get("talks",False); tk=find(talk,cues[i],"shot "+s["id"]) if isinstance(talk,str) else 0; span=[(frame(w)-f0,round(W[w]["end"]*FPS)-f0) for w in range(tk,len(W)) if f0<=frame(w)<f1] if talk else []
        A={k:{"rot":[]} for k in("root","hip","legL","legR","armL","armR","head")}; A["root"]["pos"]=[]; A["root"]["scale"]=[]; A["hip"]["pos"]=[]; seq=[]
        t0,t1=when(a.get("go_from"),i,s),N if a.get("go_until") is None else when(a["go_until"],i,s)
        stride=size*(1.07 if go=="run" else .68); spins=sorted((when(q.get("on"),i,s),q["turn"]) for q in a.get("turns",[])); dist=math.hypot(to[0]-x,to[1]-y) if to else 0; head=math.degrees(math.atan2(to[0]-x,-(to[1]-y))) if to else fc
        for f in range(N):
            u=min(1,max(0,(f-t0)/max(1,t1-t0))) if to else 0; px,py=(x+(to[0]-x)*u,y+(to[1]-y)*u) if to else (x,y); mv=to and 0<u<1
            cur=[q for q in poses if q[0]<=f][-1]; ci=poses.index(cur); prev=poses[ci-1][1] if ci else cur[1]; e=ez(min(1,(f-cur[0])/6)) if ci else 1
            pz=0; idle=math.sin((f+ai*19)/22)
            for k in("legL","legR","armL","armR","head"): 
                r=lerp(POSE[prev].get(k,(0,0,0)),POSE[cur[1]].get(k,(0,0,0)),e)
                if k.startswith("arm"): r[1]+=(2+2*idle)*(1 if k=="armL" else -1)
                if k=="head": r[0]+=1.5*idle+(a.get("look",[0,0])[1]); r[2]+=a.get("look",[0,0])[0]
                if mv and k!="head":
                    ph=math.sin(u*dist/stride*math.pi); sg=1 if k in("legL","armR") else -1; amp=(48 if go=="run" else 28) if k[:3]=="leg" else (62 if go=="run" else 26); r=[sg*ph*amp,r[1],0]
                A[k]["rot"].append([round(v,2) for v in r])
            if mv: pz=abs(math.cos(u*dist/stride*math.pi))*(.07 if go=="run" else .04)*size
            seated=POSE[cur[1]] is POSE["sit"]; A["hip"]["pos"].append([0,0,2*U*(1-e*.75) if seated else 2*U]); A["hip"]["rot"].append([9 if mv and go=="run" else 0,0,0])
            br=1+a.get("breathe",0)*math.sin(f/96*2*math.pi); rz=head if to and (mv or "turn" not in a) else fc
            for sf,st_ in spins: rz+=(st_-rz)*ez(min(1,max(0,(f-sf)/8)))
            A["root"]["pos"].append([round(px,3),round(py,3),round(z0+pz+(U*.5*size if lie else 0),3)]); A["root"]["rot"].append([-90 if lie else 0,0,round(rz,2)]); A["root"]["scale"].append([size,round(size*br,4),size])
            ex=[q for q in faces if q[0]<=f] or [faces[0]]; sp=next((q for q in span if q[0]<=f<max(q[1],q[0]+3)),None)
            seq.append((ex[-1][1],"talk" if sp and ((f-sp[0])//3)%2==0 else "blink" if ex[-1][1]!="sleep" and (f+ai*31+i*13)%97<4 and a.get("blink",True) else "open"))
        for k,v in A.items(): anim[J[k]]=v
        for q in dict.fromkeys(seq): 
            fid=n.add("face",(.63*U*hs,1.25*U*hs),(0,0,0),"#ffffff",parent=J["head"],tex=TX.face(q[0],q[1],TEX)); anim[fid]={"vis":[int(z==q) for z in seq]}
        places.setdefault(nm,(A["root"]["pos"],size,lie,A["root"]["rot"],n[-1]["parent"],J))
    c=s["camera"]; pos,look,fov=[],[],c.get("fov",50)
    def eye(at,sz,d):
        SH={"extreme":(1.0,1.66),"close":(1.7,1.55),"medium":(3.0,1.3),"full":(4.9,.95),"wide":(9.5,1.2)}
        if d["shot"] not in SH: die("shot %s: unknown camera shot %s. Known: %s"%(s["id"],d["shot"],", ".join(SH)))
        r,h=SH[d["shot"]]; r*=sz*50/fov; h*=sz; a=math.radians(d["_f"]+d.get("side",20)); T=[at[0],at[1],at[2]+h]
        return [at[0]+r*math.sin(a),at[1]-r*math.cos(a),max(.25,at[2]+h+d.get("height",0)*sz)],T
    keys=c["keys"] if "keys" in c else None
    if keys:
        ks=[(min(N-1,when(k["on"],i,s)) if "on" in k else round(k.get("u",0)*(N-1)),k["from"],k["look"]) for k in keys]
        for f in range(N):
            j=max([q for q in range(len(ks)) if ks[q][0]<=f] or [0]); q=ks[min(j+1,len(ks)-1)]; p=ks[j]; u=ez(min(1,(f-p[0])/max(1,q[0]-p[0]))) if q is not p else 0; pos.append(lerp(p[1],q[1],u)); look.append(lerp(p[2],q[2],u))
    elif "from" in c:
        for f in range(N): u=f/max(1,N-1); pos.append(lerp(c["from"],c.get("to",c["from"]),u)); look.append(lerp(c["look"],c.get("look_to",c["look"]),u))
    else:
        if c["on"] not in places: die("shot %s: the camera looks at %s, who is not in the shot"%(s["id"],c["on"]))
        pp,sz,lie,rr,_,_=places[c["on"]]; mv=c.get("move","push"); D=dict(c,_f=rr[0][2] if not c.get("fixed") else 0)
        for f in range(N):
            u=f/max(1,N-1); at=pp[f] if c.get("follow",True) else pp[0]; d=dict(D); 
            if mv=="orbit": d["side"]=d.get("side",20)+30*u
            e,t=eye([at[0],at[1],at[2] if sz>3 else (pp[0][2])],sz,d); k={"push":1-.16*u,"pull":.86+.2*u}.get(mv,1)
            e=[t[q]+(e[q]-t[q])*k for q in range(3)]
            if mv=="rise": e[2]+=2.2*sz*u
            pos.append(e); look.append(t)
    sh=s.get("shake"); 
    if sh:
        a0=when(sh.get("on"),i,s)
        for f in range(a0,min(N,a0+18)): k=sh.get("amount",.12)*(1-(f-a0)/18); pos[f]=[pos[f][0]+k*math.sin(f*2.9),pos[f][1],pos[f][2]+k*math.cos(f*3.7)]
    rd=lambda L:[[round(v,4) for v in p] for p in L]
    out.append(dict(id=s["id"],f0=f0,f1=f1,set=sets[key]["id"],indoor=sets[key]["indoor"],mood=mood,nodes=n,anim=anim,cam=dict(pos=rd(pos),look=rd(look),fov=fov)))
    for q in s.get("sounds",[]): sounds.append(dict(t=round((f0+when(q.get("on"),i,s))/FPS,3),name=q["name"],gain=q.get("gain",0),dur=(N/FPS if q.get("dur")=="shot" else q.get("dur"))))
caps=[]; CF=[0]+[frame(k) for k in range(1,len(W))]
for k in range(len(CF)-2,0,-1): CF[k]=min(CF[k],CF[k+1]-2)
for k,w in enumerate(W):
    t=re.sub(r"[^\w'’-]","",w["w"]); caps.append(dict(f=CF[k],w=t if t in st.get("names",[]) or t=="I" or t.startswith("I'") else t.lower(),y=next((s.get("caption_y",.705) for s,a,b in zip(st["shots"],starts,ends) if a<=CF[k]<b),.705)))
json.dump(dict(fps=FPS,w=st.get("width",1080),h=st.get("height",1920),total=total,sets=list(sets.values()),shots=out,captions=caps,sounds=sounds,voice=st.get("voice","voice.mp3")),open(os.path.join(B,"scene.json"),"w",encoding="utf-8"))
print("OK: %d shots, %.1f s, %d frames, %d parts. Average shot %.1f s."%(len(out),total/FPS,total,len(ALL),total/FPS/len(out)))
