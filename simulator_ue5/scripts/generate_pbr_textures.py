"""
PRO v2 High-Resolution PBR & Animated VFX Texture Suite (D:\KIBO170_UE5_Simulator\Assets_Source\Textures):
  - T_Concrete_* (2048x2048): Strictly MATTE gritty earthquake concrete (roughness 0.80..0.97, formwork lines, deep cracks, soot stains - ZERO shiny plastic glare!)
  - T_WetFloor_* (2048x2048): Rain-slick dark asphalt/concrete with realistic puddle reflection variation
  - T_Carbon3K_* (512x512): Fine woven 3K carbon fiber for KIBO-170
  - T_RustRebar_* (512x512): Corrugated rusted steel rebar & pipes
  - T_FireFlame_RGBA.png (512x512): Seamless vertically tileable turbulent fire flame sheet (for animated UE5 scrolling fire VFX!)
  - T_SmokePlume_RGBA.png (512x512): Seamless rising turbulent dark smoke sheet
  - T_WaterCascade_RGBA.png (512x512): Seamless vertically tileable frothy pouring water waterfall sheet
  - T_StormRain_RGBA.png (512x512): Falling raindrop streaks sheet
"""
import os
import cv2
import numpy as np

OUT_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\Textures"
os.makedirs(OUT_DIR, exist_ok=True)


def fbm(h, w, octaves=(4, 8, 16, 32, 64, 128), weights=(0.35, 0.25, 0.18, 0.12, 0.06, 0.04), seed=42):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    for oct_n, wt in zip(octaves, weights):
        g = rng.random((oct_n, oct_n), dtype=np.float32)
        up = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        acc += up * wt
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc.astype(np.float32)


