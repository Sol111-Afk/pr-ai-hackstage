"""Imprimanta termică de pe tejghea, văzută de sus, pentru /birou: din fanta ei iese bonul Proof.
Fanta: lățime 850 px din 1500, la y=790 px din 1000 (pagina se aliniază după aceste valori).

Rulare: blender --background --python video/blender/imprimanta_web.py
Ieșire: server/static/img/imprimanta.png
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obiecte_web as ow  # noqa: E402


def plastic(nume, culoare, rug=0.5, scara_pete=6.0, granulatie=1800):
    """Plastic mat texturat: granulație fină în relief și pete de grăsime care schimbă luciul."""
    m = bpy.data.materials.new(nume)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = ow.lin(culoare)
    pete = n.new("ShaderNodeTexNoise"); pete.inputs["Scale"].default_value = scara_pete; pete.inputs["Detail"].default_value = 6
    rampa = n.new("ShaderNodeMapRange")
    rampa.inputs["From Min"].default_value, rampa.inputs["From Max"].default_value = 0.35, 0.75
    rampa.inputs["To Min"].default_value, rampa.inputs["To Max"].default_value = rug + 0.12, rug - 0.14
    l.new(pete.outputs["Fac"], rampa.inputs["Value"]); l.new(rampa.outputs["Result"], b.inputs["Roughness"])
    gr = n.new("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = granulatie; gr.inputs["Detail"].default_value = 2
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.18; bp.inputs["Distance"].default_value = 0.0002
    l.new(gr.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def catcher_negru():
    """Planul care prinde umbra e negru, ca să nu întoarcă lumină: în PNG rămâne doar umbra."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.is_shadow_catcher:
            o.data.materials.append(ow.mat("sol", "#000000", 1.0))


def cutie(nume, dim, loc, material, tesire=0.004, seg=6, subdiv=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = nume
    o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("t", "BEVEL")
    b.width, b.segments = tesire, seg
    b.limit_method = "ANGLE"
    if subdiv:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = subdiv
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def imprimanta():
    sc = ow.scena(1500, 1000, 0.30)
    catcher_negru()
    sc.cycles.samples = 128
    lampa = bpy.data.objects["lampa"]
    lampa.location = (-0.22, 0.26, 0.95)
    lampa.data.energy = 30
    corp = plastic("corp", "#2A2C29", 0.55)
    capac = plastic("capac", "#30332F", 0.42, scara_pete=4.0)
    negru = ow.mat("fanta", "#0B0C0B", 0.9)
    metal = ow.mat("lama", "#8E918B", 0.38, bump=0.4, scara=2500, metal=1.0)
    scris = ow.mat("scris", "#575B56", 0.7)
    led = ow.mat("led", "#2F6BD8", 0.3)
    led.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = ow.lin("#5B8FF2")
    led.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
    cutie("corp", (0.20, 0.14, 0.05), (0, 0, 0.025), corp, tesire=0.014, seg=10)
    # Capacul are o canelură în jur, ca la imprimantele de casă.
    cutie("capac", (0.184, 0.104, 0.008), (0, 0.012, 0.049), capac, tesire=0.0035, seg=8)
    cutie("canelura", (0.188, 0.108, 0.002), (0, 0.012, 0.0490), negru, tesire=0.004)
    # Fanta, lama de rupere cu dinți și buza din față.
    cutie("fanta", (0.172, 0.004, 0.01), (0, -0.058, 0.047), negru, tesire=0.0012, seg=3)
    cutie("lama", (0.176, 0.0028, 0.0018), (0, -0.0618, 0.0507), metal, tesire=0.0006, seg=2)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.0011, depth=0.0012, location=(-0.087, -0.0636, 0.0507))
    d = bpy.context.object
    d.rotation_euler = (math.radians(90), 0, 0)
    a = d.modifiers.new("dinti", "ARRAY"); a.count = 79; a.relative_offset_displace = (1.0, 0, 0); a.use_relative_offset = True
    d.data.materials.append(metal)
    # Butonul de avans al hârtiei și LED-ul.
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0085, depth=0.003, vertices=64, location=(0.072, -0.044, 0.0505))
    bt = bpy.context.object
    bv = bt.modifiers.new("t", "BEVEL"); bv.width, bv.segments = 0.0012, 4
    bt.data.materials.append(plastic("buton", "#222422", 0.35, granulatie=3000))
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=0.002, vertices=32, location=(0.052, -0.044, 0.0505))
    bpy.context.object.data.materials.append(led)
    mono = bpy.data.fonts.load(str(ow.F / "IBMPlexMono-SemiBold.ttf"))
    ow.text("FEED", mono, 0.0036, (0.072, -0.0545, 0.0502), scris)
    ow.text("PR.AI", mono, 0.0062, (-0.074, 0.054, 0.0545), scris, align="LEFT")
    ow.text("termic 80 mm", ow.bpy.data.fonts.load(str(ow.F / "IBMPlexMono-Regular.ttf")), 0.0040, (-0.074, 0.047, 0.0545), scris, align="LEFT")
    sc.render.filepath = str(ow.IESIRE / "imprimanta.png")
    bpy.ops.render.render(write_still=True)


