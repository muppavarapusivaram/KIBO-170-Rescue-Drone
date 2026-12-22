"""
Hollywood VFX Third-Person Chase Pass Renderer (Blender 5.3.1 Cycles OptiX, 1920x1080 RGBA Transparent):
Renders our 100% EXACT 15-part KIBO-170 CAD drone flying smoothly in third-person chase perspective
matched to the exact lighting, rain/blue-hour, floodlight, & flickering orange fire bounce of Acts 4, 5, & 6!
Also exports exact 3D->2D screen-space coordinates of both front LED emitters & halo for true volumetric searchlights!
"""
import json
import math
import os
import sys
import time
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

PARTS_DIR = r"C:\Users\Victus\Desktop\Drone\02_Simulator_and_AI_Software\blender_movie\kibo_parts"
OUT_ROOT  = r"D:\KIBO170_UE5_Simulator\commercial\vfx_3p_rgba"
QA_DIR    = r"D:\KIBO170_UE5_Simulator\commercial\qa_3p_vfx"
LED_JS    = os.path.join(OUT_ROOT, "led_tracks_3p.json")

os.makedirs(OUT_ROOT, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)

# Exact frame counts matching build_flagship_commercial_v2.py (Acts 4, 5, 6)
N_ACT4 = 156  # 6.5s breach
N_ACT5 = 156  # 6.5s flooded office
N_ACT6 = 151  # 6.3s fire bypass


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def make_mat(name, base, metallic=0.0, roughness=0.35, coat=0.0, aniso=0.0,
             emission=None, em_str=0.0, bump_scale=0.0, carbon_weave=False):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = aniso
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_str

    if carbon_weave:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = 340.0
        chk.inputs["Color1"].default_value = (base[0] * 0.65, base[1] * 0.65, base[2] * 0.65, 1.0)
        chk.inputs["Color2"].default_value = (base[0] * 1.85, base[1] * 1.85, base[2] * 1.85, 1.0)
        nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
        nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    elif bump_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.06
        bp.inputs["Distance"].default_value = 0.0004
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def configure_optix_rgba(scene, samples=14):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if [d for d in prefs.devices if d.type == dt]:
                for d in prefs.devices:
                    d.use = (d.type == dt)
                break
        except Exception:
            pass

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPTIX"
    except Exception:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.sample_clamp_direct = 10.0

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.55  # Realistic spinning prop blur!

    world = bpy.data.worlds.new("AmbientEnv")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.07, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.65

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
    scene.view_settings.exposure = -0.25


