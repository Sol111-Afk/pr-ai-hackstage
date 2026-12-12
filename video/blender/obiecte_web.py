"""Obiectele de pe tejghea pentru /birou: brățări (artiști), etichete de preț (creatori), bilet (eveniment),
plus textura tejghelei. Randare Cycles, fundal transparent, umbră reală pe un shadow catcher.

Rulare: blender --background --python video/blender/obiecte_web.py [-- --doar c1]
Ieșire: server/static/img/obiect-<id>.png, server/static/img/tejghea.jpg
"""
import math
import sys
from pathlib import Path

import bpy

AICI = Path(__file__).resolve().parent
IESIRE = AICI.parent.parent / "server" / "static" / "img"
F = AICI / "fonts"

ROSTER = [
    ("c1", "Mara Vox", "artist", "#C8102E"),
    ("c2", "Trapzilla", "artist", "#1C1B19"),
    ("c3", "Indie Doi", "artist", "#1F4FA3"),
    ("c4", "StyleByAna", "creator", None),
    ("c5", "GameOnRO", "creator", None),
    ("c6", "Bucătăria lui Vlad", "creator", None),
    ("c7", "FitCu Ioana", "creator", None),
    ("c8", "Festivalul Valul", "eveniment", None),
]


def lin(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1)


def mat(nume, culoare, rug=0.6, bump=0.0, scara=200.0, tesatura=False, metal=0.0):
    m = bpy.data.materials.new(nume)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(culoare)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    if bump or tesatura:
        if tesatura:
            tex = n.new("ShaderNodeTexWave")
            tex.inputs["Scale"].default_value = scara
            tex.inputs["Distortion"].default_value = 1.5
            tex.bands_direction = "X"
        else:
            tex = n.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = scara
            tex.inputs["Detail"].default_value = 8
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump or 0.4
        bp.inputs["Distance"].default_value = 0.0003
        l.new(tex.outputs["Fac"] if "Fac" in tex.outputs else tex.outputs[0], bp.inputs["Height"])
        l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def text(continut, font, marime, loc, culoare_mat, rot=0.0, align="CENTER", gros=0.0):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.font, c.size = continut, font, marime
    c.align_x, c.align_y = align, "CENTER"
    c.extrude = gros
    o = bpy.data.objects.new("t", c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    o.data.materials.append(culoare_mat)
    return o


def scena(latime, inaltime, ortho):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = latime, inaltime
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.6
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    lume = bpy.data.worlds.new("l")
    lume.use_nodes = True
    lume.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03, 0.032, 0.03, 1)
    sc.world = lume
    bpy.ops.mesh.primitive_plane_add(size=4)
    sol = bpy.context.object
    sol.is_shadow_catcher = True
    lampa = bpy.data.lights.new("lampa", "AREA")
    lampa.energy, lampa.size, lampa.color = 14, 0.45, (1.0, 0.94, 0.86)
    lo = bpy.data.objects.new("lampa", lampa)
    bpy.context.collection.objects.link(lo)
    lo.location = (-0.35, 0.35, 0.6)
    lo.rotation_euler = (math.radians(-30), math.radians(-30), 0)
    lo.rotation_mode = "XYZ"
    tinta = bpy.data.objects.new("t", None)
    bpy.context.collection.objects.link(tinta)
    c = lo.constraints.new("TRACK_TO")
    c.target = tinta
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    cam.ortho_scale = ortho
    co = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(co)
    co.location = (0, 0, 1)
    sc.camera = co
    return sc


def bratara(nume, culoare, mono, titlu):
    m_band = mat("panza", culoare, 0.85, bump=1.0, scara=1400, tesatura=True)
    m_scris = mat("scris", "#ECEEE9", 0.7)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0012))
    b = bpy.context.object
    b.scale = (0.30, 0.026, 1)
    bpy.ops.object.transform_apply(scale=True)
    sol = b.modifiers.new("grosime", "SOLIDIFY")
    sol.thickness = 0.0012
    b.data.materials.append(m_band)
    b.rotation_euler = (0, 0, math.radians(-3))
    text(nume.upper(), titlu, 0.012, (-0.02, 0.001, 0.0026), m_scris, rot=math.radians(-3))
    for k in range(3):
        text("PR.AI", mono, 0.0042, (-0.11 + k * 0.03, -0.0066, 0.0026), m_scris, rot=math.radians(-3))
    text("ACCES ARTIST", mono, 0.006, (0.105, -0.0065, 0.0026), m_scris, rot=math.radians(-3))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.006, vertices=64, location=(-0.142, 0.0075, 0.0035))
    cl = bpy.context.object
    cl.scale = (1.0, 1.35, 1)
    bev = cl.modifiers.new("t", "BEVEL")
    bev.width, bev.segments = 0.0012, 4
    cl.data.materials.append(mat("clema", "#A6A9A3", 0.28, bump=0.15, scara=300, metal=1.0))
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=0.007, vertices=32, location=(-0.142, 0.0075, 0.0046))
    bpy.context.object.data.materials.append(mat("nit", "#6F726D", 0.35, metal=1.0))
    bpy.ops.object.shade_smooth()


