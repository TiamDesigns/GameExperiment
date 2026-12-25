"""Renders the same small scene twice from the game camera: 'plain' (real proportions, even detail)
and 'rules' (top-down-readability.md). Usage: blender -b --python this.py -- plain|rules out_dir distance_m [mask]"""
import bpy, math, random, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]
MODE, OUT, DIST = a[0], a[1], float(a[2]); MASK = len(a) > 3
R = MODE == "rules"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; random.seed(4)
PX = 1662.8/DIST  # pixels per meter at 1920 wide, 60 degree FOV

def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name, col, top=None, z0=0, z1=1, noise=0, glow=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    o=n.new("ShaderNodeOutputMaterial")
    if MASK:
        e=n.new("ShaderNodeEmission"); v=1 if name.startswith("hero") else 0
        e.inputs[0].default_value=(v,v,v,1); l.new(e.outputs[0],o.inputs[0]); return m
    d=n.new("ShaderNodeBsdfDiffuse"); l.new(d.outputs[0],o.inputs[0])
    d.inputs[0].default_value=lin(col); g=n.new("ShaderNodeNewGeometry")
    if top:   # painted gradient by height, plus broad strokes
        s=n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Position"],s.inputs[0])
        r=n.new("ShaderNodeMapRange"); r.inputs[1].default_value=z0; r.inputs[2].default_value=z1; l.new(s.outputs[2],r.inputs[0])
        x=n.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=lin(col); x.inputs[7].default_value=lin(top)
        l.new(r.outputs[0],x.inputs[0]); l.new(x.outputs[2],d.inputs[0])
    if noise:
        t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=9; t.inputs["Detail"].default_value=8; l.new(g.outputs["Position"],t.inputs["Vector"])
        r=n.new("ShaderNodeValToRGB"); c=lin(col)
        r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65
        r.color_ramp.elements[0].color=tuple(v*(1-noise) for v in c[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,v*(1+noise)) for v in c[:3])+(1,)
        l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],d.inputs[0])
    if glow:
        e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=lin(col); e.inputs[1].default_value=glow; l.new(e.outputs[0],o.inputs[0])
    return m
