/* Первый экран главной: 3D-сцена «робот красит стену».
   Пока посетитель прокручивает, экран стоит на месте, робот проходит стену полосами от пола до потолка
   и стена из серого бетона становится окрашенной. Это схема работы, а не съёмка с объекта.
   Без WebGL или при «уменьшении движения» остаётся прежняя плоская схема (или готовый кадр без прокрутки). */
import * as THREE from './vendor/three.module.min.js';

const hero = document.querySelector('.hero.home');
const canvas = hero && hero.querySelector('.stage-gl canvas');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

function webgl() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; }
}

/* место под сцену занимаем сразу, а тяжёлую часть запускаем, когда страница уже загрузилась и браузер свободен:
   так первый экран не подтормаживает при открытии */
if (hero && canvas && webgl()) {
  document.documentElement.classList.add('gl3d');
  const go = () => ('requestIdleCallback' in window ? requestIdleCallback(start, { timeout: 1200 }) : setTimeout(start, 250));
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
}

function start() {
  /* стили сцены должны быть на месте: если браузер взял старый файл стилей, оставляем плоскую схему */
  document.documentElement.classList.add('gl3d');
  if (getComputedStyle(canvas.parentNode).display === 'none') { document.documentElement.classList.remove('gl3d'); return; }
  const C = { night: 0x0a141d, graphite: 0x0e1a25, ink: 0x172838, line: 0x2a4152, steel: 0x4a6274, mute: 0xa6bccb, signal: 0x78cdee, white: 0xffffff };
  const W = 8, H = 3, N = 8;                       // стена 8 × 3 м, 8 проходов
  const LANE = W / N;
  const HOLES = [ { x: 1.35, y: 0, w: 0.9, h: 2.1 }, { x: 5.0, y: 0.9, w: 1.4, h: 1.25 } ];   // дверь и окно, метры от левого нижнего угла

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(C.night);
  scene.fog = new THREE.Fog(C.night, 16, 34);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 80);

  /* свет: мягкий общий, рабочий прожектор сбоку и холодный контровой */
  scene.add(new THREE.HemisphereLight(0xcfe6f5, 0x0a141d, 0.85));
  const key = new THREE.DirectionalLight(0xffffff, 1.7);
  key.position.set(-4, 7, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  Object.assign(key.shadow.camera, { left: -7, right: 7, top: 6, bottom: -2, near: 1, far: 25 });
  key.shadow.radius = 4; key.shadow.bias = -0.0004;
  scene.add(key);
  const rim = new THREE.DirectionalLight(C.signal, 0.9);
  rim.position.set(6, 3, -2);
  scene.add(rim);

  /* пол: тёмная плита и чертёжная сетка */
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0x0f1d29, roughness: 0.95 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true;
  scene.add(floor);
  const grid = new THREE.GridHelper(40, 80, C.line, 0x15283a);
  grid.position.y = 0.002;
  scene.add(grid);

  /* стена: текстура на холсте. Серый бетон с рустами, окрашенные полосы, проёмы прозрачные */
  const TX = 1024, TY = Math.round(TX * H / W);
  const raw = document.createElement('canvas'); raw.width = TX; raw.height = TY;
  const paint = document.createElement('canvas'); paint.width = TX; paint.height = TY;
  (function concrete(g) {
    g.fillStyle = '#7d8b95'; g.fillRect(0, 0, TX, TY);
    const img = g.getImageData(0, 0, TX, TY), d = img.data;
    for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 26; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
    g.putImageData(img, 0, 0);
    for (let k = 0; k < 450; k++) {            // раковины и пятна
      g.fillStyle = `rgba(${Math.random() < 0.5 ? '40,52,60' : '160,172,180'},${0.05 + Math.random() * 0.1})`;
      const r = 0.5 + Math.random() * 3; g.beginPath(); g.arc(Math.random() * TX, Math.random() * TY, r, 0, 7); g.fill();
    }
    g.strokeStyle = 'rgba(30,42,50,.35)'; g.lineWidth = 2;   // швы плит
    for (let x = 1; x < 4; x++) { g.beginPath(); g.moveTo(x * TX / 4, 0); g.lineTo(x * TX / 4, TY); g.stroke(); }
    g.beginPath(); g.moveTo(0, TY * 0.52); g.lineTo(TX, TY * 0.52); g.stroke();
  })(raw.getContext('2d'));
  const wallTex = new THREE.CanvasTexture(paint);
  wallTex.colorSpace = THREE.SRGBColorSpace;
  wallTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const pg = paint.getContext('2d');
  const px = (m) => m / W * TX, py = (m) => TY - m / H * TY;   // метры → пиксели холста

  function drawWall(state, alpha = 1) {
    pg.globalCompositeOperation = 'source-over';
    pg.globalAlpha = 1;
    pg.drawImage(raw, 0, 0);
    pg.globalAlpha = alpha;
    pg.fillStyle = 'rgba(213,227,235,.94)';
    for (let i = 0; i < N; i++) {
      const x0 = i * LANE, a = state.lane > i ? 1 : state.lane === i ? state.lift : 0;
      if (a <= 0) continue;
      const up = i % 2 === 0, h = a * H, y0 = up ? 0 : H - h;
      pg.fillRect(px(x0) - 1, py(y0 + h), px(LANE) + 2, py(0) - py(h) + 1);
    }
    /* мокрый край текущего прохода и стыки полос */
    if (state.lane < N && state.lift > 0) {
      const i = state.lane, up = i % 2 === 0, yh = up ? state.lift * H : H - state.lift * H;
      const gr = pg.createLinearGradient(0, py(yh) + (up ? 15 : -15), 0, py(yh));
      gr.addColorStop(0, 'rgba(120,205,238,0)'); gr.addColorStop(1, 'rgba(120,205,238,.9)');
      pg.fillStyle = gr;
      pg.fillRect(px(i * LANE), up ? py(yh) : py(yh) - 15, px(LANE), 15);
    }
    pg.strokeStyle = 'rgba(14,26,37,.06)'; pg.lineWidth = 2;
    for (let i = 1; i < Math.min(state.lane + 1, N); i++) { pg.beginPath(); pg.moveTo(px(i * LANE), 0); pg.lineTo(px(i * LANE), TY); pg.stroke(); }
    pg.globalAlpha = 1;
    pg.globalCompositeOperation = 'destination-out'; pg.fillStyle = '#000';
    for (const o of HOLES) pg.fillRect(px(o.x), py(o.y + o.h), px(o.w), py(0) - py(o.h));
    wallTex.needsUpdate = true;
  }

  const wall = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.2), [
    new THREE.MeshStandardMaterial({ color: 0x5f6d77, roughness: 1 }), new THREE.MeshStandardMaterial({ color: 0x5f6d77, roughness: 1 }),
    new THREE.MeshStandardMaterial({ color: 0x5f6d77, roughness: 1 }), new THREE.MeshStandardMaterial({ color: 0x5f6d77, roughness: 1 }),
    new THREE.MeshStandardMaterial({ map: wallTex, roughness: 0.92, transparent: true, alphaTest: 0.5 }),
    new THREE.MeshStandardMaterial({ color: 0x3c4a54, roughness: 1 })
  ]);
  wall.position.set(0, H / 2, 0); wall.castShadow = true; wall.receiveShadow = true;
  scene.add(wall);
  /* откосы проёмов и чертёжный контур стены */
  const edges = new THREE.Group();
  const lineMat = new THREE.LineBasicMaterial({ color: C.signal, transparent: true, opacity: 0.55 });
  const rect = (x, y, w, h, z) => {
    const g = new THREE.BufferGeometry().setFromPoints([[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]].map(([a, b]) => new THREE.Vector3(a - W / 2, b, z)));
    edges.add(new THREE.Line(g, lineMat));
  };
  rect(0, 0, W, H, 0.102);
  for (const o of HOLES) {
    rect(o.x, o.y, o.w, o.h, 0.102);
    const reveal = new THREE.Mesh(new THREE.BoxGeometry(o.w, o.h, 0.2), new THREE.MeshStandardMaterial({ color: 0x0b1620, roughness: 1, side: THREE.BackSide }));
    reveal.position.set(o.x + o.w / 2 - W / 2, o.y + o.h / 2, 0);
    scene.add(reveal);
  }
  /* размерные линии над стеной: как на чертеже */
  rect(0, H + 0.25, W, 0, 0.1);
  for (let i = 0; i <= N; i++) {
    const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(i * LANE - W / 2, H + 0.17, 0.1), new THREE.Vector3(i * LANE - W / 2, H + 0.33, 0.1)]);
    edges.add(new THREE.Line(g, lineMat));
  }
  scene.add(edges);

  /* ---------- робот: тележка, мачта с кареткой, рука с распылителем ---------- */
  const mat = {
    body: new THREE.MeshStandardMaterial({ color: 0x1b2c3a, roughness: 0.55, metalness: 0.35, flatShading: true }),
    panel: new THREE.MeshStandardMaterial({ color: 0xdfe9ef, roughness: 0.45, metalness: 0.1, flatShading: true }),
    signal: new THREE.MeshStandardMaterial({ color: C.signal, roughness: 0.4, emissive: C.signal, emissiveIntensity: 0.25, flatShading: true }),
    steel: new THREE.MeshStandardMaterial({ color: 0x9fb3c1, roughness: 0.3, metalness: 0.85 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x0b1117, roughness: 0.9 })
  };
  const outline = (mesh, op = 0.35) => {
    const l = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, 30), new THREE.LineBasicMaterial({ color: C.signal, transparent: true, opacity: op }));
    mesh.add(l); return mesh;
  };
  const box = (w, h, d, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = true; b.receiveShadow = true; return b; };

  const robot = new THREE.Group();
  const ROBOT_Z = 1.1;
  robot.position.set(0, 0, ROBOT_Z);
  scene.add(robot);
  // тележка
  const base = outline(box(0.95, 0.32, 0.7, mat.body)); base.position.y = 0.26; robot.add(base);
  const deck = box(0.88, 0.05, 0.62, mat.panel); deck.position.y = 0.445; robot.add(deck);
  const stripe = box(0.96, 0.05, 0.71, mat.signal); stripe.position.y = 0.2; robot.add(stripe);
  const wheelG = new THREE.CylinderGeometry(0.11, 0.11, 0.08, 20);
  for (const [x, z] of [[-0.36, -0.3], [0.36, -0.3], [-0.36, 0.3], [0.36, 0.3]]) {
    const w = new THREE.Mesh(wheelG, mat.rubber); w.rotation.z = Math.PI / 2; w.position.set(x, 0.11, z); w.castShadow = true; robot.add(w);
  }
  // шкаф с электроникой и бак
  const cab = outline(box(0.38, 0.42, 0.32, mat.panel), 0.25); cab.position.set(0.2, 0.68, 0.14); robot.add(cab);
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.4, 20), mat.body); tank.position.set(-0.24, 0.67, 0.18); tank.castShadow = true; robot.add(tank);
  const tankCap = new THREE.Mesh(new THREE.CylinderGeometry(0.135, 0.135, 0.04, 20), mat.signal); tankCap.position.set(-0.24, 0.89, 0.18); robot.add(tankCap);
  // мачта
  const MAST_H = 3.05;
  const mast = outline(box(0.12, MAST_H, 0.12, mat.steel), 0.2); mast.position.set(0, 0.47 + MAST_H / 2, -0.18); robot.add(mast);
  const mastTop = box(0.2, 0.06, 0.2, mat.body); mastTop.position.set(0, 0.47 + MAST_H + 0.03, -0.18); robot.add(mastTop);
  // датчик на макушке: кольцо медленно крутится
  const lidar = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.07, 24), mat.body); lidar.position.set(0, 0.47 + MAST_H + 0.1, -0.18); robot.add(lidar);
  const lidarRing = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.012, 8, 32), mat.signal); lidarRing.rotation.x = Math.PI / 2; lidar.add(lidarRing);
  // каретка и рука
  const carriage = new THREE.Group(); robot.add(carriage);
  const car = outline(box(0.24, 0.22, 0.22, mat.panel), 0.4); carriage.add(car);
  const arm = box(0.07, 0.07, 0.4, mat.steel); arm.position.set(0, 0, -0.3); carriage.add(arm);
  const wrist = box(0.14, 0.14, 0.12, mat.body); wrist.position.set(0, 0, -0.53); carriage.add(wrist);
  const nozzle = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.1, 16), mat.signal); nozzle.rotation.x = -Math.PI / 2; nozzle.position.set(0, 0, -0.62); carriage.add(nozzle);
  // факел краски: облачко точек от сопла до стены
  const SP = 260, spGeo = new THREE.BufferGeometry(), spPos = new Float32Array(SP * 3), spSeed = new Float32Array(SP * 3);
  for (let i = 0; i < SP; i++) { spSeed[i * 3] = Math.random(); spSeed[i * 3 + 1] = Math.random() * 2 - 1; spSeed[i * 3 + 2] = Math.random() * 2 - 1; }
  spGeo.setAttribute('position', new THREE.BufferAttribute(spPos, 3));
  const spray = new THREE.Points(spGeo, new THREE.PointsMaterial({ color: 0xdff4fd, size: 0.022, transparent: true, opacity: 0.75, depthWrite: false }));
  carriage.add(spray);
  // кабель от тележки к каретке
  const cable = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(), new THREE.Vector3(0, 1, 0)]), 1, 0.01), mat.rubber);
  robot.add(cable);

  /* подсветка «зоны работы» на полу */
  const zone = new THREE.Mesh(new THREE.PlaneGeometry(LANE, 1.7), new THREE.MeshBasicMaterial({ color: C.signal, transparent: true, opacity: 0.07, depthWrite: false }));
  zone.rotation.x = -Math.PI / 2; zone.position.set(0, 0.004, ROBOT_Z);
  scene.add(zone);

  /* ---------- состояние по прогрессу 0…1 ---------- */
  const MOVE = 0.18;                                  // доля прохода на переезд к следующей полосе
  function stateAt(p) {
    const t = Math.min(p, 0.99999) * N, lane = Math.floor(t), f = t - lane;
    if (p >= 1) return { lane: N, lift: 0, x: (N - 0.5) * LANE, head: N % 2 ? H : 0.15, painting: false };
    const paintF = Math.min(f / (1 - MOVE), 1);
    const up = lane % 2 === 0;
    let x = (lane + 0.5) * LANE;
    if (f > 1 - MOVE && lane < N - 1) { const k = (f - (1 - MOVE)) / MOVE; x += LANE * k * k * (3 - 2 * k); }
    const yTop = H - 0.12, yBot = 0.15;
    const head = up ? yBot + (yTop - yBot) * paintF : yTop - (yTop - yBot) * paintF;
    return { lane, lift: paintF, x, head, painting: f < 1 - MOVE };
  }

  const hud = { n: hero.querySelector('#gl-n'), p: hero.querySelector('#gl-p'), b: hero.querySelector('#gl-b') };
  let wallTick = 0, cableY = -1, last = -1, mouse = { x: 0, y: 0 }, mx = 0, my = 0, clock = new THREE.Clock(), alive = true;

  function apply(p, dt) {
    const s = stateAt(p);
    robot.position.x = s.x - W / 2;
    carriage.position.set(0, Math.max(0.6, s.head), -0.18);
    zone.position.x = robot.position.x;
    spray.visible = s.painting && p > 0.0005;
    if (spray.visible) {
      const tt = clock.elapsedTime;
      for (let i = 0; i < SP; i++) {
        const k = (spSeed[i * 3] + tt * 2.4) % 1, r = 0.02 + k * 0.17;
        spPos[i * 3] = spSeed[i * 3 + 1] * r; spPos[i * 3 + 1] = spSeed[i * 3 + 2] * r; spPos[i * 3 + 2] = -0.67 - k * (ROBOT_Z - 0.18 - 0.67 - 0.1);
      }
      spGeo.attributes.position.needsUpdate = true;
    }
    lidar.rotation.y += dt * 2.2;
    // кабель провисает между тележкой и кареткой
    if (Math.abs(carriage.position.y - cableY) > 0.01) { cableY = carriage.position.y;
    const a = new THREE.Vector3(0.12, 0.47, -0.05), b = new THREE.Vector3(0.12, carriage.position.y - 0.05, -0.05);
    const mid = a.clone().lerp(b, 0.5).add(new THREE.Vector3(0.16, 0, 0.12));
    cable.geometry.dispose();
    cable.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a, mid, b]), 16, 0.012, 6); }
    if (p !== last && (++wallTick % 2 === 0 || p === 0 || p === 1)) { drawWall(s); last = p; }
    if (hud.n) {
      const done = Math.round(Math.min(1, p) * 100);
      hud.n.textContent = String(Math.min(N, s.lane + (s.lane < N ? 1 : 0)));
      hud.p.textContent = String(done);
      hud.b.style.setProperty('--p', (done / 100).toFixed(3));
    }
  }

  /* камера: медленно плавает между видом сбоку и видом спереди, слегка следит за роботом */
  const camA = { pos: new THREE.Vector3(-7.0, 1.35, 7.2), look: new THREE.Vector3(-2.7, 1.25, 0.6) };
  const camB = { pos: new THREE.Vector3(1.6, 2.6, 14.5), look: new THREE.Vector3(0.9, 1.45, 0) };
  const tmpP = new THREE.Vector3(), tmpL = new THREE.Vector3();
  let wide = true;
  function frame(t) {
    const e = 0.62 + 0.18 * Math.sin(t * 0.09);
    tmpP.lerpVectors(camA.pos, camB.pos, e); tmpL.lerpVectors(camA.look, camB.look, e);
    tmpL.x += (robot.position.x - tmpL.x) * 0.25;
    tmpP.x += mx * 0.6; tmpP.y += my * 0.35;
    if (!wide) { tmpL.x += (robot.position.x - tmpL.x) * 0.65; tmpP.x = tmpP.x * 0.45 + tmpL.x * 0.55; tmpP.z -= 2.5; tmpP.y = 1.6 + my * 0.2; tmpL.y = 1.35; }
    camera.position.copy(tmpP); camera.lookAt(tmpL);
  }

  function resize() {
    const box = canvas.parentNode, w = box.clientWidth, h = box.clientHeight;
    wide = w >= 900;
    renderer.setSize(w, h, false);
    canvas.style.width = '100%'; canvas.style.height = '100%';
    camera.aspect = w / h;
    // на широком экране сцена сдвигается вправо, освобождая место для текста; на узком уходит вниз под текст
    vw = w; vh = h;
    offset();
    need = true;
  }
  let need = true, vw = 1, vh = 1;
  function offset() {
    if (wide) camera.setViewOffset(vw, vh, -vw * 0.18, 0, vw, vh);
    else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(canvas.parentNode);

  if (!reduce && matchMedia('(hover:hover) and (pointer:fine)').matches) {
    hero.addEventListener('pointermove', (e) => { const r = hero.getBoundingClientRect(); mouse.x = (e.clientX - r.left) / r.width * 2 - 1; mouse.y = -((e.clientY - r.top) / r.height * 2 - 1); });
    hero.addEventListener('pointerleave', () => { mouse.x = 0; mouse.y = 0; });
  }

  let visible = true;
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; }).observe(hero);
  document.addEventListener('visibilitychange', () => { alive = !document.hidden; });

  /* цикл работы: проход за проходом (16 с), готовая стена (3 с), робот отъезжает к началу и стена снова серая (2,5 с) */
  const PAINT = 16, HOLD = 3, BACK = 2.5, CYCLE = PAINT + HOLD + BACK;
  let t = reduce ? PAINT : 0.6, wipe = 0, shown = false;
  function loop() {
    requestAnimationFrame(loop);
    if (!visible || !alive) { clock.getDelta(); return; }
    const dt = Math.min(clock.getDelta(), 0.05);
    if (!reduce) t = (t + dt) % CYCLE;
    let p = Math.min(t / PAINT, 1);
    wipe = 0;
    if (t > PAINT + HOLD) { const k = (t - PAINT - HOLD) / BACK; wipe = k; }
    mx += (mouse.x - mx) * Math.min(1, dt * 3); my += (mouse.y - my) * Math.min(1, dt * 3);
    apply(p, dt);
    if (wipe > 0) {                                   // отъезд к началу: плавный, краска уходит
      const e = wipe * wipe * (3 - 2 * wipe), s0 = stateAt(0);
      robot.position.x = (stateAt(1).x + (s0.x - stateAt(1).x) * e) - W / 2;
      carriage.position.y = Math.max(0.6, stateAt(1).head + (s0.head - stateAt(1).head) * e);
      zone.position.x = robot.position.x;
      drawWall(stateAt(1), 1 - e); last = -1;
    }
    frame(clock.elapsedTime);
    renderer.render(scene, camera);
    if (!shown) { shown = true; canvas.parentNode.classList.add('on'); }
  }
  resize();
  drawWall(stateAt(0));
  loop();
}
