#!/usr/bin/env python3
"""Render the 3D props with Blender/Cycles as transparent cut-outs.
usage: props.py <rooster|hen|rocket|open|ship|light|bust|police|customs|dentist|boat|modern|tea|sugar|cigs|coop|palm|ramp> [samples]   -> renders/props/<name>.png"""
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


def bird(kind):
    """Papercraft bird: a metaball body shingled with hundreds of cut-paper feathers. Faces +x."""
    cock = kind == "rooster"; random.seed(7 if cock else 9)
    mb = bpy.data.metaballs.new("mb"); mb.resolution = .06; mb.render_resolution = .06; mb.threshold = .3
    mo = bpy.data.objects.new("mb", mb); S.collection.objects.link(mo)
    parts = [((0, 0, 1.0), .62), ((.28, 0, 1.06), .56), ((-.32, 0, 1.08), .5), ((-.62, 0, 1.24), .32), ((.5, 0, 1.36), .36), ((.60, 0, 1.62), .30), ((.66, 0, 1.86), .27), ((.70, 0, 2.02), .27)] if cock else \
            [((0, 0, .92), .68), ((.28, 0, .96), .58), ((-.36, 0, 1.0), .56), ((-.72, 0, 1.2), .34), ((.50, 0, 1.24), .36), ((.58, 0, 1.46), .29), ((.62, 0, 1.64), .27)]
    for c, r in parts: e = mb.elements.new(); e.co = c; e.radius = r * 1.45
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); bpy.data.objects.remove(mo)
    base = mat("base", (.35, .09, .02) if cock else (.55, .38, .2), .9); b = bpy.data.objects.new("body", me); S.collection.objects.link(b); smooth(b); me.materials.clear(); me.materials.append(base)
    H = 2.02 if cock else 1.64; hx = .70 if cock else .62
    pal = [PAPER(f"f{i}", c, sheen=.2) for i, c in enumerate([(.85, .42, .06), (.78, .24, .03), (.50, .08, .02), (.20, .03, .015), (.02, .055, .06)] if cock else [(.86, .74, .54), (.72, .50, .28), (.55, .31, .14), (.40, .2, .08), (.20, .1, .05)])]
    V, F, MI = [], [], []
    def feather(p, n, d, L, W, mi, lift=.25):
        d = (d - n * d.dot(n)).normalized(); s = n.cross(d); k = len(V)
        prof = [(0, .35), (.25, .85), (.5, 1), (.75, .85), (.92, .5), (1, .0)]
        for u, w in prof:
            c = p + d * L * u + n * (.012 + L * lift * u * u * .55)
            V.extend([c + s * W * w - n * W * .22 * w, c + n * W * .10, c - s * W * w - n * W * .22 * w])
        for i in range(len(prof) - 1):
            a = k + i * 3; F.extend([(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]); MI.extend([mi, mi])
    faces = [(f.center.copy(), f.normal.copy()) for f in me.polygons]; random.shuffle(faces); kept = []
    for c, n in faces:
        head = c.z > H - .12; neck = c.z > (1.38 if cock else 1.22) and c.x > .25
        L = .085 if head else (.26 if neck and cock else .16 if neck else .22); sp = L * (.36 if neck else .40)
        if any((c - q).length_squared < sp * sp for q in kept): continue
        kept.append(c); flow = Vector((-.35, 0, -1)) if neck else Vector((-1, 0, -.18))
        r = random.random()
        mi = (0 if r < .75 else 1) if neck else ((1 if r < .45 else 2) if c.x > -.1 else (2 if r < .5 else 3)) if cock else (0 if c.x > .2 and r < .8 else 1 if r < .6 else 2)
        feather(c, n, flow, L * (.9 + .25 * r), L * (.26 if neck and cock else .36), mi)
    for sd in (-1, 1):                                                   # layered wings
        for row, (cnt, L, z0, mi) in enumerate([(9, .62, .92, 4 if cock else 3), (8, .44, 1.04, 3 if cock else 2), (7, .3, 1.16, 1 if cock else 1), (6, .22, 1.25, 0)]):
            for i in range(cnt):
                u = i / (cnt - 1); p = Vector((.30 - .62 * u + .05 * row, sd * (.60 + .03 * (3 - row) + .05 * math.sin(math.pi * u)) * (1 if cock else 1.06), z0 - .14 * (1 - u) + .10 * u - (0 if cock else .06)))
                feather(p + Vector((0, sd * .03 * row, 0)), Vector((0, sd, .12)).normalized(), Vector((-1, 0, -.16 + .34 * u)), L, .085, mi, .06)
    n_t = 13 if cock else 9
    for i in range(n_t):                                                 # tail
        u = i / (n_t - 1); y = (random.random() - .5) * .22
        if cock:
            pts = []; R = .55 + .55 * u; a0 = math.radians(150 - 75 * u)
            for k in range(13):
                t = k / 12; a = a0 + t * math.radians(95 + 30 * u); pts.append(Vector((-.78 + .04 * i * .2 + (math.cos(a) - math.cos(a0)) * R, y * (1 + t), 1.26 + (math.sin(a) - math.sin(a0)) * R + t * (.62 + .5 * u))))
            k0 = len(V)
            for k, p in enumerate(pts):
                t = k / 12; q = (pts[min(12, k + 1)] - pts[max(0, k - 1)]).normalized(); nn = Vector((-q.z, 0, q.x)); w = .085 * math.sin(math.pi * min(1, .12 + t * .88)) ** .6 + .004
                V.extend([p + nn * w, p + Vector((0, -.035, 0)), p - nn * w])
            for k in range(12): a = k0 + k * 3; F.extend([(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]); MI.extend([4 if i % 4 else 3] * 2)
        else:
            feather(Vector((-.78, y, 1.22)), Vector((0, -1 if i % 2 else 1, .05)).normalized(), Vector((-1, 0, .25 + 1.0 * u)), .62, .10, 3 if i % 2 else 4, .02)
    fm = bpy.data.meshes.new("fe"); fm.from_pydata([tuple(v) for v in V], [], F); fo = bpy.data.objects.new("fe", fm); S.collection.objects.link(fo); [fm.materials.append(m) for m in pal]
    for p, mi in zip(fm.polygons, MI): p.material_index = mi
    so = fo.modifiers.new("so", "SOLIDIFY"); so.thickness = .008
    red = PAPER("red", (.72, .03, .02)); yel = PAPER("yel", (.85, .48, .08)); blk = mat("eye", (.01, .01, .01), .08); wh = mat("wh", (.9, .8, .5), .4)
    if cock: comb = [(-.24, .05), (-.36, .30), (-.20, .22), (-.18, .46), (-.04, .28), (.02, .50), (.12, .27), (.22, .40), (.24, .16), (.27, .02), (.1, -.05), (-.1, -.05)]
    else: comb = [(-.10, .03), (-.13, .15), (-.03, .12), (.0, .20), (.07, .12), (.14, .15), (.17, .02), (.05, -.05)]
    slab(comb, .035, red, loc=(hx, 0, H + .20))
    for s in (-1, 1): ball((hx + .20, s * .06, H - .22), .10 if cock else .06, red, (.75, .5, 1.5)); ball((hx + .11, s * (.23 if cock else .25), H + .02), .075, wh); ball((hx + .125, s * (.275 if cock else .295), H + .025), .048, blk)
    cyl((hx + .20, 0, H), (hx + .50, 0, H - .06), .095, .008, yel)
    for s in (-1, 1):
        x = .02 + s * .10; y = s * .2; ball((x - .02, y, .58), .19, pal[2 if cock else 1], (1, .9, 1.1)); cyl((x, y, .55), (x + .04, y, .06), .05, .04, yel)
        for a in (-.5, 0, .5, math.pi): cyl((x + .04, y, .06), (x + .04 + math.cos(a) * (.26 if a != math.pi else .15), y + math.sin(a) * .26, .025), .035, .014, yel, 12)
    light((2.5, -4, 4.5), (0, 0, 1.2), 2, 420, (1, .88, .7)); light((-4, -2.5, 2), (0, 0, 1.2), 3, 90, (.75, .88, 1)); light((-1, 4, 4), (0, 0, 1.4), 1.5, 380, (1, .78, .5))
    camera((1.5, -8.2, 2.2), (-.24, 0, 1.28), 72, 1300, 1300)


def rocket(opening):
    """1930s mail rocket, nose +x: firework tube, fins, wooden guide stick."""
    tin = PAPER("tin", CREAM); org = PAPER("org", ORANGE); ink = PAPER("ink", INK); wood = mat("wood", (.34, .17, .06), .6, bump=.4, bscale=14)
    prof = [(0, 0), (.30, 0), (.33, .03), (.33, 3.0)]; lathe(prof[::-1], tin, rot=(0, math.pi / 2, 0))
    lathe([(.0, 1.0)] + [(.36 * (1 - k / 14) ** .72, 0 + k / 14) for k in range(14, -1, -1)] + [(0, 0)], org, loc=(3.0, 0, 0), rot=(0, math.pi / 2, 0))
    for a, b, m in ((.16, .30, ink), (.38, .62, org), (2.72, 2.84, ink)): lathe([(.33, a), (.342, a), (.342, b), (.33, b)], m, rot=(0, math.pi / 2, 0))
    lathe([(0, -.22), (.21, -.22), (.17, 0), (0, 0)][::-1], ink, rot=(0, math.pi / 2, 0))
    fin = [(-.12, .28), (.72, .28), (.18, .86), (-.42, .92)]
    slab(fin, .025, org); slab([(x, -z) for x, z in fin][::-1], .025, org); slab([(x, -y) for x, y in fin][::-1], .025, org, axis="z")
    cyl((-1.9, -.30, -.30), (2.3, -.30, -.30), .042, .042, wood)
    for x in (.9, 2.1): lathe([(.34, x - .03), (.352, x - .03), (.352, x + .03), (.34, x + .03)], wood, rot=(0, math.pi / 2, 0))
    if opening:                                                          # cargo door
        dk = mat("dk", (.02, .012, .008), .9); fr = PAPER("fr", ORANGE)
        for m, k, y in ((fr, 1.10, -.325), (dk, .92, -.345)):
            pts = [(1.5 + .52 * k * (abs(math.cos(t)) ** .5) * math.copysign(1, math.cos(t)), .20 * k * (abs(math.sin(t)) ** .5) * math.copysign(1, math.sin(t)) + .03) for t in [2 * math.pi * i / 40 for i in range(40)]]
            slab(pts, .02, m, loc=(0, y, 0))
    light((-1, -4, 4), (1, 0, 0), 2, 420, (1, .9, .74)); light((4, -3, -1.5), (1, 0, 0), 3, 90, (.7, .85, 1)); light((1, 4, 3), (1, 0, 0), 1.5, 260, (1, .75, .45))
    camera((1.05, -11, 1.6), (1.05, 0, 0), 62, 1800, 700)


if which in ("rooster", "hen"): bird(which)
elif which in ("rocket", "open"): rocket(which == "open")
elif which == "ship":
    hull = PAPER("hull", INK); red = PAPER("red", ORANGE); wh = PAPER("wh", CREAM); wood = mat("wood", (.34, .17, .06), .6); glass = mat("gl", (.03, .03, .03), .15)
    sec = [(-3.2, .2), (-2.6, .62), (0, .72), (1.9, .60), (2.9, .22), (3.5, .02)]
    def hullmesh(z0, z1, k0, k1, m):
        vs, fs = [], []
        for x, w in sec: xx = x * (.93 if z0 < 0 else 1); vs += [(xx, -w * k0, z0), (x, -w * k1, z1), (x, w * k1, z1), (xx, w * k0, z0)]
        for i in range(len(sec) - 1):
            a = i * 4; b = a + 4; fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
        fs += [(0, 1, 2, 3), (len(vs) - 1, len(vs) - 2, len(vs) - 3, len(vs) - 4)]
        me = bpy.data.meshes.new("h"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("h", me); S.collection.objects.link(o); me.materials.append(m)
    hullmesh(-.45, .1, .75, .9, red); hullmesh(.1, .85, .9, 1.0, hull); hullmesh(.85, .95, 1.03, 1.03, wh)
    box((-.5, 0, 1.2), (3.2, 1.0, .5), wh); box((-.3, 0, 1.62), (2.3, .85, .38), wh); box((.65, 0, 1.98), (.6, .95, .4), wh); box((-.5, 0, 1.46), (3.4, 1.15, .05), wood); box((-.3, 0, 1.83), (2.5, 1.0, .05), wood)
    for i in range(9): ball((-1.85 + i * .34, -.51, 1.22), .075, glass, (1, .3, 1))
    for i in range(6): box((-1.2 + i * .33, -.43, 1.64), (.17, .04, .16), glass, bev=0)
    for i in range(3): box((.47 + i * .18, -.48, 2.02), (.12, .04, .16), glass, bev=0)
    cyl((-.55, 0, 1.8), (-.68, 0, 3.1), .26, .24, red); cyl((-.655, 0, 2.86), (-.69, 0, 3.16), .255, .25, hull); cyl((2.1, 0, .9), (2.1, 0, 3.2), .04, .025, wood); cyl((-2.6, 0, .9), (-2.6, 0, 2.7), .04, .025, wood)
    cyl((2.1, 0, 3.1), (3.4, 0, .95), .008, .008, hull); cyl((2.1, 0, 3.1), (-2.6, 0, 2.6), .008, .008, hull)
    for i in range(12): cyl((-2.7 + i * .5, -.70 + abs(i - 5) * .015, .95), (-2.7 + i * .5, -.70 + abs(i - 5) * .015, 1.12), .012, .012, wh, 8)
    light((-3, -5, 6), (0, 0, 1), 3, 900, (1, .88, .7)); light((5, -4, 2), (0, 0, 1), 3, 160, (.7, .85, 1)); light((0, 5, 5), (0, 0, 1), 2, 500, (1, .78, .5))
    camera((1.5, -13, 3.0), (.1, 0, 1.3), 62, 1700, 1000)
elif which == "light":
    wh = PAPER("wh", CREAM); org = PAPER("org", ORANGE); ink = PAPER("ink", INK); rock = PAPER("rock", SEPIA); glow = mat("glow", (1, .7, .25), .3); g = next(n for n in glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); g.inputs["Emission Color"].default_value = (1, .55, .15, 1); g.inputs["Emission Strength"].default_value = 5
    R = lambda z: .72 - .30 * z / 4
    for i in range(5): z0, z1 = i * .8, (i + 1) * .8; lathe([(R(z0), z0), (R(z1), z1)], org if i % 2 else wh)
    lathe([(0, 4), (.62, 4), (.64, 4.06), (.62, 4.14), (0, 4.14)], ink); lathe([(0, 4.14), (.27, 4.14), (.27, 4.75), (0, 4.75)], glow); lathe([(.46, 4.75), (.40, 4.86), (.08, 5.2), (.05, 5.35), (0, 5.36)], org)
    for i in range(10): a = i * math.pi / 5; cyl((.33 * math.cos(a), .33 * math.sin(a), 4.14), (.33 * math.cos(a), .33 * math.sin(a), 4.78), .016, .016, ink, 8); cyl((.58 * math.cos(a), .58 * math.sin(a), 4.14), (.58 * math.cos(a), .58 * math.sin(a), 4.42), .014, .014, ink, 8)
    bpy.ops.mesh.primitive_torus_add(major_radius=.58, minor_radius=.016, location=(0, 0, 4.42)); bpy.context.object.data.materials.append(ink)
    slab([(-.17, 0), (.17, 0), (.17, .42), (.1, .55), (-.1, .55), (-.17, .42)], .05, ink, loc=(0, -.70, .02)); [box((0, -R(z) - .0, z), (.15, .06, .24), ink) for z in (1.6, 2.9)]
    random.seed(3)
    for i in range(24): a = random.random() * 6.28; r = .55 + random.random() * .75; o = ball((r * math.cos(a), r * math.sin(a), -.12), .30 + random.random() * .25, rock, (1.2, 1, .7)); d = o.modifiers.new("d", "DECIMATE"); d.ratio = .03; [setattr(p, "use_smooth", False) for p in o.data.polygons]
    light((-3, -5, 6), (0, 0, 2.4), 3, 800, (1, .88, .7)); light((5, -3, 2), (0, 0, 2.4), 3, 160, (.7, .85, 1)); light((1, 5, 6), (0, 0, 2.4), 2, 500, (1, .78, .5)); camera((1, -14, 3.2), (0, 0, 2.45), 62, 800, 1500)
elif which in ("bust", "police", "customs", "dentist"):
    skin = PAPER("skin", (.62, .40, .24)); suit = PAPER("suit", (.12, .075, .045)); shirt = PAPER("shirt", CREAM); org = PAPER("org", ORANGE); ink = PAPER("ink", INK); brass = mat("brass", (.85, .55, .2), .25, 1.); khaki = PAPER("kh", (.42, .28, .13)); wh = PAPER("wh2", (.85, .78, .64)); mir = mat("mir", (.85, .85, .85), .06, 1.)
    if which == "bust":                                                 # anonymous mannequin: no face, on purpose
        head = lathe([(0, 1.02)] + [(.46 * math.sin(math.pi * k / 20) ** .75, .5 - .56 * math.cos(math.pi * k / 20) * -1 - .0) for k in range(1, 20)][::1] + [(0, -.06)], skin, loc=(0, 0, 1.70)) if False else ball((0, 0, 2.18), .5, skin, (.86, .92, 1.12))
        cyl((0, 0, 1.3), (0, 0, 1.85), .22, .20, skin); ball((0, -.47, 2.12), .10, skin, (.7, .8, 1.3)); [ball((s * .43, 0, 2.15), .11, skin, (.5, .8, 1.2)) for s in (-1, 1)]
        slab([(-.32, .05), (-.16, .10), (0, .04), (.16, .10), (.32, .05), (.2, -.02), (0, -.03), (-.2, -.02)], .035, ink, loc=(0, -.46, 1.93))   # moustache
        body = cushion((0, 0, .55), (1.75, .78, 1.5), suit, r=.36)
        slab([(-.30, 1.42), (.30, 1.42), (.0, .42)], .03, shirt, loc=(0, -.40, 0)); slab([(-.07, 1.28), (.07, 1.28), (.10, .62), (0, .5), (-.10, .62)], .03, org, loc=(0, -.44, 0)); ball((0, -.46, 1.30), .085, org)
        for s in (-1, 1): slab([(s * .30, 1.46), (s * .50, 1.30), (s * .36, 1.02), (s * .02, .40), (s * .16, 1.0)][::s], .035, khaki, loc=(0, -.42, 0)); slab([(s * .30, 1.46), (s * .12, 1.42), (s * .06, 1.24), (s * .24, 1.30)][::s], .03, shirt, loc=(0, -.47, 0))
        for z in (.22, -.05): ball((.0, -.41, z), .05, brass, (1, .5, 1))
    elif which == "police":                                            # pith helmet with badge
        lathe([(.0, .62), (.05, .60), (.22, .56), (.40, .42), (.50, .20), (.53, 0)], wh, loc=(0, 0, 2.38)); lathe([(.53, .0), (.80, -.10), (.80, -.13), (.5, -.04)], wh, loc=(0, 0, 2.38)); lathe([(.52, .03), (.545, .03), (.53, .13), (.505, .13)], org, loc=(0, 0, 2.38)); ball((0, 0, 3.02), .06, brass)
        slab([(.17 * math.cos(math.pi / 2 + i * math.pi / 8) * (1 if i % 2 == 0 else .62), .17 * math.sin(math.pi / 2 + i * math.pi / 8) * (1 if i % 2 == 0 else .62)) for i in range(16)], .025, brass, loc=(0, -.56, 2.62))
    elif which == "customs":                                           # peaked cap
        lathe([(0, .44), (.40, .42), (.62, .32), (.60, .26), (.47, .14), (.46, -.02)], suit, loc=(0, 0, 2.46)); lathe([(.468, .0), (.48, .0), (.485, .13), (.47, .13)], org, loc=(0, 0, 2.46))
        slab([(-.42, -.14), (-.32, -.50), (-.14, -.64), (.14, -.64), (.32, -.50), (.42, -.14), (.2, -.30), (-.2, -.30)], .02, ink, "z", (0, -.12, 2.44)); slab([(-.13, .0), (.13, 0), (.13, .16), (0, .24), (-.13, .16)], .025, brass, loc=(0, -.53, 2.56))
    else:                                                               # head mirror
        lathe([(.475, 0), (.49, 0), (.485, .11), (.47, .11)], ink, loc=(0, 0, 2.36)); o = lathe([(0, .02), (.12, .03), (.25, .07), (.27, .08), (.27, .05), (.0, -.02)][::-1], mir, loc=(.0, -.58, 2.52), rot=(math.pi / 2, 0, 0)); lathe([(0, -.035), (.27, .045), (.285, .06), (.285, .09), (.265, .085)], brass, loc=(0, -.57, 2.52), rot=(math.pi / 2, 0, 0))
    light((-3, -5, 5), (0, 0, 1.4), 2, 560, (1, .88, .7)); light((4, -3, 1), (0, 0, 1.4), 3, 100, (.7, .85, 1)); light((1, 4, 4), (0, 0, 1.8), 1.5, 420, (1, .75, .45)); camera((0, -9.5, 1.9), (0, 0, 1.45), 78, 1100, 1300)
elif which == "boat":
    wood = mat("wood", (.30, .14, .05), .6, bump=.4, bscale=12); dk = PAPER("dk", INK); org = PAPER("org", ORANGE); wh = PAPER("wh", CREAM)
    vs, fs = [], []; N = 24
    for i in range(N + 1):
        u = i / N * 2 - 1; w = .42 * (1 - abs(u) ** 2.4); z = .55 * abs(u) ** 2.6; x = 2.0 * u; vs += [(x, -w, .42 + z), (x * .96, -w * .6, .05 + z * .8), (x * .96, w * .6, .05 + z * .8), (x, w, .42 + z)]
    for i in range(N): a, b = i * 4, i * 4 + 4; fs += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2)]
    me = bpy.data.meshes.new("b"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("b", me); S.collection.objects.link(o); me.materials.append(wood); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .05; smooth(o)
    ball((.95, 0, .72), .30, wh, (1.1, .8, .85)); ball((.45, 0, .66), .26, wh, (1.1, .8, .8)); ball((.72, -.05, 1.0), .24, org, (1.1, .8, .8)); cyl((-1.1, 0, .4), (-1.0, 0, 1.0), .20, .17, dk); ball((-1.0, 0, 1.25), .17, PAPER("sk", (.36, .19, .09))); ball((-1.0, 0, 1.34), .20, org, (1, 1, .55)); cyl((-1.0, -.1, .95), (-1.45, -.35, 1.15), .05, .04, dk); cyl((-1.2, -.38, 2.2), (-1.75, -.42, -.35), .028, .028, wood)
    light((-2, -4, 4), (0, 0, .6), 2, 380, (1, .88, .7)); light((4, -3, 1), (0, 0, .6), 3, 70, (.7, .85, 1)); light((1, 4, 3), (0, 0, .6), 1.5, 240, (1, .75, .45)); camera((0, -9, 2.0), (0, 0, .72), 74, 1300, 800)
elif which == "modern":
    wh = PAPER("wh", CREAM); org = PAPER("org", ORANGE); ink = PAPER("ink", INK); gl = mat("gl", (.02, .03, .04), .1)
    lathe([(0, 0), (.42, 0), (.42, 4.4), (.46, 4.5), (.52, 4.75), (.52, 5.2), (.44, 5.75), (.28, 6.1), (0, 6.2)][::-1], wh); [lathe([(.42, a), (.432, a), (.432, b), (.42, b)], m) for a, b, m in ((.0, .35, ink), (3.0, 3.35, ink), (1.2, 1.35, org), (4.3, 4.42, org))]
    ball((0, -.49, 5.25), .17, org, (1, .4, 1)); ball((0, -.53, 5.25), .125, gl, (1, .4, 1))
    for s in (-1, 1): lathe([(0, 0), (.24, 0), (.24, 2.6), (.16, 3.0), (0, 3.2)][::-1], wh, loc=(s * .68, 0, .05)); lathe([(.24, .3), (.252, .3), (.252, .5), (.24, .5)], org, loc=(s * .68, 0, .05)); lathe([(.12, 0), (.20, -.28), (0, -.2)], ink, loc=(s * .68, 0, .05))
    [lathe([(.10, 0), (.17, -.3), (0, -.2)], ink, loc=(x, 0, 0)) for x in (-.2, .2)]
    light((-3, -5, 6), (0, 0, 3), 3, 800, (1, .88, .7)); light((5, -3, 2), (0, 0, 3), 3, 160, (.7, .85, 1)); light((1, 5, 6), (0, 0, 3), 2, 500, (1, .78, .5)); camera((.6, -15, 3.4), (0, 0, 2.95), 62, 700, 1600)
elif which == "coop":                                                  # garden aviary
    wh = PAPER("wh", CREAM); org = PAPER("org", ORANGE); ink = PAPER("ink", INK); brass = mat("brass", (.85, .55, .2), .3, 1.); st = PAPER("st", SEPIA)
    lathe([(0, 0), (2.0, 0), (2.0, .22), (1.85, .25), (1.85, .42), (0, .42)][::-1], st)
    for i in range(12): a = (i + .5) * math.pi / 6; cyl((1.6 * math.cos(a), 1.6 * math.sin(a), .4), (1.6 * math.cos(a), 1.6 * math.sin(a), 2.8), .06, .06, wh)
    for i in range(60): a = i * math.pi / 30; cyl((1.6 * math.cos(a), 1.6 * math.sin(a), .4), (1.6 * math.cos(a), 1.6 * math.sin(a), 2.8), .014, .014, brass, 8)
    for z in (.95, 2.0): bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=.025, major_segments=72, location=(0, 0, z)); bpy.context.object.data.materials.append(brass)
    lathe([(0, 2.75), (1.95, 2.75), (1.98, 2.82), (1.95, 2.92), (1.7, 2.96), (0, 2.96)][::-1], wh)
    dome = [(1.62 * math.cos(math.radians(k * 5)), 2.95 + 1.35 * math.sin(math.radians(k * 5)) ** .9) for k in range(18)] + [(.12, 4.34), (.05, 4.6), (0, 4.95)]
    lathe(dome, org); ball((0, 0, 4.62), .13, brass)
    for i in range(12): a = i * math.pi / 6; [cyl((dome[k][0] * 1.005 * math.cos(a), dome[k][0] * 1.005 * math.sin(a), dome[k][1]), (dome[k + 1][0] * 1.005 * math.cos(a), dome[k + 1][0] * 1.005 * math.sin(a), dome[k + 1][1]), .022, .022, wh, 8) for k in range(17)]
    light((-3, -5, 6), (0, 0, 2.4), 3, 800, (1, .88, .7)); light((5, -3, 2), (0, 0, 2.4), 3, 160, (.7, .85, 1)); light((1, 5, 6), (0, 0, 2.4), 2, 500, (1, .78, .5)); camera((0, -14, 3.6), (0, 0, 2.4), 62, 1100, 1300)
elif which == "palm":
    tr = PAPER("tr", (.33, .19, .09)); gs = [PAPER(f"g{i}", c) for i, c in enumerate([(.03, .12, .10), (.05, .18, .13), (.10, .24, .13)])]; random.seed(4)
    P0 = lambda t: Vector((.55 * t * t, 0, 4.0 * t))
    for i in range(16): a, b = P0(i / 16), P0((i + 1) / 16 + .012); cyl(a, b, .15 - .004 * i, .115 - .004 * i, tr, 24)
    top = P0(1)
    for i in range(17):
        az = i * 2.399; el = .75 - 1.0 * (i / 16); L = 1.5 + .4 * random.random(); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); s = Vector((-math.sin(az), math.cos(az), 0)); vs, fs = [], []; N = 26
        spine = [top + d * L * (k / N) + Vector((0, 0, -1)) * .85 * L * (k / N) ** 2.2 * .75 for k in range(N + 1)]
        for k in range(1, N):
            w = .46 * math.sin(math.pi * min(1, .1 + .9 * k / N)) ** .7; t = (spine[k + 1] - spine[k]).normalized()
            for sg in (-1, 1): q = len(vs); vs += [spine[k] - t * .028, spine[k] + t * .028, spine[k] + s * sg * w + t * w * .55 + Vector((0, 0, -.35 * w))]; fs.append((q, q + 1, q + 2))
        me = bpy.data.meshes.new("l"); me.from_pydata([tuple(v) for v in vs], [], fs); o = bpy.data.objects.new("l", me); S.collection.objects.link(o); me.materials.append(gs[i % 3]); o.modifiers.new("s", "SOLIDIFY").thickness = .01
        for k in range(N): cyl(spine[k], spine[k + 1], .016, .015, gs[2], 8)
    light((-3, -5, 7), (0, 0, 3), 3, 900, (1, .88, .7)); light((5, -3, 2), (0, 0, 3), 3, 160, (.7, .85, 1)); light((1, 5, 6), (0, 0, 3), 2, 500, (1, .78, .5)); camera((0, -14, 2.4), (.4, 0, 2.4), 56, 1000, 1200)
