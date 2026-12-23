<div align="center">

<img src="docs/media/hero_brand_finale.jpg" alt="KIBO-170 Autonomous Confined-Space Rescue Micro-UAV" width="100%" />

# KIBO-170 — Sub-250g Autonomous Disaster Search & Rescue Micro-UAV

### *Onboard Edge-AI · Zero-GPS 3D SLAM · Dual RGB + FLIR 36.5°C Radiometric Thermal · Unreal Engine 5.8 Digital Twin*

[![License: MIT](https://img.shields.io/badge/License-MIT-00d4ff.svg)](LICENSE)
[![Simulator: UE 5.8](https://img.shields.io/badge/Simulator-Unreal%20Engine%205.8-ff6b2b.svg)](https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/)
[![AI Pilot: DAgger v6](https://img.shields.io/badge/DAgger%20Pilot-96.89%25%20Collision--Free-10b981.svg)](#ai-autonomy-architecture--benchmarks)
[![Detector: YOLOv8-416](https://img.shields.io/badge/YOLOv8--416-mAP50%200.924-3b82f6.svg)](#ai-autonomy-architecture--benchmarks)
[![Weight: 233.3g Sub-250g](https://img.shields.io/badge/AUW-233.3g%20(Sub--250g)-f59e0b.svg)](#complete-aerospace-bom--weight-budget)
[![Live Showcase](https://img.shields.io/badge/Live%20Website%20%26%20Downloads-GitHub%20Pages-00d4ff.svg)](https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/)

**[🌐 Visit Official Showcase & Download Website](https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/)** · **[⬇️ Download Standalone Windows Simulator (v1.0)](https://github.com/muppavarapusivaram/KIBO-170-Rescue-Drone/releases/latest)** · **[📦 Download 3D CAD (STEP / STL)](cad/)**

</div>

---

## Overview

**KIBO-170** is a completely open-source, sub-250g (`233.3 g`) enclosed-duct micro-UAV engineered specifically for **post-earthquake confined-space disaster search & rescue**. Designed to thread cleanly through **200 mm × 200 mm** fractured concrete & rebar openings (`47.1 mm` clearance margin) with **zero GPS, zero external telemetry, and zero cloud dependency**, KIBO-170 navigates dark, smoke-filled, multi-floor collapsed structures autonomously using onboard **Edge-AI**, **5× 8×8 ToF depth arrays**, **Visual-Inertial Odometry (VIO)**, and **dual Sony RGB + FLIR Lepton 3.5 radiometric thermal optics**.

This repository contains the **entire end-to-end engineering stack**:
- **Production Aerospace 3D CAD** (`STEP`, `STL`, 15 individual 3D-printable/machinable parts, cross-section clearances, parametric Build123d scripts)
- **Full Unreal Engine 5.8 C++17 AAA Photogrammetry 2-Floor Disaster Digital Twin Simulator** + **One-Click Standalone Windows Installer** (no Unreal Engine required to run!)
- **Trained Real-Time Local AI Brain** (`DAgger Neural Pilot v6` + `4-Building Fine-Tuned YOLOv8n-416` + `Ray-Occluded FLIR 36.5°C Thermal Fusion` + `2-Floor Wavefront 3D SLAM`)
- **Flagship Commercial VFX Production Scripts** (Blender 5.3 Cycles OptiX third-person chase passes & 1080p compositor)

---

## Hardware & Mission Showcase

<table>
  <tr>
    <td width="50%">
      <img src="docs/media/exploded_zero_g_cad.jpg" alt="KIBO-170 Zero-G 15-Part Exploded CAD" />
      <p align="center"><b>15-Part Zero-Gravity Exploded Architecture</b><br/>PA12-CF Armored Ducts · Toray 3K Carbon Spine · CNC Titanium Heatsink</p>
    </td>
    <td width="50%">
      <img src="docs/media/macro_dual_optics.jpg" alt="KIBO-170 Macro Dual Optics" />
      <p align="center"><b>Dual-Spectrum Rescue Optics</b><br/>Gold FLIR Lepton 3.5 LWIR + Sapphire Sony IMX412 RGB + Twin Cree LEDs</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/media/mission_rebar_breach.jpg" alt="Confined Space Rebar Breach" />
      <p align="center"><b>152.9 mm Confined-Space Breach</b><br/>Enclosed Impact-Safe Ducts Threading Through Concrete & Rebar Fractures</p>
    </td>
    <td width="50%">
      <img src="docs/media/mission_fire_avoidance.jpg" alt="Autonomous Fire Hazard Avoidance" />
      <p align="center"><b>Onboard Edge-AI Fire & Obstacle Avoidance</b><br/>Real-Time 320-Beam 3D Depth Avoidance Without GPS</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/media/mission_flir_thermal_lock.jpg" alt="FLIR 36.5C Radiometric Thermal Lock" />
      <p align="center"><b>36.5°C Radiometric FLIR Survivor Lock</b><br/>Zero-Duplicate 3D World Pinning & Through-Wall LoRa Beacon</p>
    </td>
    <td width="50%">
      <img src="docs/media/sim_2floor_slam_map.jpg" alt="Live 2-Floor SLAM Map Proof" width="320" />
      <p align="center"><b>Live 2-Floor Wavefront SLAM & Floor-Hole Descent</b><br/>Autonomous Sweep: 7 Unique Survivors Across Ground (L0) & Basement (L1)</p>
    </td>
  </tr>
</table>

### Complete Audited Engineering Blueprint
<p align="center">
  <img src="docs/media/engineering_blueprint_poster.jpg" alt="KIBO-170 Audited Engineering Blueprint & Mass Budget" width="100%" />
</p>

---

## Quick Start: Download & Run the Standalone Simulator (Windows)

**No Unreal Engine installation required.** Anyone on Windows 10/11 (64-bit) can download and fly KIBO-170 with its real local AI brain in **2 double-clicks**:

1. **Download the Standalone Release:**
   - Go to the **[Official Website](https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/#download)** or **[GitHub Releases](https://github.com/muppavarapusivaram/KIBO-170-Rescue-Drone/releases/latest)** and download **`KIBO170_Rescue_Simulator_Windows_v1.0.zip`**.
2. **Extract to any folder** (e.g., `D:\KIBO170_Rescue_Simulator\`).
3. **One-Click AI Setup:**
   - Ensure **Python 3.10–3.12** is installed (`Add python.exe to PATH` checked).
   - Double-click **`1_Setup_KIBO170_AI.bat`** — automatically creates a clean isolated `.venv` and installs PyTorch, Ultralytics YOLOv8, OpenCV, and NumPy.
4. **Launch Simulator + Live AI Brain:**
   - Double-click **`2_Launch_KIBO170_Simulator.bat`**.
   - Both the **Local AI Brain** (DAgger Pilot v6 + YOLOv8-416 + FLIR 36.5°C) and the **Unreal Engine 5.8 2-Floor Disaster Simulator** launch automatically and connect over local TCP (`127.0.0.1:9900`).

### Simulator Cockpit Controls

| Key / Action | Function |
|---|---|
| **`P`** | Toggle **Autonomous Edge-AI Pilot** ON / OFF (starts active on takeoff) |
| **`W / A / S / D`** | Manual pitch / roll flight (when AI is paused) |
| **`Space / Ctrl`** | Ascend / Descend altitude |
| **`Q / E`** | Yaw Left / Right |
| **`C`** | Switch Camera View (Chase Third-Person / Tactical Orbit / FPV) |
| **`L`** | Toggle Twin Cree XP-G3 Searchlights |
| **`R`** | Reset Mission / Spawn New Random Disaster Layout |
| **`Esc`** | Exit Simulator (automatically shuts down background AI Brain) |

---

## Complete Aerospace BOM & Weight Budget

Every structural part mass is measured directly from **OpenCASCADE B-Rep solid volumes** (`33/33` valid closed solids, `0` collisions, `0` floating parts); every electronic component uses verified manufacturer datasheet mass.

| # | Aerospace Component | Qty | Unit Mass | Total Mass |
|---:|---|---:|---:|---:|
| 1 | Toray 3K Carbon Unibody Spine (`2.0 mm` CNC CAD) | 1 | 14.5 g | **14.5 g** |
| 2 | SLS PA12-CF Curved Armor Prop Ducts (CAD) | 1 | 20.3 g | **20.3 g** |
| 3 | PA12-CF Canopy + Roll-Cage + Skids + CNC Alu/Ti Heatsink (CAD) | 1 | 32.2 g | **32.2 g** |
| 4 | T-Motor F1404 4600KV Brushless Motors | 4 | 8.6 g | **34.4 g** |
| 5 | Gemfan D63 2.5" (`63.5 mm`) 3-Blade PC Ducted Props | 4 | 1.3 g | **5.2 g** |
| 6 | ModalAI VOXL 2 Mini (`15 TOPS` Edge AI + PX4 Flight DSP) | 1 | 11.0 g | **11.0 g** |
| 7 | 25A 4-in-1 BLHeli_32 Brushless ESC | 1 | 6.0 g | **6.0 g** |
| 8 | FLIR Lepton 3.5 (`160×120` LWIR) + Sony IMX412 `12MP` RGB | 1 | 6.7 g | **6.7 g** |
| 9 | Downward OV9281 VIO + 4× VL53L5CX 8×8 ToF (`F/L/R/Up`) + Alt | 1 | 7.0 g | **7.0 g** |
| 10 | 2× Cree XP-G3 Searchlights + 16× RGB Status Halo + 95 dB Buzzer | 1 | 6.5 g | **6.5 g** |
| 11 | SX1262 Sub-GHz LoRa Through-Wall Rescue Radio + Antenna | 1 | 3.0 g | **3.0 g** |
| 12 | 5V/4A Power Module + M2 Titanium Fasteners + Silicone Harness | 1 | 12.5 g | **12.5 g** |
| 13 | 3S `11.4V` `850 mAh` `95C` LiHV Battery (`XT30`) | 1 | 64.0 g | **64.0 g** |
| | **NOMINAL AUW / CONSERVATIVE DESIGN AUW (+10 g margin)** | **33** | | **223.3 g / 233.3 g** |

### Verified Aerodynamics, Geometry & Flight Dynamics

| Parameter | Verified Engineering Value |
|---|---|
| **Outer Envelope (`L × W × H`)** | `152.9 × 152.9 × 64.0 mm` (`47.1 mm` clearance inside `200×200 mm` wall crack) |
| **Wheelbase / Duct ID / Tip Gap** | `115.97 mm` wheelbase · `66.5 mm` duct ID · `1.50 mm` prop tip clearance |
| **Maximum Static Thrust (`4× 285 g`)** | `1,140.0 g` (`11.18 N`) |
| **Thrust-to-Weight Ratio (TWR)** | **`4.89×`** at `233.3 g` design AUW · Hover Throttle `26.2%` |
| **Max Vertical Acceleration** | `38.2 m/s²` (`3.89 G`) |
| **Disk Loading / Swept Area** | `1.84 g/cm²` · `0.01267 m²` |
| **Hover Power Budget** | `51.8 W` propulsion (`η_tot = 0.38`) + `11.0 W` avionics/AI/LEDs = **`62.8 W`** (`5.51 A`) |
| **Usable Energy & Endurance** | `7.75 Wh` (`80%` DoD) → **`7.4 min`** (`~444 m` indoor search range @ `1.0 m/s`) |
| **6-DOF Inertia Tensor** | `Ixx = 4.3×10⁻⁴` · `Iyy = 4.3×10⁻⁴` · `Izz = 7.8×10⁻⁴ kg·m²` |
| **Camera Placements (CAD Audited)** | Sony RGB `(+37.2, +6.5, +26.0 mm)` · FLIR `(+36.3, -6.5, +26.0 mm)` · Down VIO `(+32.2, 0, -19.0 mm)` (`174.5°` unobstructed FOV) |

---

## AI Autonomy Architecture & Benchmarks

```mermaid
flowchart LR
    UE["UE 5.8 C++ Digital Twin<br/>5x VL53L5CX ToF (320 rays)<br/>RGB 320x240 + Ray-Occluded FLIR<br/>6-DOF Drone Physics & VIO"]
    TCP["Local TCP Binary Stream<br/>127.0.0.1:9900 (11-15 Hz)"]
    SLAM["2-Floor 3D Wavefront SLAM<br/>Voronoi Centerline A*<br/>Floor Collapse Hole Descent"]
    PILOT["DAgger Neural Pilot v6<br/>kibo_neural_pilot_v4.pt<br/>(96.89% Collision-Free)"]
    DET["Dual-Spectrum Detector<br/>YOLOv8n-416 (mAP50=0.924)<br/>+ FLIR 36.5C Thermal Fusion"]
    COOP["Closed-Loop INVESTIGATING State<br/>Zero-Duplicate 3D World Pins<br/>1.8m-2.4m Inspection Lock"]

    UE -->|Telemetry + RGB + FLIR + 320 ToF| TCP
    TCP --> SLAM
    TCP --> DET
    SLAM --> PILOT
    DET -->|New Survivor Alert| COOP
    COOP -->|Spotlight & Standoff Lock| PILOT
    PILOT -->|vx, vy, vz, yaw_rate + HUD| TCP
    TCP --> UE
```

### Verified Performance (Unseen 2-Floor Collapsed Building Benchmark)
- **DAgger 3D Neural Flight Pilot (`kibo_neural_pilot_v4.pt`):** **`96.89%`** collision-free across cluttered burning 12-room benchmarks with narrow `1.15 m` fractured concrete doorways and active floor-hole descents (`min_z = -2.68 m`).
- **4-Building Multi-Scale Survivor Detector (`kibo_survivor_yolov8.pt`):** **`mAP50 = 0.924`** (`18.5 ms` CPU inference at `416×416`) fused with complex-mesh ray-occluded FLIR `36.5°C` thermal verification.
- **Zero-Duplicate 3D World Pinning:** Live unseen 2-floor mission verified **`7` unique survivors located** (`3` Ground Floor + `4` Underground Basement, **`0` duplicate detections**) across `6` swept rooms at `11.3 Hz` closed-loop real time.

---

## Repository Structure

```text
KIBO-170-Rescue-Drone/
├── README.md                              # Complete documentation, specs, BOM & guides
├── LICENSE                                # MIT Open-Source License
├── ai_brain/                              # Portable Local AI Brain (PyTorch + Ultralytics + MAVLink)
│   ├── kibo_ai_brain.py                   # Live closed-loop AI pilot, SLAM, dual detector & MAVLink GCS stream
│   ├── mavlink_gcs_bridge.py              # MAVLink v2 / QGroundControl UDP telemetry & survivor alert bridge
│   ├── train_ai_pilot.py                  # DAgger 3D Neural Pilot training script
│   ├── train_survivor_detector.py         # Multi-building YOLOv8n-416 fine-tuning script
│   ├── rescue_console.py                  # Live telemetry console
│   ├── requirements.txt                   # Python dependencies
│   └── models/
│       ├── kibo_neural_pilot_v4.pt        # Trained DAgger neural pilot weights (2.08 MB)
│       └── kibo_survivor_yolov8.pt        # Fine-tuned survivor YOLOv8n weights (6.17 MB)
├── cad/                                   # Open-Source Aerospace CAD & Specs
│   ├── kibo170_complete_drone.step        # Parametric B-Rep assembly (SolidWorks/NX/Fusion)
│   ├── kibo170_complete_drone.stl         # Complete 3D mesh
│   ├── kibo170_complete_drone_section.stl # Internal clearance cross-section mesh
│   ├── kibo170_engineering_specs.json     # Full CAD-audited mass, TWR, power & FOV data
│   ├── parts_stl/                         # 15 individual 3D-printable / CNC STL components
│   └── scripts/                           # Parametric Build123d CAD generation scripts
├── simulator_ue5/                         # Unreal Engine 5.8 C++17 Simulator Source
│   ├── Kibo170Sim.uproject                # UE 5.8 project descriptor
│   ├── Config/                            # Engine, Game & Input configurations
│   ├── Source/                            # Full C++17 source (Pawn, GameMode, HUD, Slate Cockpit)
│   └── scripts/                           # Procedural photogrammetry & level generation scripts
├── commercial/                            # Blender 5.3 Cycles OptiX & 1080p VFX scripts
├── installer_scripts/                     # Double-click Windows Setup & Launchers
└── docs/                                  # GitHub Pages Showcase Website + Live 3D Viewer
```

---

## Developer Guide: Running or Training From Source

### 1. Run the AI Brain Locally
```bash
git clone https://github.com/muppavarapusivaram/KIBO-170-Rescue-Drone.git
cd KIBO-170-Rescue-Drone
python -m venv .venv
.venv\Scripts\activate
pip install -r ai_brain/requirements.txt
python ai_brain/kibo_ai_brain.py
```

### 2. Stream Live MAVLink v2 Telemetry to QGroundControl (GCS)
`kibo_ai_brain.py` automatically publishes real-time **MAVLink v2** telemetry (`HEARTBEAT`, `SYS_STATUS`, `ATTITUDE`, `LOCAL_POSITION_NED`, `GLOBAL_POSITION_INT`, 5-axis `DISTANCE_SENSOR`, and `STATUSTEXT` survivor thermal lock alerts) over UDP (`127.0.0.1:14550`) for **QGroundControl** / PX4 GCS.

To test the MAVLink v2 GCS stream standalone (no Unreal Engine required):
```bash
# Open QGroundControl (listens on UDP 14550 by default), then run:
python ai_brain/mavlink_gcs_bridge.py --demo --duration 30
```

### 3. Retrain the Neural Flight Pilot or Survivor Detector
```bash
# Train DAgger 3D Neural Pilot
python ai_brain/train_ai_pilot.py

# Fine-tune YOLOv8n-416 Survivor Detector
python ai_brain/train_survivor_detector.py
```

### 3. Open the Unreal Engine 5.8 C++ Project
1. Install **Unreal Engine 5.8** and **Visual Studio 2022** (Desktop C++ + .NET Framework 4.8.1 SDK).
2. Right-click `simulator_ue5/Kibo170Sim.uproject` → **Generate Visual Studio project files**, or open directly in UE 5.8 Editor.
3. Run `simulator_ue5/scripts/setup_ue5_project_v6.py` inside UE5 Python to reconstruct the procedural PBR collapsed 2-floor disaster environment, or download the pre-built standalone Windows simulator from **[Releases](https://github.com/muppavarapusivaram/KIBO-170-Rescue-Drone/releases/latest)**.

### 4. Regenerate Parametric 3D CAD Models
```bash
pip install build123d
python cad/scripts/build_kibo170_complete.py
```

---

## License & Author

Released under the **[MIT License](LICENSE)** — free to use, modify, build, simulate, and extend for humanitarian disaster robotics, research, and education.

Built by **Sivaram Muppavarapu** (`muppavarapusivaram`).
