import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';

// ================= BILINGUAL EN / 日本語 DICTIONARY =================
const I18N = {
  en: {
    page_title: 'KIBO-170 — Sub-250g Autonomous Disaster Rescue UAV & UE 5.8 AI Simulator',
    nav_film: 'Film',
    nav_download: 'Download Simulator',
    nav_cad: '3D CAD',
    nav_mission: 'Mission',
    nav_specs: 'Specs & BOM',
    nav_ai: 'Edge AI',
    nav_github: 'GitHub Repo',
    hero_pill: 'OPEN-SOURCE DISASTER ROBOTICS · MIT LICENSE · v1.0',
    hero_sub: 'Sub-250g (<code>233.3 g</code>) enclosed-duct autonomous disaster search &amp; rescue micro-UAV. Threads <strong>200 mm</strong> rubble fractures with <strong>Zero GPS</strong>, onboard <strong>DAgger Edge-AI</strong>, and <strong>36.5°C FLIR Lepton 3.5</strong> radiometric thermal fusion.',
    cta_download: 'Download Windows Simulator (v1.0)',
    cta_film: 'Watch Flagship Film',
    cta_cad: 'Inspect Live 3D CAD',
    stat_auw: 'Sub-250g Design AUW',
    stat_size: 'Armored Duct Footprint',
    stat_twr: 'Thrust-to-Weight Ratio',
    stat_dagger: 'DAgger Pilot Collision-Free',
    stat_yolo: 'YOLOv8-416 mAP50',
    film_eyebrow: 'FLAGSHIP REVEAL · 43.5s',
    film_title: 'Designed for the Cracks Humans Cannot Reach',
    film_desc: 'Zero-gravity 15-part CAD reveal, dual-spectrum optics ignition, third-person rebar breach, fire avoidance, and radiometric FLIR 36.5°C survivor lock.',
    film_meta: 'Stream preview: 720p H.264 · Stereo AAC',
    film_dl: 'Download Full Broadcast 1080p Master (81.5 MB) →',
    dl_eyebrow: 'UNREAL ENGINE 5.8 DIGITAL TWIN · STANDALONE WINDOWS BUILD',
    dl_title: 'Download & Run in Two Double-Clicks',
    dl_desc: "No Unreal Engine installation required. Extract one clean folder, double-click Setup, and watch KIBO-170's real local AI brain sweep a 2-floor collapsed burning building live on your PC.",
    dl_badge_rec: 'RECOMMENDED · ALL-IN-ONE PACKAGE',
    dl_sim_title: 'KIBO-170 Standalone Simulator (Windows 64-bit)',
    dl_sim_desc: 'Includes the compiled <strong>Unreal Engine 5.8 Shipping Executable (<code>Kibo170Sim.exe</code>)</strong>, portable local AI Brain, trained <code>DAgger v6</code> &amp; <code>YOLOv8-416</code> weights, and automated 1-click setup/launcher scripts.',
    dl_li1: 'Zero Unreal Engine 5 installation needed',
    dl_li2: 'Real-time 2-floor photogrammetry collapse + underground flood hole',
    dl_li3: 'Live TCP AI bridge (11–15 Hz) with YOLOv8 + FLIR 36.5°C HUD',
    dl_li4: 'Windows 10/11 64-bit · DirectX 12 · Python 3.10–3.12',
    dl_sim_btn: 'Download KIBO170_Rescue_Simulator_Windows_v1.0.zip',
    dl_badge_cad: 'PARAMETRIC CAD',
    dl_cad_title: 'Complete 3D CAD Package (STEP + STL)',
    dl_cad_desc: 'Full B-Rep assembly, cross-section model, exploded parts map, 15 individual 3D-printable/CNC STL parts, and Build123d source scripts.',
    dl_cad_btn: 'Download CAD Bundle (STEP / STL)',
    dl_badge_src: 'FULL SOURCE CODE',
    dl_src_title: 'GitHub Open-Source Repository',
    dl_src_desc: 'Clone all UE 5.8 C++17 source code, PyTorch DAgger &amp; YOLOv8 training pipelines, trained <code>.pt</code> weights, and Blender Cycles VFX scripts.',
    dl_src_btn: 'Browse Source on GitHub →',
    steps_title: 'Professional 3-Step Installation & Launch Guide',
    step1_title: 'Extract Single Folder',
    step1_desc: 'Unzip <code>KIBO170_Rescue_Simulator_Windows_v1.0.zip</code> anywhere on your drive (e.g. <code>D:\\KIBO170_Rescue_Simulator\\</code>).',
    step2_title: 'Double-Click Setup',
    step2_desc: 'Run <code>1_Setup_KIBO170_AI.bat</code> once. It builds an isolated <code>.venv</code> and installs PyTorch, YOLOv8, and OpenCV automatically.',
    step3_title: 'Double-Click Launch',
    step3_desc: 'Run <code>2_Launch_KIBO170_Simulator.bat</code>. Both the local AI Brain and UE 5.8 Simulator launch &amp; pair instantly. Press <code>P</code> to toggle AI/Manual.',
    cad_eyebrow: 'INTERACTIVE 3D HARDWARE INSPECTOR · 33 VALID B-REP SOLIDS',
    cad_title: 'Spin & Inspect the Exact KIBO-170 CAD Model',
    cad_desc: 'Real-time WebGL STL preview of <code>kibo170_complete_drone.stl</code> (152.9 × 152.9 × 64.0 mm, 0 collisions). Drag to orbit, scroll to zoom.',
    cad_loading: 'Loading 3D KIBO-170 CAD Mesh...',
    cad_reset: 'Reset View',
    cad_dl: 'Download STL',
    cad_spin_on: 'Auto-Rotate: ON',
    cad_spin_off: 'Auto-Rotate: OFF',
    cad_wire_on: 'Wireframe: ON',
    cad_wire_off: 'Wireframe: OFF',
    gal_eyebrow: 'HARDWARE ARCHITECTURE & MISSION VISUALS',
    gal_title: 'Built for Extreme Confined-Space Survival',
    g1_t: '15-Part Zero-G Exploded CAD',
    g1_d: 'SLS PA12-CF armor shrouds, 3K carbon unibody spine & titanium heatsink',
    g2_t: 'Dual-Spectrum Rescue Visor',
    g2_d: 'FLIR Lepton 3.5 LWIR + Sony IMX412 12MP RGB + 65mm ducted props',
    g3_t: '152.9 mm Confined-Space Breach',
    g3_d: '47.1 mm clearance margin inside 200×200 mm fractured concrete openings',
    g4_t: 'Zero-GPS 3D Wavefront SLAM',
    g4_d: '5× VL53L5CX 8×8 ToF arrays + downward OV9281 optical-flow VIO',
    g5_t: 'Edge-AI Fire & Obstacle Avoidance',
    g5_d: 'DAgger 3D neural policy banks autonomously around active hazards',
    g6_t: '36.5°C Radiometric Thermal Lock',
    g6_d: 'Zero-duplicate 3D world pinning & sub-GHz LoRa coordinate relay',
    spec_eyebrow: 'CAD-MEASURED & DATASHEET AUDITED',
    spec_title: 'Complete Parts List & Aerodynamic Mathematics',
    th_comp: 'Aerospace Component',
    th_qty: 'Qty',
    th_unit: 'Unit',
    th_tot: 'Total',
    bom_total_lbl: 'Nominal AUW / Conservative Design AUW (+10 g)',
    math1_title: 'Propulsion & Thrust Authority',
    m1_1: 'Max Static Thrust (4× 285 g)',
    m1_2: 'Thrust-to-Weight Ratio (233.3 g)',
    m1_3: 'Hover Throttle',
    m1_4: 'Max Vertical Acceleration',
    m1_5: 'Disk Loading (0.01267 m²)',
    math2_title: 'Power, Endurance & 6-DOF Inertia',
    m2_1: 'Real Prop Hover Power (η=0.38)',
    m2_2: 'Edge AI + FLIR + LEDs + LoRa',
    m2_3: 'Total Hover Draw (11.4 V 3S LiHV)',
    m2_4: 'Estimated Search Endurance',
    m2_5: 'Inertia (Ixx / Iyy / Izz)',
    ai_eyebrow: 'CLOSED-LOOP AUTONOMY · ZERO CLOUD',
    ai_title: 'Real Local AI Brain & Verified 2-Floor Rescue Proof',
    ai1_t: 'DAgger 3D Neural Flight Pilot (v6)',
    ai1_d: 'Trained via Dataset Aggregation across cluttered, burning 12-room benchmarks with narrow <code>1.15 m</code> concrete fractures. Achieves <strong>96.89% collision-free</strong> trajectory tracking using 320-ray ToF inputs.',
    ai2_t: '4-Building Multi-Scale YOLOv8n-416 + FLIR',
    ai2_d: 'Fine-tuned survivor detector reaching <strong>mAP50 = 0.924</strong> at <strong>18.5 ms CPU</strong>, fused with ray-occluded <code>36.5°C</code> FLIR thermal verification and a 3.0 m sphere + 1.25 m ray-cone deduplicator.',
    ai3_t: '2-Floor Wavefront SLAM & Floor-Hole Descent',
    ai3_d: 'Builds live 40 m × 40 m multi-floor occupancy grids with Voronoi centerline A* pathing. Detects floor collapse holes via downward ToF edge rays (>2.35 m drop) and autonomously descends to rescue basement victims.',
    ai3_code: 'Verified Live: 7 Unique Survivors (3 Ground + 4 Basement, 0 Duplicates)',
    slam_t: 'Live Unseen 2-Floor Mission Capture',
    slam_d: '11.3 Hz closed-loop · max_x = 12.70 m · min_z = −2.68 m basement descent · 6 rooms swept · 7 unique survivor 3D pins.',
    foot_t: 'KIBO-170 Open-Source Rescue UAV',
    foot_d: 'MIT Licensed · Built by Sivaram Muppavarapu',
    foot_repo: 'GitHub Repository',
    foot_rel: 'Releases',
    foot_lic: 'MIT License',
  },
  ja: {
    page_title: 'KIBO-170 — 250g未満 自律災害救助マイクロUAV ＆ UE 5.8 AIシミュレータ',
    nav_film: '紹介映像',
    nav_download: 'シミュレータ',
    nav_cad: '3D CAD',
    nav_mission: 'ミッション',
    nav_specs: '仕様・部品表',
    nav_ai: 'エッジAI',
    nav_github: 'GitHub',
    hero_pill: 'オープンソース災害ロボティクス · MITライセンス · v1.0',
    hero_sub: '250g未満（設計総重量 <code>233.3 g</code>）の密閉ダクト型・自律災害救助マイクロUAV。<strong>無GPS環境</strong>で<strong>200 mm</strong>の瓦礫亀裂へ進入し、機載<strong>DAggerエッジAI</strong>と<strong>FLIR Lepton 3.5（36.5°C）</strong>熱画像融合により要救助者を探索します。',
    cta_download: 'Windowsシミュレータをダウンロード (v1.0)',
    cta_film: '公式プロモーション映像を見る',
    cta_cad: '3D CADモデルを操作する',
    stat_auw: '250g未満 設計総重量',
    stat_size: '防衝ダクト外形寸法',
    stat_twr: '推力重量比 (TWR)',
    stat_dagger: 'DAgger AI 無衝突率',
    stat_yolo: 'YOLOv8-416 精度 (mAP50)',
    film_eyebrow: '公式コンセプト映像 · 43.5秒',
    film_title: '救助隊が入れない瓦礫の隙間へ、自律進入。',
    film_desc: '無重力15部品の分解CAD演出から、デュアル光学センサー起動、鉄筋亀裂の三人称進入、火災回避、36.5°C放射温度熱ロックまでを一貫描写。',
    film_meta: 'Webプレビュー再生：720p H.264 · ステレオAAC',
    film_dl: 'フルHD 1080p マスター映像をダウンロード (81.5 MB) →',
    dl_eyebrow: 'UNREAL ENGINE 5.8 デジタルツイン · WINDOWS単体実行版',
    dl_title: '2回のダブルクリックで即起動・自律飛行を体験',
    dl_desc: 'Unreal Engine 5のインストールは不要です。フォルダを展開してセットアップを実行するだけで、ローカルAI頭脳と連動した2階層倒壊ビルのリアルタイム救助シミュレーションが動作します。',
    dl_badge_rec: '推奨 · オールインワンパッケージ',
    dl_sim_title: 'KIBO-170 スタンドアロン・シミュレータ (Windows 64-bit)',
    dl_sim_desc: 'ビルド済み <strong>Unreal Engine 5.8 実行ファイル（<code>Kibo170Sim.exe</code>）</strong>、ローカルAI推論コード、学習済み <code>DAgger v6</code> ＆ <code>YOLOv8-416</code> モデル、自動セットアップ用バッチをすべて同梱。',
    dl_li1: 'Unreal Engine 5 本体のインストール不要',
    dl_li2: '2階層フォトグラメトリ倒壊建物＋地下浸水崩落孔を完全再現',
    dl_li3: 'ローカルTCP連携（11〜15 Hz）によるYOLOv8＋FLIR 36.5°C HUD',
    dl_li4: '対応環境：Windows 10/11 64-bit · DirectX 12 · Python 3.10–3.12',
    dl_sim_btn: 'KIBO170_Rescue_Simulator_Windows_v1.0.zip をダウンロード',
    dl_badge_cad: 'パラメトリック 3D CAD',
    dl_cad_title: '完全3D CADデータ一式 (STEP + STL)',
    dl_cad_desc: 'B-Rep完全アセンブリ、断面干渉確認モデル、分解図、3Dプリント／CNC加工用15個別STL部品、Build123d生成スクリプトを収録。',
    dl_cad_btn: 'CADデータ一式をダウンロード (STEP / STL)',
    dl_badge_src: '全ソースコード公開',
    dl_src_title: 'GitHub オープンソース・リポジトリ',
    dl_src_desc: 'UE 5.8 C++17全ソースコード、PyTorch DAgger・YOLOv8学習パイプライン、学習済み<code>.pt</code>重み、Blender Cycles VFXスクリプトを公開。',
    dl_src_btn: 'GitHubでソースコードを見る →',
    steps_title: '簡単3ステップ 導入・起動ガイド',
    step1_title: 'フォルダを展開',
    step1_desc: '<code>KIBO170_Rescue_Simulator_Windows_v1.0.zip</code> を任意のドライブ（例：<code>D:\\KIBO170_Rescue_Simulator\\</code>）へ展開します。',
    step2_title: '初回セットアップを実行',
    step2_desc: '<code>1_Setup_KIBO170_AI.bat</code> をダブルクリック。仮想環境<code>.venv</code>を作成しPyTorch・YOLOv8・OpenCVを自動導入します。',
    step3_title: 'シミュレータを起動',
    step3_desc: '<code>2_Launch_KIBO170_Simulator.bat</code> を実行するとAI頭脳とUE 5.8が自動接続して自律探索を開始します（<code>P</code>キーで手動切替可）。',
    cad_eyebrow: 'インタラクティブ 3D CADビューア · 33個の検証済みB-Repソリッド',
    cad_title: '実寸設計のKIBO-170 3Dモデルをブラウザ上で回転確認',
    cad_desc: '<code>kibo170_complete_drone.stl</code>（152.9 × 152.9 × 64.0 mm・干渉ゼロ）のWebGLリアルタイム表示。ドラッグで回転、スクロールで拡大縮小できます。',
    cad_loading: '3D KIBO-170 CADメッシュを読み込み中...',
    cad_reset: '視点リセット',
    cad_dl: 'STLをダウンロード',
    cad_spin_on: '自動回転：ON',
    cad_spin_off: '自動回転：OFF',
    cad_wire_on: 'ワイヤーフレーム：ON',
    cad_wire_off: 'ワイヤーフレーム：OFF',
    gal_eyebrow: '機体アーキテクチャ ＆ ミッションビジュアル',
    gal_title: '極限の狭小倒壊空間に耐える耐衝撃設計',
    g1_t: '15部品・無重力分解CAD構造',
    g1_d: 'SLS PA12-CF耐衝撃ダクト・3Kカーボン一体フレーム・CNCチタン放熱フィン',
    g2_t: 'デュアルスペクトル救助光学バイザー',
    g2_d: 'FLIR Lepton 3.5 赤外線カメラ＋Sony IMX412 12MP RGB＋65mmダクトプロペラ',
    g3_t: '152.9 mm 狭小亀裂への自律進入',
    g3_d: '200×200 mmの鉄筋コンクリート開口部を47.1 mmの安全クリアランスで通過',
    g4_t: '無GPS環境 3DウェーブフロントSLAM',
    g4_d: '5基のVL53L5CX 8×8 ToF測距センサー＋下方OV9281光学フローVIO',
    g5_t: 'エッジAIによる火災・障害物回避',
    g5_d: 'DAgger 3Dニューラル操縦ポリシーが炎や瓦礫をリアルタイム自律回避',
    g6_t: '36.5°C 放射温度サーマルロック',
    g6_d: '重複排除3D座標ピン留め＆壁貫通サブGHz LoRa救助ビーコン送信',
    spec_eyebrow: 'CAD体積実測 ＆ データシート厳密監査済み',
    spec_title: '全構成部品リスト（BOM）＆ 空力・力学計算',
    th_comp: '航空グレード構成部品',
    th_qty: '数量',
    th_unit: '単重',
    th_tot: '合計重量',
    bom_total_lbl: '公称総重量 / 余裕込 設計総重量 (+10 g)',
    math1_title: '推進性能 ＆ 推力余裕',
    m1_1: '最大静止推力 (4基 × 285 g)',
    m1_2: '推力重量比 (233.3 g 時)',
    m1_3: 'ホバリング・スロットル',
    m1_4: '最大垂直加速度',
    m1_5: '円板荷重 (回転面積 0.01267 m²)',
    math2_title: '消費電力・航続時間・6自由度慣性',
    m2_1: '実推進ホバリング電力 (η=0.38)',
    m2_2: 'エッジAI＋FLIR＋LED＋LoRa',
    m2_3: '総ホバリング消費電力 (3S 11.4V)',
    m2_4: '推定屋内探索時間',
    m2_5: '慣性モーメント (Ixx / Iyy / Izz)',
    ai_eyebrow: '完全オンボード自律制御 · クラウド非依存',
    ai_title: 'ローカルAI頭脳 ＆ 2階層自律救助の実証結果',
    ai1_t: 'DAgger 3Dニューラル飛行パイロット (v6)',
    ai1_d: '幅<code>1.15 m</code>の狭い瓦礫開口と火災を含む12室ベンチマークでDAgger学習を実施。320本ToF測距入力により<strong>96.89%の無衝突飛行</strong>を達成。',
    ai2_t: '4建物マルチスケール YOLOv8n-416 ＋ FLIR融合',
    ai2_d: '要救助者向けにファインチューニングし<strong>mAP50 = 0.924</strong>（CPU <strong>18.5 ms</strong>）を達成。遮蔽考慮の<code>36.5°C</code>熱検証と3.0 m球＋視線コーン重複排除を統合。',
    ai3_t: '2階層3D SLAM ＆ 床崩落孔の自律降下',
    ai3_d: '40 m×40 mの2階層占有格子マップとボロノイ中心線A*経路をリアルタイム構築。下方ToF外周光線（落差2.35 m超）で崩落孔を検知し地下階へ自律降下します。',
    ai3_code: '実機シム検証：要救助者7名を重複ゼロで発見（1階3名＋地下4名）',
    slam_t: '未知2階層ビルでのライブ自律探索ログ',
    slam_d: '11.3 Hzクローズドループ · 到達距離 12.70 m · 地下降下 −2.68 m · 6室走破 · 要救助者7名を3D座標登録。',
    foot_t: 'KIBO-170 オープンソース災害救助マイクロUAV',
    foot_d: 'MITライセンス · 開発者：Sivaram Muppavarapu（シヴァラム）',
    foot_repo: 'GitHub リポジトリ',
    foot_rel: 'リリース一覧',
    foot_lic: 'MIT ライセンス',
  },
};

