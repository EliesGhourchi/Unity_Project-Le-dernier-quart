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
# v2 : coque peinte (liseré crème, bleu, carène rouge), membrures, tolets,
# et des objets autour (rames, caisse, seau, filet, corde, bouée, lanterne...).
STATIONS = [(-1.40, 0.52, 0.48), (-0.70, 0.62, 0.46), (0.00, 0.64, 0.46),
            (0.70, 0.56, 0.48), (1.20, 0.32, 0.54), (1.50, 0.02, 0.62)]


def section(y):
    """Demi-largeur et hauteur du plat-bord à la position y (interpolation linéaire)."""
    for (y1, w1, h1), (y2, w2, h2) in zip(STATIONS, STATIONS[1:]):
        if y1 <= y <= y2:
            t = (y - y1) / (y2 - y1)
            return w1 + t * (w2 - w1), h1 + t * (h2 - h1)
    return STATIONS[-1][1], STATIONS[-1][2]


def torus(name, loc, R, r, material, rot=(0, 0, 0), seg=12, segr=6):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg,
                                     minor_segments=segr, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True)
    return finish(o, material)


def build_barque():
    reset()
    creme = mat("Peinture_Creme", "#EFE6D2")
    bleu = mat("Peinture_Bleu", "#2D6E9E")
    rouge_car = mat("Peinture_Carene", "#B5382E")
    bois_int = mat("Bois_Interieur", "#8A5A34")
    bois_clair = mat("Bois_Banc", "#B98552")
    plat_bord = mat("Bois_PlatBord", "#5E3B22")
    gris = mat("Moteur_Gris", "#3B4148")
    rouge = mat("Moteur_Capot", "#C0392B")
    noir = mat("Moteur_Poignee", "#1E1E22")
    acier = mat("Acier", "#9AA3A8", 0.5)

    # --- Coque : 9 points par section, pour pouvoir peindre des bandes
    verts, faces, mids = [], [], []
    for y, w, h in STATIONS:
        side = [(w, h), (w * 0.985, h - 0.09), (w * 0.86, 0.19), (w * 0.78, 0.13)]
        pts = [(-x, y, z) for x, z in side] + [(0, y, 0.0)] + [(x, y, z) for x, z in reversed(side)]
        verts += pts
    n = 9
    bande = [0, 1, 2, 2, 2, 2, 1, 0]   # 0 crème, 1 bleu, 2 carène rouge
    for s in range(len(STATIONS) - 1):
        a, b = s * n, (s + 1) * n
        for k in range(n - 1):
            faces.append((a + k, a + k + 1, b + k + 1, b + k))
            mids.append(bande[k])
    faces.append(tuple(range(n - 1, -1, -1)))  # tableau arrière
    mids.append(1)
    me = bpy.data.meshes.new("Coque")
    me.from_pydata(verts, [], faces)
    me.update()
    coque = bpy.data.objects.new("Coque", me)
    bpy.context.collection.objects.link(coque)
    for m in (creme, bleu, rouge_car, bois_int):
        me.materials.append(m)
    for p, i in zip(me.polygons, mids):
        p.material_index = i
    bpy.ops.object.select_all(action="DESELECT")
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
    # Les faces tournées vers l'intérieur de la barque deviennent du bois
    for p in coque.data.polygons:
        c, nrm = V(p.center), V(p.normal)
        cible = V((0, min(max(c.y, -1.25), 1.2), 0.7))
        if (c + nrm * 0.02 - cible).length < (c - cible).length:
            p.material_index = 3

    parts = [coque]
    # Plats-bords
    for side in (-1, 1):
        for i in range(len(STATIONS) - 1):
            (y1, w1, h1), (y2, w2, h2) = STATIONS[i], STATIONS[i + 1]
            parts.append(cyl(f"PlatBord_{side}_{i}", (side * w1, y1, h1 + 0.01), (side * w2, y2, h2 + 0.01),
                             0.025, plat_bord, verts=4))
    # Membrures : les côtes en bois à l'intérieur de la coque
    for y in (-1.15, -0.65, -0.2, 0.35, 0.8):
        w, h = section(y)
        for side in (-1, 1):
            parts.append(cyl(f"Membrure_{side}_{y}", (side * (w * 0.78 - 0.05), y, 0.15),
                             (side * (w - 0.045), y, h - 0.02), 0.018, plat_bord, verts=4))
    # Bancs
    parts.append(cube("Banc_Arriere", (0, -1.05, 0.30), (0.88, 0.26, 0.04), bois_clair))
    parts.append(cube("Banc_Milieu", (0, 0.05, 0.30), (1.06, 0.28, 0.04), bois_clair))
    parts.append(cube("Banc_Avant", (0, 0.95, 0.32), (0.70, 0.22, 0.04), bois_clair))
    # Plancher (caillebotis)
    for i, x in enumerate((-0.22, 0.0, 0.22)):
        parts.append(cube(f"Plancher_{i}", (x, -0.15, 0.125), (0.205, 2.3, 0.025), bois_clair))
    # Tolets (supports des rames) au milieu
    w, h = section(0.35)
    for side in (-1, 1):
        x = side * w
        parts.append(cyl(f"Tolet_{side}", (x, 0.35, h + 0.03), (x, 0.35, h + 0.10), 0.012, acier, verts=4))
        parts.append(cube(f"ToletU_{side}", (x, 0.35, h + 0.10), (0.02, 0.09, 0.015), acier))
    # Mât de la lanterne, à la proue
    parts.append(cyl("Mat", (0, 1.30, 0.10), (0, 1.30, 1.30), 0.025, plat_bord, verts=6))
    parts.append(cyl("Potence", (0, 1.30, 1.25), (0.17, 1.30, 1.25), 0.015, plat_bord, verts=4))
    barque = join("Barque", parts)

    # --- Moteur hors-bord sur le tableau arrière
    moteur = join("Moteur", [
        cube("Capot", (0, -1.62, 0.62), (0.24, 0.30, 0.26), rouge),
        cube("Bloc", (0, -1.62, 0.44), (0.18, 0.22, 0.12), gris),
        cyl("Arbre", (0, -1.66, 0.40), (0, -1.66, -0.35), 0.035, gris, verts=6),
        cube("Pied", (0, -1.68, -0.38), (0.07, 0.24, 0.09), gris),
        cyl("Helice", (0, -1.82, -0.38), (0, -1.86, -0.38), 0.07, noir, verts=6),
        cube("Fixation", (0, -1.47, 0.48), (0.16, 0.10, 0.10), gris),
    ])
    # Poignée séparée : c'est elle que le joueur attrape pour démarrer
    poignee = join("PoigneeMoteur", [
        cyl("Barre", (0, -1.60, 0.62), (0, -1.05, 0.70), 0.022, gris, verts=6),
        cyl("Grip", (0, -1.10, 0.69), (0, -0.92, 0.72), 0.032, noir, verts=8),
    ])

    # --- Rames, posées sur les bancs le long des bords (pelle vers l'arrière)
    pelle = mat("Rame_Pelle", "#E9E2D0")
    rames = []
    for side, nom in ((-1, "Rame_G"), (1, "Rame_D")):
        x = side * 0.33
        rames.append(join(nom, [
            cyl(f"Manche_{side}", (x, 1.00, 0.37), (x, -0.55, 0.355), 0.02, bois_clair, verts=6),
            cube(f"Pelle_{side}", (x, -0.85, 0.35), (0.13, 0.60, 0.018), bois_clair),
            cube(f"Bout_{side}", (x, -1.12, 0.35), (0.135, 0.08, 0.02), pelle),
        ]))

    # --- Caisse à poissons en plastique bleu (là où on pourra ranger les prises)
    bleu_caisse = mat("Caisse_Bleu", "#3C8DC7")
    cx, cy, cz = 0.20, 0.50, 0.14
    L, P, H, e = 0.34, 0.46, 0.20, 0.02
    caisse = join("Caisse", [
        cube("Fond", (cx, cy, cz + e / 2), (L, P, e), bleu_caisse),
        cube("Paroi_G", (cx - L / 2 + e / 2, cy, cz + H / 2), (e, P, H), bleu_caisse),
        cube("Paroi_D", (cx + L / 2 - e / 2, cy, cz + H / 2), (e, P, H), bleu_caisse),
        cube("Paroi_Av", (cx, cy + P / 2 - e / 2, cz + H / 2), (L, e, H), bleu_caisse),
        cube("Paroi_Ar", (cx, cy - P / 2 + e / 2, cz + H / 2), (L, e, H), bleu_caisse),
    ])

    # --- Seau en zinc avec un peu d'eau
    eau = mat("Eau_Seau", "#2C4A5E")
    seau = join("Seau", [
        cyl("Corps", (-0.30, -0.62, 0.14), (-0.30, -0.62, 0.36), 0.10, acier, verts=10, r2=0.13),
        cyl("Eau", (-0.30, -0.62, 0.335), (-0.30, -0.62, 0.365), 0.122, eau, verts=10),
        cyl("Anse", (-0.43, -0.62, 0.36), (-0.17, -0.62, 0.36), 0.007, gris, verts=4),
    ])

    # --- Bidon d'essence rouge pour le moteur
    rouge_bidon = mat("Bidon_Rouge", "#C93A2F")
    bidon = join("Bidon", [
        cube("Corps", (0.30, -0.62, 0.24), (0.20, 0.30, 0.20), rouge_bidon),
        cyl("Bouchon", (0.30, -0.53, 0.34), (0.30, -0.53, 0.38), 0.025, noir, verts=6),
    ])

    # --- Filet de pêche en tas, avec ses flotteurs orange
    vert = mat("Filet_Vert", "#4E7D5B")
    orange = mat("Flotteur_Orange", "#E8772E")
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(-0.22, 0.50, 0.20))
    tas = bpy.context.active_object
    tas.name = "Tas"
    tas.scale = (0.20, 0.27, 0.09)
    bpy.ops.object.transform_apply(location=False, scale=True)
    import random
    random.seed(4)
    for v in tas.data.vertices:
        v.co += V((random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), random.uniform(-0.02, 0.03)))
    finish(tas, vert)
    filet = join("Filet", [tas] + [
        sphere(f"Flotteur_{i}", p, (0.035, 0.035, 0.03), orange, seg=6, rings=4)
        for i, p in enumerate([(-0.30, 0.40, 0.27), (-0.15, 0.62, 0.26), (-0.24, 0.66, 0.23)])
    ])

    # --- Rouleau de corde à l'avant
    corde_m = mat("Corde", "#C8A96A")
    corde = join("Corde", [
        torus("Tour1", (-0.13, 0.95, 0.365), 0.10, 0.028, corde_m),
        torus("Tour2", (-0.13, 0.95, 0.41), 0.085, 0.026, corde_m),
    ])

    # --- Pare-battages orange qui pendent à l'extérieur
    p_parts = []
    for side in (-1, 1):
        for y in (-0.55, 0.45):
            w, h = section(y)
            x = side * (w + 0.065)
            p_parts.append(cyl(f"PB_{side}_{y}", (x, y, h - 0.13), (x, y, h - 0.38), 0.055, orange, verts=8))
            p_parts.append(cyl(f"Bout_{side}_{y}", (side * w, y, h + 0.02), (x, y, h - 0.13), 0.008, corde_m, verts=4))
    pare_battages = join("PareBattages", p_parts)

    # --- Bouée couronne rouge et blanche accrochée au mât
    rouge_b = mat("Bouee_Rouge", "#D23B2E")
    blanc_b = mat("Bouee_Blanc", "#F4F1EA")
    bouee = torus("Bouee", (0, 1.22, 0.62), 0.17, 0.045, rouge_b, rot=(math.radians(90), 0, 0), seg=16)
    bouee.data.materials.append(blanc_b)
    for p in bouee.data.polygons:
        ang = math.atan2(p.center.z, p.center.x)  # maillage centré sur l'origine de l'objet
        p.material_index = int((ang + math.pi) / (math.pi / 4)) % 2

    # --- Lanterne suspendue à la potence (ajouter une Point Light dans Unity)
    verre = mat("Lanterne_Verre", "#FFD36B", 0.3)
    lx, ly = 0.15, 1.30
    lanterne = join("Lanterne", [
        cyl("Crochet", (lx, ly, 1.25), (lx, ly, 1.18), 0.006, noir, verts=4),
        cyl("Chapeau", (lx, ly, 1.12), (lx, ly, 1.18), 0.065, noir, verts=6, r2=0.015),
        cyl("Verre", (lx, ly, 1.00), (lx, ly, 1.12), 0.045, verre, verts=6),
        cyl("Socle", (lx, ly, 0.97), (lx, ly, 1.00), 0.055, noir, verts=6),
    ])

    # Objets mobiles : origine au centre de l'objet (sinon la main les tiendrait
    # depuis le centre de la barque). La coque, le moteur et la poignée gardent
    # l'origine de la barque pour rester bien placés.
    mobiles = rames + [caisse, seau, bidon, filet, corde, bouee, lanterne]
    for o in mobiles:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    objs = [barque, moteur, poignee, pare_battages] + mobiles
    export("Barque", objs)
    return objs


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
    """Vieille botte repêchée : caoutchouc délavé, bord déchiré, trou sur le côté,
    semelle décollée à l'avant et algues accrochées."""
    reset()
    caoutchouc = mat("Botte_Caoutchouc", "#56604A")
    interieur = mat("Botte_Interieur", "#1A1C18")
    semelle = mat("Botte_Semelle", "#2A2622")
    algue = mat("Botte_Algue", "#5F8A3A")
    import random
    random.seed(7)

    # Tige : tube ouvert en haut, bord déchiré, un trou sur le côté
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.062, depth=0.30,
                                        location=(0, 0, -0.15), end_fill_type="NOTHING")
    tige = bpy.context.active_object
    tige.name = "Tige"
    bm = bmesh.new()
    bm.from_mesh(tige.data)
    # 3 anneaux en plus sur la hauteur, pour pouvoir percer un petit trou
    verticales = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1]
    bmesh.ops.subdivide_edges(bm, edges=verticales, cuts=3, use_grid_fill=False)
    for v in bm.verts:
        if v.co.z > 0:                       # bord du haut déchiré
            v.co.z -= random.uniform(0.0, 0.045)
        else:                                # le bas se resserre vers la cheville
            v.co.x *= 0.92
            v.co.y *= 0.92
    # Trou : on enlève une face du côté (vers -Y, visible de face)
    trou = max(bm.faces, key=lambda f: -f.calc_center_median().y - abs(f.calc_center_median().z + 0.11))
    bmesh.ops.delete(bm, geom=[trou], context="FACES")
    bm.to_mesh(tige.data)
    bm.free()
    tige.data.materials.append(caoutchouc)
    tige.data.materials.append(interieur)
    bpy.ops.object.select_all(action="DESELECT")
    tige.select_set(True)
    bpy.context.view_layer.objects.active = tige
    mod = tige.modifiers.new("Epaisseur", "SOLIDIFY")
    mod.thickness = 0.006
    mod.offset = -1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in tige.data.polygons:             # faces tournées vers l'axe = intérieur sombre
        c, n = V(p.center), V(p.normal)
        if V((c.x, c.y, 0)).dot(V((n.x, n.y, 0))) < 0:
            p.material_index = 1
    # Fond de la tige (on voit du noir en regardant dedans)
    fond = cyl("Fond", (0, 0, -0.29), (0, 0, -0.285), 0.055, interieur, verts=10)

    # Pied, et semelle décollée à l'avant (charnière au talon)
    pied = cube("Pied", (0.06, 0, -0.33), (0.22, 0.11, 0.07), caoutchouc)
    bouche = cube("Bouche", (0.10, 0, -0.367), (0.13, 0.10, 0.004), interieur)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.06, 0, -0.378))
    sem = bpy.context.active_object
    sem.name = "Semelle"
    sem.scale = (0.23, 0.115, 0.02)
    bpy.ops.object.transform_apply(location=True, scale=True)
    # pivot au talon, puis rotation vers le bas
    talon = V((-0.055, 0, -0.368))
    for v in sem.data.vertices:
        v.co -= talon
    sem.location = talon
    sem.rotation_euler = (0, math.radians(14), 0)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    finish(sem, semelle)

    # Algues qui pendent du bord et du trou
    algues = []
    for i, (x, y, z, l) in enumerate([(0.05, -0.035, -0.02, 0.10), (-0.04, -0.05, -0.03, 0.07),
                                       (0.0, -0.064, -0.13, 0.08), (0.055, 0.03, -0.25, 0.06)]):
        algues.append(cyl(f"Algue_{i}", (x, y, z), (x * 1.05 + 0.01, y * 1.1, z - l), 0.009,
                          algue, verts=4, r2=0.002))
    # Une rustine sur le côté
    rustine = cube("Rustine", (-0.045, 0.045, -0.20), (0.004, 0.05, 0.04), semelle,
                   rot=(0, 0, math.radians(-45)))

    o = join("Botte", [tige, fond, pied, bouche, sem, rustine] + algues)
    export("Botte", [o])
    return [o]


