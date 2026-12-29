#!/usr/bin/env python3
"""Render the 3D props with Blender/Cycles as transparent cut-outs.
usage: props.py <name> [samples]   -> renders/props/<name>.png"""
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


PAPER = lambda n, c, **k: mat(n, c, .85, bump=.25, bscale=28, **k)
ORANGE, INK, CREAM, SEPIA = (.80, .17, .03), (.028, .022, .02), (.80, .68, .48), (.36, .23, .12)


def slab(pts, th, m, axis="y", loc=(0, 0, 0), bev=.35):
    """Extrude a 2D outline; axis = extrusion direction."""
    me = bpy.data.meshes.new("s"); n = len(pts)
    f = {"y": lambda a, b, t: (a, t, b), "z": lambda a, b, t: (a, b, t), "x": lambda a, b, t: (t, a, b)}[axis]
    me.from_pydata([f(a, b, -th) for a, b in pts] + [f(a, b, th) for a, b in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    o = bpy.data.objects.new("s", me); S.collection.objects.link(o); me.materials.append(m); o.location = loc
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = th * bev; b.segments = 3
    return o


def ball(loc, r, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r, location=loc); o = bpy.context.object; o.scale = sc; smooth(o); o.data.materials.append(m); return o


def box(loc, size, m, rot=(0, 0, 0), bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3
    return o



import json
from bpy_extras.object_utils import world_to_camera_view
BRICK, TEALP, STONE, BRASS = (.50, .09, .045), (.035, .16, .17), (.62, .44, .26), (.85, .55, .2)
ANCH = []


def face(c, r, rim, ticks=True):
    """Clock dial looking at -y; its hands are added later in the collage."""
    x, y, z = c; F = PAPER("face", (.88, .80, .62)); K_ = PAPER("tick", INK)
    lathe([(0, .03), (r, .03), (r, 0)][::-1], F, loc=c, rot=(math.pi / 2, 0, 0)); lathe([(r * .97, 0), (r * .97, .07), (r * 1.03, .10), (r * 1.15, .08), (r * 1.18, 0)], rim, loc=c, rot=(math.pi / 2, 0, 0))
    if ticks:
        for i in range(60 if r > .9 else 12):
            big = i % 5 == 0 or r <= .9; a = i * 2 * math.pi / (60 if r > .9 else 12); L, W = (r * .17, r * .055) if big else (r * .06, r * .018)
            box((x + math.sin(a) * (r * .90 - L / 2), y - .035, z + math.cos(a) * (r * .90 - L / 2)), (W, .02, L), K_, (0, a, 0), bev=0)
    ANCH.append(((x, y - .04, z), r))


def arch(x, z, w, h, m, y=-.5, th=.03):
    pts = [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h * .6)] + [(x + w / 2 - w * .5 * (1 - math.cos(t)), z + h * .6 + h * .4 * math.sin(t)) for t in (.35, .7, 1.05, 1.35)] + [(x, z + h)] + [(x - w / 2 + w * .5 * (1 - math.cos(t)), z + h * .6 + h * .4 * math.sin(t)) for t in (1.35, 1.05, .7, .35)] + [(x - w / 2, z + h * .6)]
    slab(pts, th, m, loc=(0, y, 0), bev=.2)


def spire(x, y, z, r, h, m, tip, n=8): cyl((x, y, z), (x, y, z + h), r, .01, m, n); ball((x, y, z + h), r * .16 + .015, tip)


def studio(c, k=1.): x, z = c; light((x - 3 * k, -5 * k, z + 4 * k), (x, 0, z), 2.6 * k, 620 * k * k, (1, .88, .7)); light((x + 5 * k, -3 * k, z), (x, 0, z), 3 * k, 110 * k * k, (.7, .82, 1)); light((x + 1 * k, 4 * k, z + 4 * k), (x, 0, z), 2 * k, 420 * k * k, (1, .76, .46))


def peg(x, y, h, cloth, cap, skin, kind, arm=0):
    """Small paper-doll worker, no face."""
    cyl((x, y, 0), (x, y, h * .66), .24, .17, cloth, 32); ball((x, y, h * .66), .17, cloth, (1, 1, .55)); ball((x, y, h * .84), .155, skin, (.92, .95, 1.1))
    if kind == 0: ball((x, y, h * .91), .185, cap, (1.05, 1.05, .62)); ball((x + .06, y - .10, h * .97), .09, cap, (1.2, .8, .7))
    elif kind == 1: cyl((x, y, h * .87), (x, y, h * .99), .16, .145, cap, 32)
    else: ball((x, y, h * .90), .165, cap, (1, 1, .75))
    for s in (-1, 1):
        up = arm and (arm == 2 or s > 0); e = (x + s * .34, y - .05, h * (1.02 if up else .34)); cyl((x + s * .15, y - .02, h * .62), e, .065, .05, cloth, 20); ball(e, .06, skin)


cr, org, ink, brick, teal, stone = (PAPER(n, c) for n, c in (("cr", CREAM), ("org", ORANGE), ("ink", INK), ("brick", BRICK), ("teal", TEALP), ("stone", STONE)))
brass = mat("brass", BRASS, .28, 1.); mus = PAPER("mus", (.80, .42, .05)); navy = PAPER("navy", (.02, .035, .10)); skin = PAPER("skin", (.42, .22, .11)); white = PAPER("white", (.86, .80, .68))
if which in ("dial_a", "dial_b"):
    a = which == "dial_a"; rim = brass if a else teal; face((0, 0, 0), 1.6, rim)
    lathe([(1.86, -.1), (1.86, .06), (2.0, .12), (2.12, .04), (2.12, -.1)], org if a else brass, rot=(math.pi / 2, 0, 0))
    for i in range(24 if a else 12): t = i * 2 * math.pi / (24 if a else 12); ball((math.sin(t) * 2.0, -.11, math.cos(t) * 2.0), .05 if a else .085, brass if a else org)
    studio((0, 0)); camera((0, -12, 0), (0, 0, 0), 78, 1300, 1300)
elif which == "watch":
    face((0, 0, 0), 1.3, brass); cyl((0, 0, 1.45), (0, 0, 1.78), .13, .13, brass); cyl((0, 0, 1.78), (0, 0, 1.96), .20, .20, brass, 24)
    bpy.ops.mesh.primitive_torus_add(major_radius=.30, minor_radius=.05, location=(0, 0, 2.18), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(brass)
    studio((0, .4)); camera((0, -12, .4), (0, 0, .4), 88, 1000, 1200)
elif which == "tower":                                                  # Gothic university clock tower (invented design)
    box((0, 0, .2), (2.5, 2.5, .4), stone); box((0, 0, 1.5), (1.9, 1.9, 2.4), cr); arch(0, .4, .9, 1.7, ink, -.96); arch(0, .4, 1.15, 1.95, org, -.95, .02)
    box((0, 0, 2.75), (2.1, 2.1, .16), org); box((0, 0, 4.1), (1.55, 1.55, 2.6), cr); [arch(x, 3.0, .32, 1.5, ink, -.79) for x in (-.38, .0, .38)]; box((0, 0, 5.4), (1.75, 1.75, .14), org)
    box((0, 0, 6.35), (1.62, 1.62, 1.8), cr); face((0, -.82, 6.35), .62, brass); box((0, 0, 7.3), (1.85, 1.85, .16), org)
    for sx in (-1, 1):
        for z0, z1, w in ((.4, 2.9, 1.0), (2.9, 5.5, .80), (5.5, 7.4, .84)): cyl((sx * w, -w, z0), (sx * w, -w, z1), .13, .11, stone, 8)
        spire(sx * .84, -.84, 7.38, .17, .9, org, brass)
    cyl((0, 0, 7.3), (0, 0, 8.4), .62, .55, cr, 8); [arch(x, 7.5, .26, .75, ink, -.60) for x in (-.24, .24)]; spire(0, 0, 8.4, .68, 1.9, teal, brass)
    studio((0, 5), 2.1); camera((0, -26, 5.0), (0, 0, 5.15), 78, 800, 1700)
elif which == "station":                                                # domed railway terminus (invented design)
    box((0, 0, .12), (9.4, 1.6, .24), stone); box((0, .1, 1.35), (9.0, 1.2, 2.3), brick)
    for s in (-1, 1):
        for i in range(4): x = s * (1.55 + i * .82); arch(x, .3, .50, 1.05, cr, -.505, .02); arch(x, .3, .38, .92, ink); arch(x, 1.6, .44, .75, cr, -.505, .02); arch(x, 1.6, .32, .64, ink)
        box((s * 4.2, 0, 1.75), (1.0, 1.5, 3.1), brick); arch(s * 4.2, .3, .6, 1.3, ink, -.78); arch(s * 4.2, 2.0, .5, .9, ink, -.78); box((s * 4.2, 0, 3.35), (1.15, 1.65, .12), cr); spire(s * 4.2, 0, 3.4, .55, 1.3, teal, brass)
    box((0, .1, 2.55), (9.1, 1.3, .12), cr); box((0, -.1, 1.9), (2.2, 1.6, 3.4), brick); arch(0, .25, 1.0, 1.3, cr, -.92, .02); arch(0, .25, .8, 1.12, ink, -.94)
    slab([(-1.2, 3.55), (1.2, 3.55), (0, 4.75)], .1, cr, loc=(0, -.85, 0)); box((0, -.1, 3.58), (2.35, 1.75, .12), cr); face((0, -.94, 2.45), .68, brass)
    cyl((0, .1, 3.6), (0, .1, 4.7), .95, .95, brick, 16); lathe([(.98 * math.cos(math.radians(k * 6)), 4.7 + 1.25 * math.sin(math.radians(k * 6))) for k in range(15)] + [(.05, 6.05), (0, 6.5)], teal, loc=(0, .1, 0)); ball((0, .1, 6.1), .12, brass)
    studio((0, 2.6), 1.9); camera((0, -26, 2.9), (0, 0, 2.95), 76, 1800, 1200)
elif which == "hall":                                                   # municipal building with a tall central tower (invented design)
    box((0, 0, .12), (9.4, 1.6, .24), stone); box((0, .1, 1.2), (9.0, 1.2, 2.0), cr); box((0, .1, 2.25), (9.2, 1.35, .12), teal)
    for s in (-1, 1):
        for i in range(4): x = s * (1.5 + i * .72); arch(x, .3, .40, .85, ink); arch(x, 1.3, .32, .7, ink)
        box((s * 4.25, 0, 1.5), (.9, 1.5, 2.6), cr); arch(s * 4.25, .3, .5, 1.2, ink, -.78); arch(s * 4.25, 1.7, .4, .8, ink, -.78); box((s * 4.25, 0, 2.85), (1.02, 1.62, .1), teal); lathe([(.48 * math.cos(math.radians(k * 10)), 2.9 + .6 * math.sin(math.radians(k * 10))) for k in range(9)] + [(0, 3.75)], mus, loc=(s * 4.25, 0, 0))
    box((0, -.1, 2.2), (1.9, 1.7, 4.0), cr); arch(0, .25, .9, 1.5, teal, -.97, .02); arch(0, .25, .72, 1.3, ink, -.99); box((0, -.1, 4.2), (2.1, 1.9, .14), teal); face((0, -.98, 3.15), .70, teal)
    box((0, -.1, 4.8), (1.4, 1.3, 1.1), cr); [arch(x, 4.35, .28, .8, ink, -.77) for x in (-.38, 0, .38)]; box((0, -.1, 5.4), (1.6, 1.5, .12), teal); lathe([(.72 * math.cos(math.radians(k * 6)), 5.46 + .95 * math.sin(math.radians(k * 6))) for k in range(15)] + [(.04, 6.6), (0, 7.0)], mus, loc=(0, -.1, 0)); ball((0, -.1, 6.55), .10, brass)
    studio((0, 2.8), 1.9); camera((0, -26, 3.1), (0, 0, 3.2), 74, 1800, 1300)
elif which == "loco":
    def wheel(x, z, r, m=org):
        for y in (-.62,): lathe([(r, -.06), (r, .06), (r * .86, .07), (r * .86, -.06)], ink, loc=(x, y, z), rot=(math.pi / 2, 0, 0)); [box((x, y, z), (r * 1.8, .05, r * .10), m, (0, i * math.pi / 5, 0), .01) for i in range(5)]; lathe([(0, .1), (r * .2, .1), (r * .2, 0)][::-1], brass, loc=(x, y, z), rot=(math.pi / 2, 0, 0))
    cyl((-1.0, 0, 1.55), (2.6, 0, 1.55), .62, .62, teal); [cyl((x, 0, 1.55), (x + .08, 0, 1.55), .64, .64, brass) for x in (-.6, .5, 1.6, 2.5)]; cyl((2.6, 0, 1.55), (2.72, 0, 1.55), .60, .5, ink)
    cyl((2.15, 0, 2.05), (2.15, 0, 2.85), .17, .20, ink); cyl((2.15, 0, 2.85), (2.15, 0, 3.02), .20, .30, brass); lathe([(.28, 2.05), (.28, 2.35), (.2, 2.5), (0, 2.56)], brass, loc=(1.0, 0, 0)); lathe([(.2, 2.1), (.2, 2.3), (.12, 2.42), (0, 2.45)], brass, loc=(.1, 0, 0))
    box((.6, 0, .82), (4.6, 1.1, .16), org); box((-1.65, 0, 1.75), (1.3, 1.25, 1.7), teal); box((-1.65, 0, 2.68), (1.6, 1.45, .12), org); slab([(-1.95, 1.75), (-1.35, 1.75), (-1.35, 2.35), (-1.95, 2.35)], .02, ink, loc=(0, -.64, 0))
    box((-3.45, 0, 1.35), (1.8, 1.15, 1.1), teal); box((-3.45, 0, .82), (2.0, 1.1, .16), org); random.seed(2); [ball((-4.1 + random.random() * 1.3, -.25 + random.random() * .5, 1.92), .22, ink) for i in range(12)]
    [wheel(x, .66, .64) for x in (-1.3, .1, 1.5)]; [wheel(x, .36, .34) for x in (2.45, -2.9, -4.0)]; box((.15, -.74, .62), (2.9, .06, .11), brass); slab([(2.9, .1), (3.45, .1), (2.95, .8)], .5, org); box((0, -.62, -.04), (9.2, .14, .08), ink)
    studio((-.6, 1.4), 1.5); camera((1.2, -17, 2.3), (-.65, 0, 1.4), 72, 1700, 800)
elif which == "gov":                                                    # an official, not a likeness: no face on purpose
    pale = PAPER("pale", (.66, .44, .30)); gr = PAPER("gr", (.50, .44, .36)); ball((0, 0, 2.18), .5, pale, (.86, .92, 1.12)); cyl((0, 0, 1.3), (0, 0, 1.85), .22, .20, pale); ball((0, -.47, 2.12), .10, pale, (.7, .8, 1.3))
    slab([(-.36, .12), (-.2, .12), (0, .03), (.2, .12), (.36, .12), (.30, -.06), (.1, -.07), (0, -.02), (-.1, -.07), (-.30, -.06)], .04, gr, loc=(0, -.46, 1.92)); [ball((s * .42, -.05, 2.0), .13, gr, (.5, .9, 2.1)) for s in (-1, 1)]
    cushion((0, 0, .55), (1.8, .78, 1.5), navy, r=.36); slab([(-.18, 1.42), (.18, 1.42), (.22, 1.22), (-.22, 1.22)], .05, org, loc=(0, -.40, 0)); [ball((s * .22, -.43, z), .055, brass, (1, .5, 1)) for s in (-1, 1) for z in (.95, .65, .35, .05)]; [box((0, -.42, z), (.42, .02, .035), brass, bev=0) for z in (.95, .65, .35)]
    for s in (-1, 1): ball((s * .74, -.05, 1.28), .25, brass, (1.15, 1, .42)); [cyl((s * (.56 + i * .06), -.28, 1.22), (s * (.57 + i * .065), -.33, 1.0), .022, .022, brass, 8) for i in range(7)]
    slab([(-.28, 1.3), (-.12, 1.36), (.62, .02), (.40, -.04)], .02, org, loc=(0, -.445, 0)); ball((-.42, -.44, .72), .12, brass, (1, .4, 1)); ball((-.42, -.48, .72), .06, org, (1, .4, 1))
    slab([(-.95, .0), (.95, .0), (.62, .34), (.22, .56), (0, .60), (-.22, .56), (-.62, .34)], .24, navy, loc=(0, 0, 2.50)); slab([(-.95, -.03), (.95, -.03), (.95, .05), (-.95, .05)], .25, brass, loc=(0, 0, 2.50)); random.seed(5)
    for i in range(26): t = i / 25; x = -.55 + 1.1 * t; ball((x, -.05 + random.random() * .1, 3.02 + .20 * math.sin(math.pi * t) + random.random() * .06), .13, white if i % 5 else org, (1, .8, 1.2))
    studio((0, 1.4)); camera((0, -9.5, 1.9), (0, 0, 1.55), 72, 1100, 1300)
elif which == "lamp":                                                   # gas street lamp
    lathe([(0, 0), (.42, 0), (.42, .12), (.26, .2), (.16, .5), (.10, .7), (.075, 3.4), (.13, 3.45), (.13, 3.55), (0, 3.55)], ink); [lathe([(.0, z), (.15, z), (.15, z + .07), (0, z + .07)], brass) for z in (.75, 2.4)]
    cyl((-.4, 0, 3.1), (.4, 0, 3.1), .035, .035, ink); g = mat("glow", (1, .75, .35), .3); n = next(q for q in g.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); n.inputs["Emission Color"].default_value = (1, .55, .15, 1); n.inputs["Emission Strength"].default_value = 3
    cyl((0, 0, 3.6), (0, 0, 4.35), .20, .34, g, 6); [cyl((.205 * math.cos(i * math.pi / 3), .205 * math.sin(i * math.pi / 3), 3.58), (.35 * math.cos(i * math.pi / 3), .35 * math.sin(i * math.pi / 3), 4.37), .025, .025, ink, 8) for i in range(6)]; cyl((0, 0, 4.36), (0, 0, 4.72), .42, .10, org, 6); ball((0, 0, 4.8), .09, brass)
    studio((0, 2.4), 1.2); camera((0, -14, 2.7), (0, 0, 2.42), 80, 600, 1500)
elif which == "coins":
    random.seed(8)
    for x, n in ((-.8, 9), (0, 14), (.8, 6)):
        for i in range(n): ox, oy = random.random() * .06, random.random() * .06; lathe([(0, 0), (.36, 0), (.38, .02), (.38, .08), (.36, .10), (.30, .10), (.29, .085), (0, .085)][::-1], brass, loc=(x + ox, oy, i * .105))
    for x, y in ((-.35, -.7), (.5, -.75)): lathe([(0, 0), (.36, 0), (.38, .02), (.38, .08), (.36, .10), (.30, .10), (.29, .085), (0, .085)][::-1], brass, loc=(x, y, 0))
    studio((0, .7)); camera((.6, -9, 3.0), (0, 0, .62), 100, 1000, 800)
elif which == "ballot":
    box((0, 0, .8), (1.7, 1.2, 1.6), teal); box((0, 0, 1.63), (1.85, 1.35, .12), org); box((0, -.0, 1.70), (.8, .12, .03), ink, bev=0); [box((s * .80, -.60, .8), (.12, .06, 1.6), brass) for s in (-1, 1)]; slab([(-.42, .5), (.42, .5), (.42, 1.1), (-.42, 1.1)], .02, cr, loc=(0, -.62, 0)); slab([(-.20, .80), (-.12, .88), (-.04, .78), (.20, 1.02), (.27, .94), (-.04, .62)], .02, org, loc=(0, -.65, 0)); studio((0, .9)); camera((.8, -9, 3.0), (0, 0, .86), 100, 900, 900)
elif which == "mill":
    box((0, 0, 1.1), (6.2, 1.6, 2.2), brick)
    for i in range(5): x = -3.1 + i * 1.24; slab([(x, 2.2), (x + 1.24, 2.2), (x + .12, 2.95), (x, 2.95)], .8, teal); slab([(x + .2, 2.28), (x + .95, 2.28), (x + .2, 2.78)], .02, mus, loc=(0, -.82, 0))
    for r in range(2):
        for i in range(9): x = -2.72 + i * .68; box((x, -.80, .72 + r * .9), (.42, .05, .52), cr, bev=.01); box((x, -.825, .72 + r * .9), (.34, .05, .44), ink, bev=0); box((x, -.85, .72 + r * .9), (.03, .03, .44), cr, bev=0); box((x, -.85, .72 + r * .9), (.34, .03, .03), cr, bev=0)
    box((0, 0, 2.2), (6.35, 1.7, .10), cr)
    for x, h in ((-2.2, 6.0), (2.5, 5.2)): cyl((x, .3, 2.2), (x, .3, h), .32, .22, brick); [cyl((x, .3, z), (x, .3, z + .14), .29, .29, cr) for z in (h - .5, h - .06)]
    studio((0, 2.6), 1.6); camera((1, -19, 3.4), (0, 0, 2.85), 72, 1500, 1300)
elif which in ("work_a", "work_b", "work_c"):
    i = "abc".index(which[-1]); peg(0, 0, 1.9, (cr, mus, teal)[i], (org, ink, brick)[i], skin, i, (1, 2, 1)[i]); studio((0, 1)); camera((.3, -9, 1.5), (0, 0, 1.0), 104, 700, 1000)
elif which == "office":                                                 # timekeeper's booth
    wood = mat("wood", (.34, .17, .06), .6, bump=.4, bscale=14); box((0, 0, .1), (2.7, 1.7, .2), stone); box((0, 0, 1.3), (2.4, 1.4, 2.3), wood); [box((x, -.71, 1.3), (.04, .04, 2.3), ink, bev=0) for x in (-1.0, -.6, .6, 1.0)]
    box((0, -.72, .85), (1.0, .05, 1.3), ink); box((0, -.74, .34), (1.1, .14, .1), org); slab([(-1.5, 2.4), (1.5, 2.4), (0, 3.45)], .9, org); slab([(-1.2, 2.45), (1.2, 2.45), (0, 3.28)], .02, cr, loc=(0, -.92, 0)); face((0, -.80, 1.95), .40, brass); studio((0, 1.6), 1.1); camera((.8, -12, 2.4), (0, 0, 1.68), 88, 1000, 1100)
elif which == "temple":                                                 # columned fire-temple front, exterior only (invented design)
    for i in range(3): box((0, -.2 - .16 * (2 - i), .1 + i * .18), (6.4 - i * .3, 2.2, .18), stone)
    box((0, .3, 2.1), (5.6, 1.4, 3.2), cr); arch(0, .55, 1.0, 2.2, brass, -.41, .02); arch(0, .55, .82, 2.0, ink, -.43)
    for x in (-2.4, -1.45, 1.45, 2.4): cyl((x, -.75, .55), (x, -.75, 3.3), .21, .17, white, 20); [cyl((x, -.75, z), (x, -.75, z + .14), .29, .29, brass, 24) for z in (.55, 3.2)]; box((x, -.75, 3.42), (.62, .5, .16), white)
    [arch(x, 1.0, .42, 1.3, teal, -.41, .02) for x in (-1.93, 1.93)]; box((0, -.25, 3.65), (6.0, 1.7, .32), cr); box((0, -.3, 3.88), (6.2, 1.8, .12), org); [box((-2.8 + i * .4, -.4, 4.05), (.2, 1.5, .24), cr) for i in range(15)]
    box((0, -.3, 4.35), (1.7, 1.2, .5), cr); lathe([(0, 4.6), (.45, 4.6), (.30, 4.72), (.14, 4.85), (.14, 5.0), (.42, 5.18), (.46, 5.26), (0, 5.26)], brass, loc=(0, -.4, 0)); studio((0, 2.5), 1.5); camera((0, -20, 2.9), (0, 0, 2.62), 84, 1500, 1200)

S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -.15
S.render.filepath = os.path.join(OUT, which + ".png"); bpy.ops.render.render(write_still=True)

C_ = S.camera; bpy.context.view_layer.update(); out = []
for p, r in ANCH:
    a, b = world_to_camera_view(S, C_, Vector(p)), world_to_camera_view(S, C_, Vector(p) + Vector((r, 0, 0))); W, H = S.render.resolution_x, S.render.resolution_y; out.append([a.x * W, (1 - a.y) * H, (b.x - a.x) * W])
json.dump(out, open(os.path.join(OUT, which + ".json"), "w"))
