"""METHOD 2: builds the whole film as a Blender file (town, cast, a camera for every shot), then renders it.
blender -b --python render_blender.py -- <project> [preview|build|frames]   preview = one still per shot, build = .blend only"""
import bpy, json, math, os, sys, time
from mathutils import Vector, Quaternion
A=sys.argv[sys.argv.index("--")+1:]; P=os.path.abspath(A[0]); mode=A[1] if len(A)>1 else "frames"; B=os.path.join(P,"build"); D=json.load(open(os.path.join(B,"scene.json"),encoding="utf-8")); t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render
r.engine="BLENDER_EEVEE"; r.resolution_x,r.resolution_y=D["w"],D["h"]; r.fps=D["fps"]; sc.frame_start,sc.frame_end=0,D["total"]-1
e=sc.eevee; e.taa_render_samples=32
for k,v in dict(use_raytracing=True,use_shadows=True,shadow_ray_count=2,shadow_step_count=6).items():
    try: setattr(e,k,v)
    except Exception: pass
r.use_motion_blur=True; r.motion_blur_shutter=.4; sc.view_settings.view_transform="AgX"
try: sc.view_settings.look="AgX - Punchy"
except Exception: pass
def rgb(h): h=h.lstrip("#"); f=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4; return [f(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
IM={}; M={}
def mat(n):
    k=(n["color"],n.get("tex"),n.get("glow"),n.get("rough"),n["kind"]=="face",n.get("tile"))
    if k in M: return M[k]
    m=bpy.data.materials.new("m%d"%len(M)); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=rgb(n["color"]); b.inputs["Roughness"].default_value=n.get("rough",.62)
    if n.get("tex"):
        i=t.nodes.new("ShaderNodeTexImage"); f=n["tex"]; IM[f]=IM.get(f) or bpy.data.images.load(os.path.join(B,"tex",f)); i.image=IM[f]; t.links.new(i.outputs["Color"],b.inputs["Base Color"])
        if n["kind"]=="face": t.links.new(i.outputs["Alpha"],b.inputs["Alpha"]); i.extension="CLIP"
        else: bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.35; bp.inputs["Distance"].default_value=.05; t.links.new(i.outputs["Color"],bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    if n.get("glow"): b.inputs["Emission Color"].default_value=rgb(n["color"]); b.inputs["Emission Strength"].default_value=n["glow"]*2
    M[k]=m; return m
def mesh(n):
    s=n["size"]; k=n["kind"]; V=[];F=[];UV=None
    if k=="box": x,y,z=[q/2 for q in s]; V=[(a,b,c) for c in(-z,z) for a,b in((-x,-y),(x,-y),(x,y),(-x,y))]; F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    elif k=="prism": x,y,h=s[0]/2,s[1]/2,s[2]; V=[(-x,-y,0),(x,-y,0),(x,0,h),(-x,0,h),(-x,y,0),(x,y,0)]; F=[(0,1,2,3),(4,3,2,5),(0,3,4),(1,5,2),(0,4,5,1)]
    elif k=="face":
        R,h=s[0]*1.012,s[1]; o=1.13; UV=[]
        for i in range(25):
            a=-o+2*o*i/24
            for z in(h*.07,h*.93): V.append((R*math.sin(a),-R*math.cos(a),z)); UV.append((i/24,0 if z<h*.5 else 1))
        F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(24)]
    else:
        if k=="sphere": R=s[0]; pr=[(R*math.sin(math.pi*i/14),-R*math.cos(math.pi*i/14)) for i in range(15)]
        elif k=="cyl": h=s[1]/2; r2=s[2] if len(s)>2 else s[0]; pr=[(0,-h),(s[0],-h),(r2,h),(0,h)]
        else:
            R,h=s; q=.17*h; pr=[(0,0)]+[(R-q+q*math.sin(i/5*math.pi/2),q-q*math.cos(i/5*math.pi/2)) for i in range(6)]+[(R-q+q*math.cos(i/5*math.pi/2),h-q+q*math.sin(i/5*math.pi/2)) for i in range(6)]+[(0,h)]
        N=32; V=[(max(p,1e-4)*math.cos(2*math.pi*j/N),max(p,1e-4)*math.sin(2*math.pi*j/N),z) for p,z in pr for j in range(N)]; F=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(pr)-1) for j in range(N)]
    m=bpy.data.meshes.new(k); m.from_pydata(V,[],F); m.update()
    u=m.uv_layers.new(name="uv").data; T=n.get("tile",1)
    for p in m.polygons:
        a=[abs(q) for q in p.normal]; p.use_smooth=k in("sphere","cyl","head","face") and not(k=="cyl" and a[2]>.95)
        for l in p.loop_indices:
            v=m.vertices[m.loops[l].vertex_index]; c=v.co
            u[l].uv=UV[v.index] if UV else ((c.x/T,c.y/T) if a[2]>=max(a[0],a[1]) else (c.y/T,c.z/T) if a[0]>=a[1] else (c.x/T,c.z/T))
    m.materials.append(mat(n)); return m
