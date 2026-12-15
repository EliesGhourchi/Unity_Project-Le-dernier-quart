"""Atlas de feuillage peint (RGBA 1024 x 512) :
   [0..512]   x [0..256] : palme de cocotier (folioles de part et d'autre de la nervure)
   [512..768] x [0..256] : grande feuille tropicale (type bananier / monstera)
   [768..1024]x [0..256] : fronde de fougère
Usage : python3 feuillage_texture.py <fichier.png>"""
import sys, math
import numpy as np, cv2

W, H = 1024, 512
img = np.zeros((H, W, 4), np.uint8)
rng = np.random.default_rng(5)

def col(t, c1, c2):
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)) + (255,)
def bgr(h): h = h.lstrip("#"); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def feuille(p0, p1, w, c, img=img):
    """Foliole pointue de p0 (base) à p1 (pointe), largeur max w."""
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d)
    if L < 1: return
    u = d / L; n = np.array([-u[1], u[0]])
    pts = []
    for k in range(9):
        t = k / 8; ww = w * math.sin(math.pi * min(1, t * 1.15)) ** 0.8
        pts.append(p0 + d * t + n * ww / 2)
    for k in range(8, -1, -1):
        t = k / 8; ww = w * math.sin(math.pi * min(1, t * 1.15)) ** 0.8
        pts.append(p0 + d * t - n * ww / 2)
    cv2.fillPoly(img, [np.round(np.array(pts) * 4).astype(np.int32)], c, cv2.LINE_AA, shift=2)

# --- palme de cocotier
VERT_FONCE, VERT_CLAIR, JAUNE = bgr("#2F8A3A"), bgr("#7CCB4E"), bgr("#B9D65A")
cy = 128
for i, x in enumerate(np.arange(14, 500, 10.5)):
    t = x / 500
    for side in (-1, 1):
        L = 112 * (1 - (t - 0.35) ** 2 * 1.4) * rng.uniform(0.85, 1.05)
        ang = math.radians(55 - 25 * t + rng.uniform(-6, 6))
        tip = (x + L * math.cos(ang), cy + side * L * math.sin(ang))
        c = col(min(1, t * 0.8 + rng.uniform(0, 0.25)), VERT_FONCE, VERT_CLAIR)
        if rng.random() < 0.08: c = col(0.6, VERT_CLAIR, JAUNE)
        feuille((x, cy + side * 2), tip, rng.uniform(7, 9), c)
cv2.line(img, (2, cy), (505, cy), bgr("#C9D67A") + (255,), 5, cv2.LINE_AA)

# --- grande feuille tropicale (nervure centrale + nervures + quelques fentes)
ox = 512; cx_, cyy = ox + 128, 128
pts = []
for k in range(41):
    t = k / 40; x = ox + 8 + t * 240; ww = 112 * math.sin(math.pi * t) ** 0.7
    pts.append((x, cyy - ww))
for k in range(40, -1, -1):
    t = k / 40; x = ox + 8 + t * 240; ww = 112 * math.sin(math.pi * t) ** 0.7
    pts.append((x, cyy + ww))
cv2.fillPoly(img, [np.round(np.array(pts) * 4).astype(np.int32)], bgr("#3FA34A") + (255,), cv2.LINE_AA, shift=2)
nerv = np.zeros_like(img)
for k in range(1, 12):                                     # nervures plus claires (seulement à l'intérieur de la feuille)
    x0 = ox + 8 + k * 20
    for side in (-1, 1):
        cv2.line(nerv, (x0, cyy), (x0 + 34, cyy + side * 112), bgr("#62C25C") + (255,), 3, cv2.LINE_AA)
a_n = (nerv[..., 3:4].astype(np.float32) / 255) * (img[..., 3:4] > 200)
img[..., :3] = (img[..., :3] * (1 - a_n) + np.array(bgr("#6CCB63"), np.float32) * a_n).astype(np.uint8)
for k in (3, 6, 9):                                        # fentes
    x0 = ox + 8 + k * 20 + 10
    for side in (-1, 1):
        cv2.line(img, (x0 + 18, cyy + side * 45), (x0 + 40, cyy + side * 112), (0, 0, 0, 0), 5, cv2.LINE_AA)
cv2.line(img, (ox + 6, cyy), (ox + 250, cyy), bgr("#A8DB72") + (255,), 4, cv2.LINE_AA)

# --- fronde de fougère
ox = 768; cyy = 128
for x in np.arange(ox + 8, ox + 250, 8.0):
    t = (x - ox) / 250
    for side in (-1, 1):
        L = 70 * math.sin(math.pi * min(1, t * 1.1)) ** 0.8 + 6
        feuille((x, cyy), (x + L * 0.5, cyy + side * L), 7, col(t, bgr("#4FAA45"), bgr("#9BDB63")))
cv2.line(img, (ox + 6, cyy), (ox + 252, cyy), bgr("#8CC458") + (255,), 3, cv2.LINE_AA)

# léger dégradé d'ombre vers la base de chaque élément
for (x0, x1) in ((0, 512), (512, 768), (768, 1024)):
    ramp = np.clip(np.linspace(0.75, 1.05, x1 - x0), 0, 1.05)[None, :, None]
    img[:256, x0:x1, :3] = np.clip(img[:256, x0:x1, :3] * ramp, 0, 255).astype(np.uint8)
# garde-fou pour l'alpha clipping : pas de franges sombres
a = img[..., 3]
img[..., :3] = np.where(a[..., None] > 0, img[..., :3], np.array(bgr("#4FAA45"), np.uint8))
cv2.imwrite(sys.argv[1], img)
print("ok", img.shape)
