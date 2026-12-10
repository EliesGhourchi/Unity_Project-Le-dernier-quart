"""Assets low poly de la scène de la barque (style How to Fish).
Chaque asset est exporté dans son propre FBX, prêt pour Unity (Y vers le haut).
Lancer : python3 build_barque_assets.py <dossier_sortie>
"""
import sys, math
import bpy, bmesh, mathutils

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
V = mathutils.Vector


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


_mats = {}
def mat(name, hexcol, rough=0.85):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    _mats[name] = m
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def finish(o, material):
    o.data.materials.append(material)
    return o


def cube(name, loc, size, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return finish(o, material)


def cyl(name, p1, p2, r, material, verts=8, r2=None):
    a, b = V(p1), V(p2)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2,
                                    depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    bpy.ops.object.transform_apply(location=False, rotation=True)
    return finish(o, material)


def sphere(name, loc, scale, material, seg=8, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, scale=True)
    return finish(o, material)


def mesh_from(name, verts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, material)


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    return o


def flat_all():
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = False


def export(fname, objs):
    flat_all()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{fname}.fbx", use_selection=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, mesh_smooth_type="FACE",
                             object_types={"MESH", "EMPTY"})
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == "MESH")
    print(f"{fname}: {tris} triangles")


# ---------------------------------------------------------------- BARQUE
# Longueur selon Y (proue vers +Y), largeur selon X, Z vers le haut.
# Origine : centre du fond intérieur, au niveau de la quille.
def build_barque():
    reset()
    bois = mat("Bois_Coque", "#8A5A34")
    bois_clair = mat("Bois_Banc", "#B98552")
    plat_bord = mat("Bois_PlatBord", "#5E3B22")
    gris = mat("Moteur_Gris", "#3B4148")
    rouge = mat("Moteur_Capot", "#C0392B")
    noir = mat("Moteur_Poignee", "#1E1E22")

    # Sections (y, demi-largeur au plat-bord, hauteur du plat-bord)
    stations = [(-1.40, 0.52, 0.48), (-0.70, 0.62, 0.46), (0.00, 0.64, 0.46),
                (0.70, 0.56, 0.48), (1.20, 0.32, 0.54), (1.50, 0.02, 0.62)]
    verts, faces = [], []
    for y, w, h in stations:
        # plat-bord G, bouchain G, quille, bouchain D, plat-bord D
        verts += [(-w, y, h), (-w * 0.78, y, 0.13), (0, y, 0.0), (w * 0.78, y, 0.13), (w, y, h)]
    n = 5
    for s in range(len(stations) - 1):
        a, b = s * n, (s + 1) * n
        for k in range(n - 1):
            faces.append((a + k, a + k + 1, b + k + 1, b + k))
    faces.append(tuple(range(n - 1, -1, -1)))  # tableau arrière
    coque = mesh_from("Coque", verts, faces, bois)
    bpy.context.view_layer.objects.active = coque
    coque.select_set(True)
    mod = coque.modifiers.new("Epaisseur", "SOLIDIFY")
    mod.thickness = 0.035
    mod.offset = -1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.01)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    parts = [coque]
    # Plats-bords (liseré foncé le long du bord)
    for side in (-1, 1):
        for i in range(len(stations) - 1):
            (y1, w1, h1), (y2, w2, h2) = stations[i], stations[i + 1]
            parts.append(cyl(f"PlatBord_{side}_{i}", (side * w1, y1, h1 + 0.01), (side * w2, y2, h2 + 0.01),
                             0.025, plat_bord, verts=4))
    # Bancs
    parts.append(cube("Banc_Arriere", (0, -1.05, 0.30), (0.88, 0.26, 0.04), bois_clair))
    parts.append(cube("Banc_Milieu", (0, 0.05, 0.30), (1.06, 0.28, 0.04), bois_clair))
    parts.append(cube("Banc_Avant", (0, 0.95, 0.32), (0.70, 0.22, 0.04), bois_clair))
    # Plancher (caillebotis)
    for i, x in enumerate((-0.22, 0.0, 0.22)):
        parts.append(cube(f"Plancher_{i}", (x, -0.15, 0.07), (0.16, 2.3, 0.025), bois_clair))
    barque = join("Barque", parts)

    # Moteur hors-bord sur le tableau arrière
    m_parts = [
        cube("Capot", (0, -1.62, 0.62), (0.24, 0.30, 0.26), rouge),
        cube("Bloc", (0, -1.62, 0.44), (0.18, 0.22, 0.12), gris),
        cyl("Arbre", (0, -1.66, 0.40), (0, -1.66, -0.35), 0.035, gris, verts=6),
        cube("Pied", (0, -1.68, -0.38), (0.07, 0.24, 0.09), gris),
        cyl("Helice", (0, -1.82, -0.38), (0, -1.86, -0.38), 0.07, noir, verts=6),
        cube("Fixation", (0, -1.47, 0.48), (0.16, 0.10, 0.10), gris),
    ]
    moteur = join("Moteur", m_parts)
    # Poignée séparée : c'est elle que le joueur attrape pour démarrer
    poignee = join("PoigneeMoteur", [
        cyl("Barre", (0, -1.60, 0.62), (0, -1.05, 0.70), 0.022, gris, verts=6),
        cyl("Grip", (0, -1.10, 0.69), (0, -0.92, 0.72), 0.032, noir, verts=8),
    ])
    export("Barque", [barque, moteur, poignee])
    return [barque, moteur, poignee]


