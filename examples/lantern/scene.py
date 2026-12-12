"""Original low-poly demo; Blender invokes this script, not the manifest."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

out, fps, n, width, height = sys.argv[sys.argv.index("--")+1:]
fps,n,width,height = map(int,(fps,n,width,height))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


def mesh(kind, name, pos, dims, material_):
    if kind == "sphere":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, location=pos)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1, radius2=.65, depth=2, location=pos)
    else:
        bpy.ops.mesh.primitive_cube_add(size=2, location=pos)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    o.data.materials.append(material_)
    return o


def key(obj, at, field, value):
    setattr(obj, field, value)
    obj.keyframe_insert(data_path=field, frame=1+min(n-1,round(at*(n-1)/8)))


navy = material("night water", (.055,.12,.18))
blue = material("wave edge", (.14,.32,.39))
rock = material("basalt", (.15,.19,.23))
bone = material("chalk paint", (.79,.69,.48))
coral = material("red bands", (.61,.19,.14))
amber = material("lamp", (1,.73,.16))
mint = material("visitor lamp", (.30,.95,.68))
mesh("cube","sea",(0,0,-.28),(13,12,.24),navy)
for i in range(22):
    x,y=(i%6-3)*1.28,(i//6-2)*1.12
    strip=mesh("cube","wave",(x,y,.02),(.58,.023,.014),blue)
    for t in (0,2,4,6,8):
        key(strip,t,"location",(x+.52*math.sin(i+t),y+.085*math.cos(t+i),.022))
mesh("sphere","island",(-.61,.77,.18),(1.16,.80,.46),rock)
for i in range(4):
    q=mesh("cone","tower band",(-.63,.77,.59+i*.34),(.35-i*.026,.35-i*.026,.23),bone if i%2==0 else coral)
mesh("cone","roof",(-.63,.77,2.13),(.33,.33,.15),coral)
lamp=mesh("sphere","lighthouse lamp",(-.63,.77,1.92),(.20,.20,.12),amber)
for t,s in [(0,.42),(.18,1.3),(.43,.42),(.93,1.3),(1.2,.42),(8,.42)]:
    key(lamp,t,"scale",(.20*s,.20*s,.12*s))
visitor=mesh("sphere","offshore visitor",(1.05,-.16,-.41),(.51,.29,.28),rock)
beacon=mesh("sphere","visitor's lamp",(1.05,-.30,-.43),(.15,.12,.10),mint)
for t,x,y,z in [(0,1.18,.12,-.43),(2.8,1.18,.12,-.43),(3.8,1.05,-.06,.18),(5.2,1.02,-.12,.38),(6.8,.91,-.26,.22),(8,.91,-.26,.27)]:
    key(visitor,t,"location",(x,y,z))
    key(beacon,t,"location",(x+.06,y-.205,z+.11))
for t,s in [(0,.002),(5.15,.002),(5.45,1.4),(6.0,.83),(7.1,1.04),(8,.85)]:
    key(beacon,t,"scale",(.15*s,.12*s,.10*s))
bpy.ops.object.camera_add()
cam=bpy.context.object
for t,pos,target in [(0,(3,-5.8,3.7),(-.36,.32,1.22)),(3.8,(2.61,-5.42,3.15),(.0,.22,1.04)),(8,(2.43,-4.95,2.90),(.30,.10,.92))]:
    key(cam,t,"location",pos)
    key(cam,t,"rotation_euler",(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler())
cam.data.lens=37
s=bpy.context.scene
s.camera=cam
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
v=s.display.shading
v.light="STUDIO"
v.color_type="MATERIAL"
v.show_shadows=True
v.show_cavity=True
v.cavity_type="BOTH"
v.background_type="WORLD"
s.world.color=(.025,.038,.055)
bpy.ops.render.render(animation=True)
