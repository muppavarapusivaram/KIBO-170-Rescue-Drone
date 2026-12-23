import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';

// ================= BILINGUAL EN / 日本語 DICTIONARY =================
const I18N = {
  en: {
    page_title: 'KIBO-170 — Autonomous Confined-Space Rescue Micro-UAV',
    nav_film: 'Film',
    nav_download: 'Simulator',
    nav_cad: '3D CAD',
    nav_mission: 'Design',
    nav_specs: 'Specs',
    nav_ai: 'Autonomy',
    nav_github: 'GitHub',
    hero_pill: 'OPEN-SOURCE RESCUE UAV · MIT LICENSE · v1.0',
    hero_sub: 'A 233 g enclosed-duct autonomous micro-UAV designed to search collapsed buildings without GPS.',
    cta_download: 'Download Simulator',
    cta_film: 'Watch Film',
    cta_cad: '3D Model',
    stat_auw: 'Takeoff Weight',
    stat_size: 'Outer Width',
    stat_twr: 'Thrust / Weight',
    stat_dagger: 'Collision-Free',
    stat_yolo: 'Detection mAP50',
    film_eyebrow: 'OVERVIEW FILM',
    film_title: 'Built for Spaces Teams Cannot Reach',
    film_meta: '720p web preview',
    film_dl: 'Download 1080p master (81.5 MB) →',
    dl_eyebrow: 'UNREAL ENGINE 5.8 SIMULATOR',
    dl_title: 'Run the Simulator on Windows',
    dl_desc: 'Pre-packaged with the local AI pilot and survivor detector. No Unreal Engine installation required.',
    dl_badge_rec: 'WINDOWS 64-BIT',
    dl_sim_title: 'Standalone Simulator (v1.0)',
    dl_sim_desc: 'Includes the compiled Unreal Engine 5.8 build (<code>Kibo170Sim.exe</code>), local Python AI brain, trained weights, and setup scripts.',
    dl_li1: 'No Unreal Engine required',
    dl_li2: 'Two-floor collapsed building with basement descent',
    dl_li3: 'Live local AI control and MAVLink v2 telemetry (QGroundControl)',
    dl_li4: 'Windows 10/11 64-bit · DirectX 12 · Python 3.10–3.12',
    dl_sim_btn: 'Download Windows Build (ZIP)',
    dl_badge_cad: '3D CAD',
    dl_cad_title: 'CAD Files (STEP & STL)',
    dl_cad_desc: 'Complete assembly, cross-section model, 15 individual parts, and Build123d scripts.',
    dl_cad_btn: 'Download CAD Package',
    dl_badge_src: 'SOURCE CODE',
    dl_src_title: 'GitHub Repository',
    dl_src_desc: 'UE 5.8 C++ source, PyTorch and YOLOv8 training pipelines, trained weights, and MAVLink bridge.',
    dl_src_btn: 'View on GitHub →',
    steps_title: 'Quick Start',
    step1_title: 'Extract',
    step1_desc: 'Unzip <code>KIBO170_Rescue_Simulator_Windows_v1.0.zip</code> to any folder.',
    step2_title: 'Setup',
    step2_desc: 'Run <code>1_Setup_KIBO170_AI.bat</code> once to create a local virtual environment and install dependencies.',
    step3_title: 'Launch',
    step3_desc: 'Run <code>2_Launch_KIBO170_Simulator.bat</code>. Press <code>P</code> inside the simulator to switch between AI and manual flight.',
    cad_eyebrow: '3D MODEL',
    cad_title: 'Interactive CAD Preview',
    cad_desc: '152.9 × 152.9 × 64.0 mm. Drag to rotate, scroll to zoom.',
    cad_loading: 'Loading 3D model...',
    cad_reset: 'Reset View',
    cad_dl: 'Download STL',
    cad_spin_on: 'Auto-Rotate: ON',
    cad_spin_off: 'Auto-Rotate: OFF',
    cad_wire_on: 'Wireframe: ON',
    cad_wire_off: 'Wireframe: OFF',
    gal_eyebrow: 'DESIGN & SIMULATION',
    gal_title: 'Inside KIBO-170',
    g1_t: 'Internal Layout',
    g1_d: 'PA12-CF prop ducts, 3K carbon spine, and aluminum heatsink',
    g2_t: 'Front Sensor Bay',
    g2_d: 'FLIR Lepton 3.5 thermal camera and Sony IMX412 RGB optics',
    g3_t: 'Confined-Space Entry',
    g3_d: '152.9 mm width fits through 200 mm structural cracks',
    g4_t: 'GPS-Denied Navigation',
    g4_d: 'Five VL53L5CX ToF arrays paired with downward optical-flow VIO',
    g5_t: 'Hazard Avoidance',
    g5_d: 'Real-time 3D obstacle and fire avoidance during indoor sweep',
    g6_t: 'Thermal Detection',
    g6_d: '36.5°C radiometric lock with 3D coordinate relay via MAVLink',
    spec_eyebrow: 'SPECIFICATIONS',
    spec_title: 'Bill of Materials & Flight Dynamics',
    th_comp: 'Component',
    th_qty: 'Qty',
    th_unit: 'Unit',
    th_tot: 'Total',
    bom_total_lbl: 'Nominal / Design AUW (+10 g margin)',
    math1_title: 'Propulsion',
    m1_1: 'Max Static Thrust (4× 285 g)',
    m1_2: 'Thrust-to-Weight Ratio',
    m1_3: 'Hover Throttle',
    m1_4: 'Max Vertical Acceleration',
    m1_5: 'Disk Loading (0.01267 m²)',
    math2_title: 'Power & Inertia',
    m2_1: 'Propulsion Hover Power (η=0.38)',
    m2_2: 'Avionics, AI, LEDs & LoRa',
    m2_3: 'Total Hover Draw (11.4 V 3S)',
    m2_4: 'Estimated Endurance',
    m2_5: 'Inertia (Ixx / Iyy / Izz)',
    ai_eyebrow: 'AUTONOMY',
    ai_title: 'Onboard AI Architecture',
    ai1_t: 'Flight Control (DAgger Pilot)',
    ai1_d: 'Neural flight policy trained across 12-room cluttered indoor environments using 320 ToF depth rays. Achieved 96.89% collision-free tracking in evaluation.',
    ai2_t: 'Perception (YOLOv8 + FLIR)',
    ai2_d: 'Fine-tuned YOLOv8n-416 (mAP50 0.924, 18.5 ms CPU) fused with ray-occluded 36.5°C thermal checks and 3D duplicate filtering.',
    ai3_t: 'Mapping & GCS (2-Floor SLAM + MAVLink v2)',
    ai3_d: 'Multi-floor occupancy grid with Voronoi centerline A*, downward ToF floor-hole descent detection, and live MAVLink v2 telemetry to QGroundControl.',
    slam_t: '2-Floor Test Run',
    slam_d: '11.3 Hz closed-loop · 12.7 m range · −2.68 m basement descent · 6 rooms swept · 7 unique survivors located.',
    foot_t: 'KIBO-170',
    foot_d: 'MIT License · Sivaram Muppavarapu',
    foot_repo: 'GitHub',
    foot_rel: 'Releases',
    foot_lic: 'License',
  },
  ja: {
    page_title: 'KIBO-170 — 狭小空間向け 自律災害救助マイクロUAV',
    nav_film: '映像',
    nav_download: 'シミュレータ',
    nav_cad: '3D CAD',
    nav_mission: '機体設計',
    nav_specs: '仕様',
    nav_ai: '自律制御',
    nav_github: 'GitHub',
    hero_pill: 'オープンソース救助UAV · MITライセンス · v1.0',
    hero_sub: '倒壊建物内の無GPS空間を自律探索するために設計した、総重量233 gのダクト型救助マイクロUAV。',
    cta_download: 'シミュレータ入手',
    cta_film: '映像を見る',
    cta_cad: '3Dモデル',
    stat_auw: '離陸総重量',
    stat_size: '機体幅',
    stat_twr: '推力重量比',
    stat_dagger: '無衝突率',
    stat_yolo: '検知精度 mAP50',
    film_eyebrow: '紹介映像',
    film_title: '救助隊が入れない空間へ。',
    film_meta: '720p Webプレビュー',
    film_dl: '1080p マスター映像をダウンロード (81.5 MB) →',
    dl_eyebrow: 'UNREAL ENGINE 5.8 シミュレータ',
    dl_title: 'Windowsでシミュレータを実行する',
    dl_desc: 'ローカルAI操縦と要救助者検知モデルを同梱。Unreal Engineのインストールは不要です。',
    dl_badge_rec: 'WINDOWS 64-BIT',
    dl_sim_title: 'スタンドアロン・シミュレータ (v1.0)',
    dl_sim_desc: 'ビルド済みUnreal Engine 5.8本体（<code>Kibo170Sim.exe</code>）、ローカルPython AI、学習済みモデル、セットアップ用スクリプトを収録。',
    dl_li1: 'Unreal Engine 本体の導入不要',
    dl_li2: '2階層倒壊建物と地下崩落孔への自律降下を再現',
    dl_li3: 'ローカルAI制御およびMAVLink v2（QGroundControl）対応',
    dl_li4: 'Windows 10/11 64-bit · DirectX 12 · Python 3.10–3.12',
    dl_sim_btn: 'Windows版をダウンロード (ZIP)',
    dl_badge_cad: '3D CAD',
    dl_cad_title: 'CADデータ (STEP / STL)',
    dl_cad_desc: '全体アセンブリ、断面確認モデル、15個別部品、Build123d生成スクリプトを収録。',
    dl_cad_btn: 'CAD一式をダウンロード',
    dl_badge_src: 'ソースコード',
    dl_src_title: 'GitHub リポジトリ',
    dl_src_desc: 'UE 5.8 C++コード、PyTorch/YOLOv8学習パイプライン、学習済み重み、MAVLink連携を公開。',
    dl_src_btn: 'GitHubで見る →',
    steps_title: '起動手順',
    step1_title: '展開',
    step1_desc: '<code>KIBO170_Rescue_Simulator_Windows_v1.0.zip</code> を任意のフォルダへ展開します。',
    step2_title: 'セットアップ',
    step2_desc: '初回のみ <code>1_Setup_KIBO170_AI.bat</code> を実行し、Python仮想環境と依存ライブラリを導入します。',
    step3_title: '起動',
    step3_desc: '<code>2_Launch_KIBO170_Simulator.bat</code> を実行します。飛行中に <code>P</code> キーでAIと手動を切り替えられます。',
    cad_eyebrow: '3Dモデル',
    cad_title: 'インタラクティブ CAD プレビュー',
    cad_desc: '152.9 × 152.9 × 64.0 mm。ドラッグで回転、スクロールで拡大縮小できます。',
    cad_loading: '3Dモデルを読み込み中...',
    cad_reset: '視点リセット',
    cad_dl: 'STLダウンロード',
    cad_spin_on: '自動回転：ON',
    cad_spin_off: '自動回転：OFF',
    cad_wire_on: 'ワイヤーフレーム：ON',
    cad_wire_off: 'ワイヤーフレーム：OFF',
    gal_eyebrow: '機体設計・シミュレーション',
    gal_title: 'KIBO-170 の構造と動作',
    g1_t: '内部レイアウト',
    g1_d: 'PA12-CFダクト、3Kカーボン一体フレーム、アルミ放熱ヒートシンク',
    g2_t: '前方センサーベイ',
    g2_d: 'FLIR Lepton 3.5 赤外線カメラとSony IMX412 RGB光学系',
    g3_t: '狭小開口部への進入',
    g3_d: '機体幅152.9 mmにより200 mmの構造亀裂を通過可能',
    g4_t: '無GPS環境での航法',
    g4_d: '5基のVL53L5CX ToF測距アレイと下方光学フローVIOを統合',
    g5_t: '障害物・火災回避',
    g5_d: '屋内探索中のリアルタイム3D障害物および火災エリア回避',
    g6_t: '熱画像による検知',
    g6_d: '36.5°C放射温度ロックとMAVLink経由の3D座標リレー',
    spec_eyebrow: '仕様・部品構成',
    spec_title: '部品表（BOM）および飛行性能',
    th_comp: '部品名',
    th_qty: '数量',
    th_unit: '単重',
    th_tot: '合計',
    bom_total_lbl: '公称 / 設計総重量 (+10 g 余裕込)',
    math1_title: '推進性能',
    m1_1: '最大静止推力 (4基 × 285 g)',
    m1_2: '推力重量比',
    m1_3: 'ホバリング・スロットル',
    m1_4: '最大垂直加速度',
    m1_5: '円板荷重 (0.01267 m²)',
    math2_title: '電力・慣性モーメント',
    m2_1: '推進ホバリング電力 (η=0.38)',
    m2_2: '電子機器・AI・LED・LoRa',
    m2_3: '総ホバリング消費電力 (11.4 V 3S)',
    m2_4: '推定飛行時間',
    m2_5: '慣性モーメント (Ixx / Iyy / Izz)',
    ai_eyebrow: '自律制御',
    ai_title: '機載AIアーキテクチャ',
    ai1_t: '飛行制御（DAggerパイロット）',
    ai1_d: '320本のToF測距入力を用い、12室規模の障害物環境で学習したニューラル制御ポリシー。評価試験で無衝突率96.89%を達成。',
    ai2_t: '認識系（YOLOv8 ＋ FLIR）',
    ai2_d: 'ファインチューニング済みYOLOv8n-416（mAP50 0.924、CPU 18.5 ms）と遮蔽考慮36.5°C熱検証、3D重複排除を統合。',
    ai3_t: '地図生成・GCS（2階層SLAM ＋ MAVLink v2）',
    ai3_d: 'ボロノイ中心線A*を備えた2階層占有格子マップ、下方ToFによる崩落孔降下、QGroundControl向けMAVLink v2送信を実装。',
    slam_t: '2階層探索テスト結果',
    slam_d: '11.3 Hz制御 · 進入距離12.7 m · 地下−2.68 m降下 · 6室探索 · 重複なしで要救助者7名を特定。',
    foot_t: 'KIBO-170',
    foot_d: 'MITライセンス · Sivaram Muppavarapu',
    foot_repo: 'GitHub',
    foot_rel: 'リリース',
    foot_lic: 'ライセンス',
  },
};