def ink(col):
    m=bpy.data.materials.new("ink"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    o=n.new("ShaderNodeOutputMaterial"); g=n.new("ShaderNodeNewGeometry"); x=n.new("ShaderNodeMixShader")
    e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=lin(col); t=n.new("ShaderNodeBsdfTransparent")
    # Ink shows only to the camera and only on the far side of the shell, so it neither hides the object nor casts a shadow.
    p=n.new("ShaderNodeLightPath"); b=n.new("ShaderNodeMath"); b.operation="SUBTRACT"; b.use_clamp=True
    l.new(p.outputs["Is Camera Ray"],b.inputs[0]); l.new(g.outputs["Backfacing"],b.inputs[1]); l.new(b.outputs[0],x.inputs[0])
    l.new(t.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
def fin(o, m, line=0, bevel=0):
    o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new("b","BEVEL"); b.width=bevel; b.segments=1
    if R and line and not MASK:
        o.data.materials.append(INK); s=o.modifiers.new("ink","SOLIDIFY"); s.thickness=line/PX; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=1; s.use_even_offset=False
        o.visible_shadow=True
    return o
def mesh(verts, faces, m, line=0, bevel=0):
    d=bpy.data.meshes.new("m"); d.from_pydata(verts,[],faces); d.update(); o=bpy.data.objects.new("o",d); sc.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(d); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(d); b.free()
    return fin(o,m,line,bevel)
def box(x,y,z,sx,sy,sz,m,line=0,bevel=0,rot=0):
    c,s=math.cos(rot),math.sin(rot); v=[]
    for k in (0,1):
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            px,py=i*sx/2,j*sy/2; v.append((x+px*c-py*s,y+px*s+py*c,z+k*sz))
    return mesh(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,line,bevel)
def ball(x,y,z,r,m,line=0,sq=1,sub=3,jit=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,sq)
    for v in o.data.vertices: v.co*=1+random.uniform(-jit,jit)
    if not jit: bpy.ops.object.shade_smooth()
    return fin(o,m,line)
def cyl(p,q,r,m,line=0,r2=None):
    p,q=Vector(p),Vector(q); bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=r,radius2=r if r2 is None else r2,depth=(q-p).length,location=(p+q)/2)
    o=bpy.context.object; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(q-p).to_track_quat("Z","Y"); return fin(o,m,line)

INK=ink("1b1620")
def hero(x,y,z,cloth,ctop,hair,turn=0):
    had=set(sc.collection.all_objects); _hero(x,y,z,cloth,ctop,hair); bpy.context.view_layer.update()
    from mathutils import Matrix
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(turn,4,"Z")@Matrix.Translation((-x,-y,-z))
    for o in set(sc.collection.all_objects)-had: o.matrix_world=M@o.matrix_world
def _hero(x,y,z,cloth,ctop,hair):
    k=1.45 if R else 1; L=3
    skin=mat("hero_skin","c98f6b" if not R else "e8b48c"); H=mat("hero_hair",hair); W=mat("hero_steel","8c8c8c" if not R else "dfe6ea")
    dark=mat("hero_legs","3d3a36" if not R else "2b2433")
    C=mat("hero_cloth",cloth,ctop if R else None,z+.7,z+1.6,0 if R else .25)
    for s in (-1,1): cyl((x+s*.13,y,z),(x+s*.11,y,z+.85),.09*(1.2 if R else 1),dark,L)
    cyl((x,y,z+.75),(x,y,z+1.45),.2 if not R else .3,C,L,.24 if not R else .36)
    ball(x,y,z+(1.65 if not R else 1.78),.12*(k if R else 1)*(1.25 if R else 1),skin,L)
    ball(x,y+.03,z+(1.7 if not R else 1.88),.125*(1.8 if R else 1),H,L,.8)
    if R:
        for s in (-1,1): ball(x+s*.42,y,z+1.42,.23,W,L,.75)                       # big shoulders
        mesh([(x-.36,y+.25,z+1.45),(x+.36,y+.25,z+1.45),(x+.55,y+1.1,z+.35),(x-.55,y+1.1,z+.35),(x-.3,y+.33,z+1.35),(x+.3,y+.33,z+1.35),(x+.5,y+1.1,z+.2),(x-.5,y+1.1,z+.2)],
             [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],C,L)       # cape shows the way it faces
        box(x+.75,y-.75,z+1.0,.2,1.7,.12,W,L)                                       # oversized blade
        box(x+.75,y+.15,z+.97,.55,.16,.18,mat("hero_gold","f0b83c"),L)
    else:
        for s in (-1,1): cyl((x+s*.25,y,z+1.4),(x+s*.3,y-.1,z+.8),.055,C)
        box(x+.33,y-.45,z+.85,.05,.9,.02,W)
def house(x,y):
    wall=mat("wall","a08a6c","b99f7d",0,4,0) if R else mat("wall","a58c6b",noise=.3)
    roof=mat("roof","6b3f3a","a8604c",3,6.6) if R else mat("roof","8f7558",noise=.3); wood=mat("wood","4b372c")
    box(x,y,0,6,5,3,wall,2,.1 if R else 0)
    e=.9 if R else .3; h=6.2 if R else 5; w,d=3+e,2.5+e; lift=.7 if R else 0
    v=[(x-w,y-d,3+lift),(x,y-d,3),(x+w,y-d,3+lift),(x+w,y+d,3+lift),(x,y+d,3),(x-w,y+d,3+lift),(x-2.2,y,h),(x+2.2,y,h),(x,y,3)]
    mesh(v,[(0,1,7,6),(1,2,7),(2,3,7),(3,4,6,7),(4,5,6),(5,0,6),(8,1,0),(8,2,1),(8,3,2),(8,4,3),(8,5,4),(8,0,5)],roof,2)
    if R:
        box(x,y,h-.15,5.4,.6,.5,mat("ridge","d8a25a"),2,.1); box(x+1.7,y-1.4,4.2,1.1,1.1,2.6,wood,2,.12); box(x+1.7,y-1.4,6.7,1.5,1.5,.35,mat("cap","8d7a66"),2)
        for i in range(-3,4):   # a few big tile ribs instead of many small ones
            t=.38; cyl((x+i*.95,y-d+.1,3.15+lift*abs(i)/3.3),(x+i*.66,y-.35,h-.35),.11,roof)
        box(x,y-3.2,2.1,2.2,1.6,.25,mat("awning","c9a066"),2)
    else:
        for r in range(14):
            f=(r+.5)/14; box(x,y-d+f*d,3+f*(h-3)+.01,2*(w-f*(w-2.2)),.02,.03,wood)
        box(x+1.7,y-1.2,4,.5,.5,1.4,mat("chim","857058",noise=.3))
    box(x,y-2.55,0,1,.1,2,wood)
def tree(x,y,s=1):
    bark=mat("bark","55402f"); cyl((x,y,0),(x,y,2.6*s),.28 if R else .15,bark,2)
    if R:
        lf=mat("leaf","3e4a34","8b9a5c",2*s,5*s)
        for dx,dy,z,r in ((0,0,3.9,1.35),(-1.3,-.4,3.1,1.1),(1.25,-.5,2.9,1.15),(.3,1.2,3.0,1.1)): ball(x+dx*s,y+dy*s,z*s,r*s,lf,2,.75,2,.05)
    else:
        lf=mat("leaf","6d7446",noise=.5)
        for i in range(420):
            u,t=random.uniform(-1,1),random.uniform(0,6.283); q=math.sqrt(1-u*u)*1.9*s
            box(x+q*math.cos(t),y+q*math.sin(t),(3.4+u*1.5)*s,.28,.2,.03,lf,rot=t)
def rock(x,y,r):
    m=mat("rock","6a5f58","b3a48f",0,r*1.1) if R else mat("rock","a8946f",noise=.35)
    ball(x,y,r*.25,r,m,2,.8,1 if R else 3,.14 if R else .05)
def deck(x,y,w,l,h):
    side=mat("hull","453f42","6d6462",0,h) if R else mat("hull","77706a",noise=.35)
    top=mat("deck","6f6a68") if R else mat("deck","857d76",noise=.35)
    v=[(x-w/2-1.5,y-l/2,0),(x+w/2+1.5,y-l/2,0),(x+w/2+1.5,y+l/2,0),(x-w/2-1.5,y+l/2,0),(x-w/2,y-l/2,h),(x+w/2,y-l/2,h),(x+w/2,y+l/2,h),(x-w/2,y+l/2,h)]
    mesh(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],side,2)
    box(x,y,h,w-.1,l-.1,.06,top); seam=mat("seam","5c5757" if R else "4a443f")
    st=3.4 if R else .8
    for i in range(int(l/st)+1):
        yy=y-l/2+i*st
        if abs(yy-y)<l/2-.1: box(x,yy,h+.06,w-.2,.14 if R else .03,.01,seam)
    if R:
        trim=mat("trim","b8925a")
        for s in (-1,1): box(x+s*(w/2-.15),y,h,.35,l,.28,trim,2)
        for s in (-1,1): box(x,y+s*(l/2-.15),h,w,.35,.28,trim,2)
    else:
        for s in (-1,1):
            for i in range(int(l/1)+1): cyl((x+s*w/2,y-l/2+i,h),(x+s*w/2,y-l/2+i,h+1.1),.025,seam)
            cyl((x+s*w/2,y-l/2,h+1.1),(x+s*w/2,y+l/2,h+1.1),.025,seam)
        for i in range(260): ball(x+random.uniform(-w/2,w/2),y+random.uniform(-l/2,l/2),h+.06,.03,seam,sub=1)
