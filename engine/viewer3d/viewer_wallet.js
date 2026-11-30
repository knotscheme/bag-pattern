// カードサイズ ミニウォレット（card_wallet_spring）の 3D。寸法は window.SPEC3D（mm）。x＝幅、y＝上、z＝厚み（前が +z）。原点は底面中央。
(function () {
  const { THREE, OrbitControls, GLTFExporter, RoomEnvironment, RoundedBoxGeometry } = window.T3;
  const S = window.SPEC3D;
  const W = S.W, H = S.H, D = S.D, t = S.t || 1.4;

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
  const camera = new THREE.PerspectiveCamera(30, 1, 1, 4000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const key = new THREE.DirectionalLight(0xffffff, 1.6);
  key.position.set(-250, 500, 400); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -250, right: 250, top: 250, bottom: -250, near: 10, far: 2000 });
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
  const mottle = canvasTex(512, (g, N) => {                       // プエブロ風：擦れたような明暗のまだら（色に掛ける）
    g.fillStyle = '#c8c8c8'; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 2600; i++) { const x = Math.random() * N, y = Math.random() * N, r = 2 + Math.random() * 12, a = 0.025 + Math.random() * 0.05;
      const lt = Math.random() < 0.55; g.fillStyle = lt ? 'rgba(255,255,255,' + a + ')' : 'rgba(60,60,60,' + a + ')';
      g.beginPath(); g.ellipse(x, y, r * 1.8, r * 0.6, Math.random() * Math.PI, 0, Math.PI * 2); g.fill(); }
  }, true);
  mottle.repeat.set(0.02, 0.02);
  grainN.repeat.set(0.05, 0.05);
  const leather = (name, k) => new THREE.MeshPhysicalMaterial({ name, color: col.clone().multiplyScalar(k), map: mottle, roughness: 0.72, clearcoat: 0.1, clearcoatRoughness: 0.7,
    sheen: 0.35, sheenRoughness: 0.5, sheenColor: col.clone().lerp(new THREE.Color(0xffffff), 0.5), normalMap: grainN, normalScale: new THREE.Vector2(0.35, 0.35) });   // オイルレザー（マット・まだら）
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
  meshTex.repeat.set(1, 1);
  M.mesh = new THREE.MeshStandardMaterial({ name: 'メッシュ', color: col.clone().lerp(new THREE.Color(0x6a6c70), 0.45), roughness: 0.8, alphaMap: meshTex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide });

  // =====================================================================================
  // 形（specs/wallet01_analysis.md）
  //  外装は 1 枚の帯：リーフ ─ 左の折り ─ 背面 ─ 右の折り ─ フラップ。背面を固定し、折りの曲げ角で開閉する。
  //  閉じた状態：x＝幅（背面 −W/2〜W/2）、y＝上、z＝厚み（背面の外側 −D/2、前が +z）。
  //  リーフの外側に小銭入れの前革（口は左端・板バネ）、内側にカードポケット。フラップは前面の右側を覆いホックで留める。
  //  開くと、両方の折りがほぼまっすぐになり、全体が内側を上にして寝る（写真 2 と同じ向き）。
  // =====================================================================================
  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);
  const add = (parent, mesh, name) => { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
  const LW = S.leaf, FL = S.foldL, FR = S.foldR, FW = S.flap, RC = S.rc, RF = S.rf, ST = S.st;
  const RCORN = 1.6;                                                   // 折りの角の丸み（箱形の背）
  const edgeMat = new THREE.MeshStandardMaterial({ name: 'コバ', color: col.clone().multiplyScalar(0.45), roughness: 0.4 });
  const innerMat = leather('床面側', 0.96);
  const metal = new THREE.MeshStandardMaterial({ name: '金具', color: 0x9fa2a7, roughness: 0.3, metalness: 1, envMapIntensity: 0.7 });
  const zb = -D / 2 + t / 2;                                           // 背面の中心面

  // ---------- 帯の中心線（xz 平面）：背面の両端から外へ、曲率を積分して作る ----------
  // 折りは「角の丸み → 平らな背 → 角の丸み」。曲げ角 phi を 2 つの角に半分ずつ配る（開くと 0 に近づく）
  function chain(x0, dirSign, foldLen, segLen, phi, n) {             // 戻り値：背面の端から外へ向かう点列 {x, z, a}（a＝進む向きの角度）
    const La = RCORN * Math.PI / 2, Lf = Math.max(0, foldLen - 2 * La), Ltot = foldLen + segLen;
    const kap = (s) => (s < La || (s > La + Lf && s < 2 * La + Lf)) ? (phi / 2) / La : 0;
    const pts = []; let x = x0, z = zb, a = dirSign > 0 ? 0 : Math.PI;      // a：xz 平面での向き（0＝+x）
    const turn = dirSign > 0 ? 1 : -1;                               // +z 側へ巻く向き
    const N = n, ds = Ltot / N;
    pts.push({ x, z, a, s: 0 });
    for (let i = 1; i <= N; i++) {
      const sm = (i - 0.5) * ds, k = kap(sm);
      const am = a + turn * k * ds / 2;
      x += Math.cos(am) * ds; z += Math.sin(am) * ds; a += turn * k * ds;
      pts.push({ x, z, a, s: i * ds });
    }
    return { pts, foldLen, segLen };
  }
  let phiL = Math.PI, phiR = Math.PI, path = null;
  function buildPath() {
    const L = chain(-W / 2, -1, FL, LW, phiL, 160), R = chain(W / 2, 1, FR, FW, phiR, 150);
    const out = [];
    // リーフの自由端 → 左の折り → 背面 → 右の折り → フラップの自由端（u＝帯に沿った長さ）
    for (let i = L.pts.length - 1; i >= 0; i--) { const q = L.pts[i]; out.push({ x: q.x, z: q.z, tx: -Math.cos(q.a), tz: -Math.sin(q.a), seg: q.s > FL ? 'leaf' : 'foldL', d: q.s }); }
    for (let i = 1; i < 40; i++) { const x = -W / 2 + W * i / 40; out.push({ x, z: zb, tx: 1, tz: 0, seg: 'back', d: 0 }); }
    for (let i = 0; i < R.pts.length; i++) { const q = R.pts[i]; out.push({ x: q.x, z: q.z, tx: Math.cos(q.a), tz: Math.sin(q.a), seg: q.s > FR ? 'flap' : 'foldR', d: q.s }); }
    let u = 0; out.forEach((p, i) => { if (i) u += Math.hypot(p.x - out[i - 1].x, p.z - out[i - 1].z); p.u = u; });
    // 外向きの法線：背面で −z になる向き（進行方向 (tx,tz) を回して (tz, −tx)）
    out.forEach(p => { p.nx = p.tz; p.nz = -p.tx; });
    path = { pts: out, L, R, U: u };
  }

  // ---------- 厚みのある面（格子 P(i,j) → 中心面の点と法線） ----------
  function thickSheet(name, Nu, Nv, mats) {
    const nV = Nu * Nv, pos = new Float32Array(nV * 2 * 3 + (Nu * 4 + Nv * 4) * 3), uv = new Float32Array(pos.length / 3 * 2);
    const idx = [], groups = [];
    const O = (i, j) => i * Nv + j, I = (i, j) => nV + i * Nv + j;
    const g0 = idx.length;
    for (let i = 0; i < Nu - 1; i++) for (let j = 0; j < Nv - 1; j++) idx.push(O(i, j), O(i + 1, j), O(i + 1, j + 1), O(i, j), O(i + 1, j + 1), O(i, j + 1));
    groups.push([g0, idx.length - g0, 0]);
    const g1 = idx.length;
    for (let i = 0; i < Nu - 1; i++) for (let j = 0; j < Nv - 1; j++) idx.push(I(i, j), I(i + 1, j + 1), I(i + 1, j), I(i, j), I(i, j + 1), I(i + 1, j + 1));
    groups.push([g1, idx.length - g1, 1]);
    // コバ：周囲 4 辺（外と内の点を別に持つ）
    let base = 2 * nV; const ring = [];
    for (let i = 0; i < Nu; i++) ring.push([i, 0]); for (let j = 1; j < Nv; j++) ring.push([Nu - 1, j]);
    for (let i = Nu - 2; i >= 0; i--) ring.push([i, Nv - 1]); for (let j = Nv - 2; j > 0; j--) ring.push([0, j]);
    const ringBase = base, nr = ring.length;
    const g2 = idx.length;
    for (let k = 0; k < nr; k++) { const a = ringBase + k * 2, b = ringBase + ((k + 1) % nr) * 2; idx.push(a, b, b + 1, a, b + 1, a + 1); }
    groups.push([g2, idx.length - g2, 2]);
    const geo = new THREE.BufferGeometry();
    const P2 = new Float32Array((2 * nV + 2 * nr) * 3), UV2 = new Float32Array((2 * nV + 2 * nr) * 2);
    geo.setAttribute('position', new THREE.BufferAttribute(P2, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(UV2, 2));
    geo.setIndex(idx); groups.forEach(([s, c, m]) => geo.addGroup(s, c, m));
    const mesh = add(bag, new THREE.Mesh(geo, mats), name);
    mesh.userData.update = (P) => {
      const tmp = [];
      for (let i = 0; i < Nu; i++) for (let j = 0; j < Nv; j++) {
        const q = P(i, j), k = O(i, j), h = q.th / 2;
        P2.set([q.p.x + q.n.x * h, q.p.y + q.n.y * h, q.p.z + q.n.z * h], k * 3);
        P2.set([q.p.x - q.n.x * h, q.p.y - q.n.y * h, q.p.z - q.n.z * h], (nV + k) * 3);
        UV2.set([q.uv[0], q.uv[1]], k * 2); UV2.set([q.uv[0] + 7, q.uv[1]], (nV + k) * 2);
      }
      ring.forEach(([i, j], k) => {
        const a = O(i, j); P2.copyWithin((ringBase + k * 2) * 3, a * 3, a * 3 + 3); P2.copyWithin((ringBase + k * 2 + 1) * 3, (nV + a) * 3, (nV + a) * 3 + 3);
        UV2.set([k * 0.3, 0], (ringBase + k * 2) * 2); UV2.set([k * 0.3, 0.3], (ringBase + k * 2 + 1) * 2);
      });
      geo.attributes.position.needsUpdate = true; geo.attributes.uv.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
    };
    return mesh;
  }
  // 角の丸み：端からの距離 e が r 未満なら、上下を内側へ
  const cornerOff = (e, r) => e >= r ? 0 : r - Math.sqrt(Math.max(0, r * r - (r - e) * (r - e)));

  // ---------- 外装の帯 ----------
  const NU = 380, NV = 26;
  const strip = thickSheet('外装（リーフ・背面・フラップ）', NU, NV, [M.fabric, innerMat, edgeMat]);
  let samples = null;                                                // u を等間隔に取り直した点
  function resample() {
    const P = path.pts, out = []; let k = 0;
    for (let i = 0; i < NU; i++) {
      const u = path.U * i / (NU - 1);
      while (k < P.length - 2 && P[k + 1].u < u) k++;
      const a = P[k], b = P[k + 1], f = clamp((u - a.u) / Math.max(1e-6, b.u - a.u), 0, 1);
      out.push({ x: a.x + (b.x - a.x) * f, z: a.z + (b.z - a.z) * f, nx: a.nx + (b.nx - a.nx) * f, nz: a.nz + (b.nz - a.nz) * f, u });
    }
    samples = out;
  }
  function updateStrip() {
    strip.userData.update((i, j) => {
      const q = samples[i], e0 = q.u, e1 = path.U - q.u;
      const off = Math.max(cornerOff(e0, RC), cornerOff(e1, RF));
      const y = off + (H - 2 * off) * j / (NV - 1), nl = Math.hypot(q.nx, q.nz);
      const dent = q.u < LW ? BACKSHARE * bowAt(LW - q.u, y) : 0;     // 小銭入れの口が開くと、後ろの口に押されてリーフも内側へ少したわむ
      return { p: V(q.x - q.nx / nl * dent, y, q.z - q.nz / nl * dent), n: V(q.nx / nl, 0, q.nz / nl), th: t, uv: [q.u, y] };
    });
  }

  // ---------- 区間の座標系（リーフ・フラップ）：原点＝折り側の端（y=0）、X＝自由端へ、Z＝外向き ----------
  function segFrame(which) {                                         // リーフ：(T, Y, N)・原点 y=0。フラップ：(T, −Y, N)・原点 y=H（右手系を保つ）
    const C = which === 'leaf' ? path.L : path.R, P = C.pts;
    let k = P.findIndex(q => q.s >= C.foldLen); if (k < 0) k = P.length - 1;
    const q = P[k], T_ = V(Math.cos(q.a), 0, Math.sin(q.a));
    if (which === 'leaf') return new THREE.Matrix4().makeBasis(T_, V(0, 1, 0), V(-Math.sin(q.a), 0, Math.cos(q.a))).setPosition(q.x, 0, q.z);
    return new THREE.Matrix4().makeBasis(T_, V(0, -1, 0), V(Math.sin(q.a), 0, -Math.cos(q.a))).setPosition(q.x, H, q.z);
  }
  const leafG = new THREE.Group(), flapG = new THREE.Group();
  leafG.matrixAutoUpdate = flapG.matrixAutoUpdate = false; bag.add(leafG, flapG);

  // ---------- 小銭入れ 前革（リーフの外側。口は s=0 側、板バネで平らに閉じる） ----------
  const CH = S.channel, BUL = S.bulge;
  let coinK = 0;                                                      // 小銭入れの口を押して開いた量（0〜1）。動画 0〜3 秒・ユーザーの写真
  // 板バネがしなって口がレンズ形に開く。前と後ろの両方の口が離れる（前 0.6・後ろ 0.4 の割合）。口から約 22 mm までがしなる
  const yn = (y) => clamp((y - 1) / (H - 2), 0, 1);                  // 袋の上下の脇（縫い目）で 0
  function bowAt(s, y) { return coinK * 32 * Math.pow(Math.sin(Math.PI * yn(y)), 0.5) * (1 - sstep(3, 32, s)); }   // 両端は脇の縫い目で閉じ、真ん中は丸く大きく開く
  const BACKSHARE = 0.12;                                             // 後ろの口はリーフを押して少しだけ内側へ（最大 約 4 mm。リーフの内側にはカードと札がある）
  const gapAt = (s, y) => (1.6 + (BUL - 1.6) * sstep(CH - 2, CH + 8, s) * (1 - sstep(LW - 18, LW - 6, s))) * Math.pow(Math.sin(Math.PI * yn(y)), 0.35);   // 上下の脇では前と後ろが合わさる
  const TBK = (s) => 1 - sstep(CH - 2.5, CH - 1, s);                  // 口の折り返し（トンネル）の範囲は 2 枚重ね
  const thk = (s) => t + 1.8 * TBK(s);                               // 口の近くは折り返しで 2 枚＋板バネ
  const back0 = (s) => t / 2 + 0.2 + thk(s) / 2;                       // 閉じたときの小銭入れ（後ろ）の中心面：リーフに貼る
  const backH = (s, y) => back0(s) - BACKSHARE * bowAt(s, y);          // 開くと後ろの口は内側へ
  const lipH = (s, y) => back0(s) + thk(s) / 2 + gapAt(s, y) + thk(s) / 2 + (1 - BACKSHARE) * bowAt(s, y);   // 小銭入れ（前）の中心面
  const lip = thickSheet('小銭入れ（前）', 80, 34, [M.fabric, innerMat, edgeMat]);
  const pback = thickSheet('小銭入れ（後ろ）', 60, 30, [M.fabric, innerMat, edgeMat]);
  leafG.add(lip, pback);
  const PD = LW - 4, PY0 = 1, PY1 = H - 1;                           // 袋の深さ（口→底）と高さ
  let mouthEdge = [], foldEdge = null;
  function tubeAlong(name, pts, r, old) {
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, r, 10, false);
    if (old) { old.geometry.dispose(); old.geometry = g; return old; }
    return add(leafG, new THREE.Mesh(g, M.fabric), name);
  }
  function updateLip() {
    lip.userData.update((i, j) => {
      const s = 1.6 + (PD - 1.6) * Math.pow(i / 79, 1.15), y = PY0 + (PY1 - PY0) * j / 33;
      return { p: V(s, y, lipH(s, y)), n: V(0, 0, 1), th: thk(s), uv: [s + 300, y] };
    });
    pback.userData.update((i, j) => {
      const s = 1.6 + (PD - 1.6) * i / 59, y = PY0 + (PY1 - PY0) * j / 29;
      return { p: V(s, y, backH(s, y)), n: V(0, 0, 1), th: thk(s), uv: [s + 500, y] };
    });
    const mf = [], mb = [], fd = [];
    for (let j = 0; j <= 40; j++) { const y = PY0 + (PY1 - PY0) * j / 40; mf.push(V(1.6, y, lipH(1.6, y))); mb.push(V(1.6, y, backH(1.6, y))); fd.push(V(PD, y, (lipH(PD, y) + backH(PD, y)) / 2)); }
    mouthEdge[0] = tubeAlong('小銭入れの口（前の折り山）', mf, thk(0) / 2, mouthEdge[0]);
    mouthEdge[1] = tubeAlong('小銭入れの口（後ろの折り山）', mb, thk(0) / 2, mouthEdge[1]);
    foldEdge = tubeAlong('小銭入れの底（折り山）', fd, (lipH(PD, H / 2) - backH(PD, H / 2) + t) / 2, foldEdge);
  }
  updateLip();

  // ---------- カードポケット（リーフの内側、上辺に V の切り欠き） ----------
  {
    const ph = S.pocketH, nw = S.notchW, nd = S.notchD, sh = new THREE.Shape();
    const ph2 = Math.min(ph, H - 0.6); sh.moveTo(0.6, 0.3); sh.lineTo(LW - 0.6, 0.3); sh.lineTo(LW - 0.6, ph2); sh.lineTo(LW / 2 + nw / 2, ph2);
    sh.quadraticCurveTo(LW / 2 + 6, ph2 - nd, LW / 2, ph2 - nd); sh.quadraticCurveTo(LW / 2 - 6, ph2 - nd, LW / 2 - nw / 2, ph2); sh.lineTo(0.6, ph2); sh.closePath();
    const g = new THREE.ExtrudeGeometry(sh, { depth: 1.0, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.2, bevelSegments: 1 });
    g.translate(0, 0, -t / 2 - 2.45);
    add(leafG, new THREE.Mesh(g, [innerMat, edgeMat]), 'カードポケット 前');
    const bhh = Math.min(H - 0.6, ph + 10), bg = new THREE.BoxGeometry(LW - 1.2, bhh, 1.0); bg.translate(LW / 2, bhh / 2 + 0.3, -t / 2 - 0.75);
    add(leafG, new THREE.Mesh(bg, innerMat), 'カードポケット 台（札押さえ）');
    // 刻印（ロゴ）：浅いへこみの色
    const lg = new THREE.PlaneGeometry(16, 6); lg.rotateY(Math.PI); lg.translate(17, 12, -t / 2 - 2.67);
    add(leafG, new THREE.Mesh(lg, new THREE.MeshStandardMaterial({ name: '刻印', color: col.clone().multiplyScalar(0.55), roughness: 0.8 })), '刻印');
  }

  // ---------- 板バネ口金の蝶番（口の上下） ----------
  for (const yy of [-1.2, H + 1.2]) {
    const g = new THREE.BoxGeometry(10, 2.6, 3.6); g.translate(5.6, yy, t / 2 + 1.6);
    add(leafG, new THREE.Mesh(g, metal), '板バネ口金 蝶番');
    const p = new THREE.CylinderGeometry(0.7, 0.7, 4.4, 10); p.rotateX(Math.PI / 2); p.translate(1.2, yy, t / 2 + 1.6);
    add(leafG, new THREE.Mesh(p, metal), '蝶番ピン');
  }

  // ---------- ホック：フラップに頭、前革にゲンコ ----------
  const capR = S.snapCap / 2, gengo = [];
  for (const yy of [S.snapTop, H - S.snapTop]) {
    const cg = new THREE.SphereGeometry(capR, 28, 12, 0, Math.PI * 2, 0, 0.75); cg.scale(1, 1, 0.55); cg.rotateX(Math.PI / 2);
    cg.translate(FW - S.snapEdge, yy, t / 2 - capR * 0.55 * Math.cos(0.75) + 0.1);
    add(flapG, new THREE.Mesh(cg, metal), 'ホック 頭');
    const sg = new THREE.CylinderGeometry(4.6, 4.6, 1.2, 24); sg.rotateX(Math.PI / 2); sg.translate(FW - S.snapEdge, yy, -t / 2 - 0.6);
    add(flapG, new THREE.Mesh(sg, metal), 'ホック 受け');
    const sx = (W - FW) + S.snapEdge - 0.0;                          // 口からの距離（閉じたときフラップの頭の真下）
    const gg = new THREE.CylinderGeometry(3.4, 3.4, 1.4, 20); gg.rotateX(Math.PI / 2);
    const gm = add(leafG, new THREE.Mesh(gg, metal), 'ホック ゲンコ'); gm.position.set(sx, yy, lipH(sx, yy) + t / 2 + 0.7); gm.userData = { s: sx, y: yy }; gengo.push(gm);
  }

  // ---------- ステッチ（区間の座標系に置く） ----------
  const stitchGeo = new THREE.BoxGeometry(2.4, 0.55, 0.45);
  function stitchMesh(parent, pts, name) {                           // pts：区間座標の点列（面の上）
    const items = [];
    for (let k = 0; k < pts.length - 1; k++) {
      const a = pts[k], b = pts[k + 1], L = a.distanceTo(b), n = Math.max(1, Math.floor(L / 3.85));
      for (let i = 0; i < n; i++) { const f = (i + 0.5) / n; items.push({ p: a.clone().lerp(b, f), d: b.clone().sub(a).normalize() }); }
    }
    const m = new THREE.InstancedMesh(stitchGeo, M.thread, items.length), q = new THREE.Quaternion(), o = new THREE.Object3D();
    items.forEach((it, i) => { o.position.copy(it.p); o.quaternion.setFromUnitVectors(V(1, 0, 0), it.d); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
    m.name = name; m.castShadow = false; parent.add(m); return m;
  }
  const onLip = (s, y) => V(s, y, lipH(s, y) + (t + 1.8 * TBK(s)) / 2 + 0.15);
  let lipStitches = [];
  function updateLipStitches() {
    lipStitches.forEach(m => { leafG.remove(m); m.dispose(); });
    const G = S.openEnds, line = [];
    const top = [], bot = [];
    for (let s = G; s <= PD - 2; s += 2) { top.push(onLip(s, PY0 + ST)); bot.push(onLip(s, PY1 - ST)); }
    const tl = []; for (let y = PY0 + 1; y <= PY1 - 1; y += 2) tl.push(onLip(CH - 2, y));
    lipStitches = [stitchMesh(leafG, top, 'ステッチ（小銭入れの脇）'), stitchMesh(leafG, bot, 'ステッチ（小銭入れの脇）'), stitchMesh(leafG, tl, 'ステッチ（板バネのトンネル）')];
  }
  updateLipStitches();
  { const inn = (s, y) => V(s, y, -t / 2 - 2.7);
    stitchMesh(leafG, [inn(LW - ST, S.pocketH), inn(LW - ST, ST), inn(ST, ST), inn(ST, S.pocketH)], 'ステッチ（カードポケット）');
  }
  // 中の硬貨（写真のように、開くと見える）
  const coinMat = new THREE.MeshStandardMaterial({ name: '硬貨', color: 0xc9cbcf, roughness: 0.35, metalness: 0.9 });
  const coins = [[24, 34, 11.5], [30, 58, 12.5], [42, 44, 11], [36, 72, 10.5]].map(([cs, cy, r], i) => {
    const g = new THREE.CylinderGeometry(r, r, 1.7, 32); g.rotateX(Math.PI / 2);
    const m = add(leafG, new THREE.Mesh(g, coinMat), '硬貨'); m.userData = { s: cs, y: cy, k: i }; return m;
  });
  function placeCoins() { coins.forEach(m => { const { s: cs, y: cy, k } = m.userData; m.position.set(cs, cy, backH(cs, cy) + thk(cs) / 2 + 0.95 + (k % 2) * coinK * 2.5); m.rotation.y = coinK * 0.35 * (k % 2 ? 1 : -1); }); }
  placeCoins();
  function applyCoin(k) { coinK = k; updateStrip(); updateLip(); placeCoins(); updateLipStitches(); gengo.forEach(m => m.position.z = lipH(m.userData.s, m.userData.y) + t / 2 + 0.7); }

  // ---------- 開閉 ----------
  let openK = 0;
  function applyOpen(k) {
    openK = k;
    const e = sstep(0, 1, k);
    phiL = Math.PI * (1 - e) + 0.06 * e; phiR = Math.PI * (1 - e) + 0.1 * e;
    buildPath(); resample(); updateStrip();
    leafG.matrix.copy(segFrame('leaf')); flapG.matrix.copy(segFrame('flap'));
    leafG.matrixWorldNeedsUpdate = flapG.matrixWorldNeedsUpdate = true;
    // 開くと内側を上にして寝かせる（写真 2）
    bag.rotation.x = -Math.PI / 2 * e; bag.position.set(5 * e, (D / 2) * e, (H / 2) * e);
  }

  // ---------------- カメラ・操作 ----------------
  let openT = 0, openTarget = 0, coinT = 0, coinTarget = 0;
  const views = { '斜め': [-170, 120, 250], '正面': [0, 50, 340], '背面': [0, 50, -340], '左（小銭入れの口）': [-340, 50, 0], '右（フラップ）': [340, 50, 0], '上から': [0, 340, 1], '小銭入れを開く': [-210, 95, 70], '開いた内側': [-40, 400, 330] };
  let lastView = '斜め';
  function setView(k) {
    lastView = k; openTarget = k === '開いた内側' ? 1 : 0; coinTarget = k === '小銭入れを開く' ? 1 : 0;
    const tg = k === '開いた内側' ? V(0, 0, 0) : V(0, 45, 0), f = Math.max(1, 1.05 / camera.aspect);
    camera.position.copy(tg.clone().add(V(...views[k]).sub(tg).multiplyScalar(f))); controls.target.copy(tg); controls.update();
  }
  const bar = document.getElementById('views');
  for (const k of Object.keys(views)) { const b = document.createElement('button'); b.textContent = k; b.onclick = () => setView(k); bar.appendChild(b); }
  const ob = document.createElement('button'); ob.textContent = '開く／閉じる'; ob.onclick = () => setView(openTarget ? '斜め' : '開いた内側'); bar.appendChild(ob);
  document.getElementById('toggle-rotate').onclick = (ev) => { controls.autoRotate = !controls.autoRotate; ev.target.setAttribute('aria-pressed', controls.autoRotate); };
  window.__setOpen = (o) => { openTarget = o === 1 || o === true ? 1 : 0; openT = openTarget; applyOpen(openT); coinTarget = coinT = o === 'coin' ? 1 : 0; applyCoin(coinT); };
  function exportGLB() { return new Promise((res, rej) => new GLTFExporter().parse(bag, res, rej, { binary: true })); }
  window.exportGLB = exportGLB;
  const saveBtn = document.getElementById('save-glb');
  if (saveBtn) saveBtn.onclick = async () => { const buf = await exportGLB(); const el = document.createElement('a'); el.href = URL.createObjectURL(new Blob([buf], { type: 'model/gltf-binary' })); el.download = S.id + '.glb'; el.click(); };
  window.__silhouette = (dir) => {
    const black = new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide });
    bag.traverse(o => { if (o.isMesh) o.material = black; });
    scene.background = new THREE.Color(0xffffff); ground.visible = false; renderer.toneMapping = THREE.NoToneMapping;
    camera.fov = 3; camera.near = 100; camera.far = 20000; camera.updateProjectionMatrix();
    const Dd = 6000, c = H / 2;
    camera.position.set(...{ front: [0, c, Dd], back: [0, c, -Dd], right: [Dd, c, 0], left: [-Dd, c, 0] }[dir]);
    controls.target.set(0, c, 0); controls.enableDamping = false; controls.update();
  };
  window.__view = (pos, tgt) => { camera.position.set(...pos); controls.target.set(...tgt); controls.update(); };
  function resize() { const w = wrap.clientWidth, h = wrap.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  window.addEventListener('resize', () => { resize(); setView(lastView); }); resize(); applyOpen(0); setView('斜め');
  renderer.setAnimationLoop(() => {
    if (openT !== openTarget) { openT += Math.sign(openTarget - openT) * 0.025; if (Math.abs(openT - openTarget) < 0.025) openT = openTarget; applyOpen(openT); }
    if (coinT !== coinTarget) { coinT += Math.sign(coinTarget - coinT) * 0.05; if (Math.abs(coinT - coinTarget) < 0.05) coinT = coinTarget; applyCoin(coinT); }
    controls.update(); renderer.render(scene, camera);
  });
  window.__ready = true;
})();
