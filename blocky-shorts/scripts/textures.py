"""Draws every texture and face as a PNG, so both render methods use the same art. Needs Pillow."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
def rgb(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in(0,2,4))
def mul(c,k): return tuple(max(0,min(255,int(v*k))) for v in c)
S=512
def grain(im,amt=10,seed=1):
    n=Image.effect_noise(im.size,amt*2).convert("L"); return Image.blend(im,Image.merge("RGB",[n]*3),.06)
def bricks(c,rows,cols,gap,var,seed,round_=6):
    r=random.Random(seed); im=Image.new("RGB",(S,S),mul(c,.55)); d=ImageDraw.Draw(im); h=S/rows; w=S/cols
    for y in range(rows):
        for x in range(-1,cols+1):
            k=1+r.uniform(-var,var) if 0<=x<cols else 1; o=w/2 if y%2 else 0
            random.seed((y*31+(x%cols))*7+seed); k=1+random.uniform(-var,var)
            d.rounded_rectangle((x*w+o+gap,y*h+gap,(x+1)*w+o-gap,(y+1)*h-gap),round_,fill=mul(c,k))
    return grain(im)
def planks(c,n,seed):
    r=random.Random(seed); im=Image.new("RGB",(S,S),mul(c,.6)); d=ImageDraw.Draw(im); w=S/n
    for i in range(n): d.rectangle((i*w+2,0,(i+1)*w-2,S),fill=mul(c,1+r.uniform(-.1,.1)))
    return grain(im)
def blotch(c,seed,var=.14):
    r=random.Random(seed); im=Image.new("RGB",(S,S),c); d=ImageDraw.Draw(im)
    for _ in range(900):
        x,y,s=r.uniform(0,S),r.uniform(0,S),r.uniform(4,22); f=mul(c,1+r.uniform(-var,var))
        for ox in(-S,0,S):
            for oy in(-S,0,S): d.ellipse((x+ox-s,y+oy-s,x+ox+s,y+oy+s),fill=f)
    return grain(im.filter(ImageFilter.GaussianBlur(2)))
def plaid(c):
    im=Image.new("RGB",(S,S),c); o=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(o)
    for i in range(0,S,128):
        d.rectangle((i,0,i+56,S),fill=(0,0,0,60)); 
    p=Image.new("RGBA",(S,S),(0,0,0,0)); e=ImageDraw.Draw(p)
    for i in range(0,S,128): e.rectangle((0,i,S,i+56),fill=(0,0,0,60)); e.rectangle((0,i+88,S,i+94),fill=(255,255,255,50))
    im=im.convert("RGBA"); im.alpha_composite(o); im.alpha_composite(p); return im.convert("RGB")
def stripes(c):
    im=Image.new("RGB",(S,S),c); d=ImageDraw.Draw(im)
    for i in range(0,S,128): d.rectangle((0,i,S,i+60),fill=(245,240,232))
    return im
def texture(name,color,out):
    """name: brick stone cobble roof grass sand wood plaid stripes plaster"""
    fn="%s_%s.png"%(name,color.lstrip("#")); p=os.path.join(out,fn)
    if not os.path.exists(p):
        c=rgb(color); sd=len(name)*13
        im={"brick":lambda:bricks(c,12,5,3,.12,sd),"stone":lambda:bricks(c,8,4,4,.2,sd,14),"cobble":lambda:bricks(c,10,8,4,.14,sd,16),
            "roof":lambda:bricks(c,8,8,2,.13,sd,20),"grass":lambda:blotch(c,sd,.2),"sand":lambda:blotch(c,sd,.07),"plaster":lambda:blotch(c,sd,.03),
            "wood":lambda:planks(c,6,sd),"plaid":lambda:plaid(c),"stripes":lambda:stripes(c)}[name]()
        im.save(p)
    return fn
# ---------------------------------------------------------------- faces
FACES={ # eyes, brows, mouth
 "neutral":("dot",None,"flat"),"smile":("dot",None,"smile"),"happy":("arc",None,"grin"),"laugh":("arc","up","open"),"smug":("half","one","smirk"),
 "worried":("dot","worried","frown"),"scared":("wide","worried","wobble"),"shock":("wide","up","o"),"angry":("dot","angry","frown"),
 "shout":("dot","angry","open"),"sad":("half","worried","frown"),"sleep":("line",None,"o"),"suspicious":("half","angry","flat"),"evil":("glow","angry","grin")}
def face(expr,mode,out):
    """mode: open | talk | blink. Transparent PNG laid over the front of the head."""
    fn="face_%s_%s.png"%(expr,mode); p=os.path.join(out,fn)
    if os.path.exists(p): return fn
    eyes,brow,mouth=FACES[expr]; Z=1024; im=Image.new("RGBA",(Z,Z),(0,0,0,0)); d=ImageDraw.Draw(im); K=(24,18,20,255); W=(255,255,255,255)
    if mode=="blink" and eyes not in("arc","line"): eyes="line"
    if mode=="talk": mouth="talk" if mouth!="open" else "o"
    for s in(-1,1):
        x,y=512+s*170,430
        if eyes in("dot","half","wide","glow"):
            rx,ry=(98,112) if eyes=="wide" else (78,92)
            d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(255,214,90,255) if eyes=="glow" else W,outline=K,width=14)
            pr=(26 if eyes=="wide" else 46); d.ellipse((x-pr,y-pr+6,x+pr,y+pr+6),fill=(190,20,10,255) if eyes=="glow" else K)
            if eyes!="glow": d.ellipse((x-pr*.1,y-pr*.6,x+pr*.6,y),fill=W)
            if eyes=="half": d.chord((x-rx-8,y-ry-8,x+rx+8,y+ry+8),185,355,fill=(0,0,0,0)); d.line((x-rx,y-8,x+rx,y-8),fill=K,width=20)
        elif eyes=="arc": d.arc((x-80,y-50,x+80,y+90),190,350,fill=K,width=26)
        else: d.arc((x-80,y-80,x+80,y+40),20,160,fill=K,width=24)
        if brow:
            a={"up":(-150,-150),"worried":(-120,-175),"angry":(-150,-95),"one":(-120,-120) if s<0 else (-175,-160)}[brow]
            ox,ix=x+s*95,x-s*85; d.line((ox,y+a[0],ix,y+a[1]),fill=K,width=30)
    x,y=512,690
    if mouth=="flat": d.line((x-90,y,x+90,y),fill=K,width=24)
    elif mouth=="smile": d.arc((x-130,y-130,x+130,y+60),25,155,fill=K,width=24)
    elif mouth=="smirk": d.arc((x-60,y-110,x+170,y+40),35,150,fill=K,width=24)
    elif mouth=="frown": d.arc((x-105,y-20,x+105,y+130),205,335,fill=K,width=24)
    elif mouth=="wobble": d.line([(x-120+i*8,y+16*math.sin(i*.75)) for i in range(31)],fill=K,width=22,joint="curve")
    elif mouth=="o": d.ellipse((x-52,y-52,x+52,y+72),fill=(70,16,24,255),outline=K,width=14)
    elif mouth=="talk": d.ellipse((x-85,y-40,x+85,y+62),fill=(90,20,28,255),outline=K,width=14); d.chord((x-50,y+10,x+50,y+70),180,360,fill=(224,90,100,255))
    else:
        d.chord((x-150,y-150,x+150,y+130),0,180,fill=(90,20,28,255),outline=K,width=16)
        if mouth=="grin": d.rectangle((x-128,y-4,x+128,y+34),fill=W)
        else: d.rectangle((x-128,y-4,x+128,y+26),fill=W); d.chord((x-80,y+50,x+80,y+150),180,360,fill=(224,90,100,255))
    im.resize((512,512),Image.LANCZOS).save(p); return fn