def stampila_obiect(cuvant, fisier):
    """Ștampilă de birou din lemn, văzută de sus: talpă cu eticheta obiectivului și mâner strunjit."""
    sc = ow.scena(900, 520, 0.12)
    catcher_negru()
    sc.cycles.samples = 96
    lampa = bpy.data.objects["lampa"]
    lampa.location = (-0.22, 0.26, 0.95)
    lampa.data.energy = 30
    lemn = bpy.data.materials.new("lemn")
    lemn.use_nodes = True
    n, l = lemn.node_tree.nodes, lemn.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.62
    # Fibra lemnului: inele întinse pe lungime, deformate de zgomot, nu valuri regulate.
    coord = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 9.0, 1.0)
    l.new(coord.outputs["Object"], mp.inputs["Vector"])
    zg = n.new("ShaderNodeTexNoise"); zg.inputs["Scale"].default_value = 60; zg.inputs["Detail"].default_value = 6; zg.inputs["Distortion"].default_value = 2.5
    l.new(mp.outputs["Vector"], zg.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = ow.lin("#6A4A30"); r.color_ramp.elements[1].color = ow.lin("#8C6744")
    l.new(zg.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Base Color"])
    cutie("talpa", (0.084, 0.036, 0.016), (0, 0, 0.012), lemn, tesire=0.003, seg=5)
    cutie("cauciuc", (0.082, 0.034, 0.004), (0, 0, 0.002), ow.mat("cauciuc", "#1F4FA3", 0.85), tesire=0.001, seg=2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.013, 0, 0.0202))
    et = bpy.context.object
    et.scale = (0.05, 0.024, 1)
    et.data.materials.append(ow.mat("eticheta", "#ECEEE9", 0.7, bump=0.25, scara=900))
    titlu = bpy.data.fonts.load(str(ow.F / "ArchivoBlack-Regular.ttf"))
    ow.text(cuvant, titlu, 0.0068 if len(cuvant) < 9 else 0.0046, (-0.013, 0.0, 0.0204), ow.mat("cern", "#1F4FA3", 0.8))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0055, depth=0.026, vertices=64, location=(0.027, 0, 0.032))
    gat = bpy.context.object
    gat.data.materials.append(lemn)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0105, segments=64, ring_count=32, location=(0.027, 0, 0.049))
    cap = bpy.context.object
    cap.scale.z = 0.72
    cap.data.materials.append(lemn)
    bpy.ops.object.shade_smooth()
    sc.render.filepath = str(ow.IESIRE / f"unealta-{fisier}.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--stampile" in argv or not argv:
        for cuvant, fisier in [("VÂNZĂRI", "vanzari"), ("BILETE", "bilete"), ("NOTORIETATE", "notorietate"), ("LANSARE", "lansare")]:
            stampila_obiect(cuvant, fisier)
    if "--imprimanta" in argv or not argv:
        imprimanta()
