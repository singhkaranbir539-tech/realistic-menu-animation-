#!/usr/bin/env python3
"""Render the 3D props (armchair, mug, bullet, jet) with Blender/Cycles as transparent cut-outs.
usage: props.py <chair|mug|splash|bullet|jet> [samples]   -> renders/props/<name>.png"""
import math, os, random, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "renders", "props"); os.makedirs(OUT, exist_ok=True)
which = sys.argv[1]; SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 96
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


def mat(name, col, rough=.5, metal=0., sheen=0., bump=0., bscale=40, coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Coat Weight"].default_value = coat
    if sheen:
        b.inputs["Sheen Tint"].default_value = (*[min(1, c * 2 + .25) for c in col], 1)
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 6
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def smooth(o):
    for p in o.data.polygons: p.use_smooth = True


def cushion(loc, size, m, rot=(0, 0, 0), r=.12, puff=0.):
    """Upholstered block: bevelled, subdivided and slightly inflated box."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = min(r, min(size) * .48); b.segments = 6
    if puff:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 3
        c = o.modifiers.new("c", "CAST"); c.factor = puff; c.radius = max(size) * .5; c.size = max(size) * .5
    smooth(o); o.data.materials.append(m); return o


def cyl(a, b, r1, r2, m, v=32):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    smooth(o); o.data.materials.append(m); return o


def lathe(profile, m, loc=(0, 0, 0), steps=96, rot=(0, 0, 0)):
    me = bpy.data.meshes.new("l"); n = len(profile); vs = []; fs = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for i in range(steps):
        j = (i + 1) % steps
        fs += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me.from_pydata(vs, [], fs); me.validate(); me.update()
    o = bpy.data.objects.new("l", me); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    smooth(o); me.materials.append(m)
    w = o.modifiers.new("w", "WELD"); w.merge_threshold = 1e-4
    return o


def mug(loc=(0, 0, 0), s=1., coffee=True):
    white = mat("ceramic", (.86, .82, .72), .25, coat=.6)
    stripe = mat("stripe", (.9, .13, .07), .3, coat=.6)
    cof = mat("coffee", (.045, .015, .005), .08)
    p = [(0, 0), (.36, 0), (.42, .03), (.44, .1), (.45, .95), (.435, .985), (.41, .97), (.4, .9), (.39, .12), (0, .1)]
    P = [(r * s, z * s) for r, z in p]
    objs = [lathe(P, white, loc), lathe([(r * s, z * s) for r, z in [(.446, .52), (.456, .53), (.457, .68), (.447, .69)]], stripe, loc)]
    cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .062 * s; cu.bevel_resolution = 8
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(3)
    for bp, c in zip(sp.bezier_points, [(.42, .8), (.74, .74), (.72, .34), (.43, .22)]):
        bp.co = (c[0] * s, 0, c[1] * s); bp.handle_left_type = bp.handle_right_type = "AUTO"
    h = bpy.data.objects.new("h", cu); h.location = loc; h.rotation_euler = (0, 0, -.35); S.collection.objects.link(h); cu.materials.append(white)
    if coffee:
        objs.append(lathe([(0, .86 * s), (.395 * s, .86 * s), (.402 * s, .868 * s)], cof, loc))
    return objs, cof


def light(loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new("a", l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens, w, h):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); S.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera = o; S.render.resolution_x, S.render.resolution_y = w, h


W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, .93, .82, 1); bg.inputs[1].default_value = .45

if which == "chair":
    vel = mat("velvet", (.006, .20, .21), .75, sheen=.8, bump=.25, bscale=9)
    pipe = mat("pipe", (.004, .11, .12), .6, sheen=.5)
    wood = mat("wood", (.23, .085, .03), .35, coat=.5)
    brass = mat("brass", (.85, .55, .2), .25, 1.)
    cushion((0, 0, .52), (1.75, 1.45, .32), vel, r=.1)                       # base
    cushion((0, -.1, .80), (1.28, 1.42, .34), vel, r=.15, puff=.07)           # seat cushion
    cushion((0, .72, 1.42), (1.52, .34, 1.62), vel, (-.17, 0, 0), .17, .05)   # back
    for s in (-1, 1):
        cushion((s * .86, -.02, .84), (.32, 1.5, .82), vel, r=.155)           # arm
        cyl((s * .86, -.76, 1.1), (s * .86, .72, 1.1), .2, .2, vel)           # rolled arm top
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(s * .86, -.77, 1.1)); o = bpy.context.object
        smooth(o); o.data.materials.append(brass)
        bpy.ops.mesh.primitive_torus_add(major_radius=.195, minor_radius=.014, location=(s * .86, -.765, 1.1), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(pipe)
        cushion((s * .78, .55, 1.72), (.24, .5, .82), vel, (-.17, 0, 0), .115) # wing
        cyl((s * .72, -.58, .38), (s * .80, -.68, 0), .075, .04, wood)
        cyl((s * .72, .58, .38), (s * .80, .70, 0), .075, .04, wood)
    for row, z in enumerate((1.3, 1.62, 1.94)):                               # tufting buttons
        for x in ((-.38, 0, .38) if row % 2 == 0 else (-.19, .19)):
            y = .72 - .185 + (z - 1.42) * .172
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.04, location=(x, y, z)); o = bpy.context.object; o.scale.y = .5
            smooth(o); o.data.materials.append(pipe)
    m, _ = mug((.86, -.35, 1.295), .30)
    light((-3.5, -4, 5), (0, 0, 1), 2.2, 520, (1, .88, .7)); light((4, -2.5, 2.5), (0, 0, 1), 3, 130, (.75, .88, 1))
    light((1.5, 4, 4), (0, 0, 1.4), 1.5, 420, (1, .8, .55))
    camera((-2.6, -7.2, 2.7), (0, 0, 1.08), 78, 1400, 1500)
elif which in ("mug", "splash"):
    m, cof = mug((0, 0, 0), 1., which == "mug")
    if which == "splash":
        # coffee surface tilted hard against one wall, with a crown of droplets thrown forward
        o = lathe([(0, .80), (.385, .80), (.392, .81)], cof); o.rotation_euler = (0, 0, 0)
        for v in o.data.vertices: v.co.z += v.co.x * .42
        random.seed(5); mb = bpy.data.metaballs.new("mb"); mb.resolution = .02; mb.render_resolution = .012; mb.threshold = .35
        mo = bpy.data.objects.new("mb", mb); S.collection.objects.link(mo); mb.materials.append(cof)
        for arm in range(7):
            yaw = (arm - 3) * .26; L = .55 + random.random() * .5; up = .45 + random.random() * .45
            for k in range(26):
                t = k / 25
                e = mb.elements.new(); x = .12 + math.cos(yaw) * L * t; y = math.sin(yaw) * L * t * .9 + (arm - 3) * .045
                e.co = (x, y, .86 + up * 1.9 * t - 1.35 * up * t * t); e.radius = .15 * (1 - t) ** .8 + .042 + (.05 if k == 25 else 0)
        for _ in range(26):
            e = mb.elements.new(); r = .7 + random.random() * .75; a = (random.random() - .5) * 1.5
            e.co = (r * math.cos(a), r * math.sin(a), 1.0 + random.random() * .85); e.radius = .03 + random.random() * .055
    light((-2.5, -2.5, 3.4), (0, 0, .5), 1.4, 150, (1, .9, .75)); light((2.6, -1.5, 1.6), (0, 0, .5), 1.6, 45, (.75, .88, 1))
    light((.6, 2.6, 2.6), (0, 0, .8), 1, 130, (1, .82, .6))
    camera((.25, -4.6, 2.75), (.22, 0, .68), 72, 1400, 1400)
elif which == "bullet":
    cop = mat("copper", (.86, .36, .16), .22, 1., bump=.05, bscale=60)
    ogive = [(0, 1.55)] + [(.26 * math.sqrt(max(0, 1 - (z / 1.0) ** 1.9)), .55 + z) for z in [1 - k / 24 for k in range(1, 25)]]
    prof = ogive + [(.26, .3), (.245, .29), (.245, .25), (.26, .24), (.26, -.2), (.22, -.42), (0, -.42)]
    lathe(prof[::-1], cop, rot=(0, math.pi / 2, 0))
    light((-1, -2.5, 3), (.5, 0, 0), 1.2, 160, (1, .92, .8)); light((2, -2, -1.5), (.5, 0, 0), 2, 50, (.6, .8, 1)); light((0, 2.5, 1.5), (.5, 0, 0), 1, 90, (1, .7, .4))
    camera((.55, -5, .55), (.55, 0, 0), 72, 1300, 520)
elif which == "jet":
    wh = mat("white", (.82, .82, .8), .3, coat=.5); red = mat("red", (.85, .1, .05), .35, coat=.4); dk = mat("dk", (.03, .04, .08), .2)
    prof = [(0, 0), (.05, .04), (.12, .2), (.2, .5), (.235, .9), (.24, 3.2), (.2, 3.9), (.1, 4.5), (.03, 4.75), (0, 4.76)]
    lathe(prof, wh, rot=(0, -math.pi / 2, 0), loc=(2.4, 0, 0))                # nose at +x
    def slab(pts, th, m, vertical=False):
        me = bpy.data.meshes.new("s"); n = len(pts)
        f = (lambda x, y, z: (x, z, y)) if vertical else (lambda x, y, z: (x, y, z))
        me.from_pydata([f(x, y, -th) for x, y in pts] + [f(x, y, th) for x, y in pts], [],
                       [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        o = bpy.data.objects.new("s", me); S.collection.objects.link(o); me.materials.append(m)
        b = o.modifiers.new("b", "BEVEL"); b.width = th * .8; b.segments = 3; return o
    for s in (-1, 1):
        slab([(.75, s * .15), (-.55, s * 2.3), (-.95, s * 2.3), (-.45, s * .15)], .03, wh).location.z = -.06
        slab([(-.62, s * 2.18), (-.5, s * 2.32), (-.95, s * 2.32), (-.98, s * 2.18)], .036, red).location.z = -.06
        slab([(-1.6, s * .08), (-2.1, s * .85), (-2.35, s * .85), (-2.1, s * .08)], .022, red)
        lathe([(0, 0), (.1, .0), (.13, .1), (.13, .4), (.08, .6), (0, .6)], red, loc=(.45, s * .85, -.2), rot=(0, -math.pi / 2, 0))
    slab([(-1.45, .15), (-2.1, 1.0), (-2.45, 1.0), (-2.2, .1)], .028, red, True)
    for i in range(22):
        for s in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.028, location=(1.45 - i * .13, s * .232, .06)); bpy.context.object.data.materials.append(dk)
    light((-2, -3, 6), (0, 0, 0), 3, 600, (1, .92, .8)); light((4, -4, 2), (0, 0, 0), 3, 150, (.7, .85, 1))
    camera((-1.2, -5.4, 7.2), (.05, -.3, 0), 52, 1400, 1200)

S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -.15
S.render.filepath = os.path.join(OUT, which + ".png"); bpy.ops.render.render(write_still=True)
