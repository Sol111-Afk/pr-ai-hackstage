"""Bonul iese din imprimantă și ștampila cade pe cifra umflată.

Rulare (din rădăcina proiectului):
  blender --background --python video/blender/bon_stampila.py -- --cadru 60      # un cadru de test
  blender --background --python video/blender/bon_stampila.py -- --tot          # toate cadrele în video/blender/out/
"""
import math
import sys
from pathlib import Path

import bpy

AICI = Path(__file__).resolve().parent
FONTURI = AICI / "fonts"
IESIRE = AICI / "out"

TEJGHEA = (0x3A, 0x3F, 0x3A)
HARTIE = (0xEC, 0xEE, 0xE9)
CERNEALA = (0x1C, 0x1B, 0x19)
ROSU = (0xC8, 0x10, 0x2E)

LATIME_BON = 0.08
LUNGIME_BON = 0.30
CADRE = 108


def lin(rgb):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (*map(c, rgb), 1.0)


def material(nume, culoare, rugozitate=0.6, zgomot_rug=0.0, bump=0.0, scara_zgomot=80.0):
    m = bpy.data.materials.new(nume)
    m.use_nodes = True
    noduri, legaturi = m.node_tree.nodes, m.node_tree.links
    bsdf = noduri["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lin(culoare)
    bsdf.inputs["Roughness"].default_value = rugozitate
    if zgomot_rug or bump:
        zg = noduri.new("ShaderNodeTexNoise")
        zg.inputs["Scale"].default_value = scara_zgomot
        zg.inputs["Detail"].default_value = 8
        if zgomot_rug:
            rampa = noduri.new("ShaderNodeMapRange")
            rampa.inputs["To Min"].default_value = rugozitate - zgomot_rug
            rampa.inputs["To Max"].default_value = rugozitate + zgomot_rug
            legaturi.new(zg.outputs["Fac"], rampa.inputs["Value"])
            legaturi.new(rampa.outputs["Result"], bsdf.inputs["Roughness"])
        if bump:
            b = noduri.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = bump
            b.inputs["Distance"].default_value = 0.0004
            legaturi.new(zg.outputs["Fac"], b.inputs["Height"])
            legaturi.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def tus(nume, culoare, gauri=0.35):
    """Cerneală de ștampilă: culoare cu goluri neregulate, ca o apăsare reală."""
    m = bpy.data.materials.new(nume)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    bsdf = n.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = lin(culoare)
    bsdf.inputs["Roughness"].default_value = 0.9
    transp = n.new("ShaderNodeBsdfTransparent")
    zg = n.new("ShaderNodeTexNoise")
    zg.inputs["Scale"].default_value = 420
    zg.inputs["Detail"].default_value = 6
    rampa = n.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position = gauri
    rampa.color_ramp.elements[1].position = gauri + 0.08
    amest = n.new("ShaderNodeMixShader")
    l.new(zg.outputs["Fac"], rampa.inputs["Fac"])
    l.new(rampa.outputs["Color"], amest.inputs["Fac"])
    l.new(transp.outputs["BSDF"], amest.inputs[1])
    l.new(bsdf.outputs["BSDF"], amest.inputs[2])
    l.new(amest.outputs["Shader"], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    else:
        m.blend_method = "HASHED"
    return m


def text(continut, font, marime, x, y, mat, parinte, z=0.0013, rot=0.0):
    curba = bpy.data.curves.new(f"t_{continut[:8]}", "FONT")
    curba.body = continut
    curba.font = font
    curba.size = marime
    curba.align_x = "LEFT"
    ob = bpy.data.objects.new(f"text_{continut[:8]}", curba)
    bpy.context.collection.objects.link(ob)
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, rot)
    ob.data.materials.append(mat)
    ob.parent = parinte
    return ob


def construieste():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, CADRE
    sc.render.fps = 24
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    lume = bpy.data.worlds.new("lume")
    lume.use_nodes = True
    lume.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.013, 0.012, 1)
    sc.world = lume

    mono = bpy.data.fonts.load(str(FONTURI / "IBMPlexMono-Regular.ttf"))
    mono_b = bpy.data.fonts.load(str(FONTURI / "IBMPlexMono-SemiBold.ttf"))
    stampila_font = bpy.data.fonts.load(str(FONTURI / "ArchivoBlack-Regular.ttf"))

    m_tejghea = material("tejghea", TEJGHEA, 0.72, zgomot_rug=0.12, bump=0.15, scara_zgomot=35)
    m_hartie = material("hartie", HARTIE, 0.55, zgomot_rug=0.05, bump=0.35, scara_zgomot=900)
    m_cerneala = material("cerneala", CERNEALA, 0.8)
    m_plastic = material("imprimanta", (0x2A, 0x2C, 0x2A), 0.45, zgomot_rug=0.05)
    m_lemn = material("maner", (0x6B, 0x4B, 0x2E), 0.55, zgomot_rug=0.1, bump=0.2, scara_zgomot=60)
    m_cauciuc = material("cauciuc", (0x22, 0x1C, 0x1C), 0.85)
    m_tus = tus("tus_rosu", ROSU)

    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    bpy.context.object.name = "tejghea"
    bpy.context.object.data.materials.append(m_tejghea)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.075, 0.035))
    impr = bpy.context.object
    impr.name = "imprimanta"
    impr.scale = (0.12, 0.13, 0.07)
    bev = impr.modifiers.new("tesitura", "BEVEL")
    bev.width, bev.segments = 0.008, 4
    impr.data.materials.append(m_plastic)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.012, 0.012))
    fanta = bpy.context.object
    fanta.name = "fanta"
    fanta.scale = (0.095, 0.006, 0.004)
    fanta.data.materials.append(material("fanta", (0x0E, 0x0E, 0x0D), 0.9))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.10, 0.0705))
    capac = bpy.context.object
    capac.name = "capac"
    capac.scale = (0.10, 0.07, 0.002)
    capac.data.materials.append(material("capac", (0x34, 0x36, 0x34), 0.35))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=0.002, location=(0.045, 0.02, 0.0705))
    led = bpy.context.object
    led.data.materials.append(material("led", (0x3C, 0x8A, 0x4A), 0.4))

    bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=60, size=1, location=(0, 0, 0))
    bon = bpy.context.object
    bon.name = "bon"
    bon.scale = (LATIME_BON, LUNGIME_BON, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in bon.data.vertices:
        v.co.z = 0.0007 + 0.004 * max(0.0, (-v.co.y - 0.11) / 0.04) ** 2
    bon.data.materials.append(m_hartie)
    bpy.ops.object.shade_smooth()

    sus = -0.004
    rand = 0.0125
    stanga = -LATIME_BON / 2 + 0.006
    linii = [
        ("BON DE DOVADĂ", stampila_font, 0.0088),
        ("Postare sponsorizată", mono, 0.0050),
        ("------------------------", mono, 0.0050),
        ("Comentarii brute    412", mono, 0.0058),
        ("Suspecte, scoase    284", mono, 0.0058),
        ("Conservator         128", mono_b, 0.0064),
        ("------------------------", mono, 0.0050),
        ("Intenție declarată   35", mono, 0.0058),
    ]
    for i, (t, f, m) in enumerate(linii):
        text(t, f, m, stanga, sus - rand * (i + 1), m_cerneala, bon)
    tinta_y = sus - rand * 4 + 0.002
    marca = text("ANULAT", stampila_font, 0.0115, -0.024, tinta_y - 0.004, m_tus, bon, z=0.0017, rot=math.radians(-6))
    bpy.ops.mesh.primitive_plane_add(size=1)
    chenar = bpy.context.object
    chenar.name = "chenar"
    chenar.scale = (0.05, 0.016, 1)
    sol = chenar.modifiers.new("contur", "WIREFRAME")
    sol.thickness = 0.0016
    sol.use_even_offset = True
    chenar.data.materials.append(m_tus)
    chenar.parent = bon
    chenar.location = (-0.001, tinta_y - 0.0006, 0.0016)
    chenar.rotation_euler = (0, 0, math.radians(-6))

    pasi = 9
    for i in range(pasi + 1):
        f = 1 + i * 4
        bon.location.y = 0.10 - 0.11 * (i / pasi)
        bon.keyframe_insert("location", index=1, frame=f)
    for fc in bon.animation_data.action.fcurves if hasattr(bon.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"

    stamp = bpy.data.objects.new("stampila", None)
    bpy.context.collection.objects.link(stamp)
    bpy.ops.mesh.primitive_cube_add(size=1)
    baza = bpy.context.object
    baza.scale = (0.056, 0.022, 0.012)
    baza.data.materials.append(m_cauciuc)
    tes = baza.modifiers.new("tesitura", "BEVEL")
    tes.width, tes.segments = 0.0025, 3
    baza.parent = stamp
    baza.location = (0, 0, 0.006)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.07, vertices=48)
    maner = bpy.context.object
    maner.data.materials.append(m_lemn)
    bpy.ops.object.shade_smooth()
    maner.parent = stamp
    maner.location = (0, 0, 0.047)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=48, ring_count=24)
    cap = bpy.context.object
    cap.data.materials.append(m_lemn)
    bpy.ops.object.shade_smooth()
    cap.parent = stamp
    cap.location = (0, 0, 0.088)

    x_t, y_t = 0.0, (0.10 - 0.11) + tinta_y
    stamp.rotation_euler = (0, 0, math.radians(-6))
    for f, z in [(1, 0.22), (40, 0.22), (45, 0.012), (46, 0.0008), (48, 0.0008), (50, 0.006), (60, 0.20), (CADRE, 0.20)]:
        stamp.location = (x_t, y_t, z)
        stamp.keyframe_insert("location", frame=f)
    for ob in (marca, chenar):
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=46)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=47)

    lampa = bpy.data.lights.new("lampa", "AREA")
    lampa.energy = 22
    lampa.size = 0.35
    lampa.color = (1.0, 0.9, 0.78)
    lob = bpy.data.objects.new("lampa", lampa)
    bpy.context.collection.objects.link(lob)
    lob.location = (-0.45, 0.25, 0.55)
    lob.rotation_euler = (math.radians(40), math.radians(-35), 0)
    umplere = bpy.data.lights.new("umplere", "AREA")
    umplere.energy = 3
    umplere.size = 1.0
    uob = bpy.data.objects.new("umplere", umplere)
    bpy.context.collection.objects.link(uob)
    uob.location = (0.5, -0.4, 0.3)
    uob.rotation_euler = (math.radians(60), math.radians(40), 0)

    cam = bpy.data.cameras.new("camera")
    cam.lens = 60
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 8
    cob = bpy.data.objects.new("camera", cam)
    bpy.context.collection.objects.link(cob)
    cob.location = (0.0, -0.36, 0.33)
    cob.rotation_euler = (math.radians(42), 0, 0)
    tinta = bpy.data.objects.new("focus", None)
    bpy.context.collection.objects.link(tinta)
    tinta.location = (0, (0.10 - 0.11) + tinta_y, 0)
    cam.dof.focus_object = tinta
    sc.camera = cob
    return sc


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sc = construieste()
    IESIRE.mkdir(exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    if "--cadru" in argv:
        f = int(argv[argv.index("--cadru") + 1])
        sc.frame_set(f)
        sc.render.filepath = str(IESIRE / f"test_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    elif "--tot" in argv:
        sc.render.filepath = str(IESIRE / "cadru_")
        bpy.ops.render.render(animation=True)
    if "--salveaza" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(AICI / "bon_stampila.blend"))


main()