def fc(o,path,idx,vals,f0,const=False):  # writes a whole channel at once: fast
    c=o.keyframe_insert(path,index=idx,frame=f0) if False else None
    for f,v in vals:
        if idx<0: setattr(o,path,v); o.keyframe_insert(path,frame=f)
        else: q=getattr(o,path); q[idx]=v; o.keyframe_insert(path,index=idx,frame=f)
def curves(o):
    a=o.animation_data.action if o.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def build(nodes,coll,map_):
    for n in nodes:
        if n["kind"]=="group": o=bpy.data.objects.new("grp",None); o.empty_display_size=.1
        elif n["kind"]=="light": L=bpy.data.lights.new("lamp","POINT"); L.color=rgb(n["color"])[:3]; L.energy=n["power"]*2.2; L.shadow_soft_size=.25; o=bpy.data.objects.new("lamp",L)
        else:
            o=bpy.data.objects.new(n["kind"],mesh(n))
            if n.get("bevel") and n["kind"] in("box","cyl"): b=o.modifiers.new("soft edges","BEVEL"); b.width=min(n["bevel"],min(n["size"][:2] if n["kind"]=="cyl" else n["size"])*.45); b.segments=3; b.limit_method="ANGLE"; b.angle_limit=math.radians(50); b.harden_normals=False
            if n["kind"]=="face": o.visible_shadow=False
        o.location=n["pos"]; o.rotation_euler=[math.radians(q) for q in n.get("rot",(0,0,0))]; coll.objects.link(o)
        if n.get("parent"): o.parent=map_[n["parent"]]
        map_[n["id"]]=o
def onoff(o,ranges):
    o.hide_render=o.hide_viewport=True; [o.keyframe_insert(p,frame=-1) for p in("hide_render","hide_viewport")]
    for a,b in ranges:
        for f,v in((a,False),(b,True)):
            o.hide_render=o.hide_viewport=v; [o.keyframe_insert(p,frame=f) for p in("hide_render","hide_viewport")]
    for c in curves(o):
        if c.data_path.startswith("hide"): 
            for q in c.keyframe_points: q.interpolation="CONSTANT"
