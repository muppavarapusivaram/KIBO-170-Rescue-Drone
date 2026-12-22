import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';

// 1. Populate Audited Aerospace BOM Table
const BOM = [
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
];

const bomBody = document.getElementById('bomBody');
if (bomBody) {
  bomBody.innerHTML = BOM.map(
    ([id, name, qty, unit, tot]) =>
      `<tr><td>${id}</td><td>${name}</td><td>${qty}</td><td>${unit}</td><td><strong>${tot}</strong></td></tr>`
  ).join('');
}

// 2. Live Three.js WebGL 3D CAD Viewer for kibo170_complete_drone.stl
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

  // Aerospace studio three-point lighting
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

  let meshRef = null;
  const loader = new STLLoader();
  loader.load(
    'media/kibo170_complete_drone.stl',
    (geo) => {
      geo.computeVertexNormals();
      geo.center();
      const mesh = new THREE.Mesh(geo, mat);
      // CAD Z-up -> Three.js Y-up
      mesh.rotation.x = -Math.PI / 2;
      scene.add(mesh);
      meshRef = mesh;
      if (loaderEl) loaderEl.style.display = 'none';
    },
    undefined,
    () => {
      if (loaderEl) loaderEl.textContent = '3D Preview unavailable offline — use Download STL below.';
    }
  );

  // Interactive Controls
  const btnSpin = document.getElementById('btnAutoSpin');
  const btnWire = document.getElementById('btnWireframe');
  const btnReset = document.getElementById('btnResetCam');

  btnSpin?.addEventListener('click', () => {
    controls.autoRotate = !controls.autoRotate;
    btnSpin.classList.toggle('active', controls.autoRotate);
    btnSpin.textContent = `Auto-Rotate: ${controls.autoRotate ? 'ON' : 'OFF'}`;
  });
  btnWire?.addEventListener('click', () => {
    mat.wireframe = !mat.wireframe;
    btnWire.classList.toggle('active', mat.wireframe);
    btnWire.textContent = `Wireframe: ${mat.wireframe ? 'ON' : 'OFF'}`;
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
