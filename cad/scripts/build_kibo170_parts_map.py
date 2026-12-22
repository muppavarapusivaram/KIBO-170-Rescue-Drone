r"""
KIBO-170 (Plan B — Rev 3 Mission-Audited) — Side-by-Side 3D Showcase:
  LEFT:  Complete Assembled 33-Solid Zero-Collision Rescue Drone (152.9 x 152.9 x 64.0 mm)
  RIGHT: Every Individual Subsystem Separated Flat on Z=0 with 3D Extruded Labels,
         Exact CAD-Verified Structural Weights + Real Datasheet Component Weights, & Math!
"""

import copy
import importlib.util
import os
from build123d import *

out_dir = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location(
    "kibo_src", os.path.join(out_dir, "build_kibo170_complete.py")
)
kibo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kibo)

LABEL_COLOR = Color(0.10, 0.12, 0.16)
DIVIDER_COLOR = Color(0.92, 0.42, 0.08)

def clone_shape(shape):
    return copy.copy(shape)

def place_flat(shape, tx: float, ty: float, label: str, color: Color, rot_x: float = 0.0, rot_z: float = 0.0):
    s = clone_shape(shape)
    if rot_x:
        s = s.rotate(Axis.X, rot_x)
    if rot_z:
        s = s.rotate(Axis.Z, rot_z)
    bb = s.bounding_box()
    cx = (bb.min.X + bb.max.X) / 2.0
    cy = (bb.min.Y + bb.max.Y) / 2.0
    s = s.translate((tx - cx, ty - cy, -bb.min.Z))
    s.label = label
    s.color = color
    return s

def make_3d_label(lines, x: float, y: float, size: float = 5.4, gap: float = 7.4, name: str = "Lbl", align_x=Align.CENTER):
    out = []
    for idx, line in enumerate(lines):
        with BuildPart() as tp:
            with BuildSketch(Plane.XY):
                Text(line, font_size=size, font_style=FontStyle.BOLD, align=(align_x, Align.CENTER))
            extrude(amount=0.9)
        t = tp.part.translate((x, y - idx * gap, 0.0))
        t.label = f"{name}_L{idx+1}"
        t.color = LABEL_COLOR
        out.append(t)
    return out

# =============================================================================
# 1. LEFT SIDE: COMPLETE VERIFIED ZERO-COLLISION KIBO-170 DRONE
# =============================================================================
LEFT_X = -120.0
LEFT_Y = 20.0
Z_LIFT = 19.2  # lifts landing skids (Z_min = -19.2) cleanly onto Z = 0.0

assembled_nodes = []
for p in kibo.all_parts:
    s = clone_shape(p).translate((LEFT_X, LEFT_Y, Z_LIFT))
    s.label = f"Assembled_{p.label}"
    s.color = p.color
    assembled_nodes.append(s)