MOOD=dict(day=("#3d8fe0","#d6ecff","#ffeed2",4.6,(-.55,-.65,.9),1.0,.1),sunset=("#6a5aa8","#ffb27a","#ffa860",4.6,(-.75,-.55,.38),.85,.1),night=("#050a20","#28407a","#a9c2ff",1.5,(.5,-.6,.8),.55,1.0),storm=("#30384a","#7d8a9c","#cfd9ea",1.6,(.2,-.4,1),.8,.4))
# sky: a two-colour gradient that switches with the shot
w=bpy.data.worlds.new("Sky"); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); mr=N("ShaderNodeMapRange"); mr.inputs["From Max"].default_value=.65; mx=N("ShaderNodeMix"); mx.data_type="RGBA"; ns=N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=2.4; ns.inputs["Detail"].default_value=6
cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.54; cr.color_ramp.elements[1].position=.7; mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,3); cl=N("ShaderNodeMix"); cl.data_type="RGBA"; ml=N("ShaderNodeMath"); ml.operation="MULTIPLY"; bg=N("ShaderNodeBackground"); ou=N("ShaderNodeOutputWorld"); L=nt.links.new
L(tc.outputs["Generated"],sp.inputs[0]); L(sp.outputs["Z"],mr.inputs["Value"]); L(mr.outputs["Result"],mx.inputs["Factor"]); L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],ns.inputs["Vector"]); L(ns.outputs[0],cr.inputs[0]); L(cr.outputs[0],ml.inputs[0]); L(ml.outputs[0],cl.inputs["Factor"]); L(mx.outputs[2],cl.inputs[6]); cl.inputs[7].default_value=(1,1,1,1); L(cl.outputs[2],bg.inputs["Color"]); L(bg.outputs[0],ou.inputs["Surface"])
su=bpy.data.lights.new("Sun","SUN"); su.angle=math.radians(1.5); so=bpy.data.objects.new("Sun",su); sc.collection.objects.link(so)
def K(o,p,v,f): setattr(o,p,v); o.keyframe_insert(p,frame=f)
use={}
for i,s in enumerate(D["shots"]):
    use.setdefault(s["set"],[]).append((s["f0"],s["f1"])); f0=s["f0"]; n=s["f1"]-f0
    c=bpy.data.collections.new("Shot %02d %s"%(i+1,s["id"])); sc.collection.children.link(c); mp_={}; build(s["nodes"],c,mp_)
    for id_,a in s["anim"].items():
        o=mp_[id_]
        for p,q in(("pos","location"),("rot","rotation_euler"),("scale","scale")):
            if p in a:
                for ax in range(3):
                    v=[x[ax] for x in a[p]]; v=[math.radians(x) for x in v] if p=="rot" else v
                    if max(v)-min(v)<1e-5: getattr(o,q)[ax]=v[0]; continue
                    o.keyframe_insert(q,index=ax,frame=f0); cv=[z for z in curves(o) if z.data_path==q and z.array_index==ax][0]
                    cv.keyframe_points.add(n-1); cv.keyframe_points.foreach_set("co",[z for j,x in enumerate(v) for z in(f0+j,x)]); cv.keyframe_points.foreach_set("interpolation",[1]*n); cv.update()
    for nd in s["nodes"]:
        o=mp_[nd["id"]]; vis=s["anim"].get(nd["id"],{}).get("vis")
        if nd["kind"]=="group": continue
        R=[(f0,s["f1"])]
        if vis: R=[]; j=0
        while vis and j<n:
            if vis[j]: k=j; 
            else: j+=1; continue
            while j<n and vis[j]: j+=1
            R.append((f0+k,f0+j))
        onoff(o,R)
    cd=bpy.data.cameras.new("Cam %02d"%(i+1)); cd.sensor_fit="VERTICAL"; cd.angle=math.radians(s["cam"]["fov"]); cd.clip_start=.05; cd.clip_end=1500; co=bpy.data.objects.new(cd.name,cd); c.objects.link(co); co.rotation_mode="QUATERNION"; last=None
    for j,(p,l) in enumerate(zip(s["cam"]["pos"],s["cam"]["look"])):
        co.location=p; q=(Vector(l)-Vector(p)).to_track_quat("-Z","Y"); 
        if last and q.dot(last)<0: q.negate()
        last=q.copy(); co.rotation_quaternion=q; co.keyframe_insert("location",frame=f0+j); co.keyframe_insert("rotation_quaternion",frame=f0+j)
    mid=n//2; dist=(Vector(s["cam"]["look"][mid])-Vector(s["cam"]["pos"][mid])).length
    if dist<7: cd.dof.use_dof=True; cd.dof.focus_distance=dist; cd.dof.aperture_fstop=2.8
    m=sc.timeline_markers.new("Shot %02d"%(i+1),frame=f0); m.camera=co
    if i==0: sc.camera=co
    t,lo,su_c,su_e,frm,wl,cm=MOOD[s["mood"]]; ind=s["indoor"]
    K(su,"color",rgb(su_c)[:3],f0); K(su,"energy",su_e*(.15 if ind else 1),f0); K(so,"rotation_euler",Vector(frm).to_track_quat("Z","Y").to_euler(),f0)
    for sk,v in((mx.inputs[6],rgb(lo)),(mx.inputs[7],rgb(t)),(bg.inputs["Strength"],wl*(.5 if ind else 1)),(ml.inputs[1],.12 if s["mood"]=="night" else .8),(sc.view_settings,None)):
        if v is None: sc.view_settings.exposure={"night":1.15,"storm":.3}.get(s["mood"],.12)+(.3 if ind else 0); sc.view_settings.keyframe_insert("exposure",frame=f0) if False else sc.keyframe_insert("view_settings.exposure",frame=f0)
        else: sk.default_value=v; sk.keyframe_insert("default_value",frame=f0)