def hatch(x,y,z):
    if R:
        cyl((x,y,z),(x,y,z+.35),1.35,mat("rim","3a3034"),3); cyl((x,y,z+.35),(x,y,z+.38),1.0,mat("fire","ff9a3c",glow=1))
        cyl((x,y,z+.38),(x,y,z+.4),.55,mat("core","ffe08a",glow=1))
    else:
        box(x,y,z,1.4,1.4,.06,mat("lid","6b645e",noise=.3)); box(x,y,z+.06,.9,.9,.01,mat("hole","5a2f1c"))
G=mat("ground","a8936f") if R else mat("ground","b59a6c",noise=.4)
mesh([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[(0,1,2,3)],G)
if R:
    P=mat("path","9a8565")
    for i in range(9): ball(-18+i*5+random.uniform(-1,1),-9+random.uniform(-1.5,1.5),-.02,2.2,P,sq=.012)
H=3; deck(2,2,9,17,H); hatch(2,7.5,H+.06)
if R:
    hero(.2,-1.5,H+.06,"1f4f8f","3fa7e8","f6ead0"); hero(4.2,1.8,H+.06,"8f2440","f0506a","2a1a2c",2.6); hero(-9.2,-6.5,0,"4b2f86","a06ae8","f2f2f2",.6)
else:
    hero(.2,-1.5,H+.06,"5c5140",None,"3a2a20"); hero(4.2,1.8,H+.06,"6e4a3c",None,"2b211c",2.6); hero(-9.2,-6.5,0,"66603f",None,"4a3a28",.6)
house(-14,5); house(17,7); tree(-7.5,10); tree(12,-3,1.1); tree(-19,-4,.9); rock(-14,-9,1.5); rock(10.5,-9,1.9); rock(8.6,-10,.9); rock(22,-4,1.6)
tgt=Vector((1,1,1)) if DIST>40 else Vector((2,0,H+1))
p=math.radians(50); cam=bpy.data.cameras.new("c"); cam.angle=math.radians(60); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
co.location=tgt+DIST*Vector((0,-math.cos(p),math.sin(p))); co.rotation_euler=(math.radians(40),0,0)
s=bpy.data.lights.new("s","SUN"); s.energy=3.2; s.angle=.02; s.color=(1,.95,.86); so=bpy.data.objects.new("s",s); so.rotation_euler=(math.radians(38),math.radians(-28),0); sc.collection.objects.link(so)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.55,.6,.8,1); w.node_tree.nodes["Background"].inputs[1].default_value=0 if MASK else .55
sc.render.engine="CYCLES"; sc.cycles.samples=4 if MASK else 32; sc.cycles.use_denoising=False; sc.cycles.max_bounces=3
sc.view_settings.view_transform="Raw" if MASK else "Standard"
sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.render.filepath=f"{OUT}/{MODE}_{int(DIST)}{'_mask' if MASK else ''}.png"
bpy.ops.render.render(write_still=True)
