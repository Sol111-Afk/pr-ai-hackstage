"""Randează ștampilele pentru aplicație (PNG transparent): ANULAT roșu și VALID albastru, cu tuș imperfect.

Rulare: blender --background --python video/blender/stampile_web.py
Ieșire: server/static/img/stampila-anulat.png, stampila-valid.png și tus-<obiectiv>.png (urma ștampilelor de obiectiv)
"""
import math
from pathlib import Path
import bpy

AICI = Path(__file__).resolve().parent
IESIRE = AICI.parent.parent / "server" / "static" / "img"
FONT = AICI / "fonts" / "ArchivoBlack-Regular.ttf"


def lin(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1)


def tus(culoare, samanta):
    m = bpy.data.materials.new("tus")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(culoare)
    tr = n.new("ShaderNodeBsdfTransparent")
    z1 = n.new("ShaderNodeTexNoise"); z1.inputs["Scale"].default_value = 180; z1.inputs["Detail"].default_value = 8
    z2 = n.new("ShaderNodeTexNoise"); z2.inputs["Scale"].default_value = 9; z2.inputs["Detail"].default_value = 3
    if "W" in z1.inputs:
        z1.inputs["W"].default_value = samanta
    mix = n.new("ShaderNodeMath"); mix.operation = "MULTIPLY"
    l.new(z1.outputs["Fac"], mix.inputs[0]); l.new(z2.outputs["Fac"], mix.inputs[1])
    rampa = n.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position = 0.17
    rampa.color_ramp.elements[1].position = 0.24
    l.new(mix.outputs["Value"], rampa.inputs["Fac"])
    sh = n.new("ShaderNodeMixShader")
    l.new(rampa.outputs["Color"], sh.inputs["Fac"])
    l.new(tr.outputs["BSDF"], sh.inputs[1]); l.new(em.outputs["Emission"], sh.inputs[2])
    l.new(sh.outputs["Shader"], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    return m


def stampila(cuvant, culoare, fisier, samanta):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 900, 360
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    mat = tus(culoare, samanta)
    font = bpy.data.fonts.load(str(FONT))
    c = bpy.data.curves.new("t", "FONT"); c.body = cuvant; c.font = font; c.size = 1.0
    c.align_x = "CENTER"; c.align_y = "CENTER"
    t = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(t)
    t.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=1)
    ch = bpy.context.object
    ch.scale = (0.66 * len(cuvant) + 0.5, 1.55, 1)
    w = ch.modifiers.new("contur", "WIREFRAME"); w.thickness = 0.12; w.use_even_offset = True
    ch.data.materials.append(mat)
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 0.66 * len(cuvant) + 1.2
    co = bpy.data.objects.new("c", cam); bpy.context.collection.objects.link(co)
    co.location = (0, 0, 5); sc.camera = co
    IESIRE.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(IESIRE / fisier)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    stampila("ANULAT", "#C8102E", "stampila-anulat.png", 3.1)
    stampila("VALID", "#1F4FA3", "stampila-valid.png", 7.7)
    for i, (cuvant, fisier) in enumerate([("VÂNZĂRI", "vanzari"), ("BILETE", "bilete"), ("NOTORIETATE", "notorietate"), ("LANSARE", "lansare")]):
        stampila(cuvant, "#1F4FA3", f"tus-{fisier}.png", 11.3 + i * 4.1)
