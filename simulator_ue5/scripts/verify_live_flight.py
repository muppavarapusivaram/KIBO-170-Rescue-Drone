"""
Automated Short Live Verification Flight (38s, Self-Terminating UE 5.8 Process):
  1) Launches UE 5.8 KiboRescueLevel in a managed subprocess and ALWAYS terminates it cleanly in `finally`!
  2) Connects to TCP 5555, auto-arms KIBO-170, runs Cooperative DAgger Pilot v4 + FT-YOLOv8 + Complex-Mesh FLIR
  3) Saves RGB, FLIR, and 2-Floor SLAM Radar proof frames to D:\\KIBO170_UE5_Simulator\\verify_proof\\
  4) Logs real multi-room exploration, cooperative approaches, floor holes, & zero-duplicate survivor separation!
"""
import json
import math
import os
import socket
import struct
import subprocess
import sys
import time
import cv2
import numpy as np

sys.path.insert(0, r"D:\KIBO170_UE5_Simulator\ai_brain")
from kibo_ai_brain import KiboProAIBrain

PROOF_DIR = r"D:\KIBO170_UE5_Simulator\verify_proof"
UE5_EXE   = r"D:\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
UPROJECT  = r"D:\KIBO170_UE5_Simulator\Kibo170Sim.uproject"
os.makedirs(PROOF_DIR, exist_ok=True)


def run_verify(duration_s=38.0):
    brain = KiboProAIBrain()
    ue_proc = subprocess.Popen(
        [UE5_EXE, UPROJECT, "/Game/Maps/KiboRescueLevel", "-game", "-ResX=1280", "-ResY=720", "-WINDOWED"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    sock = None
    try:
        t_wait = time.time()
        while time.time() - t_wait < 40.0:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2.5)
                s.connect(("127.0.0.1", 5555))
                s.settimeout(4.0)
                sock = s
                break
            except Exception:
                time.sleep(0.8)
        if sock is None:
            print("[VERIFY] FAILED: Could not connect to UE 5.8 on 127.0.0.1:5555", flush=True)
            return

        print(f"[VERIFY] Connected LIVE to UE 5.8! Models={brain.vision.models_badge} | FineTunedYOLO={brain.vision.using_finetuned}", flush=True)
        # Randomize to a brand-new unseen 2-floor building layout before flying!
        brain.udp.sendto(json.dumps({"randomize": True}).encode("utf-8"), ("127.0.0.1", 5556))
        time.sleep(1.2)
        brain.reset_mission()
        brain.send_cmd(arm=True, status="VERIFY AUTO-LAUNCH")

        t0 = time.time()
        last_log = 0.0
        frames = 0
        max_x = -99.0
        min_z = 99.0
        rooms_visited = set()
        coop_frames = 0
        saved = set()

        while time.time() - t0 < duration_s:
            hdr = brain._recv_exact(sock, 20)
            if not hdr:
                break
            magic, meta_len, tof_len, rgb_len, thm_len = struct.unpack("<5I", hdr)
            if magic != 0x4F42494B:
                break
            meta_b = brain._recv_exact(sock, meta_len)
            tof_b  = brain._recv_exact(sock, tof_len)
            rgb_b  = brain._recv_exact(sock, rgb_len)
            thm_b  = brain._recv_exact(sock, thm_len)
            if not (meta_b and tof_b and rgb_b and thm_b):
                break

            meta = json.loads(meta_b.decode("utf-8"))
            tof = np.frombuffer(tof_b, dtype=np.float32)
            rgb = cv2.imdecode(np.frombuffer(rgb_b, dtype=np.uint8), cv2.IMREAD_COLOR)
            thm = cv2.imdecode(np.frombuffer(thm_b, dtype=np.uint8), cv2.IMREAD_COLOR)
            if rgb is None or thm is None or len(tof) != 320:
                continue

            elapsed = time.time() - t0
            if meta["state"] == 0 and elapsed < 6.0:
                brain.send_cmd(arm=True, status="VERIFY AUTO-LAUNCH")
            else:
                brain.step(meta, tof, rgb, thm)

            frames += 1
            x, y, z = float(meta["x"]), float(meta["y"]), float(meta["z"])
            floor_idx = 1 if z < -1.0 else 0
            max_x = max(max_x, x)
            min_z = min(min_z, z)
            if x > 2.6:
                rooms_visited.add((floor_idx, int((x - 2.6) // 4.0), int((y + 6.0) // 4.0)))
            if getattr(brain, "coop_target", None) is not None:
                coop_frames += 1

            if elapsed - last_log >= 5.0:
                last_log = elapsed
                print(
                    f"[LIVE t={elapsed:4.1f}s] pos=({x:5.2f},{y:5.2f},{z:+4.2f})m yaw={meta['yaw']:+5.0f} "
                    f"rooms={len(rooms_visited)} surv={len(brain.survivors)} coop={brain.coop_target is not None} holes={len(brain.slam.floor_holes)}",
                    flush=True
                )

            coop_xy = (brain.coop_target["x"], brain.coop_target["y"]) if getattr(brain, "coop_target", None) else None
            for mark, tag in [(11.0, "v4_t12_ground"), (24.0, "v4_t28_mid"), (36.0, "v4_t43_final")]:
                if elapsed >= mark and tag not in saved:
                    saved.add(tag)
                    cv2.imwrite(os.path.join(PROOF_DIR, f"{tag}_rgb.jpg"), rgb)
                    cv2.imwrite(os.path.join(PROOF_DIR, f"{tag}_flir.jpg"), thm)
                    radar = brain.slam.render_radar_200(floor_idx, x, y, float(meta["yaw"]), brain.active_path, brain.active_frontier, coop_xy)
                    cv2.imwrite(os.path.join(PROOF_DIR, f"{tag}_radar.jpg"), radar)

        min_pair = 999.0
        for i in range(len(brain.survivors)):
            for j in range(i + 1, len(brain.survivors)):
                s1, s2 = brain.survivors[i], brain.survivors[j]
                if s1["floor"] == s2["floor"]:
                    min_pair = min(min_pair, math.hypot(s1["x"] - s2["x"], s1["y"] - s2["y"]))
        print(
            f"[VERIFY DONE] frames={frames} ({frames/duration_s:.1f} Hz) | max_x={max_x:.2f}m | min_z={min_z:+.2f}m | "
            f"rooms_swept={len(rooms_visited)} | coop_frames={coop_frames} | holes_found={len(brain.slam.floor_holes)} | "
            f"survivors_locked={len(brain.survivors)} | min_same_floor_sep={min_pair:.2f}m",
            flush=True
        )
    finally:
        if sock is not None:
            try:
                sock.close()
            except Exception:
                pass
        # ALWAYS close UE 5.8 cleanly so no test window is left hanging!
        try:
            ue_proc.terminate()
            ue_proc.wait(timeout=6)
        except Exception:
            try:
                ue_proc.kill()
            except Exception:
                pass
        print("[VERIFY] UE 5.8 test process terminated cleanly.", flush=True)


if __name__ == "__main__":
    run_verify(38.0)
