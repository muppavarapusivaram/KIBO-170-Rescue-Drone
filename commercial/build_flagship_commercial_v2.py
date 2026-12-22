"""
KIBO-170 FLAGSHIP COMMERCIAL v2 (Samsung Unpacked / Apple Pro / DJI Style — Full-Bleed 1920x1080 @ 24fps, 48kHz Stereo)
  - ZERO AI firefighters, ZERO mismatched AI drones, ZERO cheesy subtitle bars, ZERO raw simulator screenshots!
  - Act 1 (0.0-5.0s):   True 1080p Cycles OptiX OLED Void Silhouette + Sweeping Softbox Light
  - Act 2 (5.0-13.0s):  SAMSUNG ZERO-GRAVITY 15-PART EXPLODED-VIEW BALLET (exact 3D-tracked floating Swiss labels!) -> MAGNETIC SNAP!
  - Act 3 (13.0-16.5s): Macro Dual-Optics (Gold FLIR + Sapphire Sony) -> LED/Halo Awakening -> Slow-Mo Rotor Ignition
  - Act 4 (16.5-23.0s): Pure 1080p Veo 3.1 FPV Narrow Rebar Wall Breach in Rain
  - Act 5 (23.0-29.5s): Pure 1080p Veo 3.1 FPV Flooded & Sparking Collapsed Interior
  - Act 6 (29.5-35.8s): Pure 1080p Veo 3.1 FPV Thermal Fire Hazard Bypass
  - Act 7 (35.8-40.8s): Pure 1080p Veo 3.1 FPV Hushed Unconscious Victim Discovery (trimmed 2.8-7.8s, ZERO rescuers!)
                        + Authentic Radiometric FLIR Lepton 3.5 LWIR Laser Scanline Wipe -> 36.5C Lock!
  - Act 8 (40.8-45.0s): Monumental 1080p Cycles Zero-G SOS Hero -> Iconic KIBO-170 Swiss Brand Lockup
"""
import json
import math
import os
import shutil
import subprocess
import time
import wave
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG   = imageio_ffmpeg.get_ffmpeg_exe()
COMM_DIR = r"D:\KIBO170_UE5_Simulator\commercial"
CYC_DIR  = os.path.join(COMM_DIR, "cycles_zero_g_1080p")
FPV_DIR  = os.path.join(COMM_DIR, "veo_fpv")
VFX3P_DIR = os.path.join(COMM_DIR, "vfx_3p_rgba")
QA_DIR   = os.path.join(COMM_DIR, "flagship_v2_qa")
ART_DIR  = r"C:\Users\Victus\.gemini\antigravity\brain\ea9555e8-00a1-4f5c-b265-8a6443c54bca"
SFX_DIR  = r"D:\KIBO170_UE5_Simulator\Assets_Source\Audio"
TRACK_JS = os.path.join(CYC_DIR, "callout_tracks_1080p.json")
LED3P_JS = os.path.join(VFX3P_DIR, "led_tracks_3p.json")

OUT_MP4  = os.path.join(COMM_DIR, "KIBO170_Flagship_Commercial_1080p.mp4")
ART_MP4  = os.path.join(ART_DIR,  "KIBO170_Flagship_Commercial_1080p.mp4")
WAV_OUT  = os.path.join(COMM_DIR, "kibo170_flagship_v2_audio.wav")

os.makedirs(QA_DIR, exist_ok=True)
W, H, FPS, SR = 1920, 1080, 24, 48000