const BOM_DATA = {
  en: [
    [1, 'Toray 3K Carbon Unibody Spine (2.0 mm CNC CAD)', 1, '14.5 g', '14.5 g'],
    [2, 'SLS PA12-CF Curved Armor Prop Ducts (CAD)', 1, '20.3 g', '20.3 g'],
    [3, 'PA12-CF Canopy + Roll-Cage + Skids + Titanium Heatsink', 1, '32.2 g', '32.2 g'],
    [4, 'T-Motor F1404 4600KV Brushless Motors', 4, '8.6 g', '34.4 g'],
    [5, 'Gemfan D63 2.5" (63.5 mm) 3-Blade PC Ducted Props', 4, '1.3 g', '5.2 g'],
    [6, 'ModalAI VOXL 2 Mini (15 TOPS Edge AI + PX4 DSP)', 1, '11.0 g', '11.0 g'],
    [7, '25A 4-in-1 BLHeli_32 Brushless ESC', 1, '6.0 g', '6.0 g'],
    [8, 'FLIR Lepton 3.5 (160×120 LWIR) + Sony IMX412 RGB', 1, '6.7 g', '6.7 g'],
    [9, 'Downward OV9281 VIO + 4× VL53L5CX 8×8 ToF (F/L/R/U)', 1, '7.0 g', '7.0 g'],
    [10, '2× Cree XP-G3 Searchlights + 16× RGB Halo + Buzzer', 1, '6.5 g', '6.5 g'],
    [11, 'SX1262 Sub-GHz LoRa Through-Wall Radio + Antenna', 1, '3.0 g', '3.0 g'],
    [12, '5V/4A Power Module + Ti Hardware + Silicone Harness', 1, '12.5 g', '12.5 g'],
    [13, '3S 11.4V 850mAh 95C LiHV Battery (XT30)', 1, '64.0 g', '64.0 g'],
  ],
  ja: [
    [1, '東レ 3Kカーボン一体型スパイン (2.0 mm CNC加工 CAD実測)', 1, '14.5 g', '14.5 g'],
    [2, 'SLS PA12-CF 曲面耐衝撃プロペラダクト (CAD実測)', 1, '20.3 g', '20.3 g'],
    [3, 'PA12-CF キャノピー・ロールケージ・スキッド・チタン放熱板', 1, '32.2 g', '32.2 g'],
    [4, 'T-Motor F1404 4600KV ブラシレスモーター', 4, '8.6 g', '34.4 g'],
    [5, 'Gemfan D63 2.5インチ (63.5 mm) 3枚羽根ダクトプロペラ', 4, '1.3 g', '5.2 g'],
    [6, 'ModalAI VOXL 2 Mini (15 TOPS エッジAI ＋ PX4 フライトDSP)', 1, '11.0 g', '11.0 g'],
    [7, '25A 4-in-1 BLHeli_32 ブラシレスESC', 1, '6.0 g', '6.0 g'],
    [8, 'FLIR Lepton 3.5 (160×120 LWIR) ＋ Sony IMX412 12MP RGB', 1, '6.7 g', '6.7 g'],
    [9, '下方OV9281 VIO ＋ VL53L5CX 8×8 ToF測距センサー×4 (前後左右上)', 1, '7.0 g', '7.0 g'],
    [10, 'Cree XP-G3 サーチライト×2 ＋ 360°RGBステータスリング ＋ ブザー', 1, '6.5 g', '6.5 g'],
    [11, 'SX1262 サブGHz 壁貫通LoRa無線モジュール ＋ アンテナ', 1, '3.0 g', '3.0 g'],
    [12, '5V/4A 電源モジュール ＋ チタンM2締結部品 ＋ シリコン配線', 1, '12.5 g', '12.5 g'],
    [13, '3S 11.4V 850mAh 95C LiHVバッテリー (XT30)', 1, '64.0 g', '64.0 g'],
  ],
};