def build_pied_de_biche():
    """Pied-de-biche repêché, en fer sombre rouillé. Crosse courte et serrée terminée par
    une griffe plate fendue (le « pied de biche »), bout plat en biseau de l'autre côté."""
    reset()
    fer = mat("PiedDeBiche_Fer", "#3A3F45", 0.6)
    rouille = mat("PiedDeBiche_Rouille", "#9A5530")
    acier = mat("PiedDeBiche_Acier", "#8C949B", 0.4)
    coquille = mat("PiedDeBiche_Coquillage", "#D8D2C0")
    import random
    random.seed(5)
    r = 0.014                     # barre hexagonale épaisse
    R = 0.032                     # crosse serrée
    bx = 0.0                      # la barre est sur l'axe vertical
    cx, cz = bx - R, -0.045       # centre de la crosse
    parts = []

    # Barre : 0,52 m, fer sombre avec des plaques de rouille irrégulières
    zs = [cz, cz - 0.46]
    # Plaques de rouille irrégulières collées sur la barre (pas des rayures)
    for i in range(7):
        zz = cz - random.uniform(0.03, 0.43)
        ang = random.uniform(0, 2 * math.pi)
        p = (bx + math.cos(ang) * r * 0.9, math.sin(ang) * r * 0.9, zz)
        parts.append(sphere(f"Rouille_{i}", p, (0.011, 0.011, random.uniform(0.015, 0.035)),
                            rouille, seg=6, rings=3))

    # Crosse : arc de 0° à 160° seulement (forme de col de cygne, pas de canne)
    n = 6
    pts = []
    for i in range(n + 1):
        t = math.radians(160 * i / n)
        pts.append(V((cx + R * math.cos(t), 0, cz + R * math.sin(t))))
    # Barre + crosse d'un seul tube : on fait glisser un hexagone le long du chemin
    chemin = [V((bx, 0, zs[1])), V((bx, 0, cz - 0.2))] + pts
    verts, faces = [], []
    for i, p in enumerate(chemin):
        a = chemin[min(i + 1, len(chemin) - 1)] - chemin[max(i - 1, 0)]
        t = a.normalized()
        u = V((0, 1, 0))
        w = t.cross(u)
        for k in range(6):
            ang = math.radians(60 * k + 30)
            verts.append(tuple(p + (u * math.cos(ang) + w * math.sin(ang)) * r))
    for i in range(len(chemin) - 1):
        for k in range(6):
            a0, a1 = i * 6 + k, i * 6 + (k + 1) % 6
            faces.append((a0, a1, a1 + 6, a0 + 6))
    faces.append(tuple(range(5, -1, -1)))
    last = (len(chemin) - 1) * 6
    faces.append(tuple(range(last, last + 6)))
    tube = mesh_from("Tube", verts, faces, fer)
    parts.append(tube)

    # Griffe : deux lames plates en V, larges et bien visibles
    fin = pts[-1]
    tangente = (pts[-1] - pts[-2]).normalized()
    angle = math.atan2(-tangente.z, tangente.x)
    for k, y in enumerate((-0.011, 0.011)):
        centre = fin + tangente * 0.03 + V((0, y * 1.5, 0))
        parts.append(cube(f"Griffe_{k}", centre, (0.06, 0.016, 0.009), acier,
                          rot=(0, angle, math.radians(10 if y > 0 else -10))))

    # Bout plat en biseau, légèrement coudé
    base = V((bx, 0, zs[-1]))
    cou = math.radians(12)
    dirb = V((math.sin(cou), 0, -math.cos(cou)))
    parts.append(cyl("Col", base, base + dirb * 0.03, r, fer, verts=6))
    parts.append(cube("Biseau", base + dirb * 0.055, (0.008, 0.03, 0.05), acier, rot=(0, cou, 0)))

    # Quelques coquillages collés
    for i in range(4):
        zz = cz - random.uniform(0.12, 0.45)
        ang = random.uniform(-1.3, 1.3)
        p = (bx + math.cos(ang) * r, math.sin(ang) * r, zz)
        parts.append(sphere(f"Coquillage_{i}", p, (0.01, 0.01, 0.007), coquille, seg=6, rings=3))

    o = join("PiedDeBiche", parts)
    # Origine au sommet de la crosse : c'est là que l'hameçon le tient
    top = max((o.matrix_world @ v.co).z for v in o.data.vertices)
    for v in o.data.vertices:
        v.co.z -= top
        v.co.x -= cx
    export("PiedDeBiche", [o])
    return [o]


# ---------------------------------------------------------------- ZONE BARQUE
# Forme invisible pour le trigger « dans la barque » : la coque prolongée de 0,9 m
# au-dessus du bord, partout pareil (pas de « tente » à cause du mât).
# Même origine que la barque : on la pose avec la même position et rotation que le modèle.
def build_zone_barque():
    reset()
    m = mat("Zone", "#00FF00")
    verts = []
    for y, w, h in STATIONS:
        w = max(w, 0.05)
        verts += [(-w * 0.78, y, 0.10), (w * 0.78, y, 0.10), (0, y, 0.0),
                  (-w, y, h + 0.9), (w, y, h + 0.9)]
    o = mesh_from("ZoneBarque", verts, [], m)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.convex_hull()
    bpy.ops.object.mode_set(mode="OBJECT")
    export("ZoneBarque", [o])
    return [o]


build_barque()
build_zone_barque()
build_canne()
build_poisson()
build_botte()
build_pied_de_biche()
print("OK")
