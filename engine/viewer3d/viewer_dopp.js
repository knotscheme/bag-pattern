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
  //  x＝長さ（右端＋）、y＝上、z＝奥行き（前＋）。原点は底面中央。
  //  ・稜線ごとに丸みが違う：左上（ファスナーマチが上面→左端面へ折れる）は大きく、右端（右端マチとの縫い目）は小さく、
  //    前後の肩（本体とファスナーマチの縫い目）と底は中くらい。
  //  ・本体の面は「前のファスナーの線」で切り分けて作る。前のファスナーを開けると、前の部分（前面＋前の脇）が底の稜線を軸に
  //    外へ倒れる。右端マチとの縫い目はつながったままなので、右端は0、左端（持ち手側）ほど大きく開く（写真3）。
  //  ・内側は裏地（面の裏側に裏地の材質）。後面の内側に内ポケット、前面の内側に革ループ。
  // =====================================================================================
  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);
  const add = (parent, mesh, name) => { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; };
  const rbox = (parent, name, w, h, d, mat, r) => add(parent, new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat), name);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const BW = S.band, ZW = S.zipW, SW = (D - BW - 2 * ZW) / 2, zc = D / 2 - SW - ZW / 2;    // 前のファスナーの中心 z = +zc、後ろは -zc
  const rL = 26, rR = 7, rT = 12, rB = 12, rS = 12;                                      // 左上の折れ・右端の縫い目・肩・底の丸み
  const lin = new THREE.MeshStandardMaterial({ name: '裏地', color: 0x1b1b1d, roughness: 0.95, normalMap: weaveN, normalScale: new THREE.Vector2(0.4, 0.4), side: THREE.BackSide });
  const metal = new THREE.MeshStandardMaterial({ name: '金属ファスナー', color: 0x8d9095, roughness: 0.32, metalness: 1, envMapIntensity: 0.6 });
  const tapeMat = new THREE.MeshStandardMaterial({ name: 'ファスナーテープ', color: 0x111112, roughness: 0.9, side: THREE.DoubleSide });

  // 外形：箱の面上の点 p を、角ごとに丸みの違う箱の表面へ写す
  const coreOf = (p) => V(clamp(p.x, -W / 2 + rL, W / 2 - rR), clamp(p.y, rB, H - rT), clamp(p.z, -D / 2 + rS, D / 2 - rS));
  const radOf = (p) => V(p.x < 0 ? rL : rR, p.y > H / 2 ? rT : rB, rS);
  function surf(p) {
    const c = coreOf(p), r = radOf(p), q = V((p.x - c.x) / r.x, (p.y - c.y) / r.y, (p.z - c.z) / r.z), l = q.length();
    if (l < 1e-9) return { pos: p.clone(), n: V(0, 1, 0) };
    q.divideScalar(l);
    const pos = V(c.x + q.x * r.x, c.y + q.y * r.y, c.z + q.z * r.z), n = V(q.x / r.x, q.y / r.y, q.z / r.z).normalize();
    // 柔らかい革：前後の面はわずかにふくらみ、上面はわずかに盛り上がる
    const fx = Math.max(0, 1 - Math.pow(p.x / (W / 2), 2)), fy = Math.max(0, 1 - Math.pow((p.y - H / 2) / (H / 2), 2)), fz = Math.max(0, 1 - Math.pow(p.z / (D / 2), 2));
    if (Math.abs(p.z) >= D / 2 - 1e-6) pos.addScaledVector(n, 1.4 * fx * fy);
    if (p.y >= H - 1e-6) pos.addScaledVector(n, 1.0 * fx * fz);
    return { pos, n };
  }

  // 開く：前の部分を底の前の稜線のまわりに回す。角度は右端 0 → 左端 最大
  let openK = 0;
  const AX = surf(V(0, 0, D / 2)).pos;                                 // 回転軸（底の前の稜線）
  const ANG = 0.62;
  function deform(p, out = new THREE.Vector3()) {
    if (openK <= 0) return out.copy(p);
    const t = clamp((W / 2 - rR - p.x) / (W - rR), 0, 1), th = ANG * openK * Math.pow(t, 1.15);
    const y = p.y - AX.y, z = p.z - AX.z, c = Math.cos(th), s = Math.sin(th);
    return out.set(p.x, AX.y + y * c - z * s, AX.z + z * c + y * s);
  }
  const deformables = [];                                             // 前の部分に属するもの（開くと動く）
  function deformMesh(m) { m.userData.base = m.geometry.attributes.position.array.slice(); deformables.push(m); return m; }

  // ---------------- 本体（面ごとに作る。前のファスナーの線 z=+zc で上面と左端面を切り分ける） ----------------
  const shell = new THREE.Group(); shell.name = '本体'; bag.add(shell);
  function patch(name, origin, u, v, nu, nv, front) {
    const pos = [], idx = [];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const p = origin.clone().addScaledVector(u, i / nu).addScaledVector(v, j / nv), { pos: q } = surf(p);
      pos.push(q.x, q.y, q.z);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; idx.push(a, b, d, a, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const outer = add(shell, new THREE.Mesh(g, M.fabric), name);
    const inner = add(shell, new THREE.Mesh(g, lin), name + '（裏地）');
    if (front) { deformMesh(outer); inner.userData.shared = outer; }
    return outer;
  }
  const zl = -D / 2, zr = D / 2;
  patch('前面', V(-W / 2, 0, zr), V(W, 0, 0), V(0, H, 0), 80, 40, true);
  patch('後面', V(W / 2, 0, zl), V(-W, 0, 0), V(0, H, 0), 80, 40, false);
  patch('底', V(-W / 2, 0, zl), V(W, 0, 0), V(0, 0, D), 80, 30, false);
  patch('右端マチ', V(W / 2, 0, zl), V(0, H, 0), V(0, 0, D), 40, 30, false);
  patch('上面（後ろ・中央ベルト）', V(-W / 2, H, zl), V(0, 0, zc - zl), V(W, 0, 0), 30, 80, false);
  patch('上面（前の脇）', V(-W / 2, H, zc), V(0, 0, zr - zc), V(W, 0, 0), 8, 80, true);
  patch('左端面（後ろ・中央ベルト）', V(-W / 2, 0, zl), V(0, 0, zc - zl), V(0, H, 0), 30, 40, false);
  patch('左端面（前の脇）', V(-W / 2, 0, zc), V(0, 0, zr - zc), V(0, H, 0), 8, 40, true);

  // ---------------- ファスナーマチ（上面→左上の角→左端面）に沿う線 ----------------
  function zipPath(z, inset = 0) {                                    // 右の縫い目の手前から、左端面の下まで
    const pts = [];
    for (let i = 0; i <= 120; i++) { const x = W / 2 - rR - 2 - (W - rR - 2) * i / 120; pts.push(V(x, H, z)); }
    for (let i = 1; i <= 60; i++) { const y = H - (H - 10) * i / 60; pts.push(V(-W / 2, y, z)); }
    const out = pts.map(p => { const s = surf(p); return { pos: s.pos.addScaledVector(s.n, inset), n: s.n }; });
    let L = 0; out[0].s = 0; for (let i = 1; i < out.length; i++) { L += out[i].pos.distanceTo(out[i - 1].pos); out[i].s = L; }
    out.L = L; return out;
  }
  function at(pp, s) { let i = 1; while (i < pp.length - 1 && pp[i].s < s) i++; const a = pp[i - 1], b = pp[i], f = (s - a.s) / Math.max(1e-6, b.s - a.s);
    return { pos: a.pos.clone().lerp(b.pos, clamp(f, 0, 1)), n: a.n.clone().lerp(b.n, f).normalize(), tg: b.pos.clone().sub(a.pos).normalize() }; }
  function strip(name, z0, z1, inset, mat, front) {
    const A = zipPath(z0, inset), B = zipPath(z1, inset), pos = [], idx = [];
    for (let i = 0; i < A.length; i++) pos.push(A[i].pos.x, A[i].pos.y, A[i].pos.z, B[i].pos.x, B[i].pos.y, B[i].pos.z);
    for (let i = 0; i < A.length - 1; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = add(bag, new THREE.Mesh(g, mat), name); if (front) deformMesh(m); return m;
  }
  function tube(name, pts, r, mat, front) {
    const m = add(bag, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.max(60, pts.length * 3), r, 6, false), mat), name);
    if (front) deformMesh(m); return m;
  }
  // インスタンス（務歯・ステッチ）：開くと前側のものだけ動く
  const inst = [];
  function instanced(name, geo, mat, items, front) {
    const im = new THREE.InstancedMesh(geo, mat, items.length); im.name = name; im.castShadow = true; bag.add(im);
    im.userData = { items, front }; inst.push(im); return im;
  }
  const tmpQ = new THREE.Quaternion(), tmpM = new THREE.Matrix4(), one = V(1, 1, 1);
  function refreshInst(im) {
    const { items, front } = im.userData;
    items.forEach((it, i) => {
      if (front && openK > 0) {
        const p = deform(it.pos), p2 = deform(it.pos.clone().add(it.dir)), dir = p2.sub(p).normalize();
        tmpQ.setFromUnitVectors(V(0, 1, 0), dir); tmpM.compose(p, tmpQ, one);
      } else { tmpQ.setFromUnitVectors(V(0, 1, 0), it.dir); tmpM.compose(it.pos, tmpQ, one); }
      im.setMatrixAt(i, tmpM);
    });
    im.instanceMatrix.needsUpdate = true;
  }
  const toothGeo = new THREE.BoxGeometry(2.4, 1.1, 1.2), stitchGeo = new THREE.CapsuleGeometry(0.3, 1.6, 3, 6);
  const stitchFixed = [], stitchFront = [];
  function stitchLine(pts, front) {
    const arr = front ? stitchFront : stitchFixed;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], n = Math.max(1, Math.floor(a.distanceTo(b) / 3.2)), dir = b.clone().sub(a).normalize();
      for (let k = 0; k < n; k++) arr.push({ pos: a.clone().lerp(b, (k + 0.5) / n), dir });
    }
  }
  for (const side of [1, -1]) {                                       // side=1：前のファスナー（開く）、-1：後ろ
    const z = side * zc, frontSide = side > 0;
    strip('ファスナーテープ（ベルト側）', z - side * ZW / 2 - side * 0.5, z, -0.25, tapeMat, false);
    strip('ファスナーテープ（脇側）', z, z + side * ZW / 2 + side * 0.5, -0.25, tapeMat, frontSide);
    const C = zipPath(z, 0.2), inner = [], outer = [];
    for (let s = 2, k = 0; s < C.L - 2; s += 1.7, k++) {
      const a = at(C, s), o = (k % 2 ? 1 : -1) * 1.0, dz = side * o;
      const it = { pos: a.pos.clone().add(V(0, 0, dz)), dir: V(0, 0, 1) };     // 務歯の向きは z 方向
      ((dz * side > 0) ? outer : inner).push(it);
    }
    instanced('務歯', toothGeo, metal, inner, false); instanced('務歯', toothGeo, metal, outer, frontSide);
    for (const [ze, fr] of [[z - side * ZW / 2, false], [z + side * ZW / 2, frontSide]]) tube('革の縁', zipPath(ze, 0.1).map(q => q.pos), 1.0, M.fabric, fr);
    for (const [ze, fr] of [[z - side * (ZW / 2 + 3), false], [z + side * (ZW / 2 + 3), frontSide]]) stitchLine(zipPath(ze, 0.35).map(q => q.pos), fr);
  }
  // 玉縁：肩（本体とファスナーマチの縫い目：上面の前後の稜線＋左端の前後の縦の稜線＋左端の底の稜線）、右端マチの周囲
  function edgeLine(pts, out = 0.6) { return pts.map(p => { const s = surf(p); return s.pos.addScaledVector(s.n, out); }); }
  for (const zs of [1, -1]) {
    const pts = []; for (let i = 0; i <= 80; i++) pts.push(V(W / 2 - (W) * i / 80, H, zs * D / 2)); for (let i = 1; i <= 40; i++) pts.push(V(-W / 2, H - H * i / 40, zs * D / 2));
    tube('玉縁（肩）', edgeLine(pts), 1.4, M.webbing, zs > 0);
  }
  { const pts = []; for (let i = 0; i <= 30; i++) pts.push(V(-W / 2, 0, -D / 2 + D * i / 30)); tube('玉縁（左端の底）', edgeLine(pts), 1.4, M.webbing, false); }
  { const pts = [], add_ = (p) => pts.push(p);                       // 右端マチの周囲
    for (let i = 0; i <= 30; i++) add_(V(W / 2, H, D / 2 - D * i / 30)); for (let i = 1; i <= 30; i++) add_(V(W / 2, H - H * i / 30, -D / 2));
    for (let i = 1; i <= 30; i++) add_(V(W / 2, 0, -D / 2 + D * i / 30)); for (let i = 1; i <= 30; i++) add_(V(W / 2, H * i / 30, D / 2));
    tube('玉縁（右端マチ）', edgeLine(pts), 1.4, M.webbing, false); }

  // 引き手：閉じると左端の下に2つ。開くと前の引き手は右の端へ
  function pull(name, base, dir) {
    const g = new THREE.Group(); g.name = name; bag.add(g);
    rbox(g, 'スライダー', 5, 7, 8, metal, 1.5);
    const tab = rbox(g, '引き手（革タブ）', 6, 3, 32, M.fabric, 1.2); tab.position.copy(dir.clone().multiplyScalar(19)); tab.lookAt(tab.position.clone().add(dir));
    g.position.copy(base); return g;
  }
  const pullFrontClosed = pull('前の引き手', zipPath(zc, 3).slice(-1)[0].pos, V(-0.85, -0.5, 0.12).normalize());
  pull('後ろの引き手', zipPath(-zc, 3).slice(-1)[0].pos, V(-0.85, -0.5, -0.12).normalize());
  const pullFrontOpen = pull('前の引き手（開いたとき）', zipPath(zc, 3)[0].pos, V(1, 0.2, 0.3).normalize()); pullFrontOpen.visible = false;

  // 持ち手：左端の下寄り、両端を前後の縦の縫い目に挟んだ横向きのループ
  { const hw = S.handleW, out = S.handleOut, y = S.handleBottom;
    const pf = surf(V(-W / 2, y, D / 2)).pos, pb = surf(V(-W / 2, y, -D / 2)).pos, xo = -W / 2 - out;
    const c = new THREE.CatmullRomCurve3([pf, V(-W / 2 - out * 0.5, y, D / 2 + 2), V(xo, y, D / 4), V(xo - 2, y, 0), V(xo, y, -D / 4), V(-W / 2 - out * 0.5, y, -D / 2 - 2), pb]);
    const N = 120, pos = [], idx = [];
    for (let i = 0; i <= N; i++) { const p = c.getPointAt(i / N); for (const s of [-1, 1]) pos.push(p.x, p.y + s * hw / 2, p.z); }
    for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const mat = M.fabric.clone(); mat.side = THREE.DoubleSide; add(bag, new THREE.Mesh(g, mat), '持ち手');
    for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 60; i++) { const t = 0.05 + 0.9 * i / 60, p = c.getPointAt(t), nrm = c.getTangentAt(t).cross(V(0, 1, 0)).normalize(); pts.push(p.clone().add(V(0, s * (hw / 2 - 2.5), 0)).addScaledVector(nrm, -0.6)); } stitchLine(pts, false); } }

  // 内装：後面の内側にファスナーポケット、前面の内側に革ループ（スナップ）
  { const py = H - S.pocketFromTop, pw = S.pocketW, zi = -D / 2 + 1.6, items = [];
    for (let x = -pw / 2, k = 0; x < pw / 2; x += 1.4, k++) items.push({ pos: V(x, py + (k % 2 ? 0.35 : -0.35), zi), dir: V(0, 1, 0) });
    instanced('内ポケットの務歯', new THREE.BoxGeometry(0.9, 1.0, 0.8), M.teeth, items, false);
    rbox(bag, '内ポケット 引き手', 4, 8, 1, metal, 0.5).position.set(-pw / 2 + 4, py - 6, zi + 0.5);
    stitchLine([V(-pw / 2 - 4, py - 4, zi + 0.2), V(pw / 2 + 4, py - 4, zi + 0.2)], false); }
  { const lx = W / 2 - 40 - S.loopL / 2, ly = H - S.loopTop, g = new RoundedBoxGeometry(S.loopL, S.loopW, 1.8, 2, 0.8);
    g.translate(lx, ly, D / 2 - 2.6); deformMesh(add(bag, new THREE.Mesh(g, M.fabric), '内側のループ'));
    const sg = new THREE.CylinderGeometry(3, 3, 1, 20); sg.rotateX(Math.PI / 2); sg.translate(lx + S.loopL / 2 - 10, ly, D / 2 - 3.8);
    deformMesh(add(bag, new THREE.Mesh(sg, metal), 'スナップ')); }

  const stFixed = instanced('ステッチ', stitchGeo, M.thread, stitchFixed, false), stFront = instanced('ステッチ', stitchGeo, M.thread, stitchFront, true);

  function applyOpen(t) {
    openK = t;
    const tmp = new THREE.Vector3();
    for (const m of deformables) {
      const base = m.userData.base, arr = m.geometry.attributes.position.array;
      for (let i = 0; i < base.length; i += 3) { deform(tmp.set(base[i], base[i + 1], base[i + 2]), tmp); arr[i] = tmp.x; arr[i + 1] = tmp.y; arr[i + 2] = tmp.z; }
      m.geometry.attributes.position.needsUpdate = true; m.geometry.computeVertexNormals();
    }
    inst.forEach(refreshInst);
    pullFrontClosed.visible = t <= 0; pullFrontOpen.visible = t > 0;
  }

  // ---------------- カメラ・操作 ----------------
  let openT = 0, openTarget = 0;
  const views = { '斜め': [-330, 230, 380], '正面': [0, 65, 700], '背面': [0, 65, -700], '左端（持ち手）': [-700, 65, 0], '右端': [700, 65, 0], '上から': [0, 700, 90], '開いた内側': [-230, 330, 330] };
  let lastView = '斜め';
  function setView(k) {
    lastView = k; openTarget = k === '開いた内側' ? 1 : 0;
    const tg = V(k === '開いた内側' ? -30 : 0, k === '開いた内側' ? 40 : 60, k === '開いた内側' ? 20 : 0), f = Math.max(1, 1.05 / camera.aspect);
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
