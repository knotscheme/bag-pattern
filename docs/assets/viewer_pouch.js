// 折りたたみスマホショルダー（sacoche_fold_pouch）の 3D。寸法は window.SPEC3D（mm）。y が上、原点は底面中央。
// 前ポーチ（+z 側）の後ろにフラップ（-z 側）が重なり、上端のヒンジで回転して開く。
(function () {
  const { THREE, OrbitControls, GLTFExporter, RoomEnvironment, RoundedBoxGeometry } = window.T3;
  const S = window.SPEC3D;
  const W = S.W, H = S.H, D = S.D, FT = 5;          // FT：フラップの厚み

  // ---------- シーン ----------
  const wrap = document.getElementById('view');
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.2;
  wrap.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  function syncBg() {
    const own = getComputedStyle(wrap).backgroundColor, body = getComputedStyle(document.body).backgroundColor;
    scene.background = new THREE.Color(own && own !== 'rgba(0, 0, 0, 0)' && own !== 'transparent' ? own : (body || '#eceef0'));
  }
  syncBg();
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', syncBg); } catch (e) {}
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.8;
  const camera = new THREE.PerspectiveCamera(30, 1, 1, 6000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const key = new THREE.DirectionalLight(0xffffff, 1.6);
  key.position.set(-300, 600, 500); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -500, right: 500, top: 800, bottom: -300, near: 10, far: 2000 });
  const rim = new THREE.DirectionalLight(0xffffff, 0.8); rim.position.set(400, 300, -500);
  scene.add(key, rim, new THREE.HemisphereLight(0xffffff, 0x999999, 0.5));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.ShadowMaterial({ opacity: 0.18 }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.5; ground.receiveShadow = true; scene.add(ground);

  // ---------- 材質（ナイロン帆布の織り目・メッシュの穴をその場で描く） ----------
  function canvasTex(N, draw, srgb) {
    const c = document.createElement('canvas'); c.width = c.height = N; draw(c.getContext('2d'), N);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  const weaveN = canvasTex(256, (g, N) => {                       // 平織りの凹凸（法線マップ）
    const im = g.createImageData(N, N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4, cell = ((x >> 2) + (y >> 2)) & 1;
      const sx = Math.sin((x % 4) / 4 * Math.PI), sy = Math.sin((y % 4) / 4 * Math.PI);
      const nx = cell ? 0.5 + 0.18 * Math.cos((x % 4) / 4 * Math.PI) : 0.5, ny = cell ? 0.5 : 0.5 + 0.18 * Math.cos((y % 4) / 4 * Math.PI);
      im.data[i] = nx * 255; im.data[i + 1] = ny * 255; im.data[i + 2] = 230 + 25 * sx * sy; im.data[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
  weaveN.repeat.set(12, 12);
  const col = new THREE.Color(S.color || '#2a2a2c');
  const grainN = canvasTex(512, (g, N) => {                       // 革のシボ（細かいランダムな粒）の法線マップ
    const h = new Float32Array(N * N);
    for (let i = 0; i < N * N; i++) h[i] = Math.random();
    for (let k = 0; k < 3; k++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x; h[i] = (h[i] * 2 + h[y * N + (x + 1) % N] + h[((y + 1) % N) * N + x]) / 4;
    }
    const im = g.createImageData(N, N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4, a = h[y * N + x], dx = h[y * N + (x + 1) % N] - a, dy = h[((y + 1) % N) * N + x] - a;
      im.data[i] = 128 - dx * 300; im.data[i + 1] = 128 - dy * 300; im.data[i + 2] = 255; im.data[i + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
  grainN.repeat.set(3, 3);
  const leather = (name, k) => new THREE.MeshPhysicalMaterial({ name, color: col.clone().multiplyScalar(k), roughness: 0.55, clearcoat: 0.25, clearcoatRoughness: 0.5,
    sheen: 0.2, sheenRoughness: 0.6, sheenColor: new THREE.Color(0x777777), normalMap: grainN, normalScale: new THREE.Vector2(0.35, 0.35) });
  const M = {
    fabric: leather('表革', 1),
    fabric2: leather('表革（ポケット）', 0.9),
    webbing: leather('革テープ', 0.85),
    metal: new THREE.MeshStandardMaterial({ name: '金具', color: 0x9a9ca0, roughness: 0.3, metalness: 1 }),
    plastic: new THREE.MeshStandardMaterial({ name: '樹脂パーツ', color: 0x18191b, roughness: 0.45, metalness: 0.1 }),
    teeth: new THREE.MeshStandardMaterial({ name: 'ファスナー', color: 0x121314, roughness: 0.5 }),
    cord: new THREE.MeshStandardMaterial({ name: '引き手コード', color: 0x2a2b2e, roughness: 0.9 }),
    label: new THREE.MeshStandardMaterial({ name: 'ロゴ', color: 0x141516, roughness: 0.3 }),
    thread: new THREE.MeshStandardMaterial({ name: 'ステッチ糸', color: 0x2b2c2f, roughness: 0.6 }),
  };
  const meshTex = canvasTex(256, (g, N) => {                       // メッシュ：白地に穴（alphaMap は黒＝透明）
    g.fillStyle = '#fff'; g.fillRect(0, 0, N, N); g.fillStyle = '#000';
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { g.beginPath(); g.arc((x + (y % 2) * 0.5) * N / 16, (y + 0.5) * N / 16, N / 16 * 0.32, 0, Math.PI * 2); g.fill(); }
  });
  meshTex.repeat.set(W / 40, (H * 0.6) / 40);
  M.mesh = new THREE.MeshStandardMaterial({ name: 'メッシュ', color: col.clone().lerp(new THREE.Color(0x6a6c70), 0.45), roughness: 0.8, alphaMap: meshTex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide });

  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);
  const add = (parent, mesh, name) => { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; };
  const rbox = (parent, name, w, h, d, mat, r) => add(parent, new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat), name);
  const groupOf = (name, parent = bag) => { const g = new THREE.Group(); g.name = name; parent.add(g); return g; };
  const stitchMats = [];
  const flapStitch = [];
  function stitch(pts, out = stitchMats) {                       // 1針ずつ（針目2.2mm・ピッチ3mm）
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], L = a.distanceTo(b), n = Math.floor(L / 3);
      for (let k = 0; k < n; k++) {
        const p = a.clone().lerp(b, (k + 0.5) / n), dir = b.clone().sub(a).normalize();
        out.push(new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir), new THREE.Vector3(1, 1, 1)));
      }
    }
  }
  const V = (x, y, z) => new THREE.Vector3(x, y, z);

  // ---------- 前ポーチ（ふっくらした薄い箱） ----------
  const pouch = groupOf('前ポーチ');
  const pg = new RoundedBoxGeometry(W, H, D, 6, 5);
  { const p = pg.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (Math.abs(z) > D / 2 - 3) {
        const f = Math.max(0, 1 - Math.pow(x / (W / 2), 2)) * Math.max(0, 1 - Math.pow(y / (H / 2), 2));
        p.setZ(i, z + Math.sign(z) * 2.6 * f);
      }
    }
    pg.computeVertexNormals();
    const uv = pg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * W / 120, uv.getY(i) * H / 120); }
  const body = add(pouch, new THREE.Mesh(pg, M.fabric), '前ポーチ本体'); body.position.set(0, H / 2, 0);
  const zf = D / 2 + 2.3;                                        // 前面の表（ふくらみ込み）
  // 縁のバインダー（前後の縫い目）
  for (const z of [D / 2 - 1.2, -D / 2 + 1.2]) {                // 前後の縫い目（角の外周に沿った細い玉）
    for (const [a, b] of [[V(-W / 2 + 5, 0.3, z), V(W / 2 - 5, 0.3, z)], [V(W / 2 - 0.3, 5, z), V(W / 2 - 0.3, H - 5, z)], [V(-W / 2 + 5, H - 0.3, z), V(W / 2 - 5, H - 0.3, z)]]) {
      const m = add(pouch, new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, a.distanceTo(b), 6), M.webbing), '縫い目');
      m.position.copy(a.clone().add(b).multiplyScalar(0.5)); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize());
    }
  }
  // 前ポケット（窓ファスナー）
  const fy = H - S.fpTop, fw = S.fpW;
  rbox(pouch, '前ポケットの窓', fw, 4, 0.8, M.teeth, 0.4).position.set(0, fy, zf - 0.6);
  for (let x = -fw / 2 + 1.5; x < fw / 2 - 1; x += 1.6) rbox(pouch, '務歯', 0.9, 1.1, 0.6, M.teeth, 0.2).position.set(x, fy + ((Math.round(x / 1.6) % 2) ? 0.35 : -0.35), zf - 0.2);
  stitch([V(-fw / 2 - 2, fy + 4, zf), V(fw / 2 + 2, fy + 4, zf), V(fw / 2 + 2, fy - 4, zf), V(-fw / 2 - 2, fy - 4, zf), V(-fw / 2 - 2, fy + 4, zf)]);
  function puller(parent, at, dirDown, name) {                     // スライダー＋コード＋樹脂の引き手
    rbox(parent, name + ' スライダー', 6, 9, 4, M.plastic, 1.2).position.copy(at);
    const a = at.clone().add(V(0, -5, 1.5)), b = a.clone().add(dirDown.clone().multiplyScalar(18));
    add(parent, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a, a.clone().lerp(b, 0.5).add(V(1, 0, 1)), b]), 20, 0.9, 6, false), M.cord), name + ' コード');
    const tip = rbox(parent, name + ' 引き手', 5, 12, 4, M.plastic, 1.6); tip.position.copy(b.clone().add(dirDown.clone().multiplyScalar(6)));
  }
  puller(pouch, V(-fw / 2 + 3, fy, zf + 2), V(0.15, -1, 0.1).normalize(), '前ポケット');
  // サイドファスナー（左辺）
  const sx = -W / 2 - 0.6;
  for (let y = 6; y < H - 6; y += 1.6) rbox(pouch, '務歯', 0.8, 1, 1.4, M.teeth, 0.2).position.set(sx, y, ((Math.round(y / 1.6) % 2) ? 0.5 : -0.5));
  puller(pouch, V(sx - 1.5, H - 16, 0), V(-0.35, -1, 0).normalize(), 'サイド');
  // ロゴ（立体のプレート。ブランドの文字は入れない）
  rbox(pouch, 'ロゴ位置', S.logoW, S.logoH, 1.2, M.label, 0.6).position.set(W / 2 - 15 - S.logoW / 2, S.logoBottom + S.logoH / 2, zf - 0.6);
  // 内面（-z）：スリットポケット2段・底バンド・マグネット
  const zi = -D / 2 - 2.3;
  for (const [i, top] of S.slipTops.entries()) {
    const h = H - S.band - top;
    rbox(pouch, 'スリットポケット' + (i + 1), W - 4, h, 1.4, i ? M.fabric : M.fabric2, 0.6).position.set(0, S.band + h / 2, zi - 0.4 - i * 1.4);
    stitch([V(-W / 2 + 3, S.band + h - 6, zi - 1.2 - i * 1.4), V(W / 2 - 3, S.band + h - 6, zi - 1.2 - i * 1.4)]);
  }
  rbox(pouch, '底バンド', W - 2, S.band, 2, M.fabric, 0.8).position.set(0, S.band / 2, zi - 2.6);
  const mag1 = add(pouch, new THREE.Mesh(new THREE.CylinderGeometry(S.magnet / 2, S.magnet / 2, 1, 32), M.fabric), 'マグネット凸'); mag1.rotation.x = Math.PI / 2; mag1.position.set(0, S.band / 2, zi - 3.9);

  // ---------- フラップ（ヒンジで回る） ----------
  const hinge = groupOf('フラップ'); hinge.position.set(0, H, -D / 2 - FT / 2 - 0.5);
  const flap = new THREE.Group(); flap.name = 'フラップ本体'; hinge.add(flap);
  const fl = rbox(flap, 'フラップ', W, H, FT, M.fabric, 2.4); fl.position.set(0, -H / 2, 0);
  // 外側（-z）：背面ポケット
  const bpTop = -S.backPocket;
  rbox(flap, '背面ポケット', W - 1, H + bpTop - 1, 1.2, M.fabric2, 0.6).position.set(0, -H + (H + bpTop) / 2, -FT / 2 - 0.5);
  stitch([V(-W / 2 + 2, bpTop - 3, -FT / 2 - 1.2), V(W / 2 - 2, bpTop - 3, -FT / 2 - 1.2)], flapStitch);   // フラップと一緒に動く
  // 内側（+z）：先端バンド・ファスナー・メッシュ・マグネット
  const mh = H - S.topBand - S.hingeBand;
  const mp = add(flap, new THREE.Mesh(new THREE.PlaneGeometry(W - 6, mh), M.mesh), 'メッシュポケット'); mp.position.set(0, -S.hingeBand - mh / 2, FT / 2 + 0.8);
  const zy = -H + S.topBand;
  for (let x = -W / 2 + 6; x < W / 2 - 6; x += 1.6) rbox(flap, '務歯', 1, 1.4, 0.8, M.teeth, 0.2).position.set(x, zy + ((Math.round(x / 1.6) % 2) ? 0.5 : -0.5), FT / 2 + 0.9);
  const mag2 = add(flap, new THREE.Mesh(new THREE.CylinderGeometry(S.magnet / 2, S.magnet / 2, 1, 32), M.fabric), 'マグネット凹'); mag2.rotation.x = Math.PI / 2; mag2.position.set(0, -H + S.topBand / 2, FT / 2 + 0.6);
  puller(flap, V(W / 2 - 8, zy, FT / 2 + 2.5), V(1, -0.2, 0.1).normalize(), 'メッシュ');


  // ---------- ヒンジ・Dカン・ショルダー ----------
  const hw = S.hingeW, top = groupOf('ヒンジ');
  const fold = new THREE.Group(); fold.name = '折り山'; top.add(fold);
  { const R = FT / 2 + 1.2, g = new THREE.CylinderGeometry(R, R, W - 1, 24, 1, true, 0, Math.PI);   // 半円筒＝柔らかく折れた革
    const m = add(fold, new THREE.Mesh(g, M.fabric), '折り山'); m.rotation.z = Math.PI / 2;   // 軸を左右方向に、上半分の弧
    m.position.set(0, H - 0.5, -D / 2 - FT / 2 - 0.3); }
  const ringPos = [];
  for (const s of [-1, 1]) {
    const tab = rbox(top, '革テープの耳', 9, hw * 0.55, 3, M.webbing, 1.2); tab.position.set(s * (W / 2 + 3.5), H - 3, -D / 2 - FT / 2);
    const ring = add(top, new THREE.Mesh(new THREE.TorusGeometry(hw * 0.28, 1.2, 10, 30), M.metal || M.plastic), 'Dカン');
    ring.position.set(s * (W / 2 + 10), H - 3, -D / 2 - FT / 2); ring.rotation.y = Math.PI / 2;
    ringPos.push(ring.position.clone());
  }
  const strapG = groupOf('ショルダー');
  const hookTop = [];
  for (const p of ringPos) {                                     // 回転ナスカン
    const hk = rbox(strapG, 'ナスカン', 6, 30, 4, M.plastic, 2); hk.position.copy(p).add(V(0, 18, 0));
    hookTop.push(p.clone().add(V(0, 34, 0)));
  }
  // ストラップ：肩に掛けたときの形を平置きの帯で表す（片側にコキ）
  const drop = 330;
  const sc = new THREE.CatmullRomCurve3([hookTop[0], V(hookTop[0].x + 5, H + drop * 0.45, -FT / 2), V(-W * 0.25, H + drop, -FT / 2),
    V(W * 0.25, H + drop, -FT / 2), V(hookTop[1].x - 5, H + drop * 0.45, -FT / 2), hookTop[1]]);
  { const N = 220, sw = S.strapW, pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const t = i / N, p = sc.getPointAt(t), tg = sc.getTangentAt(t), nrm = V(0, 0, 1), side = tg.clone().cross(nrm).normalize();
      for (const s of [-1, 1]) { const q = p.clone().addScaledVector(side, s * sw / 2); pos.push(q.x, q.y, q.z); }   // 帯の面を正面に向ける
    }
    for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const st = add(strapG, new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'ショルダー（ウェビング）', color: 0x1c1d1f, roughness: 0.85, normalMap: weaveN, normalScale: new THREE.Vector2(0.8, 0.8), side: THREE.DoubleSide })), 'ショルダー ウェビング');
    const kp = sc.getPointAt(0.82); rbox(strapG, 'コキ', sw + 4, 6, 4, M.plastic, 1.2).position.copy(kp);
  }

  // ステッチ（まとめて1つの InstancedMesh に）
  { const tg = new THREE.CapsuleGeometry(0.28, 1.6, 3, 6), im = new THREE.InstancedMesh(tg, M.thread, stitchMats.length);
    stitchMats.forEach((m, i) => im.setMatrixAt(i, m)); im.name = 'ステッチ'; bag.add(im);
    const fm = new THREE.InstancedMesh(tg, M.thread, flapStitch.length);
    flapStitch.forEach((m, i) => fm.setMatrixAt(i, m)); fm.name = 'ステッチ'; flap.add(fm); }

  // ---------- 開閉 ----------
  let openT = 0, openTarget = 0;
  // 0：閉じて立てた状態／1：開いて机に平置き（写真7のように内側＝メッシュとスリットポケットが上を向く）
  const ease = (x) => x * x * (3 - 2 * x);
  function applyOpen(t) {
    const a = ease(Math.min(1, t * 1.6)), b = ease(Math.max(0, (t - 0.25) / 0.75));
    hinge.rotation.x = -Math.PI * b;                                  // フラップを折り山で開く
    hinge.position.z = (-D / 2 - FT / 2 - 0.5) * (1 - b) + (D / 2 - FT / 2 - 0.5) * b;
    fold.visible = b < 0.05;
    const th = -Math.PI / 2 * a, cx_ = ringPos[1].x, cy_ = ringPos[1].y;   // ショルダーは右のDカンを軸に横へ逃がす
    strapG.rotation.z = th;
    strapG.position.set(cx_ - (cx_ * Math.cos(th) - cy_ * Math.sin(th)), cy_ - (cx_ * Math.sin(th) + cy_ * Math.cos(th)), 0);
    bag.rotation.x = (Math.PI / 2) * a;                               // 本体を寝かせる（内側が上）
    bag.position.set(0, (D / 2) * a, -H * a);
  }
  window.__setOpen = (o) => { openTarget = o ? 1 : 0; openT = openTarget; applyOpen(openT); };   // 比較画像用（すぐに切り替え）

  // ---------- カメラ・操作 ----------
  const cy = (H + 330) * 0.45;
  const views = { '斜め': [-330, 240, 430], '正面': [0, cy, 1150], '背面': [0, cy, -1150], '側面（ファスナー）': [-1150, cy, 0], '開いた内側': [0, 1000, 260] };
  let lastView = '斜め';
  function setView(k) {
    lastView = k;
    const open = k === '開いた内側';
    if (open !== (openTarget === 1)) openTarget = open ? 1 : 0;          // 開いた内側だけ開く。他の視点では閉じる
    const tg = V(0, open ? 0 : (k === '斜め' ? H * 0.62 : cy), 0), f = Math.max(1, 1.05 / camera.aspect);   // 縦長の画面では引いて全体を入れる
    camera.position.copy(tg.clone().add(V(...views[k]).sub(tg).multiplyScalar(f))); controls.target.copy(tg); controls.update();
  }
  setView('斜め');
  const bar = document.getElementById('views');
  for (const k of Object.keys(views)) { const b = document.createElement('button'); b.textContent = k; b.onclick = () => setView(k); bar.appendChild(b); }
  const ob = document.createElement('button'); ob.textContent = '開く／閉じる'; ob.onclick = () => setView(openTarget ? '斜め' : '開いた内側'); bar.appendChild(ob);
  document.getElementById('toggle-rotate').onclick = (e) => { controls.autoRotate = !controls.autoRotate; e.target.setAttribute('aria-pressed', controls.autoRotate); };

  function exportGLB() { return new Promise((res, rej) => new GLTFExporter().parse(bag, res, rej, { binary: true })); }
  window.exportGLB = exportGLB;
  const saveBtn = document.getElementById('save-glb');
  if (saveBtn) saveBtn.onclick = async () => {
    const buf = await exportGLB(); const el = document.createElement('a');
    el.href = URL.createObjectURL(new Blob([buf], { type: 'model/gltf-binary' })); el.download = S.id + '.glb'; el.click();
  };
  window.__silhouette = (dir, bodyOnly) => {
    strapG.visible = !bodyOnly;
    const black = new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide });
    bag.traverse(o => { if (o.isMesh) o.material = black; });
    scene.background = new THREE.Color(0xffffff); ground.visible = false; renderer.toneMapping = THREE.NoToneMapping;
    camera.fov = 3; camera.near = 100; camera.far = 20000; camera.updateProjectionMatrix();
    const Dd = 9000, c = (H + 300) / 2;
    camera.position.set(...{ front: [0, c, Dd], back: [0, c, -Dd], right: [Dd, c, 0], left: [-Dd, c, 0] }[dir]);
    controls.target.set(0, c, 0); controls.enableDamping = false; controls.update();
  };
  window.__view = (pos, tgt) => { camera.position.set(...pos); controls.target.set(...tgt); controls.update(); };
  function resize() { const w = wrap.clientWidth, h = wrap.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  window.addEventListener('resize', () => { resize(); setView(lastView); }); resize(); setView('斜め');
  renderer.setAnimationLoop(() => {
    if (openT !== openTarget) { openT += Math.sign(openTarget - openT) * 0.04; if (Math.abs(openT - openTarget) < 0.04) openT = openTarget; applyOpen(openT); }
    controls.update(); renderer.render(scene, camera);
  });
  window.__debugHide = (name) => bag.traverse(o => { if (o.name === name) o.visible = false; });
  window.__ready = true;
})();
