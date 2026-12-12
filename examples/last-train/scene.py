"""Original articulated 3D showcase: a mechanical porter meets the moon."""
import math
from pathlib import Path
import random
import sys
import bpy
from mathutils import Vector

out, fps, n, width, height = sys.argv[sys.argv.index("--")+1:]
fps,n,width,height=map(int,(fps,n,width,height))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def mat(name, color):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    return m


def place(o,name,loc,dims,color,parent=None):
    o.name=name
    o.parent=parent
    o.location=loc
    o.scale=dims
    o.data.materials.append(color)
    return o


def cube(name,loc,dims,color,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=place(bpy.context.object,name,loc,dims,color,parent)
    if bevel:
        b=o.modifiers.new("small rounded corners","BEVEL")
        b.width=bevel
        b.segments=2
        q=o.modifiers.new("soft highlights","WEIGHTED_NORMAL")
    return o


def sphere(name,loc,dims,color,parent=None,detail=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail,radius=1)
    return place(bpy.context.object,name,loc,dims,color,parent)


def pivot(name,loc,parent=None):
    x=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(x)
    x.parent=parent
    x.location=loc
    return x


def k(o,at,**fields):
    frame=1+min(n-1,round(at*fps))
    for attr,value in fields.items():
        setattr(o,attr,value)
        o.keyframe_insert(data_path=attr,frame=frame)


midnight=mat("midnight slate",(.035,.057,.083))
steel=mat("brushed rain steel",(.135,.20,.24))
copper=mat("burnt copper",(.66,.29,.11))
gold=mat("sodium lights",(.97,.68,.23))
dark=mat("ink recess",(.022,.032,.050))
brick=mat("dull blue tiles",(.083,.16,.21))
fog=mat("night teal",(.09,.32,.34))
paint=mat("train jade",(.11,.47,.44))
light=mat("moon ivory",(.92,.88,.66))
crater=mat("crater shade",(.64,.61,.47))
electric=mat("robot eyes",(.45,.93,.79))
cream=mat("cream lettering",(.76,.63,.37))


def sign(text,loc,size,parent=None):
    bpy.ops.object.text_add()
    o=place(bpy.context.object,text,loc,(1,1,1),cream,parent)
    o.rotation_euler=(math.pi/2,0,0)
    o.data.body=text
    o.data.size=size
    o.data.align_x="CENTER"
    o.data.extrude=.003
    return o


cube("platform",(0,0,-.15),(16,9,.30),midnight)
for i in range(-9,10):
    cube("sodium platform mark",(i*.47,-.37,.018),(.27,.055,.017),gold)
    cube("floor seam",(i*.47,-1.0,.005),(.021,4.2,.012),brick)
cube("tunnel wall",(0,2.10,2.05),(14,.28,4.10),dark)
for i in range(-9,10):
    for j in range(7):
        cube("platform tile",(i*.59,1.942,j*.54+.27),(.58,.025,.53),brick if (i+j)%9 else fog)
for x in [-3.05,2.82]:
    cube("bracket at platform",(x,1.84,2.83),(.38,.13,.62),steel,bevel=.03)
    cube("honey glass lamp",(x,1.74,2.83),(.26,.11,.47),gold,bevel=.03)
sign("NIGHT SERVICE",(0,1.89,3.54),.34)

train=pivot("night train",(5.4,.62,0))
cube("train carriage",(0,.45,1.38),(7.40,1.05,2.70),paint,train,bevel=.08)
cube("bottom rail",(0,-.09,.42),(7.40,.13,.18),copper,train)
cube("car top trim",(0,-.09,2.61),(7.38,.15,.20),steel,train)
for x in [-2.81,-1.93,1.71,2.64]:
    cube("car window frame",(x,-.11,1.87),(.74,.12,.67),steel,train,bevel=.04)
    cube("warm car window",(x,-.181,1.88),(.60,.028,.53),gold,train,bevel=.06)
cube("open doorway interior",(0,-.109,1.38),(1.9,.10,2.27),dark,train)
for x in [-.99,.99]:
    cube("door frame",(x,-.181,1.38),(.13,.13,2.36),steel,train)
cube("boarding step",(0,-.24,.28),(2.03,.39,.13),gold,train,bevel=.035)
doors=[]
for sgn in [-1,1]:
    d=pivot("sliding door",(sgn*.47,-.242,1.37),train)
    doors.append(d)
    cube("door slab",(0,0,0),(.93,.14,2.14),paint,d,bevel=.035)
    cube("door glass",(0,-.078,.42),(.35,.05,.63),fog,d,bevel=.08)
    cube("door handle",(.20*sgn,-.104,-.12),(.10,.09,.32),copper,d,bevel=.04)
    for ts,x in [(0,.47),(2.62,.47),(3.18,1.43),(7.73,1.43),(8.60,.47),(10,.47)]:
        k(d,ts,location=(sgn*x,-.242,1.37))
for at,x in [(0,5.4),(1.15,1.49),(2.16,0),(8.63,0),(9.35,-2.28),(10,-5.2)]:
    k(train,at,location=(x,.62,0))

bot=pivot("Lio, the porter",(-1.21,-.56,.02))
torso=pivot("Lio spine",(0,0,.67),bot)
cube("copper chest",(0,0,.27),(.42,.30,.47),copper,torso,bevel=.08)
cube("white station badge",(0,-.16,.24),(.26,.035,.145),cream,torso,bevel=.05)
head=pivot("Lio neck",(0,0,.60),torso)
cube("head shell",(0,0,.09),(.38,.28,.32),steel,head,bevel=.13)
cube("inset faceplate",(0,-.145,.088),(.30,.035,.205),dark,head,bevel=.08)
for x in [-.068,.068]:
    sphere("glowing eyes",(x,-.17,.099),(.026,.016,.028),electric,head)
sphere("antenna bulb",(.02,.01,.302),(.038,.038,.048),gold,head)
cube("antenna",(.02,.01,.256),(.023,.025,.10),steel,head)
arms=[]; legs=[]
for side in [-1,1]:
    a=pivot("shoulder",(side*.242,0,.41),torso); e=pivot("elbow",(0,0,-.217),a)
    sphere("ball shoulder",(0,0,0),(.083,.078,.079),gold,a)
    cube("upper arm",(0,0,-.102),(.116,.10,.193),steel,a,bevel=.07)
    sphere("ball elbow",(0,0,0),(.063,.062,.066),copper,e)
    cube("lower arm",(0,0,-.099),(.109,.10,.188),steel,e,bevel=.07)
    cube("clamp",(0,-.01,-.221),(.112,.116,.087),gold,e,bevel=.07)
    hip=pivot("hip",(side*.119,0,.62),bot)
    knee=pivot("knee",(0,0,-.28),hip)
    cube("thigh",(0,0,-.135),(.137,.105,.266),steel,hip,bevel=.07)
    sphere("knee hub",(0,0,0),(.065,.066,.066),copper,knee)
    cube("shin",(0,0,-.118),(.133,.104,.24),steel,knee,bevel=.07)
    cube("foot",(0,-.053,-.255),(.165,.23,.082),dark,knee,bevel=.05)
    arms.append((a,e)); legs.append((hip,knee))
for at,x,y,z,spin,lean,reach,look in [
    (0,-1.25,-.67,.03,.46,.03,-.15,.25),(2.48,-1.25,-.67,.03,.46,.02,-.18,.18),
    (3.60,-1.05,-.58,.033,.50,.12,-.52,.02),(4.11,-.93,-.51,.042,.55,.14,-.72,-.06),
    (4.58,-.82,-.48,.04,.55,.14,-.91,-.10),(5.68,-.80,-.47,.025,.55,.21,-1.10,-.22),
    (6.08,-.79,-.48,.018,.46,.26,-1.40,-.16),(6.58,-.82,-.52,.035,.08,.02,-1.26,-.08),
    (7.20,-.83,-.55,.046,-.02,-.06,-1.12,.10),(9.86,-.83,-.55,.046,-.02,-.06,-1.12,.09)
]:
    k(bot,at,location=(x,y,z),rotation_euler=(0,0,spin))
    k(torso,at,rotation_euler=(lean,0,0))
    k(head,at,rotation_euler=(look,-.09,-.20))
    k(arms[1][0],at,rotation_euler=(-.33,reach,.08))
    k(arms[0][0],at,rotation_euler=(-.72,-reach*.66,-.08))
    for a,e in arms:k(e,at,rotation_euler=(-.23-abs(reach)*.20,0,0))
for at,step in [(0,0),(3.60,0),(3.86,.42),(4.10,-.26),(4.34,-.48),(4.58,.08),(5.0,0),(5.72,.03),(6.10,.17),(6.50,0),(10,0)]:
    for i,(hip,knee) in enumerate(legs):
        z=step*(1-2*i)
        k(hip,at,rotation_euler=(z,0,0))
        k(knee,at,rotation_euler=(max(0,-z)*.70,0,0))

moon=pivot("moon passenger",(0,.65,1.12))
sphere("low-poly moon",(0,0,0),(.31,.31,.31),light,moon,3)
rng=random.Random(11)
for i in range(13):
    a=rng.random()*2*math.pi
    z=rng.uniform(-.25,.24)
    r=(.305**2-z*z)**.5
    spot=sphere("understated lunar crater",(r*math.cos(a),r*math.sin(a),z),(.046,.048,.014),crater,moon)
    spot.rotation_euler=Vector((r*math.cos(a),r*math.sin(a),z)).to_track_quat('Z','Y').to_euler()
for at,scale in [(0,.001),(2.96,.001),(3.20,1),(10,1)]:
    k(moon,at,scale=(scale,scale,scale))
for at,x,y,z,ry in [(0,.0,.72,1.13,0),(3.12,.0,.72,1.13,0),(4.26,.0,.34,1.06,.44),(5.75,-.20,-.30,.87,1.32),(6.03,-.40,-.46,.76,1.9),(6.38,-.41,-.55,.95,2.22),(7.02,-.44,-.66,1.03,2.50),(10,-.44,-.67,1.05,2.56)]:
    k(moon,at,location=(x,y,z),rotation_euler=(0,ry,-ry*.31))


def shot(name,first, poses):
    bpy.ops.object.camera_add()
    c=bpy.context.object
    c.name=name
    for at,loc,target,lens in poses:
        k(c,at,location=loc,rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler())
        k(c.data,at,lens=lens)
    marker=bpy.context.scene.timeline_markers.new(name,frame=1+round(first*fps))
    marker.camera=c
    return c


a=shot("arriving train",0,[(0,(2.13,-4.65,2.12),(.89,.35,1.47),39),(2.57,(1.77,-4.45,2.40),(.11,.27,1.54),38)])
shot("doors and passenger",2.625,[(2.625,(1.15,-2.86,2.08),(-.18,.35,1.40),36),(5.70,(1.09,-3.7,2.28),(-.40,.06,1.35),36)])
shot("catch and departure",5.8125,[(5.8125,(1.12,-3.41,1.98),(-.45,-.25,1.18),39),(7.21,(.89,-3.02,1.74),(-.53,-.42,1.15),42),(9.90,(.66,-2.84,1.80),(-.58,-.52,1.20),43)])
s=bpy.context.scene
s.camera=a
s.render.engine="BLENDER_WORKBENCH"
s.frame_start=1
s.frame_end=n
s.render.fps=fps
s.render.resolution_x=width
s.render.resolution_y=height
s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
s.render.filepath=str(Path(out).resolve())+"/"
s.display.render_aa="5"
q=s.display.shading
q.light="STUDIO"
q.color_type="MATERIAL"
q.show_shadows=True
q.show_cavity=True
q.cavity_type="BOTH"
q.background_type="WORLD"
s.world.color=(.028,.048,.077)
bpy.ops.render.render(animation=True)
