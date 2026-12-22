===============================================================================
  KIBO-170 AUTONOMOUS RESCUE DRONE SIMULATOR (v1.0 — STANDALONE WINDOWS 64-BIT)
===============================================================================

No Unreal Engine installation is required!

QUICK START (2 DOUBLE-CLICKS):
  1. Ensure Python 3.10 - 3.12 is installed (with "Add python.exe to PATH").
  2. Double-click "1_Setup_KIBO170_AI.bat" (first time only — installs local
     PyTorch, Ultralytics YOLOv8, OpenCV, and NumPy into an isolated .venv).
  3. Double-click "2_Launch_KIBO170_Simulator.bat" to start BOTH the Real
     Local AI Brain (DAgger Pilot v6 + YOLOv8-416 + FLIR 36.5C + 2-Floor SLAM)
     and the Unreal Engine 5.8 Photogrammetry Disaster Simulator!

CONTROLS:
  [P]            Toggle Autonomous AI Pilot ON / OFF
  [W/A/S/D]      Manual pitch / roll flight (when AI is paused)
  [Space / Ctrl] Ascend / Descend
  [Q / E]        Yaw Left / Right
  [C]            Cycle Camera View (Chase / Orbit / FPV)
  [L]            Toggle Twin Cree XP-G3 Searchlights
  [R]            Reset Mission / Generate New Disaster Layout
  [Esc]          Quit Simulator (automatically stops background AI Brain)

INCLUDED IN THIS FOLDER:
  - Simulator/          Standalone Unreal Engine 5.8 Shipping Build (Kibo170Sim.exe)
  - ai_brain/           Portable Edge-AI Python Brain + Trained Weights (.pt)
  - cad_models/         Parametric STEP & STL 3D CAD of KIBO-170 (233.3 g)

Source Code & Website:
  https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/
  https://github.com/muppavarapusivaram/KIBO-170-Rescue-Drone
===============================================================================
