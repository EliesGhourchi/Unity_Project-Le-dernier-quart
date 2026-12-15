"""Mouette riggée + 3 animations (Posee, Envol, Vol). Usage : python3 build_mouette_rig.py <dossier>"""
import math, sys
src = open(__file__.replace("build_mouette_rig.py", "build_barque_assets.py")).read()
exec(src[:src.index("# ---------------------------------------------------------------- BARQUE")])
from mathutils import Matrix, Euler, Quaternion, Vector

H = 0.172  # on remonte tout pour que les pieds touchent le sol (z = 0)
reset()
scn = bpy.context.scene
scn.render.fps = 30
blanc = mat("Mouette_Blanc", "#F2F2EE"); gris = mat("Mouette_Gris", "#9AA4AD")
noir = mat("Mouette_Noir", "#202226"); jaune = mat("Mouette_Bec", "#E8B83A"); orange = mat("Mouette_Pattes", "#D9822B")

def up(p): return (p[0], p[1], p[2] + H)
groupes = {}
def part(o, g):
    groupes.setdefault(g, []).append(o); return o

part(sphere("Corps", up((0, 0, 0)), (0.07, 0.17, 0.07), blanc, seg=8, rings=6), "Corps")
part(sphere("Dos", up((0, -0.01, 0.03)), (0.06, 0.13, 0.04), gris, seg=8, rings=5), "Corps")
part(mesh_from("Queue", [up(v) for v in [(-0.05, -0.15, 0.0), (0.05, -0.15, 0.0), (0.07, -0.27, -0.01), (-0.07, -0.27, -0.01)]], [(0, 1, 2, 3)], blanc), "Corps")
part(mesh_from("QueueB", [up(v) for v in [(-0.07, -0.27, -0.008), (0.07, -0.27, -0.008), (0.06, -0.3, -0.01), (-0.06, -0.3, -0.01)]], [(0, 1, 2, 3)], noir), "Corps")
part(sphere("Tete", up((0, 0.17, 0.05)), (0.048, 0.055, 0.048), blanc, seg=8, rings=6), "Tete")
part(cyl("Bec", up((0, 0.215, 0.045)), up((0, 0.285, 0.035)), 0.014, jaune, verts=5, r2=0.003), "Tete")
for sx in (-1, 1):
    part(sphere(f"Oeil{sx}", up((sx * 0.03, 0.2, 0.065)), (0.007, 0.007, 0.007), noir, seg=6, rings=3), "Tete")
    part(cyl(f"Patte{sx}", up((sx * 0.025, -0.03, -0.05)), up((sx * 0.025, -0.03, -0.17)), 0.008, orange, verts=4), "Pattes")
    part(cube(f"Pied{sx}", up((sx * 0.025, 0.0, -0.172)), (0.035, 0.06, 0.006), orange), "Pattes")
    nom = "Aile_D" if sx > 0 else "Aile_G"
    for (a, b, m) in [((0.05, 0.08, 0.02), (0.34, 0.06, 0.05), gris), ((0.34, 0.06, 0.05), (0.52, -0.06, 0.03), noir)]:
        pass
    q1 = [(sx * 0.05, 0.08, 0.02), (sx * 0.05, -0.04, 0.02), (sx * 0.34, -0.05, 0.05), (sx * 0.34, 0.06, 0.05)]
    q2 = [(sx * 0.34, 0.06, 0.05), (sx * 0.34, -0.05, 0.05), (sx * 0.52, -0.06, 0.03), (sx * 0.5, 0.02, 0.03)]
    f = [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)]
    for qi, (q, m) in enumerate(((q1, gris), (q2, noir))):
        o = mesh_from(f"{nom}_{qi}", [up(v) for v in q], f, m)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        md = o.modifiers.new("E", "SOLIDIFY"); md.thickness = 0.012; bpy.ops.object.modifier_apply(modifier=md.name)
        part(o, nom)

# Groupes de sommets puis fusion en un seul mesh
for g, objs in groupes.items():
    for o in objs:
        vg = o.vertex_groups.new(name=g)
        vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
allp = [o for l in groupes.values() for o in l]
mesh = join("Mouette", allp)

