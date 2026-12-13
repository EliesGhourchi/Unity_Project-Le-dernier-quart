"""Assets de l'île (Le Dernier Quart) — même style que la barque.
Usage : python3 build_ile_assets.py <dossier_sortie>"""
import math
src = open(__file__.replace("build_ile_assets.py", "build_barque_assets.py")).read()
exec(src[:src.index("# ---------------------------------------------------------------- BARQUE")])


def set_origin(o, point):
    bpy.context.scene.cursor.location = point
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")


def prisme_x(name, x0, x1, profil, material):
    """Mur dont la forme (profil en Y,Z) est extrudée de x0 à x1."""
    n = len(profil)
    verts = [(x0, y, z) for y, z in profil] + [(x1, y, z) for y, z in profil]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return mesh_from(name, verts, faces, material)


# ---------------------------------------------------------------- RESERVE
# Cabane en appentis collée au phare. Façade (avec la porte) vers -Y.
# Origine : centre du sol. Le toit monte vers l'arrière (côté phare).
def build_reserve():
    reset()
    bois = mat("Reserve_Bois", "#8C7A63")
    planche = mat("Reserve_Planche", "#76664F")
    blanc = mat("Reserve_Blanc", "#E8E2D4")
    toit = mat("Reserve_Toit", "#4A5058")
    sol_m = mat("Reserve_Sol", "#5E4F3D")
    peinture = mat("Porte_Peinture", "#5E7F8F")
    noir = mat("Porte_Ferrure", "#1E1E22")
    tonneau = mat("Tonneau", "#7A5233")
    cerclage = mat("Cerclage", "#3B4148")
    caisse_m = mat("Caisse_Bois", "#A88A5E")
    sac = mat("Sac_Toile", "#B9A77E")

    W, D, HF, HB, E = 4.0, 2.6, 2.3, 2.8, 0.1
    x0, x1, yf, yb = -W / 2, W / 2, -D / 2, D / 2
    pd0, pd1, ph = -1.1, -0.1, 1.9            # ouverture de la porte
    parts = []
    parts.append(cube("Sol", (0, 0, 0.05), (W, D, 0.1), sol_m))
    # Murs latéraux en trapèze (plus hauts à l'arrière)
    prof = [(yf, 0), (yb, 0), (yb, HB), (yf, HF)]
    parts.append(prisme_x("Mur_G", x0, x0 + E, prof, bois))
    parts.append(prisme_x("Mur_D", x1 - E, x1, prof, bois))
    parts.append(cube("Mur_Fond", (0, yb - E / 2, HB / 2), (W, E, HB), bois))
    # Façade en 3 morceaux autour de la porte
    parts.append(cube("Avant_G", ((x0 + pd0) / 2, yf + E / 2, HF / 2), (pd0 - x0, E, HF), bois))
    parts.append(cube("Avant_D", ((pd1 + x1) / 2, yf + E / 2, HF / 2), (x1 - pd1, E, HF), bois))
    parts.append(cube("Linteau", ((pd0 + pd1) / 2, yf + E / 2, (ph + HF) / 2), (pd1 - pd0, E, HF - ph), bois))
    # Planches verticales sur la façade et les côtés (effet bardage)
    x = x0 + 0.2
    while x < x1 - 0.1:
        if not (pd0 - 0.05 < x < pd1 + 0.05):
            parts.append(cube(f"Latte_F_{x:.1f}", (x, yf - 0.015, HF / 2), (0.06, 0.03, HF), planche))
        x += 0.4
    for sx, nom in ((x0 - 0.015, "G"), (x1 + 0.015, "D")):
        y = yf + 0.3
        while y < yb - 0.1:
            h = HF + (HB - HF) * (y - yf) / D
            parts.append(cube(f"Latte_{nom}_{y:.1f}", (sx, y, h / 2), (0.03, 0.06, h), planche))
            y += 0.4
    # Montants blancs aux coins et encadrement de porte
    for cx in (x0, x1):
        parts.append(cube(f"Coin_{cx}", (cx, yf, HF / 2), (0.12, 0.12, HF), blanc))
    # Encadrement posé À CÔTÉ de l'ouverture (pas dedans), pour ne pas gêner la porte
    for px in (pd0 - 0.04, pd1 + 0.04):
        parts.append(cube(f"Cadre_{px:.2f}", (px, yf - 0.03, ph / 2), (0.08, 0.06, ph), blanc))
    parts.append(cube("Cadre_Haut", ((pd0 + pd1) / 2, yf - 0.03, ph + 0.04), (pd1 - pd0 + 0.16, 0.06, 0.08), blanc))
    # Toit en pente, avec débord
    ang = math.atan2(HB - HF, D)
    lg = math.hypot(D, HB - HF) + 0.5
    parts.append(cube("Toit", (0, 0, (HF + HB) / 2 + 0.05), (W + 0.4, lg, 0.08), toit,
                      rot=(ang, 0, 0)))
    # Intérieur : étagère au fond, tonneau, caisses empilées, sac (cachette de l'écureuil)
    for i, z in enumerate((1.0, 1.6)):
        parts.append(cube(f"Etagere_{i}", (0.6, yb - E - 0.18, z), (2.2, 0.35, 0.04), planche))
    for sx in (-0.45, 1.65):
        parts.append(cube(f"Montant_{sx}", (sx, yb - E - 0.18, 0.85), (0.05, 0.3, 1.7), planche))
    for i, (x, z, s) in enumerate([(0.1, 1.1, 0.18), (0.5, 1.1, 0.14), (1.2, 1.7, 0.2)]):
        parts.append(cube(f"Boite_{i}", (x, yb - E - 0.2, z), (s, s, s), caisse_m))
    parts.append(cyl("Tonneau", (-1.45, 0.65, 0.1), (-1.45, 0.65, 0.95), 0.32, tonneau, verts=10))
    for z in (0.25, 0.8):
        parts.append(cyl(f"Cercle_{z}", (-1.45, 0.65, z), (-1.45, 0.65, z + 0.05), 0.33, cerclage, verts=10))
    for i, (x, y, z, s) in enumerate([(1.4, -0.2, 0.35, 0.5), (1.45, 0.35, 0.35, 0.5), (1.42, 0.05, 0.82, 0.44)]):
        parts.append(cube(f"Caisse_{i}", (x, y, z), (s, s, s), caisse_m))
    parts.append(sphere("Sac", (0.75, 0.55, 0.32), (0.3, 0.25, 0.24), sac, seg=8, rings=5))
    reserve = join("Reserve", parts)

    # --- Porte séparée, origine sur les gonds (bord gauche, en bas)
    # La porte commence AU-DESSUS du sol (épaisseur 0,1) avec 1 cm de jeu partout,
    # sinon son collider est enfoncé dans le plancher au lancement et la physique l'éjecte.
    jeu = 0.01
    zb, zh = 0.1 + jeu, ph - jeu                # bas et haut de la porte
    hp = zh - zb
    dw = pd1 - pd0 - 2 * jeu
    cx = pd0 + jeu + dw / 2
    yp = yf + E / 2
    zm = (zb + zh) / 2
    pparts = [cube("Panneau", (cx, yp, zm), (dw, 0.05, hp), peinture)]
    for z in (zb + 0.3, zh - 0.3):
        pparts.append(cube(f"Barre_{z:.2f}", (cx, yp + 0.035, z), (dw - 0.06, 0.03, 0.1), peinture))
    diag = math.atan2(hp - 0.6, dw - 0.1)
    pparts.append(cube("Echarpe", (cx, yp + 0.035, zm), (math.hypot(dw - 0.1, hp - 0.6), 0.03, 0.09),
                       peinture, rot=(0, -diag, 0)))
    for z in (zb + 0.3, zh - 0.3):
        pparts.append(cube(f"Penture_{z:.2f}", (pd0 + 0.2, yp - 0.03, z), (0.35, 0.01, 0.04), noir))
    pparts.append(cube("Poignee", (pd1 - 0.12, yp - 0.06, 1.0), (0.03, 0.05, 0.15), noir))
    porte = join("Porte", pparts)
    set_origin(porte, (pd0 + jeu, yp, zb))

    export("Reserve", [reserve, porte])
    return [reserve, porte]



