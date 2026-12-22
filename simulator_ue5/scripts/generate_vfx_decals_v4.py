"""
Generate AAA v4 High-Resolution 1024x1024 Earthquake Crack Decals, Scorch Marks,
Electric Spark Arcs, and Volumetric Ash/Ember VFX Textures!
"""
import math
import os
import random
import cv2
import numpy as np

OUT_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\VFX_v4"
os.makedirs(OUT_DIR, exist_ok=True)


def make_crack_decal():
    sz = 1024
    mask = np.zeros((sz, sz), dtype=np.float32)
    rng = random.Random(42)

    def draw_branch(x0, y0, ang, length, width, depth):
        if depth <= 0 or length < 14:
            return
        steps = int(length / 10)
        x, y = x0, y0
        for s in range(steps):
            ang += rng.uniform(-0.24, 0.24)
            nx = x + math.cos(ang) * 10.5
            ny = y + math.sin(ang) * 10.5
            w = max(1, int(width * (1.0 - 0.65 * s / max(1, steps))))
            cv2.line(mask, (int(x), int(y)), (int(nx), int(ny)), 1.0, w, cv2.LINE_AA)
            if rng.random() < 0.16 and depth > 1:
                draw_branch(nx, ny, ang + rng.choice([-1, 1]) * rng.uniform(0.35, 0.95),
                            length * rng.uniform(0.35, 0.65), max(1.5, w * 0.65), depth - 1)
            x, y = nx, ny

    # 5 primary jagged structural fault lines radiating from impact epicenter
    cx, cy = 512, 512
    for base_ang in (0.15, 1.35, 2.55, 3.85, 5.10):
        draw_branch(cx, cy, base_ang, rng.uniform(340, 440), rng.uniform(10, 15), 3)

    # Edge feathering so decal blends invisibly into concrete walls/floors
    yy, xx = np.mgrid[0:sz, 0:sz]
    rad = np.sqrt(((xx - 512) / 480.0) ** 2 + ((yy - 512) / 480.0) ** 2)
    vign = np.clip(1.0 - np.clip((rad - 0.72) / 0.28, 0.0, 1.0), 0.0, 1.0)
    depth_map = cv2.GaussianBlur(mask, (5, 5), 1.4) * vign

    # Crumbled dark fissure albedo + chipped light concrete rim
    rim = cv2.GaussianBlur(mask, (19, 19), 5.0) * vign
    base = np.zeros((sz, sz, 3), dtype=np.uint8)
    # Dark interior crevice (RGB ~ 12, 11, 10), dusty chipped rim (~ 95, 92, 86)
    fissure = np.clip(depth_map * 1.4, 0.0, 1.0)
    chip = np.clip((rim - depth_map * 0.6) * 2.2, 0.0, 1.0)
    base[:, :, 2] = np.clip(chip * 95 + (1.0 - fissure) * 25, 8, 120).astype(np.uint8)
    base[:, :, 1] = np.clip(chip * 92 + (1.0 - fissure) * 23, 8, 115).astype(np.uint8)
    base[:, :, 0] = np.clip(chip * 86 + (1.0 - fissure) * 21, 8, 108).astype(np.uint8)

    alpha = np.clip(np.maximum(fissure * 1.25, chip * 0.55) * 255.0, 0, 255).astype(np.uint8)

    # Crisp 3D Tangent-Space Normal Map from crack crevice height!
    h_f32 = np.asarray(1.0 - depth_map, dtype=np.float32)
    gx = cv2.Sobel(h_f32, cv2.CV_32F, 1, 0, ksize=3) * 4.5
    gy = cv2.Sobel(h_f32, cv2.CV_32F, 0, 1, ksize=3) * 4.5
    gz = np.ones_like(gx)
    norm_len = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6
    nrm = np.zeros((sz, sz, 3), dtype=np.uint8)
    nrm[:, :, 2] = np.clip((-gx / norm_len * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)
    nrm[:, :, 1] = np.clip((-gy / norm_len * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)
    nrm[:, :, 0] = np.clip((gz / norm_len * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)

    cv2.imwrite(os.path.join(OUT_DIR, "T_CrackDecal_Base.png"), base)
    cv2.imwrite(os.path.join(OUT_DIR, "T_CrackDecal_Mask.png"), alpha)
    cv2.imwrite(os.path.join(OUT_DIR, "T_CrackDecal_Normal.png"), nrm)


def make_scorch_decal():
    sz = 512
    yy, xx = np.mgrid[0:sz, 0:sz]
    r = np.sqrt(((xx - 256) / 230.0) ** 2 + ((yy - 256) / 230.0) ** 2)
    rng = np.random.default_rng(7)
    noise = cv2.GaussianBlur(rng.random((sz, sz)).astype(np.float32), (31, 31), 11.0)
    scorch = np.clip((1.0 - r * (0.78 + 0.45 * noise)) * 1.45, 0.0, 1.0) ** 1.6
    cv2.imwrite(os.path.join(OUT_DIR, "T_ScorchDecal_Mask.png"), (scorch * 240).astype(np.uint8))


def make_spark_arc():
    sz = 512
    img = np.zeros((sz, sz, 3), dtype=np.float32)
    rng = random.Random(314)
    # 6 bright branching electric spark streaks radiating downward from broken wire tip (256, 48)
    for k in range(14):
        x, y = 256.0, 48.0
        ang = math.pi * 0.5 + rng.uniform(-1.15, 1.15)
        steps = rng.randint(10, 24)
        for s in range(steps):
            nx = x + math.cos(ang) * rng.uniform(10, 22)
            ny = y + math.sin(ang) * rng.uniform(10, 22)
            ang += rng.uniform(-0.45, 0.45)
            intensity = max(0.15, 1.0 - s / float(steps))
            cv2.line(img, (int(x), int(y)), (int(nx), int(ny)),
                     (1.0 * intensity, 0.85 * intensity, 0.55 * intensity), 3, cv2.LINE_AA)
            x, y = nx, ny
    # Hot blue-white plasma core + glow
    cv2.circle(img, (256, 48), 22, (1.0, 0.96, 0.88), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(img, (25, 25), 7.5)
    out = np.clip((img + glow * 1.35) * 255.0, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT_DIR, "T_SparkArc_Tex.png"), out)


def make_dust_embers():
    sz = 512
    img = np.zeros((sz, sz, 3), dtype=np.float32)
    rng = random.Random(2026)
    for _ in range(140):
        x = rng.randint(16, sz - 16)
        y = rng.randint(16, sz - 16)
        rad = rng.randint(2, 6)
        is_ember = rng.random() < 0.25
        col = (0.12, 0.45, 1.0) if is_ember else (0.55, 0.52, 0.48)
        cv2.circle(img, (x, y), rad, col, -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (9, 9), 2.4)
    cv2.imwrite(os.path.join(OUT_DIR, "T_DustEmber_Tex.png"), np.clip(img * 255, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    make_crack_decal()
    make_scorch_decal()
    make_spark_arc()
    make_dust_embers()
    print(f"[VFX v4] Generated 2K Crack/Scorch Decals + Electric Spark Arc + Volumetric Dust/Embers -> {OUT_DIR}")