# Squelette
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.active_object; arm.name = "Squelette"; arm.data.name = "Squelette"
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
root = eb[0]; root.name = "Racine"; root.head = (0, 0, 0); root.tail = (0, 0.1, 0)
def bone(n, h, t, parent):
    b = eb.new(n); b.head = h; b.tail = t; b.parent = parent; return b
corps = bone("Corps", (0, 0, H), (0, 0.12, H), root)
bone("Tete", (0, 0.13, H + 0.04), (0, 0.24, H + 0.05), corps)
bone("Pattes", (0, -0.03, H - 0.05), (0, -0.03, H - 0.17), corps)
bone("Aile_D", (0.05, 0.02, H + 0.02), (0.5, 0.0, H + 0.03), corps)
bone("Aile_G", (-0.05, 0.02, H + 0.02), (-0.5, 0.0, H + 0.03), corps)
bpy.ops.object.mode_set(mode="OBJECT")
mesh.parent = arm
mod = mesh.modifiers.new("Armature", "ARMATURE"); mod.object = arm

pb = arm.pose.bones
for b in pb: b.rotation_mode = "QUATERNION"
rest = {b.name: arm.data.bones[b.name].matrix_local.copy() for b in pb}

def pose_world(name, rot=Euler((0, 0, 0)), loc=(0, 0, 0)):
    """Rotation (euler XYZ, en radians) autour de la tête de l'os, exprimée dans l'espace du parent au repos,
       plus une translation. Calculé via la matrice du parent posé."""
    b = pb[name]; r = rest[name]
    head = r.to_translation()
    R = rot.to_matrix().to_4x4()
    M = Matrix.Translation(head + Vector(loc)) @ R @ Matrix.Translation(-head) @ r
    if b.parent:
        pr = rest[b.parent.name]; pp = b.parent.matrix
        M = pp @ pr.inverted() @ M
    b.matrix = M
    bpy.context.view_layer.update()

def key(names, frame):
    for n in names:
        pb[n].keyframe_insert("rotation_quaternion", frame=frame)
        pb[n].keyframe_insert("location", frame=frame)

def reset_pose():
    for b in pb:
        b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    bpy.context.view_layer.update()

D = math.radians
def ailes_repliees(): 
    pose_world("Aile_D", Euler((D(-12), D(25), D(-95)), "XYZ"))
    pose_world("Aile_G", Euler((D(-12), D(-25), D(95)), "XYZ"))
def ailes(angle):  # battement : + = en haut
    pose_world("Aile_D", Euler((0, D(-angle), 0), "XYZ"))
    pose_world("Aile_G", Euler((0, D(angle), 0), "XYZ"))
def racine(rotz, x=0, y=0, z=0):
    pose_world("Racine", Euler((0, 0, D(rotz)), "XYZ"), (x, y, z))

TOUS = ["Racine", "Corps", "Tete", "Pattes", "Aile_D", "Aile_G"]
arm.animation_data_create()

# --- POSEE : 60 images en boucle, ailes repliées, tête qui regarde à gauche puis à droite
# La mouette regarde vers +X au départ (de côté par rapport à la porte).
a = bpy.data.actions.new("Posee"); a.use_fake_user = True; arm.animation_data.action = a
for f, tete, bob in [(1, 0, 0), (20, 25, 0.004), (40, -25, 0), (60, 0, 0)]:
    reset_pose(); racine(-90); pose_world("Corps", Euler((0, 0, 0)), (0, 0, bob)); ailes_repliees()
    pose_world("Tete", Euler((0, 0, D(tete))))
    key(TOUS, f)

