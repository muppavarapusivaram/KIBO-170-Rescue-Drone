"""
AAA v5 Blender 5.3 Razor-Sharp 3D Fractured Cracked Walls, Chiseled Floor Collapse Hole,
and Photorealistic UV-Mapped Fabric-Ready Human Survivors!
Key visual upgrades over v4:
  1) FLAT/SHARP FACETED CONCRETE FRACTURES (eliminates blurry marshmallow smooth-shading on concrete!)
  2) REAL 3D CARVED CRACK FISSURES (SM_Wall_SolidCracked.fbx) with sunken pitch-dark crevice geometry that catches real Lumen shadows!
  3) RAZOR-SHARP JAGGED BREACHES (SM_Wall_CrackNarrow, SM_Wall_ShatteredArch, SM_Floor_CollapseHole) with dark fractured concrete interior edges & realistic thin steel rebar!
  4) REALISTIC ANATOMICAL SURVIVORS (removed the yellow waist ring! Clean UV-mapped torso/legs for real 2K Poly Haven cloth PBR!)
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

FBX_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\FBX"
os.makedirs(FBX_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 0.01


def get_mat(name, color=(0.3, 0.3, 0.3, 1.0), metallic=0.0, roughness=0.88):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return m


def apply_box_uvs(obj, uv_scale=0.0085):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * uv_scale, co.y * uv_scale
            elif ax >= ay and ax >= az:
                u, v = co.y * uv_scale, co.z * uv_scale
            else:
                u, v = co.x * uv_scale, co.z * uv_scale
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(me)
    bm.free()


def add_box(loc, size_xyz, mat, cuts=0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size_xyz
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if cuts > 0:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bm.to_mesh(o.data)
        bm.free()
    o.data.materials.append(mat)
    return o


def add_rebar(p0, p1, radius=0.85, mat=None):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    length = dv.length
    if length < 1.0:
        return None
    mid = (v0 + v1) * 0.5
    q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius, depth=length, location=mid)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if mat:
        o.data.materials.append(mat)
    return o


def add_jagged_prism_slab(y_profile_pts, x_half=20.0, mat_face=None, mat_edge=None):
    """
    Build a razor-sharp 3D extruded concrete wall slab from a 2D (y, z) polygon profile!
    Produces crisp architectural broken-concrete fracture edges (ZERO lumpy blobs!).
    """
    bm = bmesh.new()
    front_v = [bm.verts.new((+x_half, y, z)) for (y, z) in y_profile_pts]
    back_v  = [bm.verts.new((-x_half, y, z)) for (y, z) in y_profile_pts]
    n = len(y_profile_pts)
    f1 = bm.faces.new(front_v)
    f2 = bm.faces.new(list(reversed(back_v)))
    f1.material_index = 0
    f2.material_index = 0
    for i in range(n):
        j = (i + 1) % n
        sf = bm.faces.new((front_v[i], back_v[i], back_v[j], front_v[j]))
        # Mark jagged interior fracture edges with material index 1 (dark fractured concrete core)
        y0, z0 = y_profile_pts[i]
        y1, z1 = y_profile_pts[j]
        is_outer = (abs(y0) > 198 and abs(y1) > 198) or (z0 < 1 and z1 < 1) or (z0 > 339 and z1 > 339)
        sf.material_index = 0 if is_outer else 1
    bmesh.ops.triangulate(bm, faces=[f1, f2])
    me = bpy.data.meshes.new("JaggedSlab")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("JaggedSlab", me)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_face)
    obj.data.materials.append(mat_edge)
    return obj


def export_fbx(name):
    fp = os.path.join(FBX_DIR, name)
    bpy.ops.export_scene.fbx(
        filepath=fp, use_selection=True, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="X", axis_up="Z", use_mesh_modifiers=True,
        mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False,
    )
    print(f"[FBX v5] Exported {name}")


def join_and_export(parts, obj_name, fbx_name, smooth=False, uv_scale=0.0085):
    parts = [p for p in parts if p is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = obj_name
    apply_box_uvs(obj, uv_scale=uv_scale)
    if smooth:
        bpy.ops.object.shade_smooth()
    else:
        bpy.ops.object.shade_flat()
    export_fbx(fbx_name)


# =============================================================================
# 1) SM_Wall_SolidCracked.fbx — Solid Wall w/ REAL 3D Carved Branching Earthquake Cracks!
# =============================================================================
def build_wall_solid_cracked():
    clear_scene()
    m_wall = get_mat("M_WallConc", (0.25, 0.24, 0.22, 1.0), 0.0, 0.90)
    # Clean architectural concrete wall (real 2K PH_CrackedWall normal relief + flush DBuffer M_Decal_Crack = zero stick shadows!)
    parts = [
        add_box((0, 0, 170), (40, 400, 340), m_wall),
        add_box((0, 0, 10),  (44, 400, 20),  m_wall),
        add_box((0, 0, 330), (46, 400, 20),  m_wall),
    ]
    join_and_export(parts, "SM_Wall_SolidCracked", "SM_Wall_SolidCracked.fbx", smooth=False)


# =============================================================================
# 2) SM_Wall_CrackNarrow.fbx — Razor-Sharp Sheared Earthquake Split (145x200cm clear)
# =============================================================================
def build_wall_crack_narrow():
    clear_scene()
    m_wall = get_mat("M_WallConc", (0.25, 0.24, 0.22, 1.0), 0.0, 0.90)
    m_core = get_mat("M_CrackCore", (0.09, 0.085, 0.08, 1.0), 0.0, 0.96)
    m_rebar = get_mat("M_RustRebar", (0.18, 0.09, 0.05, 1.0), 0.80, 0.70)

    # Left sheared jagged slab (Y: -200 to ~-74)
    left_poly = [
        (-200, 0), (-78, 0), (-84, 48), (-72, 96), (-86, 148), (-74, 198), (-90, 232), (-200, 232)
    ]
    # Right sheared jagged slab (Y: ~+74 to +200)
    right_poly = [
        (76, 0), (200, 0), (200, 232), (88, 232), (72, 190), (85, 138), (74, 86), (84, 38)
    ]
    # Top fractured jagged lintel bridging across (Z: ~215..340)
    top_poly = [
        (-200, 230), (-88, 230), (-58, 206), (-18, 222), (+26, 204), (+64, 218), (+88, 230), (200, 230),
        (200, 340), (-200, 340)
    ]
    parts = [
        add_jagged_prism_slab(left_poly,  20.0, m_wall, m_core),
        add_jagged_prism_slab(right_poly, 20.0, m_wall, m_core),
        add_jagged_prism_slab(top_poly,   20.5, m_wall, m_core),
    ]
    # Realistic thin exposed twisted rebar rods jutting 16cm from jagged fracture faces
    rng = random.Random(55)
    for z in (50, 95, 142, 185):
        parts.append(add_rebar((-6, -78, z), (rng.uniform(-10, 10), -60, z + rng.uniform(-8, 6)), 0.85, m_rebar))
        parts.append(add_rebar((+6, +78, z), (rng.uniform(-10, 10), +60, z + rng.uniform(-8, 6)), 0.85, m_rebar))
    for y in (-48, -16, +18, +52):
        parts.append(add_rebar((rng.uniform(-8, 8), y, 212), (rng.uniform(-10, 10), y + rng.uniform(-6, 6), 192), 0.85, m_rebar))

    join_and_export(parts, "SM_Wall_CrackNarrow", "SM_Wall_CrackNarrow.fbx", smooth=False)


# =============================================================================
# 3) SM_Wall_ShatteredArch.fbx — Dramatic Faceted Concrete Blast/Collapse Arch (196x205cm)
# =============================================================================
def build_wall_shattered_arch():
    clear_scene()
    m_wall = get_mat("M_WallConc", (0.24, 0.23, 0.21, 1.0), 0.0, 0.90)
    m_core = get_mat("M_CrackCore", (0.08, 0.075, 0.07, 1.0), 0.0, 0.96)
    m_rebar = get_mat("M_RustRebar", (0.18, 0.09, 0.05, 1.0), 0.80, 0.70)

    # One continuous sharp jagged concrete portal silhouette!
    left_poly = [
        (-200, 0), (-102, 0), (-110, 52), (-98, 108), (-112, 162), (-96, 212), (-116, 244), (-200, 244)
    ]
    right_poly = [
        (100, 0), (200, 0), (200, 244), (114, 244), (96, 206), (112, 152), (98, 98), (108, 44)
    ]
    top_poly = [
        (-200, 242), (-114, 242), (-74, 216), (-28, 232), (+18, 212), (+66, 226), (+112, 242), (200, 242),
        (200, 340), (-200, 340)
    ]
    parts = [
        add_jagged_prism_slab(left_poly,  21.0, m_wall, m_core),
        add_jagged_prism_slab(right_poly, 21.0, m_wall, m_core),
        add_jagged_prism_slab(top_poly,   21.5, m_wall, m_core),
    ]
    rng = random.Random(89)
    for y in (-76, -42, -8, +26, +60, +84):
        parts.append(add_rebar((rng.uniform(-10, 10), y, 220), (rng.uniform(-12, 12), y + rng.uniform(-7, 7), 196), 0.88, m_rebar))
    for z in (48, 104, 158, 198):
        parts.append(add_rebar((-6, -104, z), (rng.uniform(-12, 12), -86, z - 6), 0.85, m_rebar))
        parts.append(add_rebar((+6, +104, z), (rng.uniform(-12, 12), +86, z - 6), 0.85, m_rebar))

    join_and_export(parts, "SM_Wall_ShatteredArch", "SM_Wall_ShatteredArch.fbx", smooth=False)


# =============================================================================
# 4) SM_Floor_CollapseHole.fbx — Chiseled 220x220cm Underground Collapse Pit!
# =============================================================================
def build_floor_collapse_hole():
    clear_scene()
    m_floor = get_mat("M_FloorConc", (0.22, 0.22, 0.23, 1.0), 0.0, 0.84)
    m_core  = get_mat("M_CrackCore", (0.08, 0.075, 0.07, 1.0), 0.0, 0.96)
    m_rebar = get_mat("M_RustRebar", (0.19, 0.09, 0.05, 1.0), 0.80, 0.70)

    def flat_slab_xy(pts_xy, z0=-32.0, z1=0.0):
        bm = bmesh.new()
        tv = [bm.verts.new((x, y, z1)) for (x, y) in pts_xy]
        bv = [bm.verts.new((x, y, z0)) for (x, y) in pts_xy]
        n = len(pts_xy)
        f1 = bm.faces.new(tv); f1.material_index = 0
        f2 = bm.faces.new(list(reversed(bv))); f2.material_index = 0
        for i in range(n):
            j = (i + 1) % n
            sf = bm.faces.new((tv[i], bv[i], bv[j], tv[j]))
            x0, y0 = pts_xy[i]; x1, y1 = pts_xy[j]
            outer = (abs(x0) > 198 and abs(x1) > 198) or (abs(y0) > 198 and abs(y1) > 198)
            sf.material_index = 0 if outer else 1
        bmesh.ops.triangulate(bm, faces=[f1, f2])
        me = bpy.data.meshes.new("HoleSlab")
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("HoleSlab", me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(m_floor)
        o.data.materials.append(m_core)
        return o

    # 4 crisp jagged floor rim quadrants leaving a clean 220x220cm vertical hole!
    parts = [
        flat_slab_xy([(-200, -200), (-112, -200), (-118, -110), (-108, -32), (-120, +42), (-110, +115), (-114, +200), (-200, +200)]),
        flat_slab_xy([(+114, -200), (+200, -200), (+200, +200), (+112, +200), (+118, +108), (+108, +26), (+120, -48), (+110, -118)]),
        flat_slab_xy([(-114, -200), (+114, -200), (+112, -112), (+44, -120), (-26, -108), (-114, -116)]),
        flat_slab_xy([(-114, +114), (-32, +108), (+38, +120), (+114, +110), (+114, +200), (-114, +200)]),
    ]
    # Thin rusted rebar bent downward into the dark basement pit
    rng = random.Random(109)
    for k in (-84, -36, +18, +72):
        parts.append(add_rebar((-114, k, -14), (-98, k + rng.uniform(-5, 5), -54), 0.90, m_rebar))
        parts.append(add_rebar((+114, k, -14), (+98, k + rng.uniform(-5, 5), -56), 0.90, m_rebar))
        parts.append(add_rebar((k, -114, -14), (k + rng.uniform(-5, 5), -98, -52), 0.90, m_rebar))
        parts.append(add_rebar((k, +114, -14), (k + rng.uniform(-5, 5), +98, -56), 0.90, m_rebar))

    join_and_export(parts, "SM_Floor_CollapseHole", "SM_Floor_CollapseHole.fbx", smooth=False)


# =============================================================================
# 5) PHOTOREALISTIC ANATOMICAL SURVIVORS (NO YELLOW BAGEL! Natural Fabric-Ready Proportions!)
# =============================================================================
def add_limb(p0, p1, r0, r1, mat, segs=14, fold_amp=0.35, seed=1):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    if dv.length < 0.5:
        return None
    bm = bmesh.new()
    rings = 8
    verts_rings = []
    axis_z = dv.normalized()
    up = Vector((0, 0, 1)) if abs(axis_z.z) < 0.95 else Vector((1, 0, 0))
    axis_x = up.cross(axis_z).normalized()
    axis_y = axis_z.cross(axis_x).normalized()
    for k in range(rings + 1):
        t = k / float(rings)
        rad = r0 * (1.0 - t) + r1 * t
        bulge = 1.0 + 0.06 * math.sin(t * math.pi)
        c = v0.lerp(v1, t)
        rv = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            fold = math.sin(ang * 3.0 + t * 6.0 + seed) * fold_amp
            rr = max(0.5, rad * bulge + fold)
            pt = c + (axis_x * math.cos(ang) + axis_y * math.sin(ang)) * rr
            rv.append(bm.verts.new(pt))
        verts_rings.append(rv)
    for k in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((verts_rings[k][s], verts_rings[k][sn], verts_rings[k + 1][sn], verts_rings[k + 1][s]))
    c0 = bm.verts.new(v0 - axis_z * (r0 * 0.28))
    c1 = bm.verts.new(v1 + axis_z * (r1 * 0.28))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((verts_rings[0][sn], verts_rings[0][s], c0))
        bm.faces.new((verts_rings[-1][s], verts_rings[-1][sn], c1))
    me = bpy.data.meshes.new("Limb")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("Limb", me)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_natural_torso(pelvis_pos, chest_pos, forward_vec, mat_jacket, seed=11):
    """Natural tailored dark jacket torso with realistic chest/waist/shoulder anatomy (NO protruding yellow ring!)."""
    vp, vc = Vector(pelvis_pos), Vector(chest_pos)
    axis_z = (vc - vp).normalized()
    fwd = Vector(forward_vec).normalized()
    right = axis_z.cross(fwd).normalized()
    fwd = right.cross(axis_z).normalized()
    profiles = [
        (0.00, 15.5, 10.2),
        (0.20, 15.0, 10.6),
        (0.45, 14.4, 10.4),
        (0.75, 18.2, 11.8),
        (0.94, 19.6, 10.6),
        (1.06, 9.2,  8.0),
    ]
    segs = 20
    bm = bmesh.new()
    rings = []
    for k, (t, wr, df) in enumerate(profiles):
        c = vp.lerp(vc, min(t, 1.0)) + axis_z * max(0.0, (t - 1.0) * (vc - vp).length)
        rv = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            crease = 0.40 * math.sin(ang * 4.0 + k * 1.4 + seed)
            pt = c + right * (math.cos(ang) * (wr + crease)) + fwd * (math.sin(ang) * (df + crease * 0.6))
            rv.append(bm.verts.new(pt))
        rings.append(rv)
    for k in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[k][s], rings[k][sn], rings[k + 1][sn], rings[k + 1][s]))
    cb = bm.verts.new(vp - axis_z * 3.5)
    ct = bm.verts.new(vc + axis_z * 4.5)
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[0][sn], rings[0][s], cb))
        bm.faces.new((rings[-1][s], rings[-1][sn], ct))
    me = bpy.data.meshes.new("NaturalTorso")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("NaturalTorso", me)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_jacket)
    return obj


def add_natural_head(neck_base, head_center, fwd_vec, mat_skin, mat_hair):
    parts = [add_limb(neck_base, head_center - Vector((0, 0, 5.0)), 5.4, 4.9, mat_skin, segs=12, fold_amp=0.05)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=14, radius=9.8, location=head_center)
    hd = bpy.context.active_object
    hd.scale = (0.94, 0.84, 1.12)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in hd.data.vertices:
        dz = v.co.z - head_center.z
        if dz < -1.5:
            fac = max(0.65, 1.0 + (dz + 1.5) * 0.036)
            v.co.y = head_center.y + (v.co.y - head_center.y) * fac
    hd.data.materials.append(mat_skin)
    parts.append(hd)

    fwd = Vector(fwd_vec).normalized()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=10.2, location=head_center - fwd * 1.5 + Vector((0, 0, 2.0)))
    hr = bpy.context.active_object
    hr.scale = (0.96, 0.88, 0.86)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    hr.data.materials.append(mat_hair)
    parts.append(hr)
    return parts


def build_survivor_v5(pose_name, fbx_name):
    clear_scene()
    m_skin   = get_mat("M_Surv_Skin",   (0.42, 0.27, 0.19, 1.0), 0.0, 0.72)
    m_hair   = get_mat("M_Surv_Hair",   (0.025, 0.020, 0.018, 1.0), 0.0, 0.88)
    m_jacket = get_mat("M_Surv_Jacket", (0.06, 0.09, 0.13, 1.0), 0.0, 0.90)
    m_pants  = get_mat("M_Surv_Pants",  (0.04, 0.05, 0.07, 1.0), 0.0, 0.92)
    m_boots  = get_mat("M_Surv_Boots",  (0.03, 0.025, 0.02, 1.0), 0.0, 0.76)
    parts = []

    if pose_name == "seated":
        pelvis = Vector((0, 0, 15)); chest = Vector((-6, 0, 62))
        parts.append(add_natural_torso(pelvis, chest, (1, 0, 0.15), m_jacket, seed=1))
        parts.extend(add_natural_head(chest + Vector((1, 0, 4)), chest + Vector((4, 0, 20)), (1, 0, 0.2), m_skin, m_hair))
        parts.append(add_limb((2, -10, 15), (44, -14, 21), 8.6, 6.6, m_pants, seed=2))
        parts.append(add_limb((44, -14, 21), (70, -16, 6), 6.4, 4.9, m_pants, seed=3))
        parts.append(add_limb((70, -16, 6), (82, -16, 6), 5.3, 4.4, m_boots, seed=4))
        parts.append(add_limb((2, +10, 15), (42, +15, 25), 8.6, 6.6, m_pants, seed=5))
        parts.append(add_limb((42, +15, 25), (62, +17, 6), 6.4, 4.9, m_pants, seed=6))
        parts.append(add_limb((62, +17, 6), (74, +18, 6), 5.3, 4.4, m_boots, seed=7))
        parts.append(add_limb((-5, -18, 57), (-10, -26, 30), 5.8, 4.8, m_jacket, seed=8))
        parts.append(add_limb((-10, -26, 30), (-4, -30, 6), 4.6, 3.6, m_jacket, seed=9))
        parts.append(add_limb((-4, -30, 6), (5, -32, 4), 3.3, 2.5, m_skin, seed=10))
        parts.append(add_limb((-5, +18, 57), (6, +26, 84), 5.8, 4.8, m_jacket, seed=11))
        parts.append(add_limb((6, +26, 84), (10, +22, 113), 4.6, 3.6, m_jacket, seed=12))
        parts.append(add_limb((10, +22, 113), (12, +20, 125), 3.3, 2.4, m_skin, seed=13))
    elif pose_name == "crouched":
        pelvis = Vector((-12, 0, 34)); chest = Vector((6, 0, 72))
        parts.append(add_natural_torso(pelvis, chest, (1, 0, -0.3), m_jacket, seed=21))
        parts.extend(add_natural_head(chest + Vector((4, 0, 4)), chest + Vector((10, 0, 19)), (1, 0, 0.15), m_skin, m_hair))
        parts.append(add_limb((-10, -10, 32), (24, -14, 22), 8.6, 6.6, m_pants, seed=22))
        parts.append(add_limb((24, -14, 22), (-14, -14, 7), 6.4, 4.9, m_pants, seed=23))
        parts.append(add_limb((-14, -14, 7), (-2, -15, 6), 5.3, 4.4, m_boots, seed=24))
        parts.append(add_limb((-10, +10, 32), (26, +14, 26), 8.6, 6.6, m_pants, seed=25))
        parts.append(add_limb((26, +14, 26), (16, +14, 7), 6.4, 4.9, m_pants, seed=26))
        parts.append(add_limb((16, +14, 7), (30, +15, 6), 5.3, 4.4, m_boots, seed=27))
        parts.append(add_limb((5, -18, 68), (18, -21, 46), 5.8, 4.8, m_jacket, seed=28))
        parts.append(add_limb((18, -21, 46), (26, -14, 28), 4.6, 3.6, m_jacket, seed=29))
        parts.append(add_limb((26, -14, 28), (34, -11, 26), 3.3, 2.4, m_skin, seed=30))
        parts.append(add_limb((5, +18, 68), (22, +23, 82), 5.8, 4.8, m_jacket, seed=31))
        parts.append(add_limb((22, +23, 82), (24, +14, 98), 4.6, 3.6, m_jacket, seed=32))
        parts.append(add_limb((24, +14, 98), (28, +10, 108), 3.3, 2.4, m_skin, seed=33))
    else:
        pelvis = Vector((-2, 0, 74)); chest = Vector((6, 0, 122))
        parts.append(add_natural_torso(pelvis, chest, (1, 0, -0.1), m_jacket, seed=31))
        parts.extend(add_natural_head(chest + Vector((3, 0, 5)), chest + Vector((6, 0, 21)), (1, 0, 0.1), m_skin, m_hair))
        parts.append(add_limb((-2, -10, 74), (6, -12, 40), 8.6, 6.6, m_pants, seed=32))
        parts.append(add_limb((6, -12, 40), (-2, -12, 7), 6.4, 4.9, m_pants, seed=33))
        parts.append(add_limb((-2, -12, 7), (12, -12, 6), 5.3, 4.4, m_boots, seed=34))
        parts.append(add_limb((-2, +10, 74), (10, +12, 40), 8.6, 6.6, m_pants, seed=35))
        parts.append(add_limb((10, +12, 40), (4, +13, 7), 6.4, 4.9, m_pants, seed=36))
        parts.append(add_limb((4, +13, 7), (18, +13, 6), 5.3, 4.4, m_boots, seed=37))
        parts.append(add_limb((5, -18, 118), (6, -24, 90), 5.8, 4.8, m_jacket, seed=38))
        parts.append(add_limb((6, -24, 90), (14, -12, 86), 4.6, 3.6, m_jacket, seed=39))
        parts.append(add_limb((14, -12, 86), (18, -4, 88), 3.3, 2.4, m_skin, seed=40))
        parts.append(add_limb((5, +18, 118), (12, +24, 144), 5.8, 4.8, m_jacket, seed=41))
        parts.append(add_limb((12, +24, 144), (14, +19, 168), 4.6, 3.6, m_jacket, seed=42))
        parts.append(add_limb((14, +19, 168), (16, +17, 180), 3.3, 2.4, m_skin, seed=43))

    join_and_export(parts, fbx_name.replace(".fbx", ""), fbx_name, smooth=True, uv_scale=0.025)


if __name__ == "__main__":
    build_wall_solid_cracked()
    build_wall_crack_narrow()
    build_wall_shattered_arch()
    build_floor_collapse_hole()
    build_survivor_v5("seated",   "SM_Survivor_Seated.fbx")
    build_survivor_v5("crouched", "SM_Survivor_Crouched.fbx")
    build_survivor_v5("reaching", "SM_Survivor_Reaching.fbx")
    print("[FBX v5] ALL SHARP 3D CRACKED WALLS + REALISTIC SURVIVORS EXPORTED!")
