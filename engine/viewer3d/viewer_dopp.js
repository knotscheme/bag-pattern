// ダブルジップ トラベルポーチ（dopp_kit）の 3D。寸法は window.SPEC3D（mm）。x＝長さ、y＝上、z＝奥行き（前が +z）。原点は底面中央。
(function () {
  const { THREE, OrbitControls, GLTFExporter, RoomEnvironment, RoundedBoxGeometry } = window.T3;
  const S = window.SPEC3D;
  const W = S.W, H = S.H, D = S.D, R = S.R || 10, T = 2.4;   // R：稜線の丸み、T：壁の厚み（開いた状態）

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
    sheen: 0.2, sheenRoughness: 0.6, sheenColor: new THREE.Color(0x777777), normalMap: grainN, normalScale: new THREE.Vector2(0.12, 0.12) });   // スムース（シボはごく弱く）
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


  // =====================================================================================
  // 形（specs/dopp01_analysis.md）
  //  ・箱：x ∈ [-W/2, W/2]、y ∈ [0, H]、z ∈ [-D/2, D/2]。本体は前・底・後の一枚、右端（+x）は一枚マチ。
  //  ・ファスナーマチ：上面と左端面（-x）を一続きに。z 方向に 脇｜ファスナー｜中央ベルト｜ファスナー｜脇。
  //  ・閉じた状態：角の丸い箱。開いた状態：前のファスナーを開け、前面が下の稜線を軸に外へ倒れて内装が見える（写真3）。
  // =====================================================================================
  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);
  const add = (parent, mesh, name) => { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; };
  const rbox = (parent, name, w, h, d, mat, r) => add(parent, new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat), name);
  const grp = (name, parent) => { const g = new THREE.Group(); g.name = name; parent.add(g); return g; };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const BW = S.band, ZW = S.zipW, SW = (D - BW - 2 * ZW) / 2, zc = D / 2 - SW - ZW / 2;   // ファスナーの中心線 z = ±zc
  const lin = new THREE.MeshStandardMaterial({ name: '裏地', color: 0x18181a, roughness: 0.95, normalMap: weaveN, normalScale: new THREE.Vector2(0.4, 0.4), side: THREE.DoubleSide });
  const metal = new THREE.MeshStandardMaterial({ name: '金属ファスナー', color: 0x8d9095, roughness: 0.32, metalness: 1, envMapIntensity: 0.6 });
  const stitchSets = [];
  function stitch(parent, pts) {
    let set = stitchSets.find(s => s.parent === parent); if (!set) stitchSets.push(set = { parent, m: [] });
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], n = Math.max(1, Math.floor(a.distanceTo(b) / 3.2)), dir = b.clone().sub(a).normalize();
      for (let k = 0; k < n; k++) set.m.push(new THREE.Matrix4().compose(a.clone().lerp(b, (k + 0.5) / n), new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir), V(1, 1, 1)));
    }
  }
  // 上面→左上の角（半径 R）→左端面を通る道のり。t∈[0,L] → (x, y) と外向き法線
  const LA = W - R, LB = Math.PI * R / 2, LC = H - R, L = LA + LB + LC;
  function path(t, off = 0) {
    if (t <= LA) return { p: V(W / 2 - t, H + off, 0), n: V(0, 1, 0) };
    if (t <= LA + LB) { const a = (t - LA) / R; const c = V(-W / 2 + R, H - R, 0), n = V(-Math.sin(a), Math.cos(a), 0); return { p: c.clone().addScaledVector(n, R + off), n }; }
    return { p: V(-W / 2 - off, H - R - (t - LA - LB), 0), n: V(-1, 0, 0) };
  }
  // 奥行き方向の位置 z では、角の丸み（R）のぶん面が内側へ下がる
  const dome = (t, z) => { if (t > LA) return 0; const x = W / 2 - t; return 1.5 * Math.max(0, 1 - Math.pow(x / (W / 2), 2)) * Math.max(0, 1 - Math.pow(z / (D / 2), 2)); };   // 上面の盛り上がり
  const sink = (z) => { const e = Math.abs(z) - (D / 2 - R); return e > 0 ? R - Math.sqrt(Math.max(0, R * R - e * e)) : 0; };
  function stripAlong(parent, z0, z1, off, t0, t1, mat, name) {      // 道のりに沿った帯（ベルト・脇・テープ）
    const N = 120, pos = [], idx = [];
    for (let i = 0; i <= N; i++) { const t = t0 + (t1 - t0) * i / N, a = path(t, off - sink(z0) + dome(t, z0)).p, b = path(t, off - sink(z1) + dome(t, z1)).p; pos.push(a.x, a.y, z0, b.x, b.y, z1); }
    for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return add(parent, new THREE.Mesh(g, mat), name);
  }
  function teethAlong(parent, z, off, t0, t1) {
    for (let t = t0; t < t1; t += 1.7) {
      const o = (Math.round(t / 1.7) % 2) ? 1.1 : -1.1, { p, n } = path(t, off - sink(z + o * 0.8) + dome(t, z));
      const m = rbox(parent, '務歯', 1.2, 1.1, 2.4, metal, 0.25); m.position.set(p.x, p.y, z + o * 0.8);
      m.quaternion.setFromUnitVectors(V(0, 1, 0), n);
    }
  }
  function pullAt(parent, at, down, name) {                          // 金属スライダー＋小さな引き手
    rbox(parent, name + ' スライダー', 5, 7, 8, metal, 1.5).position.copy(at);
    const tab = rbox(parent, name + ' 引き手（革タブ）', 6, 3, 32, M.fabric, 1.2);    // 細長い黒い革タブ
    tab.position.copy(at.clone().add(down.clone().multiplyScalar(19))); tab.lookAt(tab.position.clone().add(down));
  }

  // ---------------- 閉じた状態（角の丸い一つの箱） ----------------
  const closed = grp('閉じた状態', bag);
  { const g = new RoundedBoxGeometry(W, H, D, 6, R), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {                             // 前後の面と上面をわずかにたわませる（柔らかい革）
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), fx = Math.max(0, 1 - Math.pow(x / (W / 2), 2)), fy = Math.max(0, 1 - Math.pow(y / (H / 2), 2));
      if (Math.abs(z) > D / 2 - 1) p.setZ(i, z + Math.sign(z) * 1.6 * fx * fy);
      if (y > H / 2 - 1) p.setY(i, y + 1.5 * fx * Math.max(0, 1 - Math.pow(z / (D / 2), 2)));   // 上面はわずかに盛り上がる
    }
    g.computeVertexNormals();
    add(closed, new THREE.Mesh(g, M.fabric), '本体').position.set(0, H / 2, 0); }
  // ファスナーマチ（上面＋左端面）：ベルトのステッチ、2本のファスナー、引き手（左下）
  // ファスナー：革と革の間に沈む（テープは面より下、務歯の頭は面とほぼ同じ高さ）。両脇の革の縁は丸く巻き込む
  const T0 = R * 0.75;                                              // 右の上の角（丸み）の手前でファスナーマチが終わる
  const tapeMat = new THREE.MeshStandardMaterial({ color: 0x111112, roughness: 0.9, side: THREE.DoubleSide });
  for (const s of [-1, 1]) {
    stripAlong(closed, s * (zc - ZW / 2 - 0.5), s * (zc + ZW / 2 + 0.5), -0.2, T0, L - 6, tapeMat, 'ファスナーテープ');
    teethAlong(closed, s * zc, 0.45, T0 + 2, L - 8);
    for (const ze of [s * (zc - ZW / 2), s * (zc + ZW / 2)]) {       // 革の縁（ファスナーへ巻き込む）
      const pts = []; for (let i = 0; i <= 90; i++) { const t = T0 + (L - 4 - T0) * i / 90; pts.push(path(t, 0.15 - sink(ze) + dome(t, ze)).p.setZ(ze)); }
      add(closed, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 240, 1.1, 6, false), M.fabric), '革の縁');
    }
    for (const zz of [s * (zc - ZW / 2 - 3), s * (zc + ZW / 2 + 3)]) {
      const pts = []; for (let i = 0; i <= 60; i++) { const t = T0 + (L - 6 - T0) * i / 60; pts.push(path(t, 0.35 - sink(zz) + dome(t, zz)).p.setZ(zz)); } stitch(closed, pts);
    }
    pullAt(closed, V(-W / 2 - 1 + sink(zc), 14, s * zc), V(-0.85, -0.5, s * 0.12).normalize(), s > 0 ? '前' : '後');
  }
  // 稜線の玉縁（ファスナーマチの両縁・右端マチの周囲）
  const pip = (pts, name) => add(closed, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 200, 1.5, 8, false), M.webbing), name);
  for (const s of [-1, 1]) {
    const pts = []; for (let i = 0; i <= 80; i++) pts.push(path(T0 + (L - T0) * i / 80, -R * 0.29).p.setZ(s * (D / 2 - R * 0.29)));
    pts.push(V(-W / 2 + R * 0.29, R * 0.29, s * (D / 2 - R * 0.29)));
    pip(pts, '玉縁（ファスナーマチ）');
  }
  { const r = R * 0.29, pts = [], x = W / 2 - r;                    // 右端マチの周囲（角R）
    const corner = (cy, cz, a0) => { for (let k = 0; k <= 6; k++) { const a = a0 + Math.PI / 2 * k / 6; pts.push(V(x, cy + (R - r) * Math.sin(a), cz + (R - r) * Math.cos(a))); } };
    corner(H - R, D / 2 - R, 0); corner(H - R, -D / 2 + R, Math.PI / 2); corner(R, -D / 2 + R, Math.PI); corner(R, D / 2 - R, Math.PI * 1.5); pts.push(pts[0].clone());
    pip(pts, '玉縁（右端）'); }
  // 持ち手（左端面のベルトの上、上下2か所で縫い付けたループ）
  const handle = grp('持ち手', bag);
  { const hw = S.handleW, out = S.handleOut, y = S.handleBottom, xe = -W / 2 + R * 0.45, xo = -W / 2 - out;
    const c = new THREE.CatmullRomCurve3([V(xe, y, D / 2 - 1), V(-W / 2 - out * 0.45, y, D / 2 + 3), V(xo, y, D / 4), V(xo - 2, y, 0),
      V(xo, y, -D / 4), V(-W / 2 - out * 0.45, y, -D / 2 - 3), V(xe, y, -D / 2 + 1)]);
    const N = 120, pos = [], idx = [];
    for (let i = 0; i <= N; i++) { const p = c.getPointAt(i / N); for (const s of [-1, 1]) pos.push(p.x, p.y + s * hw / 2, p.z); }
    for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const strapMat = M.fabric.clone(); strapMat.side = THREE.DoubleSide;
    add(handle, new THREE.Mesh(g, strapMat), '持ち手（縫い目に挟んだループ）');
    for (const s of [-1, 1]) {                                     // 持ち手の両縁のステッチ（外側の面）
      const pts = []; for (let i = 0; i <= 60; i++) { const t = 0.04 + 0.92 * i / 60, p = c.getPointAt(t), tg = c.getTangentAt(t), nrm = tg.clone().cross(V(0, 1, 0)).normalize();
        pts.push(p.clone().add(V(0, s * (hw / 2 - 2.5), 0)).addScaledVector(nrm, -0.6)); }
      stitch(handle, pts);
    } }

  // ---------------- 開いた状態（前のファスナーを開け、前面が外へ倒れる） ----------------
  const opened = grp('開いた状態', bag); opened.visible = false;
  const wall = (parent, name, w, h, d, x, y, z, mat) => { const m = rbox(parent, name, w, h, d, mat, 1); m.position.set(x, y, z); return m; };
  wall(opened, '後面', W, H, T, 0, H / 2, -D / 2 + T / 2, M.fabric);
  wall(opened, '底', W, T, D, 0, T / 2, 0, M.fabric);
  wall(opened, '後面の裏地', W - 6, H - 8, 0.6, 0, H / 2, -D / 2 + T + 0.4, lin);
  wall(opened, '底の裏地', W - 6, 0.6, D - 6, 0, T + 0.4, 0, lin);
  { const py = H - S.pocketFromTop - 4, pw = S.pocketW;                // 内ポケット（後面の内側）
    for (let x = -pw / 2; x < pw / 2; x += 1.4) rbox(opened, '務歯', 0.9, 1, 0.8, M.teeth, 0.2).position.set(x, py + ((Math.round(x / 1.4) % 2) ? 0.35 : -0.35), -D / 2 + T + 1);
    wall(opened, '内ポケット 引き手', 4, 8, 1, -pw / 2 + 4, py - 6, -D / 2 + T + 1.4, metal); }
  // 上面：中央ベルト＋後ろのファスナー＋後ろの脇（後面の上に付いたまま）
  const topBack = grp('上面（後ろ側）', opened);
  wall(topBack, '中央ベルト', W - 2, T, BW, 0, H - T / 2, 0, M.fabric);
  wall(topBack, '後ろの脇', W - 2, T, SW, 0, H - T / 2, -D / 2 + SW / 2, M.fabric);
  for (const zz of [BW / 2 - 3, -BW / 2 + 3]) stitch(topBack, [V(W / 2 - 4, H + 0.2, zz), V(-W / 2 + 4, H + 0.2, zz)]);
  for (let x = -W / 2 + 4; x < W / 2 - 4; x += 2) rbox(topBack, '務歯', 1.5, 1.4, 3, metal, 0.3).position.set(x, H, -zc + ((Math.round(x / 2) % 2) ? 1.1 : -1.1));
  for (let x = -W / 2 + 4; x < W / 2 - 4; x += 4) rbox(topBack, '務歯（開いた片側）', 1.5, 1.4, 2.2, metal, 0.3).position.set(x, H - 0.3, BW / 2 + 1.5);
  // 前面（下の稜線を軸に回る）：前面＋前の脇＋開いた片側のファスナー、内側にループ
  const front = grp('前面（回転軸）', opened); front.position.set(0, 0, D / 2);
  wall(front, '前面', W, H, T, 0, H / 2, -T / 2, M.fabric);
  wall(front, '前の脇', W - 2, T, SW, 0, H - T / 2, -SW / 2, M.fabric);
  wall(front, '前面の裏地', W - 6, H - 8, 0.6, 0, H / 2, -T - 0.4, lin);
  for (let x = -W / 2 + 4; x < W / 2 - 4; x += 4) rbox(front, '務歯（開いた片側）', 1.5, 1.4, 2.2, metal, 0.3).position.set(x, H - 0.3, -SW - 1.5);
  { const lx = W / 2 - 40 - S.loopL / 2;                              // 内側のループ（スナップ）
    wall(front, '内側のループ', S.loopL, S.loopW, 1.8, lx, H - S.loopTop, -T - 1.4, M.fabric);
    const sn = add(front, new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 1, 20), metal), 'スナップ'); sn.rotation.x = Math.PI / 2; sn.position.set(lx + S.loopL / 2 - 10, H - S.loopTop, -T - 2.6); }
  // 左右の端（前の上の角が動く多角形）
  const ends = [-1, 1].map(s => { const m = add(opened, new THREE.Mesh(new THREE.BufferGeometry(), M.fabric), s < 0 ? '左端' : '右端'); m.userData.x = s * (W / 2 - T / 2); return m; });
  const endLin = [-1, 1].map(s => { const m = add(opened, new THREE.Mesh(new THREE.BufferGeometry(), lin), '端の裏地'); m.userData.x = s * (W / 2 - T - 0.5); return m; });
  function setEnd(m, th, th2) {
    const fz = D / 2 + H * Math.sin(th), fy = H * Math.cos(th);
    const sh = new THREE.Shape(); sh.moveTo(-D / 2, 0); sh.lineTo(D / 2, 0); sh.lineTo(fz, fy); sh.quadraticCurveTo(D / 2 * 0.3, H * 0.9, -D / 2, H); sh.lineTo(-D / 2, 0);
    m.geometry.dispose(); m.geometry = new THREE.ExtrudeGeometry(sh, { depth: th2, bevelEnabled: false });
    m.rotation.y = -Math.PI / 2; m.position.set(m.userData.x + th2 / 2 * Math.sign(m.userData.x) * -1, 0, 0);
  }
  // 左端面のベルトと持ち手は、開いても後ろ側に残る（ここでは閉じた状態の持ち手をそのまま使う）
  { const pts = []; for (let i = 0; i <= 30; i++) pts.push(V(-W / 2 - 0.4, H - 4 - (H - 10) * i / 30, BW / 2 - 3)); stitch(opened, pts); }
  const ANG = 0.48;                                                 // 写真3：前面は口が開く程度に外へ倒れる
  function applyOpen(t) {
    const th = ANG * t;
    closed.visible = t <= 0; opened.visible = t > 0;
    front.rotation.x = th;
    ends.forEach(m => setEnd(m, th, T)); endLin.forEach(m => setEnd(m, th * 0.98, 0.6));
  }

  // ステッチ
  { const tg = new THREE.CapsuleGeometry(0.3, 1.6, 3, 6);
    for (const s of stitchSets) { const im = new THREE.InstancedMesh(tg, M.thread, s.m.length); s.m.forEach((m, i) => im.setMatrixAt(i, m)); im.name = 'ステッチ'; s.parent.add(im); } }

  // ---------------- カメラ・操作 ----------------
  let openT = 0, openTarget = 0;
  const views = { '斜め': [-330, 230, 380], '正面': [0, 65, 700], '背面': [0, 65, -700], '左端（持ち手）': [-700, 65, 0], '上から': [0, 700, 90], '開いた内側': [150, 430, 420] };
  let lastView = '斜め';
  function setView(k) {
    lastView = k; openTarget = k === '開いた内側' ? 1 : 0;
    const tg = V(0, k === '開いた内側' ? 30 : 60, k === '開いた内側' ? 40 : 0), f = Math.max(1, 1.05 / camera.aspect);
    camera.position.copy(tg.clone().add(V(...views[k]).sub(tg).multiplyScalar(f))); controls.target.copy(tg); controls.update();
  }
  const bar = document.getElementById('views');
  for (const k of Object.keys(views)) { const b = document.createElement('button'); b.textContent = k; b.onclick = () => setView(k); bar.appendChild(b); }
  const ob = document.createElement('button'); ob.textContent = '開く／閉じる'; ob.onclick = () => setView(openTarget ? '斜め' : '開いた内側'); bar.appendChild(ob);
  document.getElementById('toggle-rotate').onclick = (e) => { controls.autoRotate = !controls.autoRotate; e.target.setAttribute('aria-pressed', controls.autoRotate); };
  window.__setOpen = (o) => { openTarget = o ? 1 : 0; openT = openTarget; applyOpen(openT); };
  function exportGLB() { return new Promise((res, rej) => new GLTFExporter().parse(bag, res, rej, { binary: true })); }
  window.exportGLB = exportGLB;
  const saveBtn = document.getElementById('save-glb');
  if (saveBtn) saveBtn.onclick = async () => { const buf = await exportGLB(); const el = document.createElement('a'); el.href = URL.createObjectURL(new Blob([buf], { type: 'model/gltf-binary' })); el.download = S.id + '.glb'; el.click(); };
  window.__silhouette = (dir) => {
    const black = new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide });
    bag.traverse(o => { if (o.isMesh) o.material = black; });
    scene.background = new THREE.Color(0xffffff); ground.visible = false; renderer.toneMapping = THREE.NoToneMapping;
    camera.fov = 3; camera.near = 100; camera.far = 20000; camera.updateProjectionMatrix();
    const Dd = 9000, c = H / 2;
    camera.position.set(...{ front: [0, c, Dd], back: [0, c, -Dd], right: [Dd, c, 0], left: [-Dd, c, 0] }[dir]);
    controls.target.set(0, c, 0); controls.enableDamping = false; controls.update();
  };
  window.__view = (pos, tgt) => { camera.position.set(...pos); controls.target.set(...tgt); controls.update(); };
  function resize() { const w = wrap.clientWidth, h = wrap.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  window.addEventListener('resize', () => { resize(); setView(lastView); }); resize(); setView('斜め'); applyOpen(0);
  renderer.setAnimationLoop(() => {
    if (openT !== openTarget) { openT += Math.sign(openTarget - openT) * 0.03; if (Math.abs(openT - openTarget) < 0.03) openT = openTarget; applyOpen(openT); }
    controls.update(); renderer.render(scene, camera);
  });
  window.__ready = true;
})();