# ---------------------------------------------------------------- CANNE
# Le long de +Z dans Blender (= +Y dans Unity), 1,5 m, centrée sur l'origine,
# pour remplacer le cylindre "Manche" sans rien changer d'autre.
def build_canne():
    reset()
    liege = mat("Canne_Liege", "#C49A6C")
    carbone = mat("Canne_Carbone", "#25303A")
    metal = mat("Canne_Moulinet", "#9AA3AB")
    noir = mat("Canne_Noir", "#1E1E22")
    jaune = mat("Canne_Bague", "#E8B21E")
    parts = [
        cyl("Talon", (0, 0, -0.75), (0, 0, -0.72), 0.022, noir),
        cyl("Poignee", (0, 0, -0.72), (0, 0, -0.38), 0.019, liege),
        cyl("Bague", (0, 0, -0.38), (0, 0, -0.35), 0.016, jaune),
        cyl("Scion", (0, 0, -0.35), (0, 0, 0.75), 0.011, carbone, r2=0.004, verts=6),
        # Moulinet sous la poignée
        cyl("Pied_Moulinet", (0, 0, -0.50), (0.05, 0, -0.50), 0.008, metal, verts=4),
        cyl("Bobine", (0.05, -0.02, -0.50), (0.05, 0.03, -0.50), 0.035, metal, verts=10),
        cyl("Manivelle", (0.05, 0.03, -0.50), (0.05, 0.06, -0.47), 0.006, noir, verts=4),
        sphere("Bouton", (0.05, 0.065, -0.465), (0.012, 0.012, 0.012), noir, seg=6, rings=4),
    ]
    # Anneaux guide-fil
    for i, z in enumerate((-0.10, 0.20, 0.45, 0.65)):
        parts.append(cyl(f"Anneau_{i}", (0.0, 0, z), (0.025, 0, z), 0.006, metal, verts=4))
    o = join("Canne", parts)
    export("Canne", [o])
    return [o]


# ---------------------------------------------------------------- PRISES
# Origine = point d'accroche, en haut : la prise pend vers le bas sous l'hameçon.
def build_poisson():
    reset()
    dos = mat("Poisson_Dos", "#4F7C96")
    ventre = mat("Poisson_Ventre", "#C9D8DF")
    nageoire = mat("Poisson_Nageoire", "#35576B")
    blanc = mat("Oeil_Blanc", "#F4F4F0", 0.4)
    noir = mat("Pupille", "#111111", 0.3)
    # Corps : tête en haut (près de l'origine), queue en bas, longueur 0,32 m
    corps = sphere("Corps", (0, 0, -0.15), (0.045, 0.028, 0.15), dos, seg=8, rings=6)
    bm = bmesh.new()
    bm.from_mesh(corps.data)
    for v in bm.verts:  # ventre plus clair : on éclaircit en séparant par matériau plus bas
        pass
    bm.free()
    flanc = sphere("Ventre", (0.012, 0, -0.14), (0.036, 0.022, 0.12), ventre, seg=8, rings=6)
    queue = mesh_from("Queue", [(0, 0, -0.28), (-0.06, 0, -0.38), (0.06, 0, -0.38)], [(0, 1, 2)], nageoire)
    dorsale = mesh_from("Dorsale", [(-0.045, 0, -0.10), (-0.075, 0, -0.16), (-0.04, 0, -0.20)], [(0, 1, 2)], nageoire)
    parts = [corps, flanc, queue, dorsale]
    for s in (-1, 1):
        parts.append(sphere(f"Oeil_{s}", (0.015, s * 0.024, -0.045), (0.012, 0.006, 0.012), blanc, seg=6, rings=4))
        parts.append(sphere(f"Pupille_{s}", (0.018, s * 0.029, -0.045), (0.006, 0.003, 0.006), noir, seg=6, rings=4))
    o = join("Poisson", parts)
    # Les nageoires plates sont visibles des deux côtés
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new("Epaisseur", "SOLIDIFY")
    mod.thickness = 0.004
    bpy.ops.object.modifier_apply(modifier=mod.name)
    export("Poisson", [o])
    return [o]


def build_botte():
    reset()
    caoutchouc = mat("Botte_Caoutchouc", "#2F5240")
    semelle = mat("Botte_Semelle", "#1E1E22")
    revers = mat("Botte_Revers", "#3E6B54")
    # Pend par le haut de la tige : origine en haut, la botte descend
    parts = [
        cyl("Revers", (0, 0, 0.0), (0, 0, -0.04), 0.068, revers, verts=8),
        cyl("Tige", (0, 0, -0.04), (0, 0, -0.30), 0.062, caoutchouc, verts=8, r2=0.058),
        cube("Pied", (0.06, 0, -0.33), (0.22, 0.11, 0.08), caoutchouc),
        cube("Semelle", (0.06, 0, -0.375), (0.23, 0.115, 0.02), semelle),
    ]
    o = join("Botte", parts)
    export("Botte", [o])
    return [o]


def build_pied_de_biche():
    reset()
    rouille = mat("PiedDeBiche_Rouille", "#8E4A2E")
    acier = mat("PiedDeBiche_Acier", "#5C636B")
    # Origine au bout du crochet (là où l'hameçon le tient), la barre descend
    a = (0, 0, 0)
    b = (0.06, 0, -0.04)
    c = (0.07, 0, -0.10)
    d = (0.07, 0, -0.50)
    e = (0.11, 0, -0.55)
    parts = [
        cyl("Crochet_1", a, b, 0.012, acier, verts=6),
        cyl("Crochet_2", b, c, 0.012, rouille, verts=6),
        cyl("Barre", c, d, 0.013, rouille, verts=6),
        cyl("Pied", d, e, 0.012, acier, verts=6, r2=0.006),
    ]
    o = join("PiedDeBiche", parts)
    export("PiedDeBiche", [o])
    return [o]


build_barque()
build_canne()
build_poisson()
build_botte()
build_pied_de_biche()
print("OK")