elif which == "ramp":                                                  # wooden launch cradle, modelled flat; tilted in the collage
    wood = mat("wood", (.34, .17, .06), .6, bump=.4, bscale=14); dk = mat("dk", (.20, .09, .03), .7, bump=.4, bscale=14); org = PAPER("org", ORANGE); a = math.radians(38); C, Sn = math.cos(a), math.sin(a); pt = lambda u, v=0: (u * C - v * Sn, u * Sn + v * C)
    for y in (-.32, .32): p, q = pt(-.3), pt(4.3); cyl((p[0], y, p[1]), (q[0], y, q[1]), .07, .07, wood)
    for i in range(9): p = pt(.1 + i * .5); cyl((p[0], -.36, p[1]), (p[0], .36, p[1]), .045, .045, dk)
    for u, dx in ((1.7, .25), (3.7, .35)):
        p = pt(u)
        for y in (-.34, .34): cyl((p[0], y, p[1]), (p[0] + dx, y * 1.5, 0), .06, .06, wood); cyl((p[0], y, p[1]), (p[0] - dx, y * 1.5, 0), .06, .06, wood)
        cyl((p[0] - dx * .6, -.45, p[1] * .4), (p[0] + dx * .6, .45, p[1] * .4), .04, .04, dk)
    box((-.15, 0, .02), (.6, 1.0, .12), dk); p = pt(4.3); box((p[0], 0, p[1]), (.1, .8, .1), org)
    light((-2, -5, 5), (1.6, 0, 1.2), 2.5, 520, (1, .88, .7)); light((5, -3, 1), (1.6, 0, 1.2), 3, 90, (.7, .85, 1)); light((1, 4, 4), (1.6, 0, 1.2), 2, 350, (1, .76, .46)); camera((1.6, -12, 2.6), (1.6, 0, 1.25), 72, 1200, 900)