with BuildPart() as div_bp:
    with Locations((-15.0, -25.0, 0.0)):
        Box(2.4, 390.0, 1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
divider = div_bp.part
divider.label = "Showcase_Divider_Rail"
divider.color = DIVIDER_COLOR

# =============================================================================
# 2. RIGHT SIDE: EVERY SUBSYSTEM SEPARATED + 3D LABELED WITH EXACT CAD/REAL WEIGHTS
# =============================================================================
exploded_nodes = []
label_nodes = []
cm = kibo.specs["cad_structural_masses_g"]

label_nodes.extend(
    make_3d_label(
        [
            "KIBO-170 RESCUE UAV (VERIFIED)",
            "152.9 x 152.9 x 64.0 mm",
            f"AUW: {kibo.specs['nominal_auw_g']:.1f}g NOM / {kibo.specs['conservative_design_auw_g']:.1f}g MAX",
            f"THRUST: 1140g | TWR: {kibo.specs['twr_at_design_auw']:.2f}x",
            f"HOVER: {kibo.specs['total_hover_power_w']:.1f}W | FLIGHT: {kibo.specs['estimated_flight_time_min']:.1f} MIN",
            "0 COLLISIONS | 3 CAMERAS",
        ],
        LEFT_X, -82.0, size=5.4, gap=8.6, name="Left_Math_Summary",
    )
)

label_nodes.extend(
    make_3d_label(
        ["ALL COMPONENTS & VERIFIED CAD / DATASHEET WEIGHTS"],
        205.0, 200.0, size=6.8, gap=10.0, name="Right_Header",
    )
)

# ROW 1: STRUCTURAL AIRFRAME (EXACT CAD MASSES!)
exploded_nodes.append(
    place_flat(kibo.part_armor_ducts, 90.0, 105.0, "Part01_PA12CF_Armor_Ducts", kibo.part_armor_ducts.color)
)
label_nodes.extend(make_3d_label(["1. PA12-CF ARMOR DUCTS", f"{cm['pa12cf_ducts_g']:.2f} g (CAD)"], 90.0, 15.0, size=5.0, gap=6.8, name="L01"))

exploded_nodes.append(
    place_flat(kibo.part_carbon_spine, 235.0, 115.0, "Part02_3K_Carbon_Spine", kibo.part_carbon_spine.color)
)
label_nodes.extend(make_3d_label(["2. 3K CARBON SPINE (2.0mm)", f"{cm['carbon_spine_g']:.2f} g (CAD)"], 235.0, 46.0, size=4.8, gap=6.6, name="L02"))

exploded_nodes.append(place_flat(kibo.part_canopy, 355.0, 145.0, "Part03a_Armored_Canopy", kibo.part_canopy.color))
exploded_nodes.append(place_flat(kibo.part_heatsink, 355.0, 92.0, "Part03b_CNC_Alu_Heatsink", kibo.part_heatsink.color))
exploded_nodes.append(place_flat(kibo.part_rollcage, 355.0, 50.0, "Part03c_Top_RollCage", kibo.part_rollcage.color))
can_hs_cage_g = cm["pa12cf_canopy_g"] + cm["alu_heatsink_g"] + cm["pa12cf_rollcage_g"]
label_nodes.extend(make_3d_label(["3. CANOPY+HEATSINK+CAGE", f"{can_hs_cage_g:.2f} g (CAD)"], 355.0, 18.0, size=4.6, gap=6.4, name="L03"))

# ROW 2: PROPULSION
for idx, (m, mx_p) in enumerate(zip(kibo.motor_parts, [32.0, 58.0, 84.0, 110.0])):
    exploded_nodes.append(place_flat(m, mx_p, -26.0, f"Part04_Motor_F1404_{idx+1}", m.color))
label_nodes.extend(make_3d_label(["4. 4x T-MOTOR F1404 4600KV", "8.6g EA = 34.4 g"], 71.0, -50.0, size=4.6, gap=6.4, name="L04"))

for idx, (p, px_p) in enumerate(zip(kibo.prop_parts, [168.0, 236.0, 304.0, 372.0])):
    exploded_nodes.append(place_flat(p, px_p, -26.0, f"Part05_Prop_2.5in_3B_{idx+1}", p.color))
label_nodes.extend(make_3d_label(["5. 4x 2.5in 3-BLADE PROPS", "1.3g EA = 5.2 g"], 270.0, -68.0, size=4.8, gap=6.6, name="L05"))

# ROW 3: AI BRAIN, ESC, CAMERAS (CLEARLY SEPARATED!), RGB HALO
exploded_nodes.append(place_flat(kibo.part_voxl, 45.0, -102.0, "Part06_VOXL2_Mini_15TOPS", kibo.part_voxl.color))
label_nodes.extend(make_3d_label(["6. VOXL 2 MINI (15 TOPS)", "11.0 g"], 45.0, -133.0, size=4.5, gap=6.2, name="L06"))

exploded_nodes.append(place_flat(kibo.part_esc, 128.0, -102.0, "Part07_ESC_25A_4in1", kibo.part_esc.color))
label_nodes.extend(make_3d_label(["7. 25A 4-in-1 ESC", "6.0 g"], 128.0, -133.0, size=4.5, gap=6.2, name="L07"))

# Separate Sony RGB Camera, FLIR Thermal Camera, and Cree Searchlights cleanly side by side!
exploded_nodes.append(place_flat(kibo.part_sony_cam, 188.0, -102.0, "Part08a_Sony_IMX412_RGB", kibo.part_sony_cam.color))
exploded_nodes.append(place_flat(kibo.part_sony_lens, 198.0, -102.0, "Part08b_Sony_Glass_Lens", kibo.part_sony_lens.color))
exploded_nodes.append(place_flat(kibo.part_flir_cam, 218.0, -102.0, "Part08c_FLIR_Lepton35", kibo.part_flir_cam.color))
exploded_nodes.append(place_flat(kibo.part_flir_lens, 228.0, -102.0, "Part08d_FLIR_Germanium_Lens", kibo.part_flir_lens.color))
exploded_nodes.append(place_flat(kibo.searchlight_parts[0], 244.0, -96.0, "Part08e_Cree_LED_L", kibo.searchlight_parts[0].color))
exploded_nodes.append(place_flat(kibo.searchlight_parts[1], 244.0, -108.0, "Part08f_Cree_LED_R", kibo.searchlight_parts[1].color))
label_nodes.extend(make_3d_label(["8. SONY RGB + FLIR 3.5 + LEDS", "3.5g + 3.2g + 3.0g"], 216.0, -133.0, size=4.3, gap=6.2, name="L08"))

exploded_nodes.append(place_flat(kibo.part_rgb_halo, 322.0, -102.0, "Part09_Survivor_RGB_Halo", kibo.part_rgb_halo.color))
label_nodes.extend(make_3d_label(["9. SURVIVOR RGB HALO+BUZZER", "3.5 g"], 322.0, -133.0, size=4.4, gap=6.2, name="L09"))

# ROW 4: BATTERY, SKIDS, VIO+ToF, LORA
exploded_nodes.append(place_flat(kibo.part_battery, 58.0, -172.0, "Part10_3S_850mAh_LiHV", kibo.part_battery.color))
label_nodes.extend(make_3d_label(["10. 3S 850mAh 95C LiHV", "64.0 g"], 58.0, -198.0, size=4.6, gap=6.4, name="L10"))

exploded_nodes.append(place_flat(kibo.part_landing_skids, 165.0, -172.0, "Part11_Armored_Skids", kibo.part_landing_skids.color))
label_nodes.extend(make_3d_label(["11. ARMORED SKIDS", f"{cm['pa12cf_skids_g']:.2f} g (CAD)"], 165.0, -198.0, size=4.6, gap=6.4, name="L11"))

# Downward OV9281 VIO Cam + 4x VL53L5CX ToF (Front/Top/Left/Right) laid out cleanly side by side
for idx, (sp, sx_p) in enumerate(zip(kibo.sensor_parts, [232.0, 248.0, 264.0, 280.0, 296.0])):
    exploded_nodes.append(place_flat(sp, sx_p, -172.0, f"Part12_Sensor_{idx+1}", sp.color))
label_nodes.extend(make_3d_label(["12. DOWN VIO CAM + 4x ToF", "7.0 g"], 264.0, -198.0, size=4.5, gap=6.4, name="L12"))

exploded_nodes.append(place_flat(kibo.part_lora, 360.0, -172.0, "Part13_SX1262_LoRa_Radio", kibo.part_lora.color))
label_nodes.extend(make_3d_label(["13. SX1262 LoRa + HARNESS", "3.0g + 12.5g"], 360.0, -198.0, size=4.4, gap=6.4, name="L13"))

showcase = Compound(
    label="KIBO170_Rev3_Audited_Complete_And_Parts_Map",
    children=assembled_nodes + [divider] + exploded_nodes + label_nodes,
)
part = showcase