for x in(su,so,sc,nt):
    for c in curves(x):
        for q in c.keyframe_points: q.interpolation="CONSTANT"
for s in D["sets"]:
    c=bpy.data.collections.new("World "+s["id"]); sc.collection.children.link(c); mp_={}; build(s["nodes"],c,mp_)
    rg=[]
    for a,b in sorted(use[s["id"]]):
        if rg and rg[-1][1]==a: rg[-1]=(rg[-1][0],b)
        else: rg.append((a,b))
    for nd in s["nodes"]:
        if nd["kind"]!="group": onoff(mp_[nd["id"]],rg)
# soft glow around lamps
try:
    g=bpy.data.node_groups.new("Finish","CompositorNodeTree"); g.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor"); a=g.nodes.new("CompositorNodeRLayers"); b=g.nodes.new("CompositorNodeGlare"); o=g.nodes.new("NodeGroupOutput"); b.inputs["Type"].default_value="Bloom"; b.inputs["Strength"].default_value=.25; b.inputs["Size"].default_value=.5; g.links.new(a.outputs["Image"],b.inputs["Image"]); g.links.new(b.outputs[0],o.inputs[0]); sc.compositing_node_group=g
except Exception as x: print("glow skipped:",x)
bl=os.path.join(B,"film.blend"); bpy.ops.wm.save_as_mainfile(filepath=bl); print("blender: built the world, %d cameras and %d objects in %.0f s -> %s"%(len(D["shots"]),len(bpy.data.objects),time.time()-t0,bl))
im=r.image_settings
try: im.media_type="IMAGE"
except Exception: pass
im.file_format="JPEG"; im.quality=95; t1=time.time()
if mode=="preview":
    d=os.path.join(B,"preview_blender"); os.makedirs(d,exist_ok=True); [os.remove(os.path.join(d,x)) for x in os.listdir(d) if x.startswith("f_")]; r.resolution_percentage=35; e.taa_render_samples=16
    for s in D["shots"]: f=int(s["f0"]+(s["f1"]-s["f0"])*.75+.5); sc.frame_set(f); r.filepath=os.path.join(d,"f_%05d.jpg"%f); bpy.ops.render.render(write_still=True)
elif mode=="frames": d=os.path.join(B,"frames_blender"); os.makedirs(d,exist_ok=True); r.use_overwrite=len(A)>2 and A[2]=="again"; r.filepath=os.path.join(d,"f_#####"); bpy.ops.wm.save_mainfile(); bpy.ops.render.render(animation=True)
if mode!="build": print("blender: rendered in %.0f s -> %s"%(time.time()-t1,d))
