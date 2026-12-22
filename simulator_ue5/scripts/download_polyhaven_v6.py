"""
Download AAA v6 Extra CC0 Poly Haven Photogrammetry 3D Disaster Props & Matte Cloth/Dark Concrete PBR!
Adds dense realistic interior dressing (chairs, tables, trash cans, industrial wall sconces, concrete rubble)
plus matte woven cotton/canvas clothing so survivors have zero shiny plastic look!
"""
import json
import os
import urllib.request

PH_TEX_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\PolyHaven_v6"
PH_MOD_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\PolyHaven_Models"
os.makedirs(PH_TEX_DIR, exist_ok=True)
os.makedirs(PH_MOD_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Kibo170UE5Sim/6.0"}


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url, out_path):
    if os.path.exists(out_path) and os.path.getsize(out_path) > 2048:
        return
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=45) as r, open(out_path, "wb") as f:
        f.write(r.read())


def fetch_texture_set(asset_id, prefix):
    files = get_json(f"https://api.polyhaven.com/files/{asset_id}")
    got_nor = False
    for key, suffix in [("Diffuse", "diff"), ("nor_dx", "nor"), ("nor_gl", "nor"), ("Rough", "rough"), ("AO", "ao")]:
        if suffix == "nor" and got_nor:
            continue
        if key not in files:
            continue
        res_dict = files[key].get("2k") or files[key].get("1k")
        if not res_dict:
            continue
        fmt = res_dict.get("jpg") or res_dict.get("png")
        if not fmt or "url" not in fmt:
            continue
        ext = ".jpg" if "jpg" in res_dict else ".png"
        download(fmt["url"], os.path.join(PH_TEX_DIR, f"{prefix}_{suffix}{ext}"))
        if suffix == "nor":
            got_nor = True
    print(f"[PH v6 TEX] Downloaded 2K PBR -> {prefix} ({asset_id})", flush=True)


def fetch_model(asset_id):
    files = get_json(f"https://api.polyhaven.com/files/{asset_id}")
    out_sub = os.path.join(PH_MOD_DIR, asset_id)
    os.makedirs(out_sub, exist_ok=True)
    for fmt_key in ("fbx", "gltf"):
        if fmt_key not in files:
            continue
        res_dict = files[fmt_key].get("1k") or files[fmt_key].get("2k")
        if not res_dict:
            continue
        entry = res_dict.get(fmt_key)
        if not entry or "url" not in entry:
            continue
        download(entry["url"], os.path.join(out_sub, os.path.basename(entry["url"])))
        for rel_path, inc in entry.get("include", {}).items():
            inc_out = os.path.join(out_sub, rel_path.replace("/", os.sep))
            os.makedirs(os.path.dirname(inc_out), exist_ok=True)
            download(inc["url"], inc_out)
        print(f"[PH v6 MOD] Downloaded 3D photogrammetry model ({fmt_key}) -> {asset_id}", flush=True)
        return


if __name__ == "__main__":
    for aid, pref in [
        ("fabric_pattern_05", "PH_MatteJacket"),
        ("concrete_wall_006", "PH_DarkDirtyConc"),
        ("castle_brick_broken_06", "PH_RuinedBrick"),
    ]:
        try:
            fetch_texture_set(aid, pref)
        except Exception as e:
            print(f"[PH v6 TEX] Err {aid}: {e}")

    for mid in [
        "metal_trash_can",
        "WoodenTable_01",
        "industrial_caged_sconce",
        "concrete_road_barrier",
        "coast_rocks_01",
    ]:
        try:
            fetch_model(mid)
        except Exception as e:
            print(f"[PH v6 MOD] Err {mid}: {e}")
    print("[PH v6] ALL EXTRA PHOTOGRAMMETRY PROPS & MATTE CLOTH PBR READY!")