def load_font(name: str, size: int):
    for p in (os.path.join(r"C:\Windows\Fonts", name), r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_MONO_BIG = load_font("segoeuil.ttf", 96)
F_STAT_BIG = load_font("segoeuil.ttf", 64)
F_TITLE    = load_font("seguisb.ttf",  26)
F_CALL     = load_font("seguisb.ttf",  20)
F_CALL_SUB = load_font("segoeuil.ttf", 17)
F_HUD      = load_font("consola.ttf",  18)


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def read_cycles_range(f0: int, f1: int) -> list:
    out = []
    for f in range(f0, f1):
        im = cv2.imread(os.path.join(CYC_DIR, f"frame_{f:04d}.png"))
        if im is None:
            raise RuntimeError(f"Missing Cycles frame {f}")
        out.append(im)
    return out


def read_veo_clean(path: str, start_s: float = 0.0, dur_s: float = 7.0, crop_zoom: float = 1.07) -> list:
    """Read 1080p Veo clip with subtle 1.07x clean optical crop so full-bleed 16:9 has ZERO corner watermark!"""
    cap = cv2.VideoCapture(path)
    fps_in = cap.get(cv2.CAP_PROP_FPS) or 24.0
    i0 = int(round(start_s * fps_in))
    n_need = int(round(dur_s * FPS))
    cap.set(cv2.CAP_PROP_POS_FRAMES, i0)
    cw, ch = int(W / crop_zoom), int(H / crop_zoom)
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    frames = []
    while len(frames) < n_need:
        ok, fr = cap.read()
        if not ok:
            break
        crop = fr[y0:y0 + ch, x0:x0 + cw]
        frames.append(cv2.resize(crop, (W, H), interpolation=cv2.INTER_LANCZOS4))
    cap.release()
    return frames


def alpha_draw(frame_bgr: np.ndarray, draw_fn) -> np.ndarray:
    pil_im = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    draw_fn(dr)
    comp = Image.alpha_composite(pil_im, ov).convert("RGB")
    return cv2.cvtColor(np.array(comp), cv2.COLOR_RGB2BGR)


def overlay_zero_g_callouts(frame_bgr: np.ndarray, f_idx: int, tracks: dict) -> np.ndarray:
    """Pixel-locked Samsung/Apple 3D-tracked floating hairline labels during the Zero-G Exploded Ballet!"""
    u = (f_idx - 120) / 191.0  # 0..1 across 8.0s
    pts = tracks.get(str(f_idx), {})
    if not pts or u < 0.14 or u > 0.80:
        return frame_bgr

    # (part_key, t0, t1, side, target_y_px, title, sub)
    specs = [
        ("heatsink", 0.16, 0.76, "L", 170, "CNC TITANIUM HEATSINK",   "Passive Thermal Spine"),
        ("edge_ai",  0.22, 0.76, "L", 370, "ONBOARD EDGE AI CORE",    "DAgger Neural Pilot · Zero GPS"),
        ("ducts",    0.30, 0.76, "L", 615, "PA12-CF DUCTED ARMOR",    "152.9 mm Impact-Safe Shrouds"),
        ("battery",  0.36, 0.76, "L", 830, "233.3 g  SUB-250 g",      "3S High-Discharge LiPo"),
        ("flir",     0.20, 0.76, "R", 240, "FLIR LEPTON 3.5 LWIR",    "36.5°C Radiometric Thermal"),
        ("optics",   0.28, 0.76, "R", 470, "SONY IMX219 OPTICS",      "Fine-Tuned YOLOv8 Vision"),
        ("canopy",   0.34, 0.76, "R", 710, "360° STATUS HALO",        "Cyan Search · Red/White SOS"),
    ]

    def paint(dr):
        for key, t0, t1, side, ty, title, sub in specs:
            if key not in pts or u < t0 or u > t1:
                continue
            al = min(ease((u - t0) / 0.08), ease((t1 - u) / 0.08))
            if al < 0.02:
                continue
            ax = int(np.clip(pts[key][0] * W, 380, W - 380))
            ay = int(np.clip(pts[key][1] * H, 100, H - 100))
            ex = 420 if side == "L" else W - 420
            ey = ty

            p_l = ease((u - t0) / 0.07)
            mx = int(ax + (ex - ax) * p_l)
            my = int(ay + (ey - ay) * p_l)

            c_dot  = (90, 225, 255, int(235 * al))
            c_line = (120, 210, 240, int(155 * al))
            c_wht  = (248, 251, 255, int(245 * al))
            c_sub  = (165, 195, 215, int(205 * al))

            dr.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=c_dot)
            dr.ellipse([ax - 9, ay - 9, ax + 9, ay + 9], outline=(90, 225, 255, int(90 * al)), width=1)
            dr.line([(ax, ay), (mx, my)], fill=c_line, width=1)

            if p_l > 0.70:
                tx_end = 90 if side == "L" else W - 90
                dr.line([(ex, ey), (tx_end, ey)], fill=c_line, width=1)
                if side == "L":
                    dr.text((92, ey - 28), title, font=F_CALL, fill=c_wht)
                    dr.text((92, ey + 6),  sub,   font=F_CALL_SUB, fill=c_sub)
                else:
                    bw = dr.textbbox((0, 0), title, font=F_CALL)[2]
                    bs = dr.textbbox((0, 0), sub,   font=F_CALL_SUB)[2]
                    dr.text((W - 92 - bw, ey - 28), title, font=F_CALL, fill=c_wht)
                    dr.text((W - 92 - bs, ey + 6),  sub,   font=F_CALL_SUB, fill=c_sub)

    return alpha_draw(frame_bgr, paint)


_GRID_YY, _GRID_XX = np.mgrid[0:H, 0:W].astype(np.float32)


