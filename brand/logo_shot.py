"""Curio's logo photographed: the word in Pirata One as extruded chrome, a sharp chrome star, shot at night with a flash.

    ~/night-shift/blender/run_blender.sh -b -P ~/curio-site/brand/logo_shot.py -- OUT_DIR [SIZE]

Writes OUT_DIR/logo_raw.png (the word and star, 16:9) and OUT_DIR/icon_raw.png (the C and the star, square).
EEVEE, small sample count; the grade (black and white, grain, a touch of motion) is done after in Pillow (logo_grade.py).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[0]); out.mkdir(parents=True, exist_ok=True)
size = int(argv[1]) if len(argv) > 1 else 1600
CUT = "--cut" in argv
FONT = Path(__file__).resolve().parent / "fonts" / "PirataOne-Regular.ttf"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 160
        sc.eevee.use_raytracing = True
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("night"); w.use_nodes = True
    nt = w.node_tree; bgn = nt.nodes["Background"]
    # the camera sees black; reflections see a studio: a bright horizon strip, a soft top, black between
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB"); lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0, 0, 0, 1); el[1].position = 1.0; el[1].color = (.9, .9, .9, 1)
    for pos, v in [(.47, 0), (.5, 2.4), (.53, 0.02), (.7, 0.04), (.86, .6)]:
        e = el.new(pos); e.color = (v, v, v, 1)
    nt.links.new(ramp.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (0, 0, 0, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bgn.inputs[0]); bgn.inputs[1].default_value = 1.6
    sc.world = w
    return sc


def chrome():
    m = bpy.data.materials.new("chrome"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.97, 0.97, 0.97, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.2
    return m


def star_curve(mat, loc, r):
    """the star built like the letters: an outline extruded and bevelled, the same chrome"""
    cu = bpy.data.curves.new("star", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = 0.06; cu.bevel_depth = 0.016; cu.bevel_resolution = 10; cu.resolution_u = 48
    sp = cu.splines.new("POLY")
    # a sparkle: four rays with curved, concave sides (the vertical a little longer), sampled smoothly
    tips = [(0, 1.22), (.92, 0), (0, -1.22), (-.92, 0)]
    pts, n = [], 28
    for k in range(4):
        ax, ay = tips[k]; bx, by = tips[(k + 1) % 4]
        cx, cy = (ax + bx) * .15, (ay + by) * .15          # the control point pulled toward the centre: concave sides
        for q in range(n):
            t = q / n
            x = (1 - t) ** 2 * ax + 2 * (1 - t) * t * cx + t * t * bx
            y = (1 - t) ** 2 * ay + 2 * (1 - t) * t * cy + t * t * by
            pts.append((x, y))
    sp.points.add(len(pts) - 1)
    for p_, (x, y) in zip(sp.points, pts):
        p_.co = (x * r, y * r, 0, 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new("star", cu); bpy.context.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0); ob.location = loc
    ob.data.materials.append(mat)
    return ob


def glowing():
    """the star: chrome that also gives off a little light, so it reads as a spark caught by the flash"""
    m = chrome(); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = 1.6
    return m


def studio_env(sc):
    """what the chrome reflects: a dark room with two softboxes and a strip, so the letters read as metal"""
    m = bpy.data.materials.new("glow"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 6.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0])
    for loc, rot, scale in [((-3.5, -2.5, 3.2), (math.radians(60), 0, math.radians(-35)), (2.2, 1.2, 1)),
                            ((3.8, -2.0, 2.4), (math.radians(65), 0, math.radians(40)), (1.4, 2.6, 1)),
                            ((0, 3.5, 0.2), (math.radians(90), 0, 0), (8, 0.18, 1))]:
        bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot)
        p = bpy.context.object; p.scale = scale; p.data.materials.append(m)
        p.visible_camera = False


def floor(sc):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.36))
    f = bpy.context.object
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    b.inputs["Roughness"].default_value = 0.12
    f.data.materials.append(m)


def word(text, mat):
    cu = bpy.data.curves.new("w", "FONT"); cu.body = text
    cu.font = bpy.data.fonts.load(str(FONT))
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.06; cu.bevel_depth = 0.016; cu.bevel_resolution = 10; cu.resolution_u = 48
    ob = bpy.data.objects.new("word", cu); bpy.context.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, math.radians(-4))
    ob.data.materials.append(mat)
    return ob


def star(mat, loc, r, depth=0.11):
    """a sharp four-point star with a ridge down each ray (a cut stone, not a sticker)"""
    import bmesh
    bm = bmesh.new()
    tip = [(0, r * 1.25), (r * .72, 0), (0, -r * 1.25), (-r * .72, 0)]   # long up and down, shorter sideways
    waist = r * .24
    ring = []
    for k in range(4):
        tx, ty = tip[k]; a = math.atan2(ty, tx) - math.pi / 4
        ring.append(bm.verts.new((tx, 0, ty)))
        ring.append(bm.verts.new((math.cos(a) * waist, 0, math.sin(a) * waist)))
    front = bm.verts.new((0, -depth, 0)); back = bm.verts.new((0, depth * .4, 0))
    n = len(ring)
    for k in range(n):
        bm.faces.new((ring[k], ring[(k + 1) % n], front))
        bm.faces.new((ring[(k + 1) % n], ring[k], back))
    me = bpy.data.meshes.new("star"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("star", me); bpy.context.collection.objects.link(ob)
    ob.location = loc; ob.data.materials.append(mat)
    for p in me.polygons: p.use_smooth = False
    return ob


def bounds(ob):
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.z for p in pts), max(p.z for p in pts))


def flash_and_camera(sc, target, dist, lens, w, h):
    cam = bpy.data.cameras.new("cam"); cam.lens = lens
    c = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(c)
    c.location = (target.x, target.y - dist, target.z + dist * .06)
    c.rotation_euler = (math.radians(90 - math.degrees(math.atan(.06))), 0, 0)
    sc.camera = c
    # the flash: a small hard light just above the lens
    L = bpy.data.lights.new("flash", "AREA"); L.size = 0.12; L.energy = 18 * dist * dist / 9
    lo = bpy.data.objects.new("flash", L); bpy.context.collection.objects.link(lo)
    lo.location = (c.location.x, c.location.y + 0.05, c.location.z + 0.18); lo.rotation_euler = (math.radians(90), 0, 0)
    # a rim from behind-left, so the edges catch light like a street lamp
    R = bpy.data.lights.new("rim", "AREA"); R.size = 2.5; R.energy = 2200
    ro = bpy.data.objects.new("rim", R); bpy.context.collection.objects.link(ro)
    ro.location = (-3, 2.5, 2.2); ro.rotation_euler = (math.radians(-60), math.radians(-30), 0)
    # a tall softbox behind the camera, bright at the top and fading down: the flat fronts of the letters mirror it
    m = bpy.data.materials.new("box"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    em = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], rp.inputs[0])
    el = rp.color_ramp.elements; el[0].position = .0; el[0].color = (0, 0, 0, 1); el[1].position = 1; el[1].color = (1, 1, 1, 1)
    e = el.new(.35); e.color = (.02, .02, .02, 1); e = el.new(.62); e.color = (.55, .55, .55, 1); e = el.new(.66); e.color = (.06, .06, .06, 1)
    nt.links.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.4; nt.links.new(em.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(location=(target.x, target.y - dist - 0.6, target.z), rotation=(math.radians(90), 0, 0))
    p = bpy.context.object; p.scale = (dist * .9, dist * .7, 1); p.data.materials.append(m); p.visible_camera = False
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = False


def shot(name, text, w, h, star_scale, lens, gap=.3):
    sc = reset(); m = chrome(); studio_env(sc)
    if not CUT: floor(sc)
    ob = word(text, m)
    x0, x1, z0, z1 = bounds(ob)
    width = x1 - x0
    r = (z1 - z0) * star_scale
    rr = r * .36
    sz = z1 + rr * 1.22 + (z1 - z0) * gap
    star_curve(m, (0, 0, sz), rr)
    mid = Vector((0, 0, (z0 + sz + rr * 1.3) / 2))
    aspect = w / h
    # distance so the word fills ~58% of the frame's width (the icon: the letter's height fills ~55%)
    fov = 2 * math.atan(36 / 2 / lens)
    span = width / 0.58 if aspect > 1 else (z1 - z0 + r * 3.2) / 0.62
    dist = span / 2 / math.tan(fov / 2) * (1 if aspect > 1 else 1)
    flash_and_camera(sc, mid, dist, lens, w, h)
    if CUT:
        sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; name = name.replace("_raw", "_cut")
    sc.render.filepath = str(out / name)
    bpy.ops.render.render(write_still=True)


shot("logo_raw.png", "curio", size, int(size * 9 / 16), .2, 85, gap=.06)
shot("icon_raw.png", "c", size * 2 // 3, size * 2 // 3, .19, 85)
print("logo_shot: wrote", out)