# --- ENVOL : se tourne vers la porte (-Y Blender = +Z Unity), ouvre les ailes, décolle et s'éloigne
a = bpy.data.actions.new("Envol"); a.use_fake_user = True; arm.animation_data.action = a
traj = [  # frame, rotZ racine, x, y, z, ailes (None = repliées), pattes rentrées ?
    (1, -90, 0, 0, 0, None, False),
    (8, -150, 0, 0, 0.02, None, False),     # se tourne
    (12, -180, 0, -0.05, 0.05, 40, False),  # ouvre les ailes
    (16, -180, 0, -0.3, 0.35, -35, True),
    (20, -180, 0, -0.7, 0.8, 40, True),
    (24, -180, 0, -1.2, 1.2, -35, True),    # passe la porte (~1,4 m de haut)
    (28, -180, 0, -1.9, 1.5, 40, True),
    (32, -180, 0, -2.8, 1.8, -35, True),
    (40, -180, 0, -4.5, 2.4, 40, True),
    (48, -180, 0, -6.5, 3.0, -35, True),
    (56, -180, 0, -8.5, 3.6, 40, True),
    (64, -180, 0, -11.0, 4.3, -35, True),
    (72, -180, 0, -14.0, 5.0, 40, True),
    (90, -180, 0, -20.0, 6.5, 0, True),
]
for f, rz, x, y, z, al, rentrees in traj:
    reset_pose(); racine(rz, x, y, z)
    # inclinaison du corps vers l'avant en vol
    pose_world("Corps", Euler((D(-10 if rentrees else 0), 0, 0)))
    if al is None: ailes_repliees()
    else: ailes(al)
    pose_world("Pattes", Euler((D(80 if rentrees else 0), 0, 0)))
    key(TOUS, f)

# --- VOL : battement en boucle sur place (pour les mouettes d'ambiance)
a = bpy.data.actions.new("Vol"); a.use_fake_user = True; arm.animation_data.action = a
for f, al, bob in [(1, 40, 0), (6, -35, 0.03), (11, 40, 0)]:
    reset_pose(); racine(0, 0, 0, bob)
    pose_world("Corps", Euler((D(-10), 0, 0))); ailes(al); pose_world("Pattes", Euler((D(80), 0, 0)))
    key(TOUS, f)

# --- TOURNE : grand cercle en boucle au-dessus de l'île, part du point d'arrivée d'Envol et y revient
# Départ : (0, -20, 6.5), cap -Y. Centre du cercle à +X (à gauche de la mouette) -> virage à gauche.
a = bpy.data.actions.new("Tourne"); a.use_fake_user = True; arm.animation_data.action = a
R, CX, CY, NB = 12.0, 12.0, -20.0, 240          # rayon 12 m, 240 images (8 s à 30 i/s) ~ 9,4 m/s
prec = {}
for f in range(1, NB + 2, 4):
    t = (f - 1) / NB                              # 0 -> 1 sur un tour
    th = math.pi + 2 * math.pi * t                # angle sur le cercle : 180° -> 540°
    x, y = CX + R * math.cos(th), CY + R * math.sin(th)
    z = 6.5 + 1.5 * (1 - math.cos(2 * math.pi * t)) / 2   # monte jusqu'à 8 m puis redescend
    rz = math.degrees(th) - 360                   # cap = tangente au cercle (-180° -> +180°)
    plane = not (f <= 33 or 121 <= f <= 153)      # deux séries de battements, le reste en vol plané
    al = 5 if plane else (40 if (f // 4) % 2 == 0 else -35)
    reset_pose(); racine(rz, x, y, z)
    pose_world("Corps", Euler((D(-5), D(-20), 0)))   # penchée vers l'intérieur du virage
    ailes(al); pose_world("Pattes", Euler((D(80), 0, 0)))
    for n in TOUS:   # continuité des quaternions (pas de demi-tour parasite entre deux clés)
        q = pb[n].rotation_quaternion
        if n in prec and q.dot(prec[n]) < 0: pb[n].rotation_quaternion = -q
        prec[n] = pb[n].rotation_quaternion.copy()
    key(TOUS, f)

arm.animation_data.action = bpy.data.actions["Posee"]

OUTD = sys.argv[1]
flat_all()
bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); mesh.select_set(True)
bpy.ops.export_scene.fbx(filepath=f"{OUTD}/MouetteAnimee.fbx", use_selection=True, apply_scale_options="FBX_SCALE_ALL",
    axis_forward="-Z", axis_up="Y", bake_space_transform=False, mesh_smooth_type="FACE", object_types={"MESH", "ARMATURE"},
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
    bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUTD}/MouetteAnimee.blend")
print("tris", sum(len(p.vertices) - 2 for p in mesh.data.polygons), "OK")