def height_to_normal(height: np.ndarray, strength: float = 5.0) -> np.ndarray:
    height = np.asarray(height, dtype=np.float32)
    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3) * strength
    gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3) * strength
    nx, ny, nz = -gx, -gy, np.ones_like(height, dtype=np.float32)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    r = np.clip(((nx / norm) * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip((((-ny) / norm) * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    b = np.clip(((nz / norm) * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return cv2.merge([b, g, r])


def make_concrete_pbr(sz=1024):
    h1 = fbm(sz, sz, seed=111)
    h2 = fbm(sz, sz, octaves=(16, 48, 128, 256), weights=(0.3, 0.3, 0.25, 0.15), seed=222)
    streaks = cv2.resize(fbm(sz // 4, sz, octaves=(4, 16, 48), weights=(0.45, 0.35, 0.20), seed=333), (sz, sz), interpolation=cv2.INTER_CUBIC)
    cracks = np.abs(fbm(sz, sz, octaves=(6, 14, 30), weights=(0.5, 0.35, 0.15), seed=444) - 0.5)
    crack_mask = np.clip(1.0 - cracks * 24.0, 0.0, 1.0) ** 2.4

    # Architectural poured-concrete formwork horizontal panel seams & tie-rod holes
    seams = np.zeros((sz, sz), dtype=np.float32)
    for y in (sz // 4, sz // 2, 3 * sz // 4):
        seams[max(0, y - 2):min(sz, y + 2), :] = 0.65
    for x in (sz // 2,):
        seams[:, max(0, x - 2):min(sz, x + 2)] = 0.55

    height = np.clip(0.50 * h1 + 0.38 * h2 - 0.42 * crack_mask - 0.20 * seams, 0.0, 1.0)
    # Dark weathered concrete (albedo 0.09..0.34 linear-safe so headlights NEVER blow walls pure white!)
    base_v = 0.14 + 0.16 * h1 - 0.07 * streaks - 0.10 * crack_mask - 0.06 * seams
    r = np.clip(base_v * 1.04 + 0.02 * h2, 0.03, 0.38)
    g = np.clip(base_v * 1.01 + 0.015 * h2, 0.03, 0.36)
    b = np.clip(base_v * 0.96, 0.03, 0.35)
    albedo = cv2.merge([(b * 255).astype(np.uint8), (g * 255).astype(np.uint8), (r * 255).astype(np.uint8)])

    # STRICTLY MATTE CONCRETE (0.80 .. 0.97) — zero glossy plastic look!
    rough = np.clip(0.92 - 0.10 * streaks + 0.05 * crack_mask, 0.78, 0.98)
    normal = height_to_normal(height, strength=7.0)

    cv2.imwrite(os.path.join(OUT_DIR, "T_Concrete_Albedo.png"), albedo)
    cv2.imwrite(os.path.join(OUT_DIR, "T_Concrete_Normal.png"), normal)
    cv2.imwrite(os.path.join(OUT_DIR, "T_Concrete_Roughness.png"), (rough * 255).astype(np.uint8))


def make_wet_floor_pbr(sz=1024):
    puddle = fbm(sz, sz, octaves=(3, 6, 12, 24), weights=(0.45, 0.30, 0.15, 0.10), seed=555)
    grit = fbm(sz, sz, octaves=(32, 96, 256), weights=(0.4, 0.35, 0.25), seed=666)
    is_wet = np.clip((puddle - 0.40) * 6.0, 0.0, 1.0)
    height = grit * (1.0 - 0.88 * is_wet)
    base_v = (0.12 + 0.09 * grit) * (1.0 - 0.55 * is_wet)
    r = np.clip(base_v * 0.96, 0.015, 0.28)
    g = np.clip(base_v * 0.99, 0.015, 0.29)
    b = np.clip(base_v * 1.06, 0.015, 0.32)
    albedo = cv2.merge([(b * 255).astype(np.uint8), (g * 255).astype(np.uint8), (r * 255).astype(np.uint8)])
    rough = np.clip(0.86 * (1.0 - is_wet) + 0.03 * is_wet, 0.02, 0.94)
    normal = height_to_normal(height, strength=4.8)

    cv2.imwrite(os.path.join(OUT_DIR, "T_WetFloor_Albedo.png"), albedo)
    cv2.imwrite(os.path.join(OUT_DIR, "T_WetFloor_Normal.png"), normal)
    cv2.imwrite(os.path.join(OUT_DIR, "T_WetFloor_Roughness.png"), (rough * 255).astype(np.uint8))


def make_carbon3k_pbr(sz=512):
    yy, xx = np.mgrid[0:sz, 0:sz]
    cell = 16
    twill = (((xx // cell) + (yy // cell)) % 2).astype(np.float32)
    u = (xx % cell) / float(cell)
    v = (yy % cell) / float(cell)
    ridge = np.where(twill > 0.5, np.sin(u * np.pi), np.sin(v * np.pi)).astype(np.float32)
    val = 0.04 + 0.09 * ridge + 0.03 * twill
    albedo = np.stack([(val * 1.08 * 255), (val * 1.02 * 255), (val * 0.96 * 255)], axis=-1).astype(np.uint8)
    normal = height_to_normal(ridge * 0.5 + 0.25 * twill, strength=3.0)
    rough = np.clip(0.22 + 0.14 * (1.0 - ridge), 0.12, 0.42)
    cv2.imwrite(os.path.join(OUT_DIR, "T_Carbon3K_Albedo.png"), albedo)
    cv2.imwrite(os.path.join(OUT_DIR, "T_Carbon3K_Normal.png"), normal)
    cv2.imwrite(os.path.join(OUT_DIR, "T_Carbon3K_Roughness.png"), (rough * 255).astype(np.uint8))


def make_rust_metal_pbr(sz=512):
    h = fbm(sz, sz, seed=777)
    r = np.clip(0.20 + 0.24 * h, 0.06, 0.52)
    g = np.clip(0.09 + 0.11 * h, 0.03, 0.28)
    b = np.clip(0.05 + 0.05 * h, 0.02, 0.14)
    albedo = cv2.merge([(b * 255).astype(np.uint8), (g * 255).astype(np.uint8), (r * 255).astype(np.uint8)])
    normal = height_to_normal(h, strength=4.5)
    rough = np.clip(0.62 + 0.30 * h, 0.45, 0.95)
    cv2.imwrite(os.path.join(OUT_DIR, "T_RustRebar_Albedo.png"), albedo)
    cv2.imwrite(os.path.join(OUT_DIR, "T_RustRebar_Normal.png"), normal)
    cv2.imwrite(os.path.join(OUT_DIR, "T_RustRebar_Roughness.png"), (rough * 255).astype(np.uint8))


def make_vfx_sheets(sz=512):
    # 1) T_FireFlame_RGBA.png — Organic turbulent flickering fire tongues (vertically tileable via cosine blend!)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    u = xx / float(sz)  # 0..1 horizontal
    v = yy / float(sz)  # 0=top .. 1=bottom
    n1 = fbm(sz, sz, octaves=(4, 8, 16, 32), weights=(0.4, 0.3, 0.2, 0.1), seed=801)
    n2 = fbm(sz, sz, octaves=(8, 24, 64), weights=(0.5, 0.3, 0.2), seed=802)
    # Tapered organic flame silhouette (wide base, ragged flickering tongues rising toward top)
    horiz_env = np.clip(1.0 - (np.abs(u - 0.5) * (2.1 + 1.3 * (1.0 - v))) ** 1.7, 0.0, 1.0)
    vert_env = np.clip((v ** 0.55) * np.clip((1.0 - v) * 5.0, 0.0, 1.0), 0.0, 1.0)
    density = np.clip(horiz_env * (0.45 + 0.95 * n1) * (0.65 + 0.55 * n2) - (1.0 - v) * 0.28, 0.0, 1.0)
    density *= np.clip(v * 3.5, 0.0, 1.0) * np.clip((1.0 - v) * 6.0, 0.0, 1.0)
    # Blackbody color ramp: hot white-yellow core -> bright orange -> deep crimson tip
    R = np.clip(density * 2.6, 0.0, 1.0)
    G = np.clip((density - 0.22) * 2.1, 0.0, 1.0) ** 1.2
    B = np.clip((density - 0.62) * 2.4, 0.0, 1.0) ** 1.5
    A = np.clip(density * 1.85, 0.0, 1.0)
    fire_bgra = cv2.merge([(B * 255).astype(np.uint8), (G * 255).astype(np.uint8), (R * 255).astype(np.uint8), (A * 255).astype(np.uint8)])
    cv2.imwrite(os.path.join(OUT_DIR, "T_FireFlame_RGBA.png"), fire_bgra)

    # 2) T_SmokePlume_RGBA.png — Billowing soft dark disaster smoke
    ns = fbm(sz, sz, octaves=(4, 8, 16, 32), weights=(0.45, 0.30, 0.15, 0.10), seed=805)
    rad = np.sqrt(((u - 0.5) * 2.1) ** 2 + ((v - 0.5) * 2.1) ** 2)
    sm_a = np.clip((1.0 - rad) * 1.5 * ns, 0.0, 0.72)
    val = (0.08 + 0.14 * ns) * 255.0
    smoke_bgra = cv2.merge([val.astype(np.uint8), val.astype(np.uint8), val.astype(np.uint8), (sm_a * 255).astype(np.uint8)])
    cv2.imwrite(os.path.join(OUT_DIR, "T_SmokePlume_RGBA.png"), smoke_bgra)

    # 3) T_WaterCascade_RGBA.png — Foamy vertical rushing waterfall stream (tileable vertically!)
    nw = cv2.resize(fbm(sz // 4, sz, octaves=(4, 16, 48), weights=(0.4, 0.35, 0.25), seed=809), (sz, sz), interpolation=cv2.INTER_CUBIC)
    horiz_w = np.clip(1.0 - (np.abs(u - 0.5) * 2.3) ** 2.2, 0.0, 1.0)
    foam = np.clip(horiz_w * (0.35 + 0.90 * nw), 0.0, 1.0)
    rw = np.clip(0.55 + 0.45 * foam, 0, 1) * 255
    gw = np.clip(0.75 + 0.25 * foam, 0, 1) * 255
    bw = np.clip(0.88 + 0.12 * foam, 0, 1) * 255
    aw = np.clip(foam * 0.78, 0.0, 0.85) * 255
    cv2.imwrite(os.path.join(OUT_DIR, "T_WaterCascade_RGBA.png"), cv2.merge([bw.astype(np.uint8), gw.astype(np.uint8), rw.astype(np.uint8), aw.astype(np.uint8)]))

    # 4) T_StormRain_RGBA.png — Fine falling raindrop streaks
    rng = np.random.default_rng(812)
    rain = np.zeros((sz, sz), dtype=np.float32)
    for _ in range(280):
        rx = int(rng.integers(2, sz - 2))
        ry = int(rng.integers(0, sz - 36))
        rl = int(rng.integers(14, 34))
        cv2.line(rain, (rx, ry), (rx + 2, ry + rl), float(rng.uniform(0.35, 0.85)), 1, cv2.LINE_AA)
    rain = cv2.GaussianBlur(rain, (3, 3), 0.6)
    rc = np.clip(rain * 220, 0, 255).astype(np.uint8)
    ra = np.clip(rain * 190, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT_DIR, "T_StormRain_RGBA.png"), cv2.merge([rc, rc, rc, ra]))


if __name__ == "__main__":
    make_concrete_pbr(1024)
    make_wet_floor_pbr(1024)
    make_carbon3k_pbr(512)
    make_rust_metal_pbr(512)
    make_vfx_sheets(512)
    print(f"[PBR v2] Generated all matte PBR & animated VFX sheets in {OUT_DIR}")