# ---------------------------------------------------------------- ECUREUIL
# Écureuil low poly, ~25 cm (sans la queue). Regarde vers +Y (Blender), pattes au sol.
# Origine : au sol, entre les pattes.
def build_ecureuil():
    reset()
    roux = mat("Ecureuil_Roux", "#B5652E")
    creme = mat("Ecureuil_Creme", "#E8D3B0")
    noir = mat("Ecureuil_Oeil", "#1A1414")
    rose = mat("Ecureuil_Nez", "#5A2E2A")
    p = []
    # Corps (penché vers l'avant) et ventre
    p.append(sphere("Corps", (0, 0, 0.09), (0.055, 0.09, 0.06), roux, seg=8, rings=6))
    p.append(sphere("Ventre", (0, 0.025, 0.075), (0.04, 0.06, 0.045), creme, seg=8, rings=5))
    # Tête, museau, oreilles, yeux, nez
    p.append(sphere("Tete", (0, 0.09, 0.15), (0.042, 0.045, 0.04), roux, seg=8, rings=6))
    p.append(sphere("Museau", (0, 0.13, 0.14), (0.022, 0.025, 0.02), creme, seg=6, rings=4))
    p.append(sphere("Nez", (0, 0.152, 0.145), (0.007, 0.007, 0.007), rose, seg=6, rings=3))
    for sx in (-1, 1):
        p.append(cyl(f"Oreille_{sx}", (sx * 0.022, 0.085, 0.18), (sx * 0.03, 0.08, 0.215), 0.012, roux, verts=4, r2=0.002))
        p.append(sphere(f"Oeil_{sx}", (sx * 0.028, 0.118, 0.16), (0.008, 0.008, 0.009), noir, seg=6, rings=3))
        # Pattes avant et arrière
        p.append(cyl(f"PatteAv_{sx}", (sx * 0.025, 0.06, 0.07), (sx * 0.028, 0.075, 0.0), 0.011, roux, verts=5))
        p.append(sphere(f"Cuisse_{sx}", (sx * 0.04, -0.045, 0.06), (0.025, 0.04, 0.035), roux, seg=6, rings=4))
        p.append(cube(f"PiedAr_{sx}", (sx * 0.04, -0.02, 0.008), (0.02, 0.06, 0.016), roux))
    # Grande queue touffue en S (une chaîne de sphères)
    pts = [(0, -0.09, 0.08), (0, -0.14, 0.12), (0, -0.16, 0.18), (0, -0.15, 0.24), (0, -0.12, 0.29), (0, -0.09, 0.31)]
    rs = [0.035, 0.045, 0.05, 0.05, 0.045, 0.035]
    for i, (q, r) in enumerate(zip(pts, rs)):
        p.append(sphere(f"Queue_{i}", q, (r * 0.9, r, r), roux, seg=8, rings=5))
    p.append(sphere("QueueBout", (0, -0.07, 0.315), (0.028, 0.03, 0.025), creme, seg=6, rings=4))
    o = join("Ecureuil", p)
    set_origin(o, (0, 0, 0))
    export("Ecureuil", [o])
    return [o]


