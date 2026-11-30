// 3D-modell av brunrotte (GLB) med gjennomsiktig bakgrunn.
// Lastes først når figuren er nær skjermen. Overskrift og nøkkelverdier står i HTML rundt.
import * as THREE from "./vendor/three.module.min.js";
import { GLTFLoader } from "./vendor/GLTFLoader.js";
import { MeshoptDecoder } from "./vendor/meshopt_decoder.module.js";

export function mount(stage) {
  const src = stage.dataset.src;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  stage.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x4a5a50, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.3);
  sun.position.set(18, 40, 30);
  scene.add(sun);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 500);
  const holder = new THREE.Group();
  scene.add(holder);
  const LENGTH = 40; // cm, totallengde (snute til halespiss), skalert i samme målestokk som den øvrige 3D-visningen
  let size = LENGTH;

  const fit = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    const d = (size * 1.2) / (2 * Math.tan((30 * Math.PI) / 360));
    camera.position.set(0, size * 0.3, d);
    camera.lookAt(0, size * 0.12, 0);
  };
  new ResizeObserver(fit).observe(stage);
  fit();

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load(src, (gltf) => {
    const model = gltf.scene;
    const box = new THREE.Box3().setFromObject(model);
    const dim = new THREE.Vector3();
    box.getSize(dim);
    const s = LENGTH / Math.max(dim.x, dim.y, dim.z);
    model.scale.setScalar(s);
    const c = new THREE.Box3().setFromObject(model).getCenter(new THREE.Vector3());
    model.position.sub(c);
    holder.add(model);
    stage.classList.add("live");
  }, undefined, () => stage.classList.add("err"));

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const t0 = performance.now();
  let visible = true;
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(stage);
  (function loop() {
    requestAnimationFrame(loop);
    if (!visible) return;
    holder.rotation.y = reduce ? 0.5 : ((performance.now() - t0) / 1000) * 0.32;
    renderer.render(scene, camera);
  })();
}
