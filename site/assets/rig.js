// 3D-visning av brunrotte og husmus side om side (leksikon, «Kan forveksles med»).
// Lastes først når seksjonen er nær skjermen, og bare der. Figurene er stiliserte
// modeller bygget i kode, skalert i cm i samme målestokk, så størrelsesforskjellen er riktig.
import * as THREE from "./vendor/three.module.min.js";

const FOV = 30;
const SPECIES = {
  rotte: { L: 21.5, H: 7.5, W: 6.5, legH: 2.4, head: 3.4, tail: 18, tailR: 0.42, earR: 0.55,
           color: 0x6b4f3a, belly: 0xb19270, ear: 0xa9766c, snout: "blunt", spin: 0.32, x: 17 },
  mus:    { L: 8, H: 3.2, W: 3.1, legH: 0.9, head: 1.7, tail: 8.5, tailR: 0.16, earR: 1.05,
            color: 0x9c958d, belly: 0xd6cec3, ear: 0xd7aaa2, snout: "pointy", spin: 0.42, x: -17 },
};

function material(color, roughness = 0.85) {
  return new THREE.MeshStandardMaterial({ color, roughness, metalness: 0 });
}

function buildAnimal(id) {
  const s = SPECIES[id];
  const g = new THREE.Group();
  const fur = material(s.color);
  const belly = material(s.belly);
  const ear = material(s.ear, 0.7);
  const dark = material(0x161616, 0.35);
  const bodyY = s.legH + s.H / 2;

  const body = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), fur);
  body.scale.set(s.L / 2, s.H / 2, s.W / 2);
  body.position.set(0, bodyY, 0);
  g.add(body);

  const under = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20), belly);
  under.scale.set((s.L / 2) * 0.8, (s.H / 2) * 0.5, (s.W / 2) * 0.66);
  under.position.set(0, bodyY - s.H * 0.24, 0);
  g.add(under);

  const hx = s.L / 2 + s.head * 0.3;
  const headY = bodyY + s.H * 0.12;
  const headGroup = new THREE.Group();
  headGroup.position.set(hx, headY, 0);
  g.add(headGroup);

  const head = new THREE.Mesh(new THREE.SphereGeometry(1, 36, 24), fur);
  head.scale.set(s.head, s.head * 0.86, s.head * 0.92);
  headGroup.add(head);

  let snoutTip;
  if (s.snout === "pointy") {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(s.head * 0.42, s.head * 1.25, 24), fur);
    cone.rotation.z = -Math.PI / 2;
    cone.position.set(s.head * 1.05, -s.head * 0.06, 0);
    headGroup.add(cone);
    snoutTip = new THREE.Vector3(hx + s.head * 1.7, headY - s.head * 0.06, 0);
  } else {
    const nose = new THREE.Mesh(new THREE.SphereGeometry(1, 30, 20), fur);
    nose.scale.set(s.head * 0.62, s.head * 0.52, s.head * 0.62);
    nose.position.set(s.head * 0.78, -s.head * 0.1, 0);
    headGroup.add(nose);
    snoutTip = new THREE.Vector3(hx + s.head * 1.45, headY - s.head * 0.1, 0);
  }

  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 10), dark);
  tip.position.copy(snoutTip).sub(new THREE.Vector3(hx, headY, 0)).add(new THREE.Vector3(0, 0, 0));
  headGroup.add(tip);

  for (const side of [-1, 1]) {
    const ex = new THREE.Mesh(new THREE.CircleGeometry(s.earR, 24), ear);
    ex.position.set(-s.head * 0.15, s.head * 0.78, side * s.head * 0.58);
    ex.rotation.set(-0.25, side > 0 ? 0 : Math.PI, 0);
    headGroup.add(ex);

    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), dark);
    eye.position.set(s.head * 0.5, s.head * 0.2, side * s.head * 0.7);
    headGroup.add(eye);
  }

  const legR = id === "rotte" ? 0.62 : 0.26;
  const legs = [
    [s.L * 0.3, s.W * 0.36], [s.L * 0.3, -s.W * 0.36],
    [-s.L * 0.28, s.W * 0.36], [-s.L * 0.28, -s.W * 0.36],
  ];
  for (const [x, z] of legs) {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(legR, legR * 0.8, s.legH, 12), fur);
    leg.position.set(x, s.legH / 2, z);
    g.add(leg);
  }

  // Halen: kurve som starter bak kroppen og følger en lett bøy.
  const tailGroup = new THREE.Group();
  tailGroup.position.set(-s.L / 2 * 0.96, bodyY - s.H * 0.08, 0);
  g.add(tailGroup);
  const t = s.tail;
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(-t * 0.32, -0.4, 0.2),
    new THREE.Vector3(-t * 0.66, -1.3, 0.5),
    new THREE.Vector3(-t, -2.2, 0.7),
  ]);
  const tail = new THREE.Mesh(new THREE.TubeGeometry(curve, 48, s.tailR, 10, false), fur);
  tailGroup.add(tail);

  return {
    group: g,
    tailGroup,
    anchors: {
      Kroppsstørrelse: new THREE.Vector3(0, bodyY + s.H * 0.25, 0),
      Snute: snoutTip,
      Hale: new THREE.Vector3(-s.L / 2 * 0.96 - t, bodyY - s.H * 0.08 - 2.2, 0.7),
    },
    tailTip: new THREE.Vector3(-t, -2.2, 0.7),
  };
}

function shadowTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const ctx = c.getContext("2d");
  const grd = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0, "rgba(0,0,0,0.38)");
  grd.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

