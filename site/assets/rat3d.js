// 3D-visning av brunrotte og husmus side om side, i samme målestokk.
// Modellene er GLB-filer med gjennomsiktig bakgrunn. Etikettene festes til kjennetegnene på hver figur.
// Lastes først når visningen er nær skjermen.
import * as THREE from "./vendor/three.module.min.js";
import { GLTFLoader } from "./vendor/GLTFLoader.js";
import { MeshoptDecoder } from "./vendor/meshopt_decoder.module.js";

export function mount(stage) {
  const models = JSON.parse(stage.dataset.models || "[]");
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setClearColor(0x000000, 0);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
  stage.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x4a5a50, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.3);
  sun.position.set(18, 40, 30);
  scene.add(sun);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 500);
  const SIZE = 64; // cm, bredden som må få plass i visningen
  const HH = SIZE * 0.7; // halv høyde av synsfeltet i cm, litt over midten
  const fit = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    const d = HH / Math.tan((30 * Math.PI) / 360);
    // Figurene plasseres i nedre del av visningen, så etikettene får plass over dem.
    camera.position.set(0, HH * 0.4, d);
    camera.lookAt(0, HH * 0.4, 0);
  };
  new ResizeObserver(fit).observe(stage);
  fit();

  const layer = document.createElement("div");
  layer.className = "rat3d-labels";
  stage.appendChild(layer);

  const Y = new THREE.Vector3(0, 1, 0);
  const pieces = []; // { holder, x, labels: [{el, L, anchor}] }

  const anchorsFrom = (model) => {
    model.updateMatrixWorld(true);
    const pts = [];
    const v = new THREE.Vector3();
    model.traverse((o) => {
      if (!o.isMesh) return;
      const p = o.geometry.attributes.position;
      for (let i = 0; i < p.count; i += 4) pts.push(v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).clone());
    });
    if (!pts.length) return {};
    // Modellen ligger langs Z-aksen før vi roterer den: finn endene og den tynneste enden (halen).
    const minZ = Math.min(...pts.map((p) => p.z)), maxZ = Math.max(...pts.map((p) => p.z));
    const minY = Math.min(...pts.map((p) => p.y)), maxY = Math.max(...pts.map((p) => p.y));
    const span = maxZ - minZ, tip = span * 0.1, cy = (minY + maxY) / 2;
    const spread = (zFrom, zTo) => {
      const s = pts.filter((p) => p.z >= zFrom && p.z <= zTo);
      return { avg: s.length ? s.reduce((a, p) => a + Math.hypot(p.x, p.y - cy), 0) / s.length : Infinity, s };
    };
    const lo = spread(minZ, minZ + tip), hi = spread(maxZ - tip, maxZ);
    const tailLow = lo.avg < hi.avg;
    const tailPts = tailLow ? lo.s : hi.s, headPts = tailLow ? hi.s : lo.s;
    const mean = (arr, fallback) => {
      const a = arr.length ? arr : fallback;
      return a.reduce((acc, p) => acc.add(p), new THREE.Vector3()).multiplyScalar(1 / Math.max(1, a.length));
    };
    const zMid = (minZ + maxZ) / 2;
    const body = pts.filter((p) => Math.abs(p.z - zMid) < span * 0.12);
    const tailHalf = pts.filter((p) => (tailLow ? p.z < zMid : p.z > zMid));
    const foot = tailHalf.filter((p) => p.y < minY + (maxY - minY) * 0.12);
    const top = body.filter((p) => p.y > maxY - (maxY - minY) * 0.1);
    const floor = body.filter((p) => p.y < minY + (maxY - minY) * 0.06);
    return {
      body: mean(body, pts),
      top: mean(top, body.length ? body : pts),
      head: mean(headPts, pts),
      tail: mean(tailPts, pts),
      foot: mean(foot, tailHalf.length ? tailHalf : pts),
      floor: mean(floor, body.length ? body : pts),
    };
  };

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  let pending = models.length;
  const done = () => { if (--pending === 0) stage.classList.add("live"); };

  for (const M of models) {
    const holder = new THREE.Group();
    holder.position.x = M.x || 0;
    scene.add(holder);
    const chips = (M.labels || []).map((L) => {
      const el = document.createElement("div");
      el.className = "rat3d-lbl" + (L.name ? " name" : "");
      el.innerHTML = L.name ? `<b>${L.name}</b>` : `<b>${L.k}</b>${L.v}`;
      layer.appendChild(el);
      const dot = document.createElement("div");
      dot.className = "rat3d-dot";
      if (L.name) dot.style.display = "none";
      layer.appendChild(dot);
      return { el, dot, L, anchor: null };
    });
    pieces.push({ holder, chips, a: 0 });
    loader.load(M.src, (gltf) => {
      const model = gltf.scene;
      const box = new THREE.Box3().setFromObject(model);
      const dim = new THREE.Vector3();
      box.getSize(dim);
      const s = (M.len || 40) / Math.max(dim.x, dim.y, dim.z);
      model.scale.setScalar(s);
      const c = new THREE.Box3().setFromObject(model).getCenter(new THREE.Vector3());
      model.position.sub(c);
      const anchors = anchorsFrom(model);
      // Legg figuren langs X-aksen, så de to kan stå side om side.
      model.rotation.y = Math.PI / 2;
      holder.add(model);
      for (const k in anchors) anchors[k].applyAxisAngle(Y, Math.PI / 2);
      chips.forEach((ch) => { ch.anchor = anchors[ch.L.at] || null; });
      done();
    }, undefined, () => { stage.classList.add("err"); done(); });
  }

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let visible = true;
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(stage);

  // Musestyring: dra for å rotere. Vanlig rotasjon fortsetter når du slipper.
  let angle = 0, dragging = false, x0 = 0, a0 = 0;
  const cv = renderer.domElement;
  cv.style.cursor = "grab";
  cv.style.touchAction = "pan-y";
  cv.addEventListener("pointerdown", (e) => { dragging = true; x0 = e.clientX; a0 = angle; cv.setPointerCapture(e.pointerId); cv.style.cursor = "grabbing"; });
  cv.addEventListener("pointermove", (e) => { if (dragging) angle = a0 + (e.clientX - x0) * 0.012; });
  const stop = () => { dragging = false; cv.style.cursor = "grab"; };
  cv.addEventListener("pointerup", stop);
  cv.addEventListener("pointercancel", stop);

  const w = new THREE.Vector3();
  const r = new THREE.Vector3();
  let last = performance.now();
  (function loop() {
    requestAnimationFrame(loop);
    if (!visible) return;
    const now = performance.now();
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (!dragging && !reduce) angle += dt * 0.32;
    const a = angle;
    const cw = stage.clientWidth, chh = stage.clientHeight;
    for (const p of pieces) {
      p.holder.rotation.y = a;
      for (const c of p.chips) {
        if (!c.anchor) { c.el.style.opacity = 0; c.dot.style.opacity = 0; continue; }
        w.copy(c.anchor).applyAxisAngle(Y, a).add(new THREE.Vector3(p.holder.position.x, 0, 0)).project(camera);
        const x = (w.x * 0.5 + 0.5) * cw, y = (-w.y * 0.5 + 0.5) * chh;
        const vis = w.z < 1 ? 1 : 0;
        // Delen som vender mot betrakteren vises tydelig, delen på baksiden blekner og legges bak figuren.
        r.copy(c.anchor).applyAxisAngle(Y, a);
        const near = r.z > 0;
        c.el.style.opacity = vis * (near ? 1 : 0.22);
        c.el.style.zIndex = near ? 3 : 1;
        c.dot.style.opacity = vis * (near ? 1 : 0.22);
        c.dot.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%)`;
        c.el.style.transform = `translate(${x + (c.L.dx || 0)}px, ${y + (c.L.dy || 0)}px) translate(-50%, -50%)`;
      }
    }
    renderer.render(scene, camera);
  })();
}
