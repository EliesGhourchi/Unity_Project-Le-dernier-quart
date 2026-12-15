"""Île low poly v2 + fonds marins (Le Dernier Quart). Remplace le cylindre 'Ile' (60 x 40 m, sol à y = 1,5).
Tout est écrit en coordonnées UNITY (x, y, z) puis converti pour Blender : B = (-x, -z, y).
Les zones de jeu (réserve, phare, chemin, quai) restent plates à 1,5 m.
Usage : python3 build_ile_terrain.py <dossier_sortie>"""
import math, random

src = open(__file__.replace("build_ile_terrain.py", "build_barque_assets.py")).read()
exec(src[:src.index("# ---------------------------------------------------------------- BARQUE")])
import mathutils
M3 = mathutils.Matrix; Vec = mathutils.Vector
random.seed(11)
def B(x, y, z): return (-x, -z, y)          # Unity -> Blender

# ============================================================ repères de la scène (Unity, plan XZ)
RESERVE = (-16.3, 1.4); PHARE = (-17.7, 5.0); EPAVE = (22.0, -16.4); CRIQUE = (18.5, -12.0)
Q0, Q1 = (-22.6, 13.8), (-13.8, 18.6)
CHEMINS = [
    [(-17.5, 14.3), (-19.8, 9.0), (-20.6, 4.0), (-20.4, 0.8), (-18.6, 0.2)],
    [(-20.6, 4.0), (-19.6, 5.0)],
    [(-20.4, 0.8), (-14.0, -4.5), (-4.0, -8.0), (6.0, -9.5), (14.0, -11.5), (18.0, -12.5)],
]
def seg_dist(p, a, b):
    (ax, az), (bx, bz), (px, pz) = a, b, p
    dx, dz = bx - ax, bz - az
    t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))