def eticheta(nume, mono, titlu):
    m_hartie = mat("hartie", "#ECEEE9", 0.6, bump=0.3, scara=700)
    m_cern = mat("cerneala", "#1C1B19", 0.8)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0005))
    e = bpy.context.object
    e.scale = (0.11, 0.055, 1)
    bpy.ops.object.transform_apply(scale=True)
    bev = e.modifiers.new("colturi", "BEVEL")
    bev.affect = "VERTICES"
    bev.width, bev.segments = 0.012, 1
    s = e.modifiers.new("grosime", "SOLIDIFY")
    s.thickness = 0.0006
    e.data.materials.append(m_hartie)
    e.rotation_euler = (0, 0, math.radians(4))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.005, minor_radius=0.0013, location=(-0.043, 0, 0.0012))
    ochi = bpy.context.object
    ochi.data.materials.append(mat("ochi", "#8E918C", 0.3, metal=1.0))
    pts = [(-0.043, 0, 0.002), (-0.07, 0.012, 0.0015), (-0.1, -0.004, 0.001), (-0.14, 0.02, 0.001)]
    cr = bpy.data.curves.new("ata", "CURVE")
    cr.dimensions = "3D"
    sp = cr.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co = co
        p.handle_left_type = p.handle_right_type = "AUTO"
    cr.bevel_depth = 0.0007
    ata = bpy.data.objects.new("ata", cr)
    bpy.context.collection.objects.link(ata)
    ata.data.materials.append(mat("sfoara", "#B49B74", 0.9))
    text(nume, titlu, 0.0105 if len(nume) < 14 else 0.0078, (0.008, 0.006, 0.0013), m_cern, rot=math.radians(4))
    text("creator de produs", mono, 0.0052, (0.008, -0.012, 0.0013), m_cern, rot=math.radians(4))


def bilet(nume, mono, titlu):
    m_hartie = mat("hartie", "#ECEEE9", 0.6, bump=0.3, scara=700)
    m_cern = mat("cerneala", "#1C1B19", 0.8)
    m_rosu = mat("rosu", "#C8102E", 0.75)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0005))
    b = bpy.context.object
    b.scale = (0.17, 0.06, 1)
    bpy.ops.object.transform_apply(scale=True)
    s = b.modifiers.new("grosime", "SOLIDIFY")
    s.thickness = 0.0005
    b.data.materials.append(m_hartie)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.066, 0, 0.0011))
    cot = bpy.context.object
    cot.scale = (0.038, 0.06, 1)
    cot.data.materials.append(m_rosu)
    for i in range(14):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0009, depth=0.001, location=(0.046, -0.027 + i * 0.0042, 0.0012))
        bpy.context.object.data.materials.append(mat("gaura", "#3A3F3A", 0.9))
    text(nume, titlu, 0.0105, (-0.02, 0.008, 0.0012), m_cern)
    text("eveniment, 3 zile", mono, 0.0055, (-0.02, -0.012, 0.0012), m_cern)
    text("ACCES", titlu, 0.0075, (0.066, 0, 0.0016), mat("alb", "#ECEEE9", 0.7), rot=math.radians(90))


def tejghea():
    sc = scena(1600, 1000, 1.6)
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.quality = 84
    sc.view_settings.exposure = 0.0
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "LIGHT"):
            bpy.data.objects.remove(o)
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.16
    bpy.ops.mesh.primitive_plane_add(size=4)
    m = bpy.data.materials.new("tejghea")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.78
    mare = n.new("ShaderNodeTexNoise"); mare.inputs["Scale"].default_value = 3.5; mare.inputs["Detail"].default_value = 4
    fin = n.new("ShaderNodeTexNoise"); fin.inputs["Scale"].default_value = 900; fin.inputs["Detail"].default_value = 2
    zgarieturi = n.new("ShaderNodeTexWave"); zgarieturi.inputs["Scale"].default_value = 2.2
    zgarieturi.inputs["Distortion"].default_value = 9; zgarieturi.inputs["Detail"].default_value = 6
    zgarieturi.bands_direction = "DIAGONAL"
    r1 = n.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].color = lin("#353A35"); r1.color_ramp.elements[1].color = lin("#444A44")
    l.new(mare.outputs["Fac"], r1.inputs["Fac"])
    pete = n.new("ShaderNodeMix"); pete.data_type = "RGBA"; pete.blend_type = "MULTIPLY"
    pete.inputs[0].default_value = 0.12
    l.new(r1.outputs["Color"], pete.inputs[6]); l.new(fin.outputs["Color"], pete.inputs[7])
    l.new(pete.outputs[2], b.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.002
    l.new(zgarieturi.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
    bpy.context.object.data.materials.append(m)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.1
    sc.render.filepath = str(IESIRE / "tejghea.jpg")
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    doar = argv[argv.index("--doar") + 1] if "--doar" in argv else None
    IESIRE.mkdir(parents=True, exist_ok=True)
    for cid, nume, tip, culoare in ROSTER:
        if doar and doar != cid:
            continue
        if tip == "artist":
            sc = scena(1400, 300, 0.34)
            mono, titlu = bpy.data.fonts.load(str(F / "IBMPlexMono-SemiBold.ttf")), bpy.data.fonts.load(str(F / "ArchivoBlack-Regular.ttf"))
            bratara(nume, culoare, mono, titlu)
        elif tip == "creator":
            sc = scena(1000, 420, 0.30)
            mono, titlu = bpy.data.fonts.load(str(F / "IBMPlexMono-Regular.ttf")), bpy.data.fonts.load(str(F / "ArchivoBlack-Regular.ttf"))
            eticheta(nume, mono, titlu)
        else:
            sc = scena(1000, 400, 0.21)
            mono, titlu = bpy.data.fonts.load(str(F / "IBMPlexMono-Regular.ttf")), bpy.data.fonts.load(str(F / "ArchivoBlack-Regular.ttf"))
            bilet(nume, mono, titlu)
        sc.render.filepath = str(IESIRE / f"obiect-{cid}.png")
        bpy.ops.render.render(write_still=True)
    if not doar or doar == "tejghea":
        tejghea()


if __name__ == "__main__":
    main()
