#!/usr/bin/env python3
"""Render the 3D props (bed, alarm clock, Concorde, space station) with Blender/Cycles as transparent cut-outs.
usage: props.py <bed|clock|concorde|iss> [samples]   -> renders/props/<name>.png"""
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

if which == "bed":
    wood = mat("wood", (.30, .11, .035), .35, coat=.5); sheet = mat("sheet", (.86, .82, .74), .8, bump=.1, bscale=6)
    duv = mat("duvet", (.80, .035, .13), .8, sheen=.5, bump=.35, bscale=3.2); skin = mat("skin", (.55, .27, .15), .5); cap = mat("cap", (.02, .09, .45), .8, sheen=.6); wh = mat("wh", (.9, .88, .8), .9, sheen=.4)
    cushion((0, 0, .34), (2.2, 1.24, .16), wood, r=.04); cushion((0, 0, .54), (2.1, 1.16, .30), sheet, r=.11)
    cushion((-1.12, 0, .78), (.11, 1.34, 1.36), wood, r=.05); cushion((1.12, 0, .52), (.10, 1.34, .74), wood, r=.05)
    for x in (-1.12, 1.12):
        for y in (-.6, .6):
            cyl((x, y, 0), (x, y, .3), .05, .07, wood); bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=(x, y, 1.5 if x < 0 else .93)); o = bpy.context.object; smooth(o); o.data.materials.append(wood)
    cushion((-.80, 0, .80), (.46, .92, .24), wh, (0, -.28, 0), .11, .1)
    # duvet: one displaced sheet over a sleeping body
    n = 90; vs = []; fs = []
    for i in range(n):
        for j in range(n):
            u, v = i / (n - 1), j / (n - 1); x = -.52 + 1.60 * u; y = -.74 + 1.48 * v; body = math.exp(-(y / .27) ** 2) * (.30 - .10 * u + .08 * math.exp(-((u - .97) / .07) ** 2) + .06 * math.exp(-((u - .12) / .12) ** 2))
            z = .715 + body + .018 * math.sin(9 * u + 5 * v) + .012 * math.sin(23 * v + 4 * u); e = max(0, abs(y) - .57); z -= e * 1.9 + e * .3 * math.sin(16 * u); vs.append((x, y * (1 if e == 0 else .97), z))
    fs = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    me = bpy.data.meshes.new("d"); me.from_pydata(vs, [], [f[::-1] for f in fs]); o = bpy.data.objects.new("d", me); S.collection.objects.link(o); smooth(o); me.materials.append(duv); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .05
    cyl((-.50, -.60, .75), (-.50, .60, .75), .055, .055, wh)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.20, location=(-.70, -.05, 1.05), segments=48, ring_count=32); o = bpy.context.object; smooth(o); o.data.materials.append(skin)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.045, location=(-.66, -.25, 1.05)); o = bpy.context.object; smooth(o); o.data.materials.append(skin)
    dk = mat("dk", (.02, .012, .01), .6)
    cyl((-.60, -.223, 1.10), (-.545, -.18, 1.115), .010, .010, dk)
    lathe([(.215, 0), (.225, .05), (.19, .16), (.12, .34), (.05, .50), (0, .54)], cap, (-.76, -.05, 1.12), rot=(0, -.75, 0)); lathe([(.19, -.03), (.245, -.03), (.25, .05), (.19, .06)], wh, (-.76, -.05, 1.12), rot=(0, -.75, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.085, location=(-1.14, -.05, 1.52)); o = bpy.context.object; smooth(o); o.data.materials.append(wh)
    light((-3, -4.5, 5), (0, 0, .7), 2.2, 480, (1, .9, .75)); light((4, -2.5, 2.5), (0, 0, .7), 3, 130, (.72, .84, 1)); light((1, 4, 4), (0, 0, .9), 1.5, 380, (1, .78, .6))
    camera((1.1, -7.6, 3.1), (0, 0, .72), 76, 1500, 1200)
elif which == "clock":
    red = mat("red", (.90, .28, .02), .25, coat=.8); br = mat("brass", (.85, .55, .2), .22, 1.); face = mat("face", (.9, .86, .75), .5); dk = mat("dk", (.01, .015, .05), .35); hot = mat("hot", (.85, .03, .12), .35)
    R90 = (math.pi / 2, 0, 0)
    lathe([(0, -.32), (.9, -.32), (1.0, -.22), (1.0, .22), (.96, .32), (.86, .33), (.86, .24), (0, .24)], red, rot=R90); lathe([(0, .242), (.86, .242), (.86, .25), (0, .25)], face, rot=R90); lathe([(.85, .24), (.96, .33), (.93, .37), (.85, .33)], br, rot=R90)
    for i in range(60):
        a = i * math.pi / 30; r0 = .80; r1 = .64 if i % 5 == 0 else .74; cyl((r0 * math.sin(a), -.262, r0 * math.cos(a)), (r1 * math.sin(a), -.262, r1 * math.cos(a)), .020 if i % 5 == 0 else .008, .020 if i % 5 == 0 else .008, dk, 8)
    for a, l, r in ((-math.pi / 3, .42, .038), (0., .66, .028)): cyl((0, -.285, 0), (l * math.sin(a), -.285, l * math.cos(a)), r, r * .5, dk)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=(0, -.29, 0)); bpy.context.object.data.materials.append(hot)
    for s in (-1, 1):
        lathe([(0, .30), (.12, .29), (.28, .20), (.37, .04), (.38, 0), (.35, 0), (.26, .16), (0, .25)], br, (s * .60, 0, .98), rot=(0, s * .62, 0)); cyl((s * .5, 0, .8), (s * .62, 0, 1.02), .035, .035, br); cyl((s * .55, 0, -.75), (s * .78, -.05, -1.15), .07, .045, br)
    cyl((0, 0, .95), (0, 0, 1.28), .03, .03, br); bpy.ops.mesh.primitive_uv_sphere_add(radius=.10, location=(0, 0, 1.32)); o = bpy.context.object; smooth(o); o.data.materials.append(br)
    light((-3, -4, 4), (0, 0, 0), 2, 420, (1, .92, .8)); light((3.5, -2.5, .5), (0, 0, 0), 2.5, 110, (.7, .82, 1)); light((0, 3, 3), (0, 0, .5), 1.5, 300, (1, .8, .6))
    camera((-1.1, -7.6, 1.1), (0, 0, .10), 78, 1200, 1300)