def dist_chemin(p): return min(seg_dist(p, a, b) for c in CHEMINS for a, b in zip(c, c[1:]))
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def sstep(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def rnorm(x, z): return math.hypot(x / 30.0, z / 20.0)
def angdiff(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi

HILLS = [(4, 9, 2.4, 7), (11, -2, 1.4, 6), (-4, -12, 1.1, 5), (20, 5, 2.0, 6), (-6, 4, 0.8, 5), (14, 12, 1.4, 5)]
RECIF_R = 1.62                                  # rayon (normalisé) de la barrière de corail
CHENAL = (-30.0, 30.0)                          # direction du passage pour la barque (vers le quai)

def masque_plat(p):
    m = sstep((dist(p, RESERVE) - 4.5) / 3) * sstep((dist(p, PHARE) - 4.0) / 3)
    m *= sstep((dist_chemin(p) - 1.5) / 3) * sstep((seg_dist(p, Q0, Q1) - 5) / 4)
    return m

def chenal(x, z):
    """1 dans le passage qui traverse la barrière vers le quai, 0 ailleurs."""
    return sstep(1 - seg_dist((x, z), (-18.0, 17.5), (-60.0, 52.0)) / 9.0)

def fond(x, z, r):
    """Lagon peu profond (sable blanc), barrière de corail, puis le large."""
    h = -0.6 - 1.2 * sstep((r - 1.02) / 0.35)                      # lagon : -0,6 -> -1,8
    h += 0.9 * math.exp(-((r - RECIF_R) / 0.07) ** 2) * (1 - chenal(x, z))   # barrière (reste sous -0,9)
    h -= 9.0 * sstep((r - RECIF_R - 0.08) / 0.35)                  # tombant vers le large
    h += 0.25 * math.sin(0.27 * x + 0.8 * math.sin(0.11 * z)) * sstep((r - 1.1) / 0.1)   # rides de sable
    h -= 1.6 * chenal(x, z) * sstep((r - 1.08) / 0.1)              # chenal plus profond
    return min(h, -0.6)

def hauteur(x, z):
    p = (x, z); r = rnorm(x, z)
    if r <= 1.02:
        h = 1.5 - 1.3 * sstep((r - 0.76) / 0.2) - 0.8 * sstep((r - 0.94) / 0.1)   # plage large en pente douce
    else:
        h = fond(x, z, r)
    m = masque_plat(p)
    for hx, hz, a, s_ in HILLS:
        h += m * a * math.exp(-((x - hx) ** 2 + (z - hz) ** 2) / (2 * s_ * s_)) * sstep((0.8 - r) / 0.12)
    h += m * 0.08 * math.sin(x * 0.7 + z * 0.4) * math.cos(z * 0.6 - x * 0.3) * (1 if r < 0.8 else 0.2)
    dq = seg_dist(p, Q0, Q1)
    if dq < 7 and r < 1.0: h = max(h, 0.6 + 0.9 * sstep((dq - 1.0) / 6))
    if dq < 1.1: h = min(h, 0.2)
    if r >= 0.97 and dq < 7: h = min(h, -0.6 - 2.0 * sstep((r - 0.97) / 0.1))    # fond pour accoster
    dc = dist(p, CRIQUE)
    if dc < 11: h = min(h, -0.6 + 2.1 * sstep((dc - 2.5) / 8.5))
    return h

# ============================================================ outil : géométrie accumulée (rapide)
class Geo:
    def __init__(s): s.v, s.f, s.m = [], [], []
    def add(s, verts, faces, mi):
        o = len(s.v); s.v += [B(*p) for p in verts]
        s.f += [tuple(o + i for i in f) for f in faces]; s.m += [mi] * len(faces)
    def build(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        for mt in mats: me.materials.append(mt)
        for poly, mi in zip(me.polygons, s.m): poly.material_index = mi
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
        return o

def tr(pts, c, R=None):
    R = R or M3.Identity(3)
    return [tuple(Vec(c) + R @ Vec(p)) for p in pts]
def rot(yaw=0, pitch=0, roll=0):  # yaw autour de Y, pitch autour de X, roll autour de Z (Unity)
    return M3.Rotation(yaw, 3, "Y") @ M3.Rotation(pitch, 3, "X") @ M3.Rotation(roll, 3, "Z")
def box(g, c, size, mi, R=None):
    sx, sy, sz = (a / 2 for a in size)
    pts = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    g.add(tr(pts, c, R), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mi)
def tube(g, p1, p2, r1, r2, mi, n=6, cap=True):
    a, b = Vec(p1), Vec(p2); d = b - a
    q = d.to_track_quat("Y", "Z"); R = q.to_matrix()
    pts = []
    for (rr, base) in ((r1, a), (r2, b)):
        for i in range(n):
            t = 2 * math.pi * i / n
            pts.append(tuple(base + R @ Vec((rr * math.cos(t), 0, rr * math.sin(t)))))
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if cap: faces += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    g.add(pts, faces, mi)
_ico = None
def ico(g, c, scale, mi, R=None, jit=0.0):
    global _ico
    if _ico is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.active_object
        _ico = ([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
        bpy.data.objects.remove(o)
    vs = [(x * scale[0] * (1 + random.uniform(-jit, jit)), z * scale[2] * (1 + random.uniform(-jit, jit)),
           y * scale[1] * (1 + random.uniform(-jit, jit))) for x, y, z in _ico[0]]
    g.add(tr(vs, c, R), _ico[1], mi)

def octa(g, c, scale, mi, R=None):
    sx, sz, sy = scale
    pts = [(sx, 0, 0), (-sx, 0, 0), (0, sy, 0), (0, -sy, 0), (0, 0, sz), (0, 0, -sz)]
    g.add(tr(pts, c, R), [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)], mi)
def lame(g, base, tip, w, mi):
    """Brin pointu (tétraèdre très fin) : 4 triangles, visible des deux côtés."""
    b, t = Vec(base), Vec(tip); d = (t - b).normalized()
    u = d.cross(Vec((0, 1, 0)) if abs(d.y) < 0.9 else Vec((1, 0, 0))).normalized()
    v = d.cross(u).normalized()
    pts = [tuple(b + u * w), tuple(b - u * w), tuple(b + v * w * 0.25), tuple(t)]
    g.add(pts, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], mi)

_ico2 = None
def ico2(g, c, scale, mi, R=None, jit=0.0):
    """Sphère géodésique plus fine (320 triangles), pour des formes rondes et lisses."""
    global _ico2
    if _ico2 is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.active_object
        _ico2 = ([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
        bpy.data.objects.remove(o)
    ph = [random.uniform(0, 6.3) for _ in range(3)]
    vs = []
    for x, y, z in _ico2[0]:
        k = 1 + jit * (math.sin(3 * x + ph[0]) + math.sin(3 * y + ph[1]) + math.sin(3 * z + ph[2])) / 3
        vs.append((x * scale[0] * k, z * scale[2] * k, y * scale[1] * k))
    g.add(tr(vs, c, R), _ico2[1], mi)

reset()
def M(n, h, r=0.85): return mat(n, h, r)

import subprocess, sys as _sys
subprocess.run([_sys.executable, __file__.replace('build_ile_terrain.py', 'feuillage_texture.py'), f'{OUT}/Ile_Feuillage.png'], check=True)
# ============================================================ 1. TERRAIN (maillage fin + lisse, texture peinte)
import numpy as np, cv2
FX, FZ, FS = 55.0, 39.0, 0.9               # zone fine (île + lagon + barrière) : pas de 0,9 m
CS = FS * 3                                # zone lointaine : pas de 2,7 m (aligné sur la zone fine)
X0, X1, Z0, Z1 = -FX - CS * 9, FX + CS * 9, -FZ - CS * 7, FZ + CS * 7
vid, verts, faces = {}, [], []
def V(x, z):
    k = (round(x, 3), round(z, 3))
    if k not in vid: vid[k] = len(verts); verts.append((x, hauteur(x, z), z))
    return vid[k]
nfx, nfz = int(round(2 * FX / FS)), int(round(2 * FZ / FS))
for i in range(nfx):
    for j in range(nfz):
        x, z = -FX + i * FS, -FZ + j * FS
        a_, b_, c_, d_ = V(x, z), V(x + FS, z), V(x + FS, z + FS), V(x, z + FS)
        faces += [(a_, b_, c_), (a_, c_, d_)] if (i + j) % 2 else [(a_, b_, d_), (b_, c_, d_)]
ncx, ncz = int(round((X1 - X0) / CS)), int(round((Z1 - Z0) / CS))
def dedans(x, z): return -FX - 1e-6 <= x <= FX + 1e-6 and -FZ - 1e-6 <= z <= FZ + 1e-6
for i in range(ncx):
    for j in range(ncz):
        x, z = X0 + i * CS, Z0 + j * CS
        if dedans(x, z) and dedans(x + CS, z + CS): continue
        ring = []                                       # contour de la case, avec les points de la zone fine sur les bords communs
        for (xa, za, xb, zb) in [(x, z, x + CS, z), (x + CS, z, x + CS, z + CS), (x + CS, z + CS, x, z + CS), (x, z + CS, x, z)]:
            ring.append(V(xa, za))
            if dedans(xa, za) and dedans(xb, zb):
                for t in (1 / 3, 2 / 3): ring.append(V(xa + (xb - xa) * t, za + (zb - za) * t))
        faces.append(tuple(ring))
me = bpy.data.meshes.new("Ile_Terrain"); me.from_pydata([B(*v) for v in verts], [], faces); me.update()
uvl = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    poly.use_smooth = True
    for li in poly.loop_indices:
        x, y, z = verts[me.loops[li].vertex_index]
        uvl.data[li].uv = ((x - X0) / (X1 - X0), (z - Z0) / (Z1 - Z0))
terrain = bpy.data.objects.new("Ile_Terrain", me); bpy.context.collection.objects.link(terrain)
bpy.ops.object.select_all(action="DESELECT"); terrain.select_set(True); bpy.context.view_layer.objects.active = terrain
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
if sum(p.normal.z for p in me.polygons) < 0:
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")

# --- texture peinte (calculée en basse résolution puis agrandie, avec du bruit fin)
TW = 2048; TH = int(TW * (Z1 - Z0) / (X1 - X0))
LW, LH = 560, int(560 * (Z1 - Z0) / (X1 - X0))
def grille(w, h):
    us = (np.arange(w) + 0.5) / w; vs = 1 - (np.arange(h) + 0.5) / h
    return X0 + us[None, :] * (X1 - X0) + 0 * vs[:, None], Z0 + vs[:, None] * (Z1 - Z0) + 0 * us[None, :]
gx, gz = grille(LW, LH)
Hm = np.zeros((LH, LW), np.float32); Pm = np.zeros_like(Hm); Rm = np.zeros_like(Hm); Cm = np.zeros_like(Hm)
for r_ in range(LH):
    for c_ in range(LW):
        x, z = float(gx[r_, c_]), float(gz[r_, c_])
        Hm[r_, c_] = hauteur(x, z); Rm[r_, c_] = rnorm(x, z)
        Pm[r_, c_] = dist_chemin((x, z)) if Rm[r_, c_] < 1.0 else 99
        Cm[r_, c_] = chenal(x, z)
px = (X1 - X0) / LW
gy, gxx = np.gradient(Hm, px)
pente = np.sqrt(gx_ := gxx ** 2 + gy ** 2)
courbure = cv2.Laplacian(cv2.GaussianBlur(Hm, (0, 0), 2), cv2.CV_32F)
up = lambda a_: cv2.resize(a_.astype(np.float32), (TW, TH), interpolation=cv2.INTER_CUBIC)
H, P, Rr, Cc, S, K = up(Hm), up(Pm), up(Rm), up(Cm), up(pente), up(courbure)
rng = np.random.default_rng(3)
def bruit(echelle_px, oct_=3):
    out = np.zeros((TH, TW), np.float32); amp = 1.0; tot = 0
    for o in range(oct_):
        e = max(2, int(echelle_px / 2 ** o))
        n = rng.random((TH // e + 2, TW // e + 2)).astype(np.float32)
        out += amp * cv2.resize(n, (TW, TH), interpolation=cv2.INTER_CUBIC)[:TH, :TW]; tot += amp; amp *= 0.5
    return out / tot
N1, N2, N3 = bruit(60), bruit(18), bruit(4, 2)
def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32)  # BGR
def ss(a_, b_, x_): t = np.clip((x_ - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
def mix(c1, c2, t): return c1 * (1 - t[..., None]) + c2 * t[..., None]
img = np.zeros((TH, TW, 3), np.float32)
# fond marin
prof = np.clip(-H, 0, 20)
sable_fond = mix(np.broadcast_to(hexc("#F7EED4"), img.shape), np.broadcast_to(hexc("#E6D6AC"), img.shape), ss(0.5, 2.0, prof))
sable_fond = mix(sable_fond, np.broadcast_to(hexc("#BFB08A"), img.shape), ss(2.5, 9, prof))
sable_fond *= (0.93 + 0.12 * N1[..., None]) * (0.97 + 0.06 * N3[..., None])
recif = ss(0.09, 0.03, np.abs(Rr - RECIF_R)) * (1 - ss(0.3, 0.6, Cc))
recif_col = mix(np.broadcast_to(hexc("#D9A394"), img.shape), np.broadcast_to(hexc("#B8889E"), img.shape), N2)
img = mix(sable_fond, recif_col, recif * ss(0.35, 0.6, N2 * 0.5 + N1 * 0.5 + 0.1))
# plage : sable mouillé -> sable sec
sable = mix(np.broadcast_to(hexc("#E3CFA0"), img.shape), np.broadcast_to(hexc("#F8EDCF"), img.shape), ss(0.0, 0.5, H))
sable *= (0.95 + 0.08 * N2[..., None]) * (0.97 + 0.05 * N3[..., None])
img = mix(img, sable, ss(-0.45, -0.1, H))
# herbe : plus claire sur les bosses, plus sombre dans les creux, taches jaunies
herbe = mix(np.broadcast_to(hexc("#5DB043"), img.shape), np.broadcast_to(hexc("#8FD65C"), img.shape), ss(-0.02, 0.03, -K) * 0.6 + N1 * 0.4)
herbe = mix(herbe, np.broadcast_to(hexc("#B3CF5E"), img.shape), ss(0.62, 0.8, N1) * 0.6)
herbe *= (0.92 + 0.12 * N3[..., None])
lim = Rr + (N2 - 0.5) * 0.05                                                   # bord herbe/sable un peu irrégulier
w_herbe = ss(0.83, 0.77, lim) * ss(1.0, 1.25, H)
img = mix(img, herbe, w_herbe)
# pentes raides : grès
img = mix(img, np.broadcast_to(hexc("#A9A59E"), img.shape) * (0.9 + 0.15 * N2[..., None]), ss(1.0, 1.6, S) * ss(0.2, 0.6, H) * 0.8)
# chemin de terre aux bords doux
chem = np.broadcast_to(hexc("#E2C48F"), img.shape) * (0.92 + 0.1 * N3[..., None])
img = mix(img, chem, ss(1.05, 0.55, P + (N2 - 0.5) * 0.4))
img = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/Ile_Sol.png", img)
sol = bpy.data.materials.new("Ile_Sol"); sol.use_nodes = True
bsdf = sol.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
tex = sol.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(f"{OUT}/Ile_Sol.png")
sol.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
me.materials.append(sol)

def libre(p, marge):
    return (dist_chemin(p) > marge and dist(p, RESERVE) > 4 + marge and dist(p, PHARE) > 3 + marge
            and seg_dist(p, Q0, Q1) > 3 + marge and dist(p, EPAVE) > 4)
def tirage(cond, n, essais=20000, zone=(-75, 75, -54, 54)):
    out = []; k = 0
    while len(out) < n and k < essais:
        k += 1
        x, z = random.uniform(zone[0], zone[1]), random.uniform(zone[2], zone[3])
        if cond(x, z, out): out.append((x, z))
    return out

# ============================================================ 2. ROCHERS (grès chaud, arrondis)
g = Geo()
rk = [M("Roche_Gris", "#A9A59E"), M("Roche_Gris2", "#959189"), M("Roche_Claire", "#BDB9B1")]
def rocher(x, z, s, mi=0, enfonce=0.35, haut=0.65):
    y = hauteur(x, z)
    ico2(g, (x, y + s * haut * (0.5 - enfonce), z), (s * random.uniform(0.9, 1.3), s * random.uniform(0.9, 1.3), s * haut),
         mi, rot(random.uniform(0, 6.3)), jit=0.06)
for x, z in tirage(lambda x, z, o: 0.86 < rnorm(x, z) < 1.04 and libre((x, z), 1.5) and all(dist((x, z), q) > 2.5 for q in o), 18):
    for k in range(random.randint(1, 3)):
        rocher(x + random.uniform(-0.8, 0.8), z + random.uniform(-0.8, 0.8), random.uniform(0.35, 1.1), random.randint(0, 2))
for x, z, s_ in [(-25.5, 3, 1.6), (-24.5, 7.5, 1.2), (-26, -2, 1.3), (14.5, -15.5, 1.6), (24, -9.5, 1.4), (26, -13, 1.1)]:
    rocher(x, z, s_, random.randint(0, 2))                                  # pointe rocheuse au pied du phare + crique
for x, z in tirage(lambda x, z, o: rnorm(x, z) < 0.92 and libre((x, z), 3.5) and all(dist((x, z), q) > 9 for q in o), 6):
    for k in range(random.randint(3, 5)):                                   # grands amas de blocs arrondis (façon Sea of Thieves)
        rocher(x + random.uniform(-2, 2), z + random.uniform(-2, 2), random.uniform(1.4, 3.2), random.randint(0, 2), 0.3, random.uniform(0.7, 1.1))
rochers = g.build("Ile_Rochers", rk)

# ============================================================ 3. VÉGÉTATION TROPICALE
# Deux objets : Ile_Vegetation (troncs, cocos, fleurs, herbe : géométrie pleine, lissée)
#               Ile_Feuillage  (palmes et feuilles en cartes texturées, double face, couleur de sommet R = force du vent)
class GeoUV:
    def __init__(s): s.v, s.f, s.uv, s.w = [], [], [], []
    def quad_strip(s, rows, uvs, ws):
        """rows : liste de sections (chaque section = liste de points Unity), uvs pareil, ws = poids du vent par section."""
        for back in (False, True):
            base = len(s.v)
            for row, wv in zip(rows, ws):
                for p_ in row: s.v.append(B(*p_)); s.w.append(wv)
            n = len(rows[0])
            for k in range(len(rows) - 1):
                for j in range(n - 1):
                    a_, b_, c_, d_ = base + k * n + j, base + k * n + j + 1, base + (k + 1) * n + j + 1, base + (k + 1) * n + j
                    face = (a_, b_, c_, d_) if not back else (d_, c_, b_, a_)
                    uvf = [uvs[k][j], uvs[k][j + 1], uvs[k + 1][j + 1], uvs[k + 1][j]]
                    s.f.append(face); s.uv.append(uvf if not back else uvf[::-1])
    def build(s, name, material):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        me.materials.append(material)
        uvl = me.uv_layers.new(name="UVMap")
        for poly, uvf in zip(me.polygons, s.uv):
            poly.use_smooth = True
            for li, uv in zip(poly.loop_indices, uvf): uvl.data[li].uv = uv
        ca = me.color_attributes.new("Vent", "BYTE_COLOR", "POINT")
        for i, wv in enumerate(s.w): ca.data[i].color = (wv, 0, 0, 1)
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        return o

def carte(gu, P0, yaw, L, W, pitch0, droop, u0, u1, segs=7, w0=0.0, pli=0.18, torsion=0.0):
    """Feuille courbée : part de P0, monte avec l'angle pitch0 puis retombe (droop). Section en V (pliée)."""
    rows, uvs, ws = [], [], []
    pos = Vec(P0); up = Vec((0, 1, 0))
    for k in range(segs + 1):
        t = k / segs; pitch = pitch0 - droop * t ** 1.3
        d = Vec((math.cos(pitch) * math.cos(yaw), math.sin(pitch), math.cos(pitch) * math.sin(yaw)))
        right = d.cross(up).normalized(); nrm = right.cross(d).normalized()
        right = (right * math.cos(torsion * t) + nrm * math.sin(torsion * t))
        if k > 0: pos = pos + d * (L / segs)
        hw = W / 2 * (0.35 + 0.65 * math.sin(math.pi * min(1, 0.15 + t)) ** 0.5)
        rows.append([tuple(pos + right * hw - nrm * hw * pli), tuple(pos + nrm * 0.0), tuple(pos - right * hw - nrm * hw * pli)])
        u = u0 + (u1 - u0) * t
        uvs.append([(u, 1.0), (u, 0.75), (u, 0.5)]); ws.append(w0 + (1 - w0) * t)
    gu.quad_strip(rows, uvs, ws)

g = Geo(); gu = GeoUV()
vm = [M("Palmier_Tronc", "#B08A5C"), M("Palmier_Bague", "#957149"), M("Coco", "#6B4A2B"), M("Tige", "#5FA84A"),
      M("Hibiscus_Rouge", "#E8483F"), M("Hibiscus_Rose", "#F27BA8"), M("Fleur_Jaune", "#F5C93B"), M("Ile_HerbeHaute", "#93D35E")]
def palmier(x, z, s=1.0):
    y = hauteur(x, z); a = random.uniform(0, 6.3); courbe = random.uniform(0.6, 1.4)
    px, py, pz = x, y - 0.2, z; n = 9; H = 5.2 * s
    for k in range(n):
        t = (k + 1) / n
        nx = x + math.cos(a) * courbe * t * t * s * 1.7; nz = z + math.sin(a) * courbe * t * t * s * 1.7; ny = y + H * t
        r1 = 0.21 * s * (1 - 0.35 * (k / n)); r2 = 0.21 * s * (1 - 0.35 * t)
        tube(g, (px, py, pz), (nx, ny, nz), r1 * 1.08, r2 * 0.92, 0 if k % 2 else 1, 8)       # bagues du tronc
        px, py, pz = nx, ny, nz
    nf = random.randint(9, 11)
    for k in range(nf):
        yaw = 2 * math.pi * k / nf + random.uniform(-0.25, 0.25)
        carte(gu, (px, py, pz), yaw, random.uniform(2.3, 2.9) * s, 1.15 * s, math.radians(random.uniform(15, 45)),
              math.radians(random.uniform(70, 110)), 0.0, 0.5, segs=6, w0=0.15, torsion=random.uniform(-0.4, 0.4))
    for k in range(2):                                                    # jeunes palmes dressées
        carte(gu, (px, py, pz), random.uniform(0, 6.3), 1.6 * s, 0.8 * s, math.radians(70), math.radians(35), 0.0, 0.5, segs=6, w0=0.1)
    for k in range(random.randint(3, 5)):
        b_ = random.uniform(0, 6.3); ico(g, (px + math.cos(b_) * 0.24 * s, py - 0.22 * s, pz + math.sin(b_) * 0.24 * s), (0.16 * s,) * 3, 2)
spots = tirage(lambda x, z, o: 0.62 < rnorm(x, z) < 0.93 and libre((x, z), 2.0) and all(dist((x, z), q) > 3.5 for q in o), 18)
spots += tirage(lambda x, z, o: rnorm(x, z) < 0.62 and libre((x, z), 3.0) and all(dist((x, z), q) > 4.5 for q in o), 6)
for x, z in spots: palmier(x, z, random.uniform(0.85, 1.2))
def plante(x, z, s=1.0):                                                  # grandes feuilles sur tiges
    y = hauteur(x, z)
    for k in range(random.randint(5, 7)):
        yaw = random.uniform(0, 6.3); hh = random.uniform(0.3, 0.6) * s; dx, dz = math.cos(yaw) * 0.15 * s, math.sin(yaw) * 0.15 * s
        tube(g, (x, y - 0.05, z), (x + dx, y + hh, z + dz), 0.025 * s, 0.018 * s, 3, 5)
        carte(gu, (x + dx, y + hh, z + dz), yaw, random.uniform(0.8, 1.1) * s, 0.75 * s, math.radians(random.uniform(30, 55)),
              math.radians(random.uniform(50, 80)), 0.5, 0.75, segs=4, w0=0.3, pli=0.12)
for x, z in tirage(lambda x, z, o: rnorm(x, z) < 0.85 and libre((x, z), 1.0) and hauteur(x, z) > 1.2, 26):
    plante(x, z, random.uniform(0.8, 1.3))
for x, z in tirage(lambda x, z, o: rnorm(x, z) < 0.82 and libre((x, z), 0.8) and hauteur(x, z) > 1.3, 30):   # fougères
    y = hauteur(x, z); s_ = random.uniform(0.8, 1.2); nf = random.randint(7, 9)
    for k in range(nf):
        carte(gu, (x, y - 0.03, z), 2 * math.pi * k / nf + random.uniform(-0.2, 0.2), random.uniform(0.7, 0.95) * s_, 0.42 * s_,
              math.radians(random.uniform(50, 70)), math.radians(random.uniform(80, 110)), 0.75, 1.0, segs=4, w0=0.1, pli=0.1)
for x, z in tirage(lambda x, z, o: rnorm(x, z) < 0.84 and libre((x, z), 0.8) and hauteur(x, z) > 1.3, 20):   # hibiscus
    y = hauteur(x, z); s_ = random.uniform(0.6, 0.9)
    for k in range(9):
        yaw = random.uniform(0, 6.3); hh = random.uniform(0.1, 0.5) * s_
        carte(gu, (x + math.cos(yaw) * 0.1, y + hh, z + math.sin(yaw) * 0.1), yaw, 0.5 * s_, 0.36 * s_,
              math.radians(random.uniform(20, 60)), math.radians(50), 0.5, 0.75, segs=4, w0=0.3, pli=0.1)
    for k in range(random.randint(4, 7)):
        b_ = random.uniform(0, 6.3); rr = s_ * random.uniform(0.3, 0.55)
        octa(g, (x + math.cos(b_) * rr, y + s_ * random.uniform(0.35, 0.6), z + math.sin(b_) * rr), (0.09, 0.09, 0.05),
             random.choice((4, 5, 6)), rot(random.uniform(0, 6.3)))
def touffe(x, z, n=6, hmax=0.55, mi=7):
    y = hauteur(x, z)
    for k in range(n):
        a_ = random.uniform(0, 6.3); l = random.uniform(0.3, hmax); inc = random.uniform(0.15, 0.5)
        bx_, bz_ = x + math.cos(a_) * 0.08, z + math.sin(a_) * 0.08
        lame(g, (bx_, y - 0.03, bz_), (bx_ + math.cos(a_) * l * math.sin(inc), y + l * math.cos(inc), bz_ + math.sin(a_) * l * math.sin(inc)), 0.03, mi)
for x, z in tirage(lambda x, z, o: rnorm(x, z) < 0.8 and hauteur(x, z) > 1.2 and libre((x, z), 0.6), 140):
    touffe(x, z)
vegetation = g.build("Ile_Vegetation", vm)
for poly in vegetation.data.polygons: poly.use_smooth = True
feuil_m = bpy.data.materials.new("Ile_Feuillage"); feuil_m.use_nodes = True
bs = feuil_m.node_tree.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.8
tx = feuil_m.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(f"{OUT}/Ile_Feuillage.png")
feuil_m.node_tree.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
feuil_m.node_tree.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
feuillage = gu.build("Ile_Feuillage", feuil_m)

# ============================================================ 4. PLAGE ET QUAI
g = Geo()
dm = [M("BoisFlotte", "#D9CBB1"), M("Pirogue", "#E8703A"), M("Pirogue_Bande", "#2F8FB8"), M("Casier_Bois", "#A9845A"),
      M("Corde", "#E6D3A6"), M("Bouee_Rouge", "#E84B3A"), M("Bouee_Blanche", "#FBF7EE"), M("Coquillage", "#FBE7D8"),
      M("Etoile_Plage", "#F28A3C"), M("Coco", "#6B4A2B")]
for x, z in tirage(lambda x, z, o: 0.88 < rnorm(x, z) < 1.0 and libre((x, z), 1.0), 5):          # quelques bois flottés
    y = hauteur(x, z); a = random.uniform(0, 6.3); l = random.uniform(1.0, 2.2)
    tube(g, (x - math.cos(a) * l / 2, y + 0.08, z - math.sin(a) * l / 2), (x + math.cos(a) * l / 2, y + 0.08, z + math.sin(a) * l / 2), 0.1, 0.07, 0, 6)
for x, z in tirage(lambda x, z, o: 0.84 < rnorm(x, z) < 1.0 and libre((x, z), 0.5), 50):          # coquillages / étoiles
    y = hauteur(x, z) + 0.02
    if random.random() < 0.35:
        a0 = random.uniform(0, 6.3); s_ = random.uniform(0.1, 0.16)
        for k in range(5):
            a = a0 + 2 * math.pi * k / 5
            tube(g, (x, y, z), (x + math.cos(a) * s_, y + 0.005, z + math.sin(a) * s_), 0.04, 0.01, 8, 4)
    else:
        octa(g, (x, y, z), (random.uniform(0.05, 0.08), 0.06, 0.025), 7, rot(random.uniform(0, 6.3)))
for x, z in tirage(lambda x, z, o: 0.7 < rnorm(x, z) < 0.92 and libre((x, z), 0.8), 12):          # noix de coco tombées
    ico(g, (x, hauteur(x, z) + 0.12, z), (0.16, 0.16, 0.15), 9)
# casiers, bouées, corde au quai
def casier(c, yaw, mi=3):
    R = rot(yaw)
    for sx in (-0.35, 0.35):
        for sz in (-0.25, 0.25):
            box(g, tuple(Vec(c) + R @ Vec((sx, 0.2, sz))), (0.05, 0.4, 0.05), mi, R)
    for yy in (0.02, 0.38):
        box(g, tuple(Vec(c) + R @ Vec((0, yy, 0))), (0.75, 0.04, 0.55), mi, R)
    for k in range(5):
        for zz in (0.26, -0.26):
            box(g, tuple(Vec(c) + R @ Vec((-0.3 + k * 0.15, 0.2, zz))), (0.02, 0.36, 0.02), 4, R)
bx, bz = -15.2, 13.9; by = hauteur(bx, bz)
casier((bx, by, bz), 0.4); casier((bx + 0.9, by, bz + 0.2), 0.3); casier((bx + 0.4, by + 0.42, bz + 0.1), 0.5)
for k, (x, z) in enumerate([(-13.8, 12.6), (-14.4, 12.1), (-13.4, 11.6)]):
    y = hauteur(x, z); tube(g, (x, y, z), (x, y + 0.55, z), 0.18, 0.18, 5 if k != 1 else 6, 8)
cx, cz = -16.3, 11.8; cy = hauteur(cx, cz)
for k in range(4): tube(g, (cx, cy + 0.05 + k * 0.06, cz), (cx, cy + 0.11 + k * 0.06, cz), 0.35 - k * 0.04, 0.35 - k * 0.04, 4, 10, cap=False)
details = g.build("Ile_Details", dm)

# ============================================================ 5. FONDS : coraux et herbiers
g = Geo()
fm = [M("Corail_Rose", "#F06C8F"), M("Corail_Orange", "#F58A4B"), M("Corail_Violet", "#9B6BD6"), M("Corail_Jaune", "#F4C94A"),
      M("Corail_Cerveau", "#E9A3C4"), M("Gorgone", "#C04FA8"), M("Herbier", "#6FB85A"), M("Eponge_Bleue", "#4FA3D9"),
      M("Anemone", "#F7A6B8"), M("Anemone_Pied", "#E7D9C5")]
def sur_recif(x, z): return abs(rnorm(x, z) - RECIF_R) < 0.09 and chenal(x, z) < 0.3
def branchu(x, z, s, mi):
    y = hauteur(x, z)
    def branche(p, d, L, r, n):
        q = tuple(Vec(p) + d * L); tube(g, p, q, r, r * 0.75, mi, 5)
        if n > 0:
            for k in range(2):
                nd = (d + Vec((random.uniform(-0.7, 0.7), random.uniform(0.1, 0.5), random.uniform(-0.7, 0.7)))).normalized()
                branche(q, nd, L * 0.75, r * 0.75, n - 1)
    branche((x, y - 0.05, z), Vec((0, 1, 0)), 0.35 * s, 0.07 * s, 2)
def cerveau(x, z, s): ico(g, (x, hauteur(x, z) + 0.15 * s, z), (0.55 * s, 0.55 * s, 0.38 * s), 4, rot(random.uniform(0, 6.3)), 0.12)
def gorgone(x, z, s):
    """Éventail de mer : des branches fines dans un plan vertical."""
    y = hauteur(x, z); a = random.uniform(0, 6.3); hx, hz = math.cos(a), math.sin(a)
    for k in range(9):
        t = math.radians(-65 + k * 16 + random.uniform(-5, 5)); L = random.uniform(0.6, 0.95) * s
        d = Vec((hx * math.sin(t), math.cos(t), hz * math.sin(t)))
        lame(g, (x, y - 0.03, z), tuple(Vec((x, y, z)) + d * L), 0.05 * s, 5)
def eponge(x, z, s):
    y = hauteur(x, z)
    for k in range(random.randint(2, 4)):
        ox, oz = random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2); hh = random.uniform(0.3, 0.7) * s
        tube(g, (x + ox, y - 0.05, z + oz), (x + ox, y + hh, z + oz), 0.09 * s, 0.11 * s, random.choice((7, 3)), 6, cap=False)
def anemone(x, z, s):
    y = hauteur(x, z)
    tube(g, (x, y - 0.05, z), (x, y + 0.15 * s, z), 0.1 * s, 0.12 * s, 9, 7)
    for k in range(9):
        a = 2 * math.pi * k / 9
        lame(g, (x + math.cos(a) * 0.09 * s, y + 0.15 * s, z + math.sin(a) * 0.09 * s),
             (x + math.cos(a) * 0.2 * s, y + 0.32 * s, z + math.sin(a) * 0.2 * s), 0.025 * s, 8)
for x, z in tirage(lambda x, z, o: sur_recif(x, z), 260, zone=(-75, 75, -54, 54)):        # la barrière de corail
    t = random.random(); s_ = random.uniform(0.7, 1.4)
    if t < 0.35: branchu(x, z, s_, random.choice((0, 1, 2, 3)))
    elif t < 0.6: cerveau(x, z, s_)
    elif t < 0.75: gorgone(x, z, s_)
    elif t < 0.9: eponge(x, z, s_)
    else: anemone(x, z, s_)
for x, z in tirage(lambda x, z, o: 1.08 < rnorm(x, z) < RECIF_R - 0.12 and seg_dist((x, z), Q0, Q1) > 5
                   and all(dist((x, z), q) > 6 for q in o), 22, zone=(-70, 70, -50, 50)):   # pâtés de corail dans le lagon
    for k in range(random.randint(3, 6)):
        xx, zz = x + random.uniform(-1.5, 1.5), z + random.uniform(-1.5, 1.5); t = random.random()
        if t < 0.4: branchu(xx, zz, random.uniform(0.6, 1.1), random.choice((0, 1, 2, 3)))
        elif t < 0.7: cerveau(xx, zz, random.uniform(0.6, 1.1))
        else: anemone(xx, zz, random.uniform(0.7, 1.2))
for x, z in tirage(lambda x, z, o: 1.05 < rnorm(x, z) < RECIF_R - 0.1 and seg_dist((x, z), Q0, Q1) > 4, 100, zone=(-70, 70, -50, 50)):
    y = hauteur(x, z)                                                       # herbiers du lagon
    for k in range(random.randint(5, 8)):
        a = random.uniform(0, 6.3); l = random.uniform(0.25, 0.6); inc = random.uniform(0.05, 0.35)
        bx_, bz_ = x + math.cos(a) * 0.1, z + math.sin(a) * 0.1
        lame(g, (bx_, y - 0.03, bz_), (bx_ + math.cos(a) * l * math.sin(inc), y + l * math.cos(inc), bz_ + math.sin(a) * l * math.sin(inc)), 0.03, 6)
fond_veg = g.build("Fond_Vegetation", fm)

# ============================================================ 6. FONDS : petite faune et quelques roches
g = Geo()
am = [M("Etoile_Orange", "#F28A3C"), M("Etoile_Bleue", "#3B7FD9"), M("Oursin", "#5A3E78"), M("Coquillage", "#FBE7D8"),
      M("Coquillage2", "#F2B89A"), M("Roche_Lagon", "#D8C6A6"), M("Roche_Recif", "#C9A79A")]
for x, z in tirage(lambda x, z, o: 1.04 < rnorm(x, z) < RECIF_R + 0.05, 90, zone=(-75, 75, -54, 54)):   # étoiles de mer
    y = hauteur(x, z) + 0.02; c = random.choice((0, 0, 1)); s_ = random.uniform(0.12, 0.22); a0 = random.uniform(0, 6.3)
    for k in range(5):
        a = a0 + 2 * math.pi * k / 5
        tube(g, (x, y, z), (x + math.cos(a) * s_, y + 0.01, z + math.sin(a) * s_), 0.045, 0.01, c, 4)
for x, z in tirage(lambda x, z, o: sur_recif(x, z), 25, zone=(-75, 75, -54, 54)):                  # oursins (sur le récif seulement)
    y = hauteur(x, z); s_ = random.uniform(0.06, 0.1)
    octa(g, (x, y + s_ * 0.6, z), (s_, s_, s_ * 0.8), 2, rot(random.uniform(0, 6.3)))
    for k in range(8):
        d = Vec((random.uniform(-1, 1), random.uniform(0.1, 1), random.uniform(-1, 1))).normalized()
        lame(g, (x, y + s_ * 0.6, z), tuple(Vec((x, y + s_ * 0.6, z)) + d * s_ * 2.2), 0.012, 2)
for x, z in tirage(lambda x, z, o: 1.03 < rnorm(x, z) < RECIF_R, 70, zone=(-75, 75, -54, 54)):     # coquillages
    y = hauteur(x, z) + 0.01; s_ = random.uniform(0.05, 0.09); R = rot(random.uniform(0, 6.3)); c = random.choice((3, 4))
    for k in range(4):
        b = -0.8 + k * 0.53
        box(g, tuple(Vec((x, y + 0.012, z)) + R @ Vec((math.sin(b) * s_ * 0.5, 0, math.cos(b) * s_ * 0.5))), (s_ * 0.3, 0.02, s_), c, R @ rot(b))
for x, z in tirage(lambda x, z, o: (sur_recif(x, z) or 1.1 < rnorm(x, z) < 1.4) and all(dist((x, z), q) > 5 for q in o), 20, zone=(-75, 75, -54, 54)):
    y = hauteur(x, z); s_ = random.uniform(0.6, 1.4)                         # roches claires
    ico(g, (x, y + s_ * 0.1, z), (s_ * 1.2, s_, s_ * 0.5), random.choice((5, 6)), rot(random.uniform(0, 6.3)), 0.1)
fond_faune = g.build("Fond_Faune", am)

# ============================================================ 7. FONDS : ancre du quai et restes de l'épave
g = Geo()
em = [M("Fer_Rouille", "#9A5E3A"), M("Bois_Noye", "#9C7F5C"), M("Bois_Noye2", "#B08E66"), M("Algue_Epave", "#7DBA5A")]
ax, az = -21.5, 19.5; ay = hauteur(ax, az); Ra = rot(0.7, 0, 1.25)
def P(local): return tuple(Vec((ax, ay + 0.25, az)) + Ra @ Vec(local))
tube(g, P((0, -0.9, 0)), P((0, 0.9, 0)), 0.07, 0.07, 0, 6)
tube(g, P((-0.25, 1.0, 0)), P((0.25, 1.0, 0)), 0.04, 0.04, 0, 5)
for sgn in (-1, 1):
    tube(g, P((0, -0.9, 0)), P((sgn * 0.55, -0.55, 0)), 0.06, 0.05, 0, 6)
    tube(g, P((sgn * 0.55, -0.55, 0)), P((sgn * 0.7, -0.25, 0)), 0.05, 0.02, 0, 5)
tube(g, P((0, 0.75, -0.55)), P((0, 0.75, 0.55)), 0.04, 0.04, 0, 5)
cx0, cz0 = ax + 0.4, az - 0.8
for k in range(14):
    t = k / 13; x = cx0 + (Q1[0] - 4 - cx0) * t * 0.6 + math.sin(k * 0.9) * 0.3; z = cz0 + (Q1[1] - 1 - cz0) * t * 0.6
    ico(g, (x, hauteur(x, z) + 0.05, z), (0.09, 0.05, 0.03 if k % 2 else 0.05), 0, rot(0.5 + (k % 2) * 1.57))
for (x1, z1, x2, z2, rr) in [(20.5, -19.5, 25.5, -23.0, 0.16)]:             # mât brisé près de l'épave
    tube(g, (x1, hauteur(x1, z1) + rr, z1), (x2, hauteur(x2, z2) + rr, z2), rr, rr * 0.8, 1, 7)
for k in range(4):
    x, z = 21 + random.uniform(-4, 5), -20 + random.uniform(-3, 3)
    box(g, (x, hauteur(x, z) + 0.03, z), (random.uniform(0.8, 1.6), 0.04, 0.18), random.choice((1, 2)), rot(random.uniform(0, 6.3)))
epaves = g.build("Fond_Epaves", em)

for o in (rochers,):
    for poly in o.data.polygons: poly.use_smooth = True
objs = [terrain, rochers, vegetation, feuillage, details, fond_veg, fond_faune, epaves]
bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=f"{OUT}/IleLowPoly.fbx", use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="FACE",
                         object_types={"MESH"}, path_mode="COPY", embed_textures=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/IleLowPoly.blend")
for o in objs:
    print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
print('IleLowPoly total', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs))