def composite_kibo_3p(bg_bgr: np.ndarray, fg_bgra: np.ndarray, info: dict, act: str, frame_idx: int) -> np.ndarray:
    """
    Hollywood VFX Third-Person Chase Compositor for Acts 4, 5, and 6:
      - Volumetric twin white LED searchlight cones anchored to exact 3D-projected LED emitters
      - Scene-matched atmospheric haze & dynamic 35mm cinema sensor grain match
      - Physical background light-wrap onto silhouette edges (fire/mist edge wrap)
      - Additive optical bloom around the 360-degree cyan status halo
    """
    bg = bg_bgr.astype(np.float32) / 255.0
    fg_c = fg_bgra[:, :, :3].astype(np.float32) / 255.0
    a = (fg_bgra[:, :, 3].astype(np.float32) / 255.0)[:, :, None]

    # 1. Volumetric Twin Forward Searchlight Cones projecting from LEDs into dark scene ahead
    beam_layer = np.zeros((H, W), dtype=np.float32)
    for lk, ak in (("led_l", "aim_l"), ("led_r", "aim_r")):
        lx, ly = info[lk][0] * W, info[lk][1] * H
        ax, ay = info[ak][0] * W, info[ak][1] * H
        dx, dy = ax - lx, ay - ly
        L = max(1.0, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        p0 = (int(lx + nx * 10),  int(ly + ny * 10))
        p1 = (int(lx - nx * 10),  int(ly - ny * 10))
        p2 = (int(ax - nx * 120), int(ay - ny * 120))
        p3 = (int(ax + nx * 120), int(ay + ny * 120))
        poly = np.zeros((H, W), dtype=np.float32)
        cv2.fillConvexPoly(poly, np.array([p0, p1, p2, p3], dtype=np.int32), 1.0)
        dist = ((_GRID_XX - lx) ** 2 + (_GRID_YY - ly) ** 2) ** 0.5
        falloff = np.exp(-dist / (L * 0.70)) * np.clip(1.0 - dist / (L * 1.15), 0.0, 1.0)
        beam_layer += poly * falloff
    beam_layer = cv2.GaussianBlur(beam_layer, (91, 91), 0)

    if act == "act4":
        b_tint = np.array([[[1.0, 0.94, 0.86]]], dtype=np.float32) * 0.24
        amb_tint = np.array([[[0.20, 0.16, 0.11]]], dtype=np.float32)
        haze_w = 0.08
    elif act == "act5":
        b_tint = np.array([[[1.0, 0.96, 0.90]]], dtype=np.float32) * 0.34
        amb_tint = np.array([[[0.14, 0.12, 0.10]]], dtype=np.float32)
        haze_w = 0.09
    else:
        b_tint = np.array([[[0.85, 0.91, 1.00]]], dtype=np.float32) * 0.26
        amb_tint = np.array([[[0.07, 0.13, 0.24]]], dtype=np.float32)
        haze_w = 0.11

    bg = np.clip(bg + beam_layer[:, :, None] * b_tint, 0.0, 1.0)

    # 2. Match drone atmospheric haze + dynamic per-frame cinema sensor grain
    fg_graded = fg_c * (1.0 - haze_w) + amb_tint * haze_w
    rng = np.random.default_rng(1000 + frame_idx)
    grain = rng.normal(0.0, 0.011, (H, W, 1)).astype(np.float32)
    fg_graded = np.clip(fg_graded + grain, 0.0, 1.0)

    # 3. Optical bloom around cyan 360-degree status halo
    cyan_mask = np.clip((fg_c[:, :, 0] - fg_c[:, :, 2]) * 1.4, 0.0, 1.0) * a[:, :, 0]
    cyan_bloom = cv2.GaussianBlur(cyan_mask, (45, 45), 0)

    # 4. Physical background light-wrap onto silhouette edges (fire/mist edge wrap)
    a_blur = cv2.GaussianBlur(a[:, :, 0], (25, 25), 0)
    edge_wrap = np.clip(a[:, :, 0] * (1.0 - np.clip(a_blur * 1.35 - 0.35, 0.0, 1.0)), 0.0, 1.0)[:, :, None]
    bg_blur = cv2.GaussianBlur(bg, (41, 41), 0)
    fg_wrapped = np.clip(fg_graded + bg_blur * edge_wrap * 0.34, 0.0, 1.0)

    comp = bg * (1.0 - a) + fg_wrapped * a
    comp = np.clip(comp + cyan_bloom[:, :, None] * np.array([[[1.0, 0.84, 0.20]]], dtype=np.float32) * 0.45, 0.0, 1.0)
    return (comp * 255.0).astype(np.uint8)


def overlay_minimal_monolith(frame_bgr: np.ndarray, big_word: str, sub_word: str, u: float, corner: str = "BL") -> np.ndarray:
    """Apple/Samsung minimalist floating negative-space typography (NO black bars, NO long sentences!)."""
    al = min(ease((u - 0.14) / 0.16), ease((0.86 - u) / 0.16))
    if al < 0.02:
        return frame_bgr

    def paint(dr):
        # Subtle viewfinder corner hairlines (pure Skydio/DJI commercial feel!)
        lc = (220, 240, 255, int(70 * al))
        m, L = 44, 24
        for cx, cy, dx, dy in [(m, m, L, L), (W - m, m, -L, L), (m, H - m, L, -L), (W - m, H - m, -L, -L)]:
            dr.line([(cx, cy), (cx + dx, cy)], fill=lc, width=1)
            dr.line([(cx, cy), (cx, cy + dy)], fill=lc, width=1)

        if corner == "BL":
            x, y = 78, H - 175
        else:
            bw = dr.textbbox((0, 0), big_word, font=F_STAT_BIG)[2]
            x, y = W - 78 - bw, H - 175

        # Crisp drop shadow for effortless legibility over bright/dark cinema frames
        dr.text((x + 2, y + 2), big_word, font=F_STAT_BIG, fill=(0, 0, 0, int(130 * al)))
        dr.text((x, y),         big_word, font=F_STAT_BIG, fill=(248, 252, 255, int(242 * al)))
        dr.text((x + 4, y + 74), sub_word, font=F_TITLE,    fill=(125, 222, 252, int(225 * al)))

    return alpha_draw(frame_bgr, paint)


def apply_flir_thermal_scanline_wipe(frame_bgr: np.ndarray, u: float) -> np.ndarray:
    """
    Signature Skydio / Hollywood Radiometric FLIR Lepton 3.5 LWIR Thermal Wipe on Act 7 (Unconscious Victim):
      - u in [0.00..0.28]: pure hushed dark cinema RGB
      - u in [0.28..0.68]: razor-thin glowing cyan laser scanline sweeps left -> right transforming the scene
                           into authentic Ironbow FLIR (cold concrete = deep indigo-violet, warm unconscious
                           human body in center-lower midground = glowing 36.5C golden-amber-white!)
      - u in [0.68..1.00]: crisp minimal 36.5C thermal reticle silently locks onto the human signature!
    """
    if u < 0.28:
        return frame_bgr

    # Build authentic Ironbow radiometric thermal mapping of this live-action frame
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    b_c, g_c, r_c = cv2.split(frame_bgr.astype(np.float32) / 255.0)
    # Warmth prior: warm beige sweater/skin hues in center midground (unconscious person on rubble!) + subtle background embers
    warm_chroma = np.clip((r_c - b_c) * 1.8 + (g_c - b_c) * 0.4, 0.0, 1.0)
    # Soft spatial focus mask around the unconscious person lying center-bottom-mid (x ~ 0.45, y ~ 0.66)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    body_roi = np.exp(-(((xx / W - 0.44) / 0.16) ** 2 + ((yy / H - 0.68) / 0.26) ** 2))
    # Combine luminance + warm tone + body ROI so the unconscious person glows vivid 36.5C while concrete stays cold navy/violet!
    heat = np.clip(gray * 0.34 + warm_chroma * body_roi * 1.45 + (gray * body_roi * 0.58), 0.0, 1.0)
    heat = cv2.GaussianBlur(heat, (7, 7), 0)

    # Authentic FLIR Ironbow Palette (0.0 midnight navy -> 0.35 deep purple -> 0.62 crimson -> 0.82 amber-gold -> 1.0 hot white)
    h8 = np.clip(heat * 255.0, 0, 255).astype(np.uint8)
    thm_bgr = cv2.applyColorMap(h8, cv2.COLORMAP_INFERNO)
    # Shift cold end toward authentic FLIR deep midnight-blue/indigo
    thm_f = thm_bgr.astype(np.float32)
    cold = (1.0 - heat)[:, :, None]
    thm_f[:, :, 0] = np.clip(thm_f[:, :, 0] + cold[:, :, 0] * 48.0, 0, 255)
    thm_f[:, :, 2] = np.clip(thm_f[:, :, 2] * (0.65 + 0.35 * heat), 0, 255)
    thm_bgr = thm_f.astype(np.uint8)

    scan_u = ease((u - 0.28) / 0.38)
    scan_x = int(scan_u * (W + 80)) - 40

    out = frame_bgr.copy()
    if scan_x > 0:
        sx = min(W, scan_x)
        # Blend 82% thermal + 18% crisp structural edges so rubble stays razor-sharp & filmic!
        out[:, :sx] = cv2.addWeighted(thm_bgr[:, :sx], 0.84, frame_bgr[:, :sx], 0.16, 0)

    # Glowing vertical LWIR scanline bar while sweeping
    if 0 < scan_x < W - 4:
        x_a, x_b = max(0, scan_x - 28), min(W, scan_x + 28)
        glow_w = np.exp(-((np.arange(x_a, x_b, dtype=np.float32) - scan_x) / 9.0) ** 2)[None, :, None]
        cyan = np.array([[[255.0, 225.0, 80.0]]], dtype=np.float32)  # BGR cyan
        out[:, x_a:x_b] = np.clip(out[:, x_a:x_b].astype(np.float32) + cyan * glow_w * 0.85, 0, 255).astype(np.uint8)
        out[:, max(0, scan_x - 1):min(W, scan_x + 2)] = (255, 245, 200)

    # Minimalist Skydio/Apple 36.5C Lock Reticle once scan passes the survivor!
    if u > 0.56:
        la = ease((u - 0.56) / 0.12)
        # Smooth bracket tightening onto the unconscious victim center
        shrink = int((1.0 - ease((u - 0.56) / 0.18)) * 42)
        bx1, by1, bx2, by2 = 665 - shrink, 455 - shrink, 975 + shrink, 995 + shrink
        def paint_lock(dr):
            c_gold = (255, 195, 70, int(230 * la))
            c_wht  = (248, 252, 255, int(240 * la))
            L = 30
            for (x0, y0, dx, dy) in [(bx1, by1, L, L), (bx2, by1, -L, L), (bx1, by2, L, -L), (bx2, by2, -L, -L)]:
                dr.line([(x0, y0), (x0 + dx, y0)], fill=c_gold, width=2)
                dr.line([(x0, y0), (x0, y0 + dy)], fill=c_gold, width=2)
            # Clean tiny thermal telemetry tag next to bracket
            dr.rectangle([bx2 + 16, by1, bx2 + 285, by1 + 64], fill=(8, 14, 22, int(185 * la)), outline=(255, 190, 65, int(170 * la)), width=1)
            dr.text((bx2 + 28, by1 + 10), "36.5°C  THERMAL LOCK", font=F_HUD, fill=c_gold)
            dr.text((bx2 + 28, by1 + 36), "3D PIN BEAMED · LORA", font=F_HUD, fill=c_wht)
        out = alpha_draw(out, paint_lock)

    return out


# ================= AUDIO SYNTHESIS & MASTERING HELPERS =================
def extract_mp4_audio_f32(mp4_path: str, start_s: float = 0.0, dur_s: float = 8.0) -> np.ndarray:
    cmd = [FFMPEG, "-v", "error", "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
           "-i", mp4_path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def load_wav_stereo(path: str) -> np.ndarray:
    cmd = [FFMPEG, "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def norm_rms(sig: np.ndarray, target: float = 0.14) -> np.ndarray:
    rms = float(np.sqrt(np.mean(sig ** 2)) + 1e-6)
    return sig * min(2.4, target / rms)


def pitch_resample(sig: np.ndarray, rate: float) -> np.ndarray:
    n_out = max(16, int(len(sig) / rate))
    xs = np.linspace(0, len(sig) - 1, n_out)
    base = np.arange(len(sig))
    return np.stack([np.interp(xs, base, sig[:, 0]), np.interp(xs, base, sig[:, 1])], axis=1).astype(np.float32)


def add_audio(mix: np.ndarray, start_s: float, clip: np.ndarray, gain: float = 1.0, fade_in: float = 0.05, fade_out: float = 0.10):
    i0 = int(start_s * SR)
    if i0 >= len(mix) or len(clip) == 0:
        return
    c = clip.copy() * gain
    fi = min(int(fade_in * SR), len(c) // 2)
    fo = min(int(fade_out * SR), len(c) // 2)
    if fi > 0:
        c[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        c[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    i1 = min(len(mix), i0 + len(c))
    if i1 > i0:
        mix[i0:i1] += c[:i1 - i0]


def make_zero_g_score(dur_s: float, f0: float = 46.25) -> np.ndarray:
    """Minimalist Apple/Samsung warm analog sub-bass drone + airy fifth shimmer (zero cheesy synth!)."""
    n = int(dur_s * SR)
    t = np.linspace(0.0, dur_s, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * np.clip(t / dur_s, 0.0, 1.0))) ** 0.55
    pulse = 0.84 + 0.16 * np.sin(2.0 * np.pi * 0.45 * t)
    s = (
        0.54 * np.sin(2.0 * np.pi * f0 * t)
        + 0.28 * np.sin(2.0 * np.pi * (f0 * 1.5) * t + 0.4)
        + 0.14 * np.sin(2.0 * np.pi * (f0 * 2.0) * t + 1.2)
        + 0.06 * np.sin(2.0 * np.pi * (f0 * 3.0) * t + 0.8)
    ) * env * pulse
    s_r = np.roll(s, 110) * 0.97
    return np.stack([s, s_r], axis=1).astype(np.float32)


def make_titanium_click(pitch: float = 1800.0) -> np.ndarray:
    """Crisp Apple/Samsung tactile precision metallic click for floating CAD parts."""
    n = int(0.045 * SR)
    t = np.linspace(0.0, 0.045, n, dtype=np.float32)
    sig = (0.65 * np.sin(2.0 * np.pi * pitch * t) + 0.35 * np.sin(2.0 * np.pi * pitch * 2.35 * t)) * np.exp(-t * 145.0)
    return np.stack([sig, sig], axis=1).astype(np.float32)


def make_magnetic_snap_impact() -> np.ndarray:
    """Tactile metallic double-CLACK + deep sub-bass resonance right when all 15 parts magnetically snap-lock!"""
    n = int(1.6 * SR)
    t = np.linspace(0.0, 1.6, n, dtype=np.float32)
    freq = 76.0 * np.exp(-t * 2.2) + 34.0
    sub = np.sin(2.0 * np.pi * np.cumsum(freq) / SR) * np.minimum(1.0, t / 0.008) * np.exp(-t * 2.3)
    clack1 = (np.sin(2.0 * np.pi * 1450.0 * t) + 0.6 * np.sin(2.0 * np.pi * 3100.0 * t)) * np.exp(-t * 110.0)
    t2 = np.maximum(0.0, t - 0.032)
    clack2 = (t >= 0.032) * (np.sin(2.0 * np.pi * 2200.0 * t2) + 0.5 * np.sin(2.0 * np.pi * 4100.0 * t2)) * np.exp(-t2 * 150.0)
    sig = 0.78 * sub + 0.42 * clack1 + 0.35 * clack2
    return np.stack([sig, sig], axis=1).astype(np.float32)


def make_thermal_scan_sweep(dur_s: float = 1.8) -> np.ndarray:
    """Sleek hushed sci-fi LWIR laser sweep + soft harmonic lock chime."""
    n = int(dur_s * SR)
    t = np.linspace(0.0, dur_s, n, dtype=np.float32)
    f = 340.0 + 920.0 * (t / dur_s)
    env = np.maximum(0.0, np.sin(np.pi * np.clip(t / dur_s, 0.0, 1.0))) ** 0.8
    sw = 0.25 * np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env
    # Soft dual-tone crystal lock chime near end
    tl = np.maximum(0.0, t - (dur_s - 0.55))
    ch = (t >= dur_s - 0.55) * (0.40 * np.sin(2.0 * np.pi * 1046.5 * tl) + 0.28 * np.sin(2.0 * np.pi * 1568.0 * tl)) * np.exp(-tl * 5.5)
    sig = sw + ch
    return np.stack([sig, np.roll(sig, 24)], axis=1).astype(np.float32)


def main():
    t0 = time.time()
    print("[FLAGSHIP v2] Loading 480x 1080p Cycles OptiX Zero-G frames + 4x 1080p Pure-FPV Veo 3.1 clips...", flush=True)
    with open(TRACK_JS, "r") as jf:
        tracks = json.load(jf)
    with open(LED3P_JS, "r") as jf:
        led_tracks_3p = json.load(jf)

    s1_void   = read_cycles_range(0, 120)     # 5.0s
    s2_zerog  = read_cycles_range(120, 312)   # 8.0s
    s3_macro  = read_cycles_range(312, 396)   # 3.5s
    s4_finale = read_cycles_range(396, 480)   # 3.5s

    fpv_a = read_veo_clean(os.path.join(FPV_DIR, "fpv_a_breach.mp4"),   start_s=0.1, dur_s=6.5, crop_zoom=1.08)
    fpv_b = read_veo_clean(os.path.join(FPV_DIR, "fpv_b_interior.mp4"), start_s=0.2, dur_s=6.5, crop_zoom=1.08)
    fpv_c = read_veo_clean(os.path.join(FPV_DIR, "fpv_c_fire.mp4"),     start_s=0.2, dur_s=6.3, crop_zoom=1.08)
    # Trim Clip D strictly to 2.8s..7.8s -> 100% ZERO firefighters, ONLY lone unconscious person on rubble!
    fpv_d = read_veo_clean(os.path.join(FPV_DIR, "fpv_d_victim.mp4"),   start_s=2.85, dur_s=5.0, crop_zoom=1.08)

    # Decorate each act cleanly (ZERO black bars, ZERO PowerPoint subtitles!)
    print("[FLAGSHIP v2] Applying pixel-locked 3D Zero-G callouts, minimal monolith typography & FLIR LWIR scanline wipe...", flush=True)

    act1 = []
    for i, fr in enumerate(s1_void):
        u = i / float(len(s1_void) - 1)
        im = fr.copy()
        if u < 0.14:
            im = (im.astype(np.float32) * ease(u / 0.14)).astype(np.uint8)
        al = min(ease((u - 0.32) / 0.18), ease((0.92 - u) / 0.14))
        if al > 0.02:
            def p1(dr, a=al):
                txt = "K I B O  -  1 7 0"
                bw = dr.textbbox((0, 0), txt, font=F_MONO_BIG)[2]
                dr.text(((W - bw) // 2, 86), txt, font=F_MONO_BIG, fill=(246, 250, 255, int(235 * a)))
            im = alpha_draw(im, p1)
        act1.append(im)

    act2 = [overlay_zero_g_callouts(fr, 120 + i, tracks) for i, fr in enumerate(s2_zerog)]
    act3 = list(s3_macro)

    def build_3p_act(veo_frames, act_key, big_w, sub_w):
        act_dir = os.path.join(VFX3P_DIR, act_key)
        tr = led_tracks_3p[act_key]
        max_k = max(int(k) for k in tr.keys())
        out = []
        n = len(veo_frames)
        for i, fr in enumerate(veo_frames):
            ki = min(i, max_k)
            fg = cv2.imread(os.path.join(act_dir, f"f_{ki:04d}.png"), cv2.IMREAD_UNCHANGED)
            if fg is None:
                raise RuntimeError(f"Missing 3P VFX RGBA frame {act_key}/f_{ki:04d}.png")
            comp = composite_kibo_3p(fr, fg, tr[str(ki)], act_key, i)
            out.append(overlay_minimal_monolith(comp, big_w, sub_w, i / float(n - 1), "BL"))
        return out

    print("[FLAGSHIP v2] Compositing Third-Person Chase KIBO-170 VFX over Acts 4, 5, and 6...", flush=True)
    act4 = build_3p_act(fpv_a, "act4", "152.9 mm", "CONFINED-SPACE BREACH")
    act5 = build_3p_act(fpv_b, "act5", "ZERO GPS",  "REAL-TIME 3D SLAM")
    act6 = build_3p_act(fpv_c, "act6", "EDGE AI",   "AUTONOMOUS OBSTACLE & FIRE AVOIDANCE")
    act7 = [apply_flir_thermal_scanline_wipe(fr, i / float(len(fpv_d) - 1)) for i, fr in enumerate(fpv_d)]

    act8 = []
    # Extend last frame gently for a serene 4.8s monumental finale lockup
    fin_frames = s4_finale + [s4_finale[-1]] * 30
    for i, fr in enumerate(fin_frames):
        u = i / float(len(fin_frames) - 1)
        dim = 1.0 - 0.72 * ease((u - 0.25) / 0.40)
        im = (fr.astype(np.float32) * dim).astype(np.uint8)
        al = ease((u - 0.26) / 0.24)
        fo = 1.0 - ease((u - 0.86) / 0.14)
        a_tot = al * fo
        if a_tot > 0.01:
            def p8(dr, a=a_tot, uu=u):
                t1 = "K I B O  -  1 7 0"
                t2 = "233.3 g   ·   FLIR 36.5°C   ·   ONBOARD EDGE AI"
                b1 = dr.textbbox((0, 0), t1, font=F_MONO_BIG)
                b2 = dr.textbbox((0, 0), t2, font=F_TITLE)
                dr.text(((W - (b1[2] - b1[0])) // 2, 410), t1, font=F_MONO_BIG, fill=(252, 254, 255, int(255 * a)))
                lw = int(260 * ease((uu - 0.34) / 0.22))
                dr.line([(W // 2 - lw, 535), (W // 2 + lw, 535)], fill=(65, 220, 255, int(230 * a)), width=2)
                dr.text(((W - (b2[2] - b2[0])) // 2, 565), t2, font=F_TITLE, fill=(170, 222, 245, int(225 * a)))
            im = alpha_draw(im, p8)
        if fo < 0.999:
            im = (im.astype(np.float32) * fo).astype(np.uint8)
        act8.append(im)

    acts = [
        (act1, 0),
        (act2, 8),   # Fluid dissolve from void silhouette into Zero-G Exploded Ballet
        (act3, 5),   # Crisp cut right after Magnetic Snap into Macro Optics & Rotor Ignition
        (act4, 5),   # Velocity match-cut from spinning rotor straight into FPV Wall Breach!
        (act5, 7),   # Smooth dissolve into flooded sparking interior
        (act6, 7),   # Smooth dissolve into fire hazard bypass
        (act7, 8),   # Hushed dissolve into unconscious victim + FLIR 36.5C LWIR scanline wipe
        (act8, 10),  # Monumental dissolve into Zero-G SOS Hero & KIBO-170 brand lockup
    ]

    timeline = []
    act_starts_s = []
    for idx, (clip, xf) in enumerate(acts):
        if idx == 0 or xf <= 0:
            act_starts_s.append(len(timeline) / FPS)
            timeline.extend(clip)
        else:
            xf = min(xf, len(timeline), len(clip))
            act_starts_s.append((len(timeline) - xf) / FPS)
            tail = timeline[-xf:]
            timeline = timeline[:-xf]
            for k in range(xf):
                w = ease((k + 1) / (xf + 1))
                timeline.append(cv2.addWeighted(tail[k], 1.0 - w, clip[k], w, 0))
            timeline.extend(clip[xf:])

    total_frames = len(timeline)
    total_dur = total_frames / FPS
    print(f"[FLAGSHIP v2] Timeline ready: {total_frames} frames ({total_dur:.2f}s @ {FPS}fps)!", flush=True)

    # Save QA frames across every act for visual verification!
    for idx, st_s in enumerate(act_starts_s):
        off = 3.6 if idx == 1 else (3.4 if idx == 6 else (3.2 if idx == 7 else 2.2))
        fi = min(total_frames - 1, int((st_s + off) * FPS))
        cv2.imwrite(os.path.join(QA_DIR, f"v2_act{idx+1}_qa.jpg"), cv2.resize(timeline[fi], (960, 540)))

    # ================= MASTER 48kHz STEREO FLAGSHIP SOUND DESIGN =================
    print("[FLAGSHIP v2] Mastering 48kHz stereo sound design (Zero-G Score + Tactile Magnetic Snap + Native Veo FPV Foley + FLIR Sweep)...", flush=True)
    mix = np.zeros((int((total_dur + 0.6) * SR), 2), dtype=np.float32)

    sfx_zub   = load_wav_stereo(os.path.join(SFX_DIR, "SFX_PropZub_Single.wav"))
    sfx_hover = load_wav_stereo(os.path.join(SFX_DIR, "SFX_DuctedHover.wav"))
    sfx_arm   = load_wav_stereo(os.path.join(SFX_DIR, "SFX_ArmChirp.wav"))

    # Act 1 & 2: Deep minimalist Zero-G harmonic score + tactile titanium micro-clicks + MAGNETIC SNAP IMPACT!
    add_audio(mix, act_starts_s[0] + 0.1, make_zero_g_score(13.2, 46.25), gain=0.26, fade_in=1.0, fade_out=0.8)
    for dt_c, pitch in [(1.3, 1900), (1.7, 2250), (2.2, 1650), (2.7, 2500), (3.1, 2050)]:
        add_audio(mix, act_starts_s[1] + dt_c, make_titanium_click(pitch), gain=0.45, fade_in=0.002, fade_out=0.01)
    # Exact frame of magnetic snap lock (u = 0.91 of 8.0s = +7.25s into Act 2!)
    add_audio(mix, act_starts_s[1] + 7.22, make_magnetic_snap_impact(), gain=0.72, fade_in=0.002, fade_out=0.25)

    # Act 3 (Macro Optics & Rotor Ignition): Arm chirp + slow ZUB... ZUB... -> ducted hover spool into Act 4!
    t3 = act_starts_s[2]
    add_audio(mix, t3 + 0.15, sfx_arm, gain=0.35, fade_in=0.01, fade_out=0.08)
    zub_ts = [1.45, 1.92, 2.28, 2.56, 2.78, 2.96, 3.10, 3.22, 3.33]
    for ki, zt in enumerate(zub_ts):
        uz = ki / float(len(zub_ts) - 1)
        zp = pitch_resample(sfx_zub, 0.80 + 0.95 * (uz ** 1.25))
        add_audio(mix, t3 + zt, zp, gain=0.52 + 0.30 * uz, fade_in=0.004, fade_out=0.02)
    hov2 = np.tile(sfx_hover, (2, 1))[:int(2.2 * SR)]
    add_audio(mix, t3 + 2.1, hov2, gain=0.36, fade_in=0.9, fade_out=0.5)

    # Acts 4, 5, 6, 7: 100% Native 48kHz Veo 3.1 cinema rain / rebar / waterfall / fire / quiet ambience!
    a_fa = norm_rms(extract_mp4_audio_f32(os.path.join(FPV_DIR, "fpv_a_breach.mp4"),   0.1, 6.6), 0.16)
    a_fb = norm_rms(extract_mp4_audio_f32(os.path.join(FPV_DIR, "fpv_b_interior.mp4"), 0.2, 6.6), 0.16)
    a_fc = norm_rms(extract_mp4_audio_f32(os.path.join(FPV_DIR, "fpv_c_fire.mp4"),     0.2, 6.4), 0.16)
    a_fd = norm_rms(extract_mp4_audio_f32(os.path.join(FPV_DIR, "fpv_d_victim.mp4"),   2.85, 5.1), 0.12)

    add_audio(mix, act_starts_s[3], a_fa, gain=1.02, fade_in=0.30, fade_out=0.40)
    add_audio(mix, act_starts_s[4], a_fb, gain=1.02, fade_in=0.35, fade_out=0.40)
    add_audio(mix, act_starts_s[5], a_fc, gain=1.02, fade_in=0.35, fade_out=0.45)
    add_audio(mix, act_starts_s[6], a_fd, gain=0.92, fade_in=0.35, fade_out=0.55)
    # Subtle ducted micro-drone acoustic presence during FPV flights
    add_audio(mix, act_starts_s[3], np.tile(sfx_hover, (8, 1))[:int(19.0 * SR)], gain=0.14, fade_in=0.4, fade_out=1.2)
    # Sleek LWIR FLIR laser scanline sweep + clean crystal lock chime in Act 7!
    add_audio(mix, act_starts_s[6] + 1.40, make_thermal_scan_sweep(2.0), gain=0.65, fade_in=0.05, fade_out=0.25)

    # Act 8 (Monumental Zero-G Brand Finale): Deep resonant dark chord + bass drop on KIBO-170 lockup!
    add_audio(mix, act_starts_s[7], make_zero_g_score(5.0, 44.0), gain=0.28, fade_in=0.5, fade_out=1.1)
    add_audio(mix, act_starts_s[7] + 1.25, make_magnetic_snap_impact(), gain=0.42, fade_in=0.01, fade_out=0.4)

    mix = mix[:int(total_dur * SR)]
    mix = np.tanh(mix * 1.15) * 0.90
    pcm16 = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(WAV_OUT, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    # ================= ENCODE FULL-BLEED 1080p BROADCAST H.264 + AAC 256k =================
    print(f"[FLAGSHIP v2] Encoding full-bleed 1080p MP4 (CRF 15, AAC 256k) -> {OUT_MP4}...", flush=True)
    cmd = [
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", WAV_OUT,
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
        "-movflags", "+faststart", "-shortest",
        OUT_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in timeline:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg encode failed: {ret}")

    shutil.copy2(OUT_MP4, ART_MP4)
    sz_mb = os.path.getsize(OUT_MP4) / (1024.0 * 1024.0)
    print(f"[FLAGSHIP v2 DONE] Saved {total_dur:.2f}s 1080p Commercial ({sz_mb:.1f} MB) -> {OUT_MP4} in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