def import_exact_kibo170():
    rig = bpy.data.objects.new("KIBO170_3P_Rig", None)
    bpy.context.collection.objects.link(rig)

    # Identical luxury materials to our Zero-G studio hero so hardware matches 100.0%!
    mats = {
        "part_carbon_spine":      make_mat("Carbon3K",     (0.016, 0.018, 0.022), metallic=0.38, roughness=0.22, coat=0.65, carbon_weave=True),
        "part_pa12cf_ducts":      make_mat("PA12CF_Matte", (0.022, 0.025, 0.030), metallic=0.20, roughness=0.34, coat=0.35, bump_scale=240.0),
        "part_orange_canopy":     make_mat("AnodOrange",   (0.56, 0.115, 0.012),  metallic=0.45, roughness=0.24, coat=0.70, aniso=0.35),
        "part_alu_heatsink":      make_mat("BrushedTi",    (0.52, 0.55, 0.59),    metallic=0.98, roughness=0.18, aniso=0.72),
        "part_skids_motors_core": make_mat("GunmetalCore", (0.045, 0.050, 0.058), metallic=0.82, roughness=0.26, aniso=0.30),
        "part_rgb_halo":          make_mat("HaloCyan",     (0.05, 0.88, 1.0),     metallic=0.05, roughness=0.12, coat=0.9, emission=(0.04, 0.90, 1.0), em_str=5.5),
        "part_led_emitters":      make_mat("TwinCreeLED",  (1.0, 0.98, 0.94),     metallic=0.05, roughness=0.05, coat=1.0, emission=(1.0, 0.97, 0.92), em_str=14.0),
        "part_sony_vio_optics":   make_mat("SapphireLens", (0.02, 0.16, 0.78),    metallic=0.75, roughness=0.04, coat=1.0),
        "part_flir_thermal":      make_mat("GermaniumAu",  (0.84, 0.46, 0.08),    metallic=0.96, roughness=0.06, coat=1.0),
        "part_battery_gold":      make_mat("ChampagneAu",  (0.68, 0.49, 0.14),    metallic=0.88, roughness=0.22, aniso=0.45),
        "part_tof_lora":          make_mat("EdgeAICore",   (0.025, 0.035, 0.052), metallic=0.68, roughness=0.24, coat=0.40),
    }
    for pname, mat in mats.items():
        bpy.ops.wm.stl_import(filepath=os.path.join(PARTS_DIR, f"{pname}.stl"))
        obj = bpy.context.active_object
        obj.name = pname
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        obj.parent = rig

    # Translucent high-RPM blurred spinning rotor discs + real 3-blade props inside all 4 ducts!
    m_pf = make_mat("PropOrg", (0.72, 0.17, 0.02),  metallic=0.18, roughness=0.24, coat=0.55)
    m_pr = make_mat("PropBlk", (0.04, 0.045, 0.055), metallic=0.25, roughness=0.28, coat=0.45)

    def make_blur_disc_mat(name, col, alpha_val):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.22
        bsdf.inputs["Metallic"].default_value = 0.15
        bsdf.inputs["Alpha"].default_value = alpha_val
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.22
        return m

    m_disc_org = make_blur_disc_mat("RotorBlurOrg", (0.90, 0.28, 0.04), 0.34)
    m_disc_blk = make_blur_disc_mat("RotorBlurBlk", (0.22, 0.26, 0.32), 0.28)
    props = []
    for pname, px, py, sdir, pmat, dmat in [
        ("prop_fl",  0.041,  0.041, -1.0, m_pf, m_disc_org),
        ("prop_fr",  0.041, -0.041,  1.0, m_pf, m_disc_org),
        ("prop_rl", -0.041,  0.041,  1.0, m_pr, m_disc_blk),
        ("prop_rr", -0.041, -0.041, -1.0, m_pr, m_disc_blk),
    ]:
        bpy.ops.wm.stl_import(filepath=os.path.join(PARTS_DIR, f"{pname}.stl"))
        po = bpy.context.active_object
        po.name = pname
        po.location = (px, py, 0.014)
        for p in po.data.polygons:
            p.use_smooth = True
        po.data.materials.clear()
        po.data.materials.append(pmat)
        po.parent = rig
        props.append((po, sdir))

        # High-RPM motion-blur rotor disc cleanly seated inside each 65mm shroud
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0305, depth=0.0014, location=(px, py, 0.0155))
        do = bpy.context.active_object
        do.name = f"blur_{pname}"
        do.data.materials.clear()
        do.data.materials.append(dmat)
        do.parent = rig

    return rig, props


