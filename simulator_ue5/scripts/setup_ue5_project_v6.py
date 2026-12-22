"""
AAA v6 UE 5.8 Masterpiece Moody Dark-Slate Photogrammetry PBR, Matte Cloth Survivors,
Extra Poly Haven 3D Disaster Props, & Filmic ACES Volumetric Lighting Setup!
"""
import glob
import os
import unreal

PH_TEX_V5 = r"D:\KIBO170_UE5_Simulator\Assets_Source\PolyHaven_v5"
PH_TEX_V6 = r"D:\KIBO170_UE5_Simulator\Assets_Source\PolyHaven_v6"
PH_MOD_DIR = r"D:\KIBO170_UE5_Simulator\Assets_Source\PolyHaven_Models"

mat_edit = unreal.MaterialEditingLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()


def import_files(paths, dest, options=None):
    tasks = []
    for fp in paths:
        if not os.path.exists(fp):
            continue
        t = unreal.AssetImportTask()
        t.filename = fp
        t.destination_path = dest
        t.automated = True
        t.replace_existing = True
        t.save = True
        if options is not None:
            t.options = options
        tasks.append(t)
    if tasks:
        asset_tools.import_asset_tasks(tasks)
        unreal.log(f"[AAA v6] Imported {len(tasks)} assets -> {dest}")


def reset_mat(name, folder="/Game/Kibo170/Materials"):
    full = f"{folder}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        mat = unreal.EditorAssetLibrary.load_asset(full)
        if isinstance(mat, unreal.Material):
            mat_edit.delete_all_material_expressions(mat)
            return mat
        unreal.EditorAssetLibrary.delete_asset(full)
    return asset_tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())


def build_pbr(mat_name, folder_uasset, prefix, uv_tile=1.4, dark_mult=0.32, rough_scale=1.1, normal_boost=2.3):
    mat = reset_mat(mat_name)
    t_diff  = unreal.EditorAssetLibrary.load_asset(f"{folder_uasset}/{prefix}_diff")
    t_nor   = unreal.EditorAssetLibrary.load_asset(f"{folder_uasset}/{prefix}_nor")
    t_rough = unreal.EditorAssetLibrary.load_asset(f"{folder_uasset}/{prefix}_rough")
    t_ao    = unreal.EditorAssetLibrary.load_asset(f"{folder_uasset}/{prefix}_ao")

    if t_nor:
        t_nor.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t_nor.set_editor_property("srgb", False)
        unreal.EditorAssetLibrary.save_loaded_asset(t_nor)
    for lin in (t_rough, t_ao):
        if lin:
            lin.set_editor_property("srgb", False)
            unreal.EditorAssetLibrary.save_loaded_asset(lin)

    uv = mat_edit.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -950, 0)
    uv.set_editor_property("u_tiling", float(uv_tile))
    uv.set_editor_property("v_tiling", float(uv_tile))

    if t_diff:
        sd = mat_edit.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -620, -240)
        sd.texture = t_diff
        mat_edit.connect_material_expressions(uv, "", sd, "UVs")
        mul_d = mat_edit.create_material_expression(mat, unreal.MaterialExpressionMultiply, -340, -240)
        mul_d.set_editor_property("const_b", float(dark_mult))
        mat_edit.connect_material_expressions(sd, "RGB", mul_d, "A")
        if t_ao:
            sao = mat_edit.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -620, -40)
            sao.texture = t_ao
            sao.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
            mat_edit.connect_material_expressions(uv, "", sao, "UVs")
            mul_ao = mat_edit.create_material_expression(mat, unreal.MaterialExpressionMultiply, -140, -180)
            mat_edit.connect_material_expressions(mul_d, "", mul_ao, "A")
            mat_edit.connect_material_expressions(sao, "R", mul_ao, "B")
            mat_edit.connect_material_property(mul_ao, "", unreal.MaterialProperty.MP_BASE_COLOR)
            mat_edit.connect_material_property(sao, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
        else:
            mat_edit.connect_material_property(mul_d, "", unreal.MaterialProperty.MP_BASE_COLOR)

    if t_rough:
        sr = mat_edit.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -620, 140)
        sr.texture = t_rough
        sr.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        mat_edit.connect_material_expressions(uv, "", sr, "UVs")
        mr = mat_edit.create_material_expression(mat, unreal.MaterialExpressionMultiply, -340, 140)
        mr.set_editor_property("const_b", float(rough_scale))
        mat_edit.connect_material_expressions(sr, "R", mr, "A")
        sat = mat_edit.create_material_expression(mat, unreal.MaterialExpressionSaturate, -160, 140)
        mat_edit.connect_material_expressions(mr, "", sat, "")
        mat_edit.connect_material_property(sat, "", unreal.MaterialProperty.MP_ROUGHNESS)

    if t_nor:
        sn = mat_edit.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -620, 340)
        sn.texture = t_nor
        sn.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mat_edit.connect_material_expressions(uv, "", sn, "UVs")
        nb = mat_edit.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -620, 520)
        nb.set_editor_property("constant", unreal.LinearColor(normal_boost, normal_boost, 1.0, 1.0))
        mn = mat_edit.create_material_expression(mat, unreal.MaterialExpressionMultiply, -340, 380)
        mat_edit.connect_material_expressions(sn, "RGB", mn, "A")
        mat_edit.connect_material_expressions(nb, "", mn, "B")
        norm = mat_edit.create_material_expression(mat, unreal.MaterialExpressionNormalize, -160, 380)
        mat_edit.connect_material_expressions(mn, "", norm, "")
        mat_edit.connect_material_property(norm, "", unreal.MaterialProperty.MP_NORMAL)

    mat_edit.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    unreal.log(f"[AAA v6] Compiled moody high-contrast 2K PBR -> {mat_name} ({prefix})")
    return mat