# ---------------------------------------------------------------- MOUETTE
# Mouette low poly en vol, ailes déployées. Regarde vers +Y (Blender).
# Corps, Aile_G et Aile_D sont des objets SÉPARÉS : l'origine de chaque aile est à l'épaule,
# pour pouvoir les faire battre en tournant autour de l'axe du corps.
def build_mouette():
    reset()
    blanc = mat("Mouette_Blanc", "#F2F2EE")
    gris = mat("Mouette_Gris", "#9AA4AD")
    noir = mat("Mouette_Noir", "#202226")
    jaune = mat("Mouette_Bec", "#E8B83A")
    orange = mat("Mouette_Pattes", "#D9822B")
    c = []
    c.append(sphere("Corps", (0, 0, 0), (0.07, 0.17, 0.07), blanc, seg=8, rings=6))
    c.append(sphere("Dos", (0, -0.01, 0.03), (0.06, 0.13, 0.04), gris, seg=8, rings=5))
    c.append(sphere("Tete", (0, 0.17, 0.05), (0.048, 0.055, 0.048), blanc, seg=8, rings=6))
    c.append(cyl("Bec", (0, 0.215, 0.045), (0, 0.285, 0.035), 0.014, jaune, verts=5, r2=0.003))
    for sx in (-1, 1):
        c.append(sphere(f"Oeil_{sx}", (sx * 0.03, 0.2, 0.065), (0.007, 0.007, 0.007), noir, seg=6, rings=3))
    # Queue en éventail
    c.append(mesh_from("Queue", [(-0.05, -0.15, 0.0), (0.05, -0.15, 0.0), (0.07, -0.27, -0.01), (-0.07, -0.27, -0.01)],
                       [(0, 1, 2, 3)], blanc))
    c.append(mesh_from("QueueBout", [(-0.07, -0.27, -0.008), (0.07, -0.27, -0.008), (0.06, -0.3, -0.01), (-0.06, -0.3, -0.01)],
                       [(0, 1, 2, 3)], noir))
    corps = join("Corps", c)

    # Pattes séparées, modélisées DEBOUT (verticales), origine aux hanches.
    # En vol, on les tourne de ~90° vers l'arrière pour les replier sous la queue.
    pt = []
    for sx in (-1, 1):
        pt.append(cyl(f"Patte_{sx}", (sx * 0.025, -0.03, -0.05), (sx * 0.025, -0.03, -0.17), 0.008, orange, verts=4))
        pt.append(cube(f"Pied_{sx}", (sx * 0.025, 0.0, -0.172), (0.035, 0.06, 0.006), orange))
    pattes = join("Pattes", pt)
    set_origin(pattes, (0, -0.03, -0.05))

    ailes = []
    for sx, nom in ((-1, "Aile_G"), (1, "Aile_D")):
        a = []
        # Aile en deux parties : intérieure grise, extrémité noire. Épaule en (sx*0.05, 0.03, 0.02)
        a.append(mesh_from("Interieure", [(sx * 0.05, 0.08, 0.02), (sx * 0.05, -0.04, 0.02),
                                          (sx * 0.34, -0.05, 0.05), (sx * 0.34, 0.06, 0.05)],
                           [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], gris))
        a.append(mesh_from("Pointe", [(sx * 0.34, 0.06, 0.05), (sx * 0.34, -0.05, 0.05),
                                      (sx * 0.52, -0.06, 0.03), (sx * 0.5, 0.02, 0.03)],
                           [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], noir))
        aile = join(nom, a)
        # Donner de l'épaisseur pour qu'elle se voie des deux côtés
        bpy.ops.object.select_all(action="DESELECT")
        aile.select_set(True)
        bpy.context.view_layer.objects.active = aile
        mod = aile.modifiers.new("Ep", "SOLIDIFY"); mod.thickness = 0.012
        bpy.ops.object.modifier_apply(modifier=mod.name)
        set_origin(aile, (sx * 0.05, 0.02, 0.02))
        ailes.append(aile)
    set_origin(corps, (0, 0, 0))
    export("Mouette", [corps, pattes] + ailes)
    return [corps, pattes] + ailes

if __name__ == "__main__" or True:
    build_mouette()
    build_reserve()
    build_ecureuil()