let currentLang = 'en';
let autoRotateOn = true;
let wireframeOn = false;

function renderBOM(lang) {
  const bomBody = document.getElementById('bomBody');
  if (!bomBody) return;
  bomBody.innerHTML = BOM_DATA[lang]
    .map(
      ([id, name, qty, unit, tot]) =>
        `<tr><td>${id}</td><td>${name}</td><td>${qty}</td><td>${unit}</td><td><strong>${tot}</strong></td></tr>`
    )
    .join('');
}

function syncCadButtonLabels() {
  const t = I18N[currentLang];
  const btnSpin = document.getElementById('btnAutoSpin');
  const btnWire = document.getElementById('btnWireframe');
  if (btnSpin) btnSpin.textContent = autoRotateOn ? t.cad_spin_on : t.cad_spin_off;
  if (btnWire) btnWire.textContent = wireframeOn ? t.cad_wire_on : t.cad_wire_off;
}

function setLanguage(lang) {
  currentLang = lang === 'ja' ? 'ja' : 'en';
  const t = I18N[currentLang];
  document.documentElement.lang = currentLang;
  document.title = t.page_title;

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (t[key] !== undefined) el.textContent = t[key];
  });
  document.querySelectorAll('[data-i18n-html]').forEach((el) => {
    const key = el.getAttribute('data-i18n-html');
    if (t[key] !== undefined) el.innerHTML = t[key];
  });

  renderBOM(currentLang);
  syncCadButtonLabels();

  document.getElementById('langEn')?.classList.toggle('active', currentLang === 'en');
  document.getElementById('langJa')?.classList.toggle('active', currentLang === 'ja');

  try {
    localStorage.setItem('kibo170_lang', currentLang);
  } catch (_) {}
}