export function mount(stage) {
  const data = JSON.parse(stage.querySelector(".rig-data").textContent);
  const canvasWrap = stage.querySelector(".rig-canvas");
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    return; // uten WebGL beholdes fotoene som de er
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  canvasWrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 500);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x3a4a40, 1.25));
  const sun = new THREE.DirectionalLight(0xffffff, 1.35);
  sun.position.set(18, 40, 30);
  scene.add(sun);
  const rim = new THREE.DirectionalLight(0xfff1d6, 0.6);
  rim.position.set(-30, 20, -20);
  scene.add(rim);

  const shadowTex = shadowTexture();
  const models = {};
  for (const id of ["rotte", "mus"]) {
    const m = buildAnimal(id);
    m.group.position.set(SPECIES[id].x, 0, 0);
    m.group.rotation.y = id === "rotte" ? 0.6 : -0.4;
    const sh = new THREE.Mesh(
      new THREE.PlaneGeometry(SPECIES[id].L * 2.2, SPECIES[id].L * 1.2),
      new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false })
    );
    sh.rotation.x = -Math.PI / 2;
    sh.position.set(SPECIES[id].x, 0.01, 0);
    scene.add(sh);
    scene.add(m.group);
    models[id] = m;
  }

  // Etiketter ligger over scenen og følger figurene i skjermbildet.
  const layer = stage.querySelector(".rig-labels");
  const labelEls = [];
  for (const side of ["A", "B"]) {
    const sp = data[side];
    const m = models[sp.id];
    for (const row of sp.labels) {
      const el = document.createElement("div");
      el.className = "rig-lbl" + (row.k ? " key" : "");
      el.innerHTML = `<b>${row.t}</b>${row.x}`;
      const dot = document.createElement("i");
      dot.className = "rig-dot" + (row.k ? " key" : "");
      layer.append(el, dot);
      labelEls.push({ el, dot, model: m, anchor: m.anchors[row.t] });
    }
    const name = document.createElement("div");
    name.className = "rig-name";
    name.textContent = sp.name;
    layer.append(name);
    labelEls.push({ el: name, model: m, anchor: new THREE.Vector3(0, 0, 0), nameTag: true });
  }

  function fit() {
    const w = canvasWrap.clientWidth || 600;
    const h = canvasWrap.clientHeight || 360;
    renderer.setSize(w, h, false);
    renderer.domElement.style.width = w + "px";
    renderer.domElement.style.height = h + "px";
    camera.aspect = w / h;
    const tan = Math.tan((FOV * Math.PI) / 360);
    const byWidth = 74 / (2 * tan * camera.aspect);
    const byHeight = 30 / (2 * tan);
    camera.position.set(0, 9, Math.max(byWidth, byHeight));
    camera.lookAt(0, 4, 0);
    camera.updateProjectionMatrix();
  }
  fit();
  new ResizeObserver(fit).observe(canvasWrap);

  // Automatisk rotasjon, dra for å snu figurene. Stillestående ved redusert bevegelse.
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let drag = null, lastInteract = -10, visible = true;
  const offset = { rotte: 0, mus: 0 };
  const canvas = renderer.domElement;
  canvas.style.touchAction = "pan-y";
  canvas.addEventListener("pointerdown", (e) => {
    drag = { x: e.clientX, id: e.pointerId };
    canvas.setPointerCapture(e.pointerId);
    lastInteract = performance.now() / 1000;
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x;
    drag.x = e.clientX;
    offset.rotte += dx * 0.012;
    offset.mus += dx * 0.012;
    lastInteract = performance.now() / 1000;
  });
  const endDrag = () => { drag = null; };
  canvas.addEventListener("pointerup", endDrag);
  canvas.addEventListener("pointercancel", endDrag);

  new IntersectionObserver((entries) => { visible = entries[0].isIntersecting; }).observe(stage);

  stage.classList.add("live");
  const start = performance.now();
  const v = new THREE.Vector3();
  const lblPos = (vec, world) => {
    v.copy(vec);
    world.updateMatrixWorld(true);
    v.applyMatrix4(world.matrixWorld).project(camera);
    return { x: (v.x + 1) / 2 * canvas.clientWidth, y: (1 - v.y) / 2 * canvas.clientHeight };
  };

  function frame() {
    requestAnimationFrame(frame);
    if (!visible) return;
    const now = performance.now() / 1000;
    const t = (performance.now() - start) / 1000;
    const idle = now - lastInteract > 2.5;
    for (const id of ["rotte", "mus"]) {
      const m = models[id];
      if (idle && !reduce) offset[id] += SPECIES[id].spin * (1 / 60);
      m.group.rotation.y = (id === "rotte" ? 0.6 : -0.4) + offset[id];
      // Hodet snuser og halen slår lett, slik at figuren virker levende.
      m.tailGroup.rotation.y = reduce ? 0 : Math.sin(t * 2.1 + (id === "mus" ? 1 : 0)) * 0.22;
      m.group.position.y = reduce ? 0 : Math.sin(t * 3.4 + (id === "mus" ? 0.8 : 0)) * 0.03;
    }
    renderer.render(scene, camera);

    const cw = canvas.clientWidth, ch = canvas.clientHeight;
    for (const it of labelEls) {
      const world = it.model.group;
      const p = it.nameTag ? lblPos(new THREE.Vector3(0, -1.5, 0), world) : lblPos(it.anchor, world);
      it.el.style.transform = it.nameTag
        ? `translate(${p.x}px, ${p.y}px) translate(-50%, 0)`
        : `translate(${p.x}px, ${p.y}px) translate(-50%, calc(-100% - 14px))`;
      if (it.dot) it.dot.style.transform = `translate(${p.x}px, ${p.y}px) translate(-50%, -50%)`;
      if (p.x < -40 || p.x > cw + 40 || p.y < -40 || p.y > ch + 40) it.el.style.opacity = 0;
      else it.el.style.opacity = "";
    }
  }
  frame();
}