def setup_chase_camera_and_lights():
    # Elevated Hollywood third-person chase camera behind & slightly above KIBO-170 looking straight forward (+X)!
    # Shows iconic top titanium heatsink, glowing cyan 360° halo, & spinning orange front ducted rotors cleanly!
    cam_d = bpy.data.cameras.new("ChaseCam")
    cam_d.lens = 40.0
    cam_d.sensor_width = 36.0
    cam_o = bpy.data.objects.new("ChaseCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    cam_o.location = Vector((-0.72, 0.0, 0.25))
    cam_o.rotation_euler = (Vector((0.35, 0.0, -0.03)) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_o

    def add_light(name, loc, target, energy, sx, sy, col):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy; ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.color = col
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return lo, ld

    _, l_sky   = add_light("SkyTop",    ( 0.0,  0.0, 0.60), (0, 0, 0), 3.0, 0.7, 0.7, (0.55, 0.76, 1.0))
    _, l_left  = add_light("LeftBounce",( 0.1,  0.45, 0.05),(0, 0, 0), 2.5, 0.5, 0.4, (0.45, 0.65, 0.95))
    _, l_right = add_light("RightBounce",(0.1, -0.45, 0.08),(0, 0, 0), 1.8, 0.5, 0.4, (0.60, 0.78, 1.0))
    _, l_back  = add_light("RearRim",   (-0.4,  0.0, 0.25), (0, 0, 0), 2.2, 0.4, 0.25,(0.65, 0.85, 1.0))
    return cam_o, l_sky, l_left, l_right, l_back


def render_vfx_passes(qa_only=False):
    t0 = time.time()
    clear_scene()
    scene = bpy.context.scene
    configure_optix_rgba(scene, samples=14 if not qa_only else 20)
    rig, props = import_exact_kibo170()
    cam_o, l_sky, l_left, l_right, l_back = setup_chase_camera_and_lights()
    bg = scene.world.node_tree.nodes.get("Background")

    # Local 3D points on KIBO-170: Left LED, Right LED, Center Halo, Forward Volumetric Searchlight Aims
    pt_led_l  = Vector((0.055, +0.022, 0.020))
    pt_led_r  = Vector((0.055, -0.022, 0.020))
    pt_aim_l  = Vector((1.450, +0.260, 0.140))
    pt_aim_r  = Vector((1.450, -0.260, 0.140))
    pt_halo   = Vector((0.000,  0.000, 0.028))

    act_defs = [
        ("act4", N_ACT4),
        ("act5", N_ACT5),
        ("act6", N_ACT6),
    ]
    qa_frames = {"act4": [48], "act5": [60], "act6": [54]}
    led_tracks = {}
    p_ang = 0.0

    for act_name, n_fr in act_defs:
        act_dir = os.path.join(OUT_ROOT, act_name)
        os.makedirs(act_dir, exist_ok=True)
        led_tracks[act_name] = {}

        for i in range(n_fr):
            u = i / float(n_fr - 1)
            t = i / 24.0
            # Realistic organic micro-quad flight turbulence + crisp intentional banking!
            turb_y = math.sin(t * 2.3) * 0.008 + math.sin(t * 5.7) * 0.0025
            turb_z = math.cos(t * 2.9) * 0.006 + math.cos(t * 6.3) * 0.0020

            if act_name == "act4":
                # ACT 4: Rainy Blue-Hour Breach -> pitches forward & threads dead-center through the narrow rebar crack!
                bg.inputs["Color"].default_value = (0.05, 0.09, 0.16, 1.0)
                bg.inputs["Strength"].default_value = 0.85
                l_sky.color   = (0.48, 0.74, 1.0); l_sky.energy   = 4.2
                l_left.color  = (0.38, 0.62, 0.96); l_left.energy  = 2.6
                l_right.color = (0.42, 0.68, 1.0); l_right.energy = 2.6
                l_back.color  = (0.58, 0.82, 1.0); l_back.energy  = 3.0

                # Starts slightly closer, threads cleanly DEAD-CENTER between the rebar teeth (u=0.25..0.60), glides inside!
                dx = -0.02 + 0.22 * ease(u) + 0.05 * math.sin(u * math.pi)
                dy = 0.012 * math.sin(u * math.pi * 1.4) + turb_y
                dz = -0.055 + 0.035 * ease(u) + turb_z
                pitch = 10.5 + 3.5 * math.sin(u * math.pi)     # Sleek forward cruise pitch
                roll  = 6.5 * math.cos(u * math.pi * 1.4)
                yaw   = -4.5 * math.sin(u * math.pi * 1.4)

            elif act_name == "act5":
                # ACT 5: Flooded Sparking Office -> dramatic cool white shafts + climbs & weaves cleanly over steel desk!
                bg.inputs["Color"].default_value = (0.04, 0.055, 0.075, 1.0)
                bg.inputs["Strength"].default_value = 0.65
                l_sky.color   = (0.88, 0.94, 1.0); l_sky.energy   = 4.5 + 1.2 * math.sin(t * 1.7)
                l_left.color  = (0.75, 0.86, 1.0); l_left.energy  = 2.8
                l_right.color = (0.60, 0.80, 1.0); l_right.energy = 2.4 + (2.5 if (i % 19 in (0, 1)) else 0.0)  # Subtle cable spark glint!
                l_back.color  = (0.72, 0.88, 1.0); l_back.energy  = 2.8

                # Sweeps gracefully over the desk & waterfall, dipping smoothly into the misty hallway
                dx = 0.06 + 0.08 * math.sin(u * math.pi)
                dy = -0.055 * math.sin(u * math.pi) + turb_y   # -Y is RIGHT in +X forward view!
                dz = -0.045 + 0.055 * math.sin(u * math.pi) + turb_z
                pitch = 9.5 - 3.0 * math.cos(u * math.pi)
                roll  = 10.5 * math.cos(u * math.pi)
                yaw   = -8.5 * math.sin(u * math.pi)

            else:
                # ACT 6: Fire Bypass -> intense flickering orange fire bounce on LEFT flank, cool skylight on RIGHT, banks smoothly RIGHT!
                flick = 0.78 + 0.22 * math.sin(t * 17.0) + 0.14 * math.sin(t * 29.0)
                bg.inputs["Color"].default_value = (0.09, 0.045, 0.025, 1.0)
                bg.inputs["Strength"].default_value = 0.75
                l_sky.color   = (0.72, 0.84, 1.0); l_sky.energy   = 3.4
                l_left.color  = (1.0, 0.36, 0.05); l_left.energy  = 8.5 * flick   # Vivid flickering orange fire bounce on left ducts!
                l_right.color = (0.58, 0.78, 1.0); l_right.energy = 2.8
                l_back.color  = (1.0, 0.50, 0.18); l_back.energy  = 3.4 * flick

                # Enters slightly left-center, banks decisively RIGHT (-Y) away from the roaring left-side flames!
                dx = 0.04 + 0.13 * ease(u)
                dy = 0.045 - 0.125 * ease(u) + turb_y
                dz = -0.040 + 0.025 * math.sin(u * math.pi) + turb_z
                pitch = 11.0 + 3.0 * math.sin(u * math.pi)
                roll  = 16.5 * math.sin(u * math.pi)           # Crisp banked right turn around the fire!
                yaw   = -12.0 * math.sin(u * math.pi)

            rig.location = Vector((dx, dy, dz))
            rig.rotation_euler = Euler((math.radians(roll), math.radians(pitch), math.radians(yaw)))
            p_ang += 2.35  # Fast high-RPM spinning rotors with authentic motion blur!
            for po, sdir in props:
                po.rotation_euler = Euler((0.0, 0.0, sdir * p_ang))

            bpy.context.view_layer.update()

            def proj(v):
                c = world_to_camera_view(scene, cam_o, rig.matrix_world @ v)
                return [round(float(c.x), 4), round(float(1.0 - c.y), 4)]

            led_tracks[act_name][str(i)] = {
                "led_l": proj(pt_led_l), "led_r": proj(pt_led_r),
                "aim_l": proj(pt_aim_l), "aim_r": proj(pt_aim_r),
                "halo":  proj(pt_halo),
            }

            if (qa_only and i in qa_frames[act_name]) or (not qa_only):
                scene.frame_set(i)
                out_p = os.path.join(QA_DIR, f"{act_name}_f{i:04d}.png") if qa_only else os.path.join(act_dir, f"f_{i:04d}.png")
                scene.render.filepath = out_p
                bpy.ops.render.render(write_still=True)
                if qa_only or i % 50 == 0 or i == n_fr - 1:
                    print(f"[3P VFX] {act_name} frame {i:03d}/{n_fr-1} ({time.time()-t0:.1f}s)", flush=True)

    if not qa_only:
        with open(LED_JS, "w") as jf:
            json.dump(led_tracks, jf)
        print(f"[3P VFX] COMPLETE! All 463 RGBA 1080p third-person KIBO-170 frames saved -> {OUT_ROOT} ({time.time()-t0:.1f}s)", flush=True)
    else:
        with open(os.path.join(QA_DIR, "qa_led_tracks.json"), "w") as jf:
            json.dump(led_tracks, jf)


if __name__ == "__main__":
    render_vfx_passes(qa_only="--qa-only" in sys.argv)