elif which == "concorde":
    wh = mat("white", (.86, .86, .84), .28, coat=.6); red = mat("red", (.80, .03, .08), .35, coat=.4); dk = mat("dk", (.02, .03, .08), .2); bl = mat("bl", (.015, .05, .30), .3, coat=.4); gr = mat("gr", (.25, .25, .27), .35, .8)
    prof = [(0, 0), (.02, .05), (.055, .45), (.10, 1.0), (.155, 1.6), (.18, 2.2), (.185, 5.2), (.15, 6.1), (.08, 6.9), (0, 7.3)]
    lathe(prof, wh, rot=(0, -math.pi / 2, 0), loc=(3.65, 0, 0))                # nose at +x
    def slab(pts, th, m, vertical=False, z=0.):
        me = bpy.data.meshes.new("s"); n = len(pts); f = (lambda x, y, z: (x, z, y)) if vertical else (lambda x, y, z: (x, y, z))
        me.from_pydata([f(x, y, -th) for x, y in pts] + [f(x, y, th) for x, y in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        o = bpy.data.objects.new("s", me); S.collection.objects.link(o); me.materials.append(m); o.location.z = z; b = o.modifiers.new("b", "BEVEL"); b.width = th * .8; b.segments = 3; return o
    for s in (-1, 1):                                                          # ogival delta
        le = [(1.75 - 4.35 * t, s * (.12 + 1.60 * (.42 * t + .58 * t ** 2.6))) for t in [k / 24 for k in range(25)]]
        slab(le + [(-2.95, s * 1.70), (-2.62, s * .10)], .030, wh, z=-.10); slab([(-2.55, s * 1.62), (-2.93, s * 1.69), (-2.66, s * .3), (-2.45, s * .3)], .034, gr, z=-.10)
        for y in (.62, .88): cushion((-2.05, s * y, -.24), (1.5, .22, .20), gr, r=.05)
    slab([(-1.55, .12), (-2.35, .55), (-2.95, 1.12), (-3.30, 1.12), (-3.22, .10)], .028, wh, True); slab([(-2.62, .80), (-2.95, 1.12), (-3.30, 1.12), (-3.26, .62)], .033, bl, True); slab([(-2.35, .55), (-2.62, .80), (-3.26, .62), (-3.24, .36)], .033, red, True)
    for s in (-1, 1):
        for i in range(34): bpy.ops.mesh.primitive_uv_sphere_add(radius=.017, location=(1.75 - i * .115, s * .178, .05)); bpy.context.object.data.materials.append(dk)
    cushion((2.42, 0, .075), (.26, .17, .05), dk, (0, .14, 0), .02)
    light((-2, -4, 7), (0, 0, 0), 3, 800, (1, .9, .78)); light((5, -4, 2), (0, 0, 0), 3, 240, (.7, .85, 1))
    camera((1.4, -9.0, 6.4), (.05, -.1, .1), 50, 1700, 1000)
elif which == "iss":
    wh = mat("white", (.82, .82, .80), .4, coat=.3); gr = mat("gr", (.35, .35, .37), .4, .7); gold = mat("gold", (.75, .30, .05), .35, .3); dk = mat("dk", (.02, .05, .22), .25, .4)
    cushion((0, 0, 0), (7.2, .18, .18), gr, r=.02)
    for i in range(36): x = -3.5 + i * .2; cyl((x, -.1, -.1), (x + .1, -.1, .1), .014, .014, wh, 8)
    for x in (-3.3, -2.35, 2.35, 3.3):
        for s in (-1, 1):
            cyl((x, 0, 0), (x, s * .35, 0), .03, .03, wh)
            cushion((x, s * 1.42, 0), (.70, 2.05, .025), gold, r=.01)
            for a in (-.18, .18):
                for k in range(12): cushion((x + a, s * (.50 + k * .168), .018), (.29, .145, .012), dk, r=.004)
    def mod(a, b, r, m=wh):
        cyl(a, b, r, r, m); d = (Vector(b) - Vector(a)).normalized(); cyl(Vector(b), Vector(b) + d * .10, r, r * .6, gr); cyl(Vector(a) - d * .10, Vector(a), r * .6, r, gr)
    mod((0, -1.35, -.30), (0, -.65, -.30), .26); mod((0, -.45, -.30), (0, .45, -.30), .28); mod((0, .65, -.30), (0, 1.75, -.30), .24); mod((-.45, -1.0, -.30), (-1.25, -1.0, -.30), .24); mod((.45, -1.0, -.30), (1.15, -1.0, -.30), .25); mod((0, .95, -.62), (0, .95, -1.0), .18)
    for s in (-1, 1): cushion((s * 1.25, .70, -.05), (.34, 1.25, .02), wh, r=.01)
    for s in (-1, 1): cushion((s * .62, 1.55, -.30), (.85, .26, .02), dk, r=.01)
    light((-3, -5, 7), (0, 0, 0), 3, 900, (1, .92, .8)); light((5, -3, 2), (0, 0, 0), 3, 260, (.65, .8, 1))
    camera((-3.6, -8.6, 7.2), (0, .05, -.1), 46, 1700, 1100)

S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -.15
S.render.filepath = os.path.join(OUT, which + ".png"); bpy.ops.render.render(write_still=True)