const BOM_DATA = {
  en: [
    [1, 'Toray 3K Carbon Unibody Spine (2.0 mm CNC)', 1, '14.5 g', '14.5 g'],
    [2, 'SLS PA12-CF Prop Ducts', 1, '20.3 g', '20.3 g'],
    [3, 'PA12-CF Canopy, Roll-Cage, Skids & Heatsink', 1, '32.2 g', '32.2 g'],
    [4, 'T-Motor F1404 4600KV Brushless Motors', 4, '8.6 g', '34.4 g'],
    [5, 'Gemfan D63 2.5" 3-Blade Props', 4, '1.3 g', '5.2 g'],
    [6, 'ModalAI VOXL 2 Mini (15 TOPS + PX4 DSP)', 1, '11.0 g', '11.0 g'],
    [7, '25A 4-in-1 BLHeli_32 ESC', 1, '6.0 g', '6.0 g'],
    [8, 'FLIR Lepton 3.5 (160×120) + Sony IMX412 RGB', 1, '6.7 g', '6.7 g'],
    [9, 'Downward OV9281 VIO + 4× VL53L5CX ToF', 1, '7.0 g', '7.0 g'],
    [10, '2× Cree XP-G3 LEDs + RGB Status Ring + Buzzer', 1, '6.5 g', '6.5 g'],
    [11, 'SX1262 LoRa Radio + Antenna', 1, '3.0 g', '3.0 g'],
    [12, '5V/4A Power Module, Fasteners & Wiring', 1, '12.5 g', '12.5 g'],
    [13, '3S 11.4V 850mAh 95C LiHV Battery (XT30)', 1, '64.0 g', '64.0 g'],
  ],
  ja: [
    [1, '東レ 3Kカーボン一体型スパイン (2.0 mm CNC)', 1, '14.5 g', '14.5 g'],
    [2, 'SLS PA12-CF プロペラダクト', 1, '20.3 g', '20.3 g'],
    [3, 'PA12-CF キャノピー・ロールケージ・スキッド・放熱板', 1, '32.2 g', '32.2 g'],
    [4, 'T-Motor F1404 4600KV ブラシレスモーター', 4, '8.6 g', '34.4 g'],
    [5, 'Gemfan D63 2.5インチ 3枚羽根プロペラ', 4, '1.3 g', '5.2 g'],
    [6, 'ModalAI VOXL 2 Mini (15 TOPS ＋ PX4 DSP)', 1, '11.0 g', '11.0 g'],
    [7, '25A 4-in-1 BLHeli_32 ESC', 1, '6.0 g', '6.0 g'],
    [8, 'FLIR Lepton 3.5 (160×120) ＋ Sony IMX412 RGB', 1, '6.7 g', '6.7 g'],
    [9, '下方OV9281 VIO ＋ VL53L5CX 8×8 ToF ×4', 1, '7.0 g', '7.0 g'],
    [10, 'Cree XP-G3 LED ×2 ＋ RGBリング ＋ ブザー', 1, '6.5 g', '6.5 g'],
    [11, 'SX1262 LoRa無線モジュール ＋ アンテナ', 1, '3.0 g', '3.0 g'],
    [12, '5V/4A 電源モジュール・締結部品・配線', 1, '12.5 g', '12.5 g'],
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
          ? '3Dプレビューを表示できません。下のボタンからSTLをダウンロードしてください。'
          : '3D preview unavailable. Use Download STL below.';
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