// Language priority: ?lang=ja URL param -> saved localStorage -> Japanese browser locale -> EN
const params = new URLSearchParams(window.location.search);
const urlLang = params.get('lang');
let initialLang = 'en';
if (urlLang === 'ja' || urlLang === 'en') {
  initialLang = urlLang;
} else {
  const saved = (() => {
    try { return localStorage.getItem('kibo170_lang'); } catch (_) { return null; }
  })();
  if (saved === 'ja' || saved === 'en') {
    initialLang = saved;
  } else if ((navigator.language || '').toLowerCase().startsWith('ja')) {
    initialLang = 'ja';
  }
}

document.getElementById('langEn')?.addEventListener('click', () => setLanguage('en'));
document.getElementById('langJa')?.addEventListener('click', () => setLanguage('ja'));
setLanguage(initialLang);

// ================= LIVE THREE.JS WEBGL 3D CAD VIEWER =================
const container = document.getElementById('stlViewport');
const loaderEl = document.getElementById('stlLoader');
if (container) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, container.clientWidth / container.clientHeight, 0.1, 2000);
  camera.position.set(175, 130, 185);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;
  container.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 1.6;

  scene.add(new THREE.AmbientLight(0x88b4d8, 0.7));
  const key = new THREE.DirectionalLight(0xffffff, 2.2);
  key.position.set(180, 260, 160);
  scene.add(key);

  const rimCyan = new THREE.DirectionalLight(0x22d3ee, 1.5);
  rimCyan.position.set(-200, 100, -160);
  scene.add(rimCyan);

  const fillOrg = new THREE.DirectionalLight(0xff6b2b, 0.9);
  fillOrg.position.set(140, -100, -180);
  scene.add(fillOrg);

  const grid = new THREE.GridHelper(260, 26, 0x22d3ee, 0x162438);
  grid.position.y = -42;
  grid.material.opacity = 0.32;
  grid.material.transparent = true;
  scene.add(grid);

  const mat = new THREE.MeshStandardMaterial({
    color: 0xd0dbe8,
    metalness: 0.58,
    roughness: 0.30,
  });

  const loader = new STLLoader();
  loader.load(
    'media/kibo170_complete_drone.stl',
    (geo) => {
      geo.computeVertexNormals();
      geo.center();
      const mesh = new THREE.Mesh(geo, mat);
      mesh.rotation.x = -Math.PI / 2;
      scene.add(mesh);
      if (loaderEl) loaderEl.style.display = 'none';
    },
    undefined,
    () => {
      if (loaderEl) {
        loaderEl.textContent = currentLang === 'ja'
          ? '3Dプレビュー読込不可 — 下のボタンからSTLをダウンロードしてください。'
          : '3D Preview unavailable offline — use Download STL below.';
      }
    }
  );

  const btnSpin = document.getElementById('btnAutoSpin');
  const btnWire = document.getElementById('btnWireframe');
  const btnReset = document.getElementById('btnResetCam');

  btnSpin?.addEventListener('click', () => {
    autoRotateOn = !autoRotateOn;
    controls.autoRotate = autoRotateOn;
    btnSpin.classList.toggle('active', autoRotateOn);
    syncCadButtonLabels();
  });
  btnWire?.addEventListener('click', () => {
    wireframeOn = !wireframeOn;
    mat.wireframe = wireframeOn;
    btnWire.classList.toggle('active', wireframeOn);
    syncCadButtonLabels();
  });
  btnReset?.addEventListener('click', () => {
    camera.position.set(175, 130, 185);
    controls.target.set(0, 0, 0);
    controls.update();
  });

  window.addEventListener('resize', () => {
    if (!container.clientWidth) return;
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);
  });

  function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  }
  animate();
}