elif which in ("tea", "sugar", "cigs"):
    a, b, c = {"tea": (ORANGE, INK, CREAM), "sugar": (CREAM, ORANGE, INK), "cigs": (SEPIA, CREAM, ORANGE)}[which]; A, B, C = PAPER("a", a), PAPER("b", b), PAPER("c", c)
    if which == "tea": lathe([(0, 0), (.55, 0), (.58, .03), (.58, 1.35), (.55, 1.38), (0, 1.38)][::-1], A); lathe([(0, 1.36), (.60, 1.36), (.60, 1.6), (.56, 1.64), (0, 1.66)][::-1], B); lathe([(.58, .32), (.592, .32), (.592, 1.02), (.58, 1.02)], C); slab([(-.24, 0), (0, .24), (.24, 0), (0, -.24)], .02, A, loc=(0, -.6, .67)); ball((0, 0, 1.70), .09, B)
    elif which == "sugar": cushion((0, 0, .6), (1.0, .7, 1.2), A, r=.10, puff=.10); box((0, -.36, .62), (.72, .04, .5), B); [box((x, y, z), (.26, .26, .26), mat("sg" + str(x), (.9, .86, .78), .7, bump=.5, bscale=90), (0, 0, r), .03) for x, y, z, r in ((.78, -.45, .13, .3), (1.02, -.2, .13, -.2), (.88, -.35, .39, .7))]
    else:
        box((0, 0, .6), (.86, .30, 1.2), A, bev=.02); box((0, -.16, .55), (.60, .02, .60), B); slab([(.2 * math.cos(t), .2 * math.sin(t)) for t in [i * math.pi / 16 for i in range(32)]], .012, C, loc=(0, -.18, .55))
        for i in range(6): x = -.32 + i * .128; h = 1.38 + (.22 if i in (2, 3) else .06 * (i % 2)); cyl((x, 0, .9), (x, 0, h), .055, .055, mat("cg", (.88, .84, .76), .8), 20); cyl((x, 0, h - .001), (x, 0, h + .004), .05, .05, mat("tb", (.35, .17, .06), .9), 20)
    light((-2, -4, 4), (0, 0, .7), 1.6, 300, (1, .88, .7)); light((4, -3, 1), (0, 0, .7), 3, 60, (.7, .85, 1)); light((1, 4, 3), (0, 0, .8), 1.5, 200, (1, .75, .45)); camera((1.2, -7, 2.0), (.1, 0, .78), 88, 800, 900)

S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6
S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -.15
S.render.filepath = os.path.join(OUT, which + ".png"); bpy.ops.render.render(write_still=True)