def upgrade_matte_skin():
    m = reset_mat("M_Surv_Skin")
    c = mat_edit.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, -60)
    c.set_editor_property("constant", unreal.LinearColor(0.36, 0.23, 0.16, 1.0))
    r = mat_edit.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 100)
    r.set_editor_property("r", 0.84)
    mat_edit.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mat_edit.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mat_edit.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)


def import_v6_props():
    fbx_opts = unreal.FbxImportUI()
    fbx_opts.import_mesh = True
    fbx_opts.import_textures = True
    fbx_opts.import_materials = True
    fbx_opts.import_as_skeletal = False
    fbx_opts.static_mesh_import_data.combine_meshes = True
    fbx_opts.static_mesh_import_data.auto_generate_collision = True
    fbx_opts.static_mesh_import_data.convert_scene_unit = True

    for pid in ["metal_trash_can", "WoodenTable_01", "industrial_caged_sconce", "concrete_road_barrier", "coast_rocks_01"]:
        sub = os.path.join(PH_MOD_DIR, pid)
        fbxs = glob.glob(os.path.join(sub, "*.fbx"))
        if fbxs:
            import_files(fbxs, f"/Game/Kibo170/PH_Props/{pid}", options=fbx_opts)


def upgrade_filmic_lighting():
    lvl_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    lvl_sub.load_level("/Game/Maps/KiboRescueLevel")
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    for act in actor_sub.get_all_level_actors():
        if isinstance(act, unreal.SkyLight):
            slc = act.light_component
            slc.set_intensity(0.24)
            slc.set_light_color(unreal.LinearColor(0.45, 0.65, 1.0, 1.0))
        elif isinstance(act, unreal.DirectionalLight):
            dlc = act.light_component
            dlc.set_intensity(1.55)
            dlc.set_light_color(unreal.LinearColor(0.48, 0.70, 1.0, 1.0))
            dlc.set_editor_property("volumetric_scattering_intensity", 6.5)
        elif isinstance(act, unreal.ExponentialHeightFog):
            fc = act.component
            fc.set_fog_density(0.048)
            fc.set_fog_inscattering_color(unreal.LinearColor(0.025, 0.045, 0.085, 1.0))
            fc.set_volumetric_fog_extinction_scale(2.5)
        elif isinstance(act, unreal.PostProcessVolume):
            s = act.get_editor_property("settings")
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.85)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.42)
            s.set_editor_property("override_scene_fringe_intensity", True)
            s.set_editor_property("scene_fringe_intensity", 0.22)
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.28)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.75)
            s.set_editor_property("override_film_slope", True)
            s.set_editor_property("film_slope", 0.96)
            s.set_editor_property("override_film_toe", True)
            s.set_editor_property("film_toe", 0.64)
            act.set_editor_property("settings", s)

    lvl_sub.save_current_level()
    unreal.log("[AAA v6] Saved cinematic dark-moody volumetric lighting + ACES PostProcessVolume!")


if __name__ == "__main__":
    import_files(sorted(glob.glob(os.path.join(PH_TEX_V6, "*.*"))), "/Game/Kibo170/PolyHaven_v6")

    # Gritty dark moody disaster palette (NO washed-out beige walls! High-contrast cracks & glossy flooded floor!)
    build_pbr("M_PH_Concrete",    "/Game/Kibo170/PolyHaven_v5", "PH_CrackedWall",    uv_tile=1.35, dark_mult=0.30, rough_scale=1.12, normal_boost=2.4)
    build_pbr("M_PH_ConcreteAlt", "/Game/Kibo170/PolyHaven_v6", "PH_DarkDirtyConc",  uv_tile=1.40, dark_mult=0.34, rough_scale=1.10, normal_boost=2.3)
    build_pbr("M_PH_Brick",       "/Game/Kibo170/PolyHaven_v6", "PH_RuinedBrick",    uv_tile=1.45, dark_mult=0.32, rough_scale=1.10, normal_boost=2.5)
    build_pbr("M_PH_WetAsphalt",  "/Game/Kibo170/PolyHaven_v5", "PH_CrackedFloor",   uv_tile=1.80, dark_mult=0.22, rough_scale=0.16, normal_boost=2.1)
    # 100% Matte woven cloth jacket + dusty denim pants (ZERO shiny plastic!)
    build_pbr("M_Surv_Jacket",    "/Game/Kibo170/PolyHaven_v6", "PH_MatteJacket",    uv_tile=4.00, dark_mult=0.24, rough_scale=1.35, normal_boost=1.8)
    build_pbr("M_Surv_Pants",     "/Game/Kibo170/PolyHaven_v5", "PH_DenimCloth",     uv_tile=4.20, dark_mult=0.28, rough_scale=1.10, normal_boost=1.7)
    upgrade_matte_skin()
    import_v6_props()
    upgrade_filmic_lighting()

    for a in unreal.EditorAssetLibrary.list_assets("/Game/Kibo170/PH_Props", recursive=True):
        obj = unreal.EditorAssetLibrary.load_asset(a)
        if isinstance(obj, unreal.StaticMesh):
            unreal.log(f"[AAA v6 PH_PROP] {a}")
    unreal.log("[AAA v6] ALL MASTERPIECE MOODY PBR + MATTE CLOTH + EXTRA 3D PROPS COMPLETE!")
