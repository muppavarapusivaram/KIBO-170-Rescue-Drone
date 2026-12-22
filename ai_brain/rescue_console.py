"""
KIBO-170 Live Rescue Command Console (PySide6 Desktop App — Prodrone Japan Application Software Showcase)
Runs alongside Unreal Engine 5.8 and embeds the Real Local Python AI Brain:
  - Live Sony IMX412 RGB Feed with Real YOLOv8n Detections
  - Live FLIR Lepton 3.5 Radiometric Thermal Feed (36.5C Survivors / >300C Fires)
  - Live Real-Time Discovered 2D/3D SLAM Occupancy Map (starts 100% blank, builds live as drone explores!)
  - Live Telemetry + Captured Survivor Evidence Gallery + One-Click Arm & Launch / Land buttons!
"""
import os
import sys
import threading
import cv2
import numpy as np
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QImage, QPixmap, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QFrame, QGridLayout
)

from kibo_ai_brain import KiboAutonomousBrain


def bgr_to_pixmap(bgr: np.ndarray, w: int, h: int) -> QPixmap:
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_LINEAR)
    qimg = QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888)
    return QPixmap.fromImage(qimg.copy())


class BridgeSignals(QObject):
    frame_ready = Signal(dict)


class KiboRescueConsole(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KIBO-170 — Live AI Rescue Command Console (UE 5.8 Digital Twin)")
        self.resize(1260, 740)
        self.setStyleSheet("""
            QMainWindow { background-color: #070b12; color: #e2e8f0; }
            QLabel { color: #e2e8f0; font-family: 'Segoe UI'; }
            QFrame#Card { background-color: #0f172a; border: 1px solid #1e293b; border-radius: 10px; }
            QPushButton { background-color: #0284c7; color: white; font-weight: bold; padding: 9px 16px; border-radius: 7px; border: none; }
            QPushButton:hover { background-color: #0369a1; }
            QPushButton#Danger { background-color: #dc2626; }
            QPushButton#Danger:hover { background-color: #b91c1c; }
            QListWidget { background-color: #090e1a; color: #cbd5e1; border: 1px solid #1e293b; border-radius: 8px; padding: 6px; }
        """)

        self.signals = BridgeSignals()
        self.signals.frame_ready.connect(self.on_frame_update)

        root = QWidget()
        self.setCentralWidget(root)
        main = QVBoxLayout(root)
        main.setSpacing(10)
        main.setContentsMargins(14, 14, 14, 14)

        # Header Bar
        hdr = QHBoxLayout()
        title = QLabel("KIBO-170  |  AUTONOMOUS EDGE-AI RESCUE COMMAND CONSOLE")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.lbl_models = QLabel("AI Brain: Initializing...")
        self.lbl_models.setStyleSheet("color: #38bdf8; font-weight: 600;")
        self.btn_launch = QPushButton("▶ ARM & LAUNCH AI MISSION")
        self.btn_launch.clicked.connect(self.cmd_arm_launch)
        self.btn_land = QPushButton("■ RETURN / LAND")
        self.btn_land.setObjectName("Danger")
        self.btn_land.clicked.connect(self.cmd_land)
        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(self.lbl_models)
        hdr.addWidget(self.btn_launch)
        hdr.addWidget(self.btn_land)
        main.addLayout(hdr)

        # 3-Column Live Vision + SLAM Grid
        grid = QGridLayout()
        grid.setSpacing(10)

        self.lbl_rgb = self._make_video_card(grid, 0, 0, "SONY IMX412 RGB + LIVE YOLOv8n", 390, 290)
        self.lbl_thm = self._make_video_card(grid, 0, 1, "FLIR LEPTON 3.5 THERMAL (36.5°C / >300°C)", 390, 290)
        self.lbl_map = self._make_video_card(grid, 0, 2, "LIVE 3D VOXEL SLAM MAP (STARTS 100% BLANK!)", 360, 360)
        main.addLayout(grid)

        # Bottom Telemetry + Discovered Survivors Log
        bot = QHBoxLayout()
        tel_card = QFrame()
        tel_card.setObjectName("Card")
        tv = QVBoxLayout(tel_card)
        self.lbl_phase = QLabel("AI PHASE: WAITING FOR UNREAL ENGINE 5.8 (127.0.0.1:5555)...")
        self.lbl_phase.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.lbl_phase.setStyleSheet("color: #fb923c;")
        self.lbl_tel = QLabel("POS: (0.0, 0.0) m | ALT: 0.00 m | RPM: 0 | BATT: 13.05 V | MIN TOF: 4.00 m")
        self.lbl_tel.setFont(QFont("Consolas", 10))
        tv.addWidget(self.lbl_phase)
        tv.addWidget(self.lbl_tel)
        bot.addWidget(tel_card, 2)

        surv_card = QFrame()
        surv_card.setObjectName("Card")
        sv = QVBoxLayout(surv_card)
        sv.addWidget(QLabel("DISCOVERED SURVIVOR LOG (REAL-TIME SENSOR LOCKS):"))
        self.surv_list = QListWidget()
        sv.addWidget(self.surv_list)
        bot.addWidget(surv_card, 2)
        main.addLayout(bot)

        # Start Real AI Brain background thread
        self.brain = KiboAutonomousBrain(on_ui_update=lambda data: self.signals.frame_ready.emit(data))
        self.worker = threading.Thread(target=self.brain.run_loop, daemon=True)
        self.worker.start()

    def _make_video_card(self, grid, row, col, caption, w, h):
        card = QFrame()
        card.setObjectName("Card")
        v = QVBoxLayout(card)
        cap = QLabel(caption)
        cap.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 11px;")
        img = QLabel("Waiting for live UE 5.8 sensor stream...")
        img.setAlignment(Qt.AlignCenter)
        img.setFixedSize(w, h)
        img.setStyleSheet("background-color: #02040a; border-radius: 6px; color: #475569;")
        v.addWidget(cap)
        v.addWidget(img, alignment=Qt.AlignCenter)
        grid.addWidget(card, row, col)
        return img

    def cmd_arm_launch(self):
        self.brain.send_cmd(0, 0, 0, 0, halo=1, status="COMMANDED ARM & LAUNCH", arm=True)

    def cmd_land(self):
        self.brain.send_cmd(0, 0, 0, 0, halo=3, status="COMMANDED LANDING", land=True)

    def on_frame_update(self, data: dict):
        meta = data["meta"]
        self.lbl_models.setText(f"AI Brain: {data['models_status']}")
        self.lbl_phase.setText(f"AI PHASE: {data['ai_phase']}")
        self.lbl_tel.setText(
            f"POS: ({meta['x']:.2f}, {meta['y']:.2f}) m  |  ALT: {meta['z']:.2f} m  |  "
            f"YAW: {meta['yaw']:.1f}°  |  RPM: {meta['rpm']:.0f}  |  BATT: {meta['batt']:.2f} V  |  "
            f"MIN TOF: {data['min_tof']:.2f} m"
        )
        self.lbl_rgb.setPixmap(bgr_to_pixmap(data["rgb_vis"], 390, 290))
        self.lbl_thm.setPixmap(bgr_to_pixmap(data["thm_vis"], 390, 290))
        self.lbl_map.setPixmap(bgr_to_pixmap(data["map_bgr"], 360, 360))

        survs = data["survivors"]
        if len(survs) != self.surv_list.count():
            self.surv_list.clear()
            for s in survs:
                self.surv_list.addItem(
                    f"[{s['time']}] SURVIVOR #{s['id']} LOCKED — Est ({s['x']}m, {s['y']}m) | Conf {s['conf']:.2f} | Evidence Saved!"
                )

    def closeEvent(self, event):
        self.brain.running = False
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = KiboRescueConsole()
    win.show()
    sys.exit(app.exec())
