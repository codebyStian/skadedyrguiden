// 3D-modell med gjennomsiktig bakgrunn, med etiketter festet til de kjennetegnene som skiller arten.
// Lastes først når figuren er nær skjermen. Overskrift og nøkkelverdier står i HTML rundt.
import * as THREE from "./vendor/three.module.min.js";
import { GLTFLoader } from "./vendor/GLTFLoader.js";
import { MeshoptDecoder } from "./vendor/meshopt_decoder.module.js";

export function mount(stage) {
  const src = stage.dataset.src;
  const labels = JSON.parse(stage.dataset.labels || "[]");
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
  const LENGTH = 40; // cm, totallengde (snute til halespiss)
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

  // Etikettene legges over scenen og flyttes hver ramme til festepunktet på figuren.
  const layer = document.createElement("div");
  layer.className = "rat3d-labels";
  stage.appendChild(layer);
  const chips = labels.map((L) => {
    const el = document.createElement("div");
    el.className = "rat3d-lbl";
    el.innerHTML = `<b>${L.k}</b>${L.v}`;
    layer.appendChild(el);
    return { el, L, anchor: null };
  });

  const anchorsFrom = (model) => {
    model.updateMatrixWorld(true);
    const pts = [];
    model.traverse((o) => {
      if (!o.isMesh) return;
      const p = o.geometry.attributes.position;
      const v = new THREE.Vector3();
      for (let i = 0; i < p.count; i += 4) pts.push(v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).clone());
    });
    if (!pts.length) return {};
    const minZ = Math.min(...pts.map((p) => p.z)), maxZ = Math.max(...pts.map((p) => p.z));
    const minY = Math.min(...pts.map((p) => p.y)), maxY = Math.max(...pts.map((p) => p.y));
    const span = maxZ - minZ, tip = span * 0.1;
    // Halen er den tynneste enden: se på gjennomsnittlig avstand fra midtlinjen nær hver ende.
    const spread = (zFrom, zTo) => {
      const s = pts.filter((p) => p.z >= zFrom && p.z <= zTo);
      if (!s.length) return { avg: Infinity, s };
      return { avg: s.reduce((a, p) => a + Math.hypot(p.x, p.y - (minY + maxY) / 2), 0) / s.length, s };
    };
    const lo = spread(minZ, minZ + tip), hi = spread(maxZ - tip, maxZ);
    const tailIsLow = lo.avg < hi.avg;
    const tailPts = tailIsLow ? lo.s : hi.s, headPts = tailIsLow ? hi.s : lo.s;
    const mean = (arr) => arr.reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / Math.max(1, arr.length));
    const zMid = (minZ + maxZ) / 2;
    const bodyPts = pts.filter((p) => Math.abs(p.z - zMid) < span * 0.12);
    const tailHalf = pts.filter((p) => (tailIsLow ? p.z < zMid : p.z > zMid));
    const footPts = tailHalf.filter((p) => p.y < minY + (maxY - minY) * 0.12);
    return {
      body: mean(bodyPts.length ? bodyPts : pts),
      head: mean(headPts),
      tail: mean(tailPts),
      foot: mean(footPts.length ? footPts : tailHalf),
    };
  };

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
    holder.rotation.y = 0;
    const anchors = anchorsFrom(model);
    chips.forEach((ch) => { ch.anchor = anchors[ch.L.at] || null; });
    stage.classList.add("live");
  }, undefined, () => stage.classList.add("err"));

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const t0 = performance.now();
  let visible = true;
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(stage);
  const Y = new THREE.Vector3(0, 1, 0);
  const w = new THREE.Vector3();
  (function loop() {
    requestAnimationFrame(loop);
    if (!visible) return;
    const a = reduce ? 0.5 : ((performance.now() - t0) / 1000) * 0.32;
    holder.rotation.y = a;
    renderer.render(scene, camera);
    const cw = stage.clientWidth, ch2 = stage.clientHeight;
    for (const c of chips) {
      if (!c.anchor) { c.el.style.opacity = 0; continue; }
      w.copy(c.anchor).applyAxisAngle(Y, a).project(camera);
      const x = (w.x * 0.5 + 0.5) * cw, y = (-w.y * 0.5 + 0.5) * ch2;
      c.el.style.opacity = w.z < 1 ? 1 : 0;
      c.el.style.transform = `translate(${x + (c.L.dx || 0)}px, ${y + (c.L.dy || 0)}px) translate(-50%, -50%)`;
    }
  })();
}
