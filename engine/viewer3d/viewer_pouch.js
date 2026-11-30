// 折りたたみスマホショルダー（sacoche_fold_pouch）の 3D。寸法は window.SPEC3D（mm）。y が上、原点は底面中央。
// 前ポーチ（+z 側）の後ろにフラップ（-z 側）が重なり、上端のヒンジで回転して開く。
(function () {
  const { THREE, OrbitControls, GLTFExporter, RoomEnvironment, RoundedBoxGeometry } = window.T3;
  const S = window.SPEC3D;
  const W = S.W, H = S.H, D = S.D, FT = S.FT || 6, GAP = 0.6;   // FT：フラップの厚み、GAP：閉じたときの隙間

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


  // =====================================================================================
  // 形の考え方（specs/sacoche01_analysis.md）
  //  ・基準は「開いて机に平置きした状態」。y が上、x が幅、z が長さ方向。折り山は z=0。
  //      前ポーチ：z ∈ [-H, 0]、表（窓ファスナー・ロゴ）が下（y=0、机側）、内側（スリットポケット）が上（y=D）
  //      フラップ：z ∈ [0, H]、外側（背面ポケット）が下、内側（メッシュ）が上（y=FT）
  //  ・閉じる：フラップを折り山の軸で 180° 返し、前ポーチの内側に重ねる（メッシュとポケットが向き合う）
  //  ・立てる：全体を x 軸まわりに -90° 回し、折り山を上、前ポーチの表を正面（+z）に向ける
  // =====================================================================================
  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);          // 置き方（立てる／寝かせる）
  const add = (parent, mesh, name) => { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; };
  const rbox = (parent, name, w, h, d, mat, r) => add(parent, new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat), name);
  const grp = (name, parent) => { const g = new THREE.Group(); g.name = name; parent.add(g); return g; };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const stitchSets = [];
  function stitch(parent, pts) {                                  // 1針ずつ（針目2mm・ピッチ3mm）
    let set = stitchSets.find(s => s.parent === parent); if (!set) stitchSets.push(set = { parent, m: [] });
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], n = Math.floor(a.distanceTo(b) / 3), dir = b.clone().sub(a).normalize();
      for (let k = 0; k < n; k++) set.m.push(new THREE.Matrix4().compose(a.clone().lerp(b, (k + 0.5) / n),
        new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir), V(1, 1, 1)));
    }
  }
  const zipLine = (parent, x0, x1, y, z, along = 'x') => {          // 務歯の列
    for (let t = x0; t < x1; t += 1.6) {
      const o = (Math.round(t / 1.6) % 2) ? 0.4 : -0.4;
      const m = rbox(parent, '務歯', along === 'x' ? 0.9 : 1.1, 0.8, along === 'x' ? 1.1 : 0.9, M.teeth, 0.2);
      if (along === 'x') m.position.set(t, y, z + o); else m.position.set(x0 === x1 ? x0 : 0, y, t), m.position.x = z + o;
    }
  };
  function puller(parent, at, dir, name) {                          // スライダー＋コード＋引き手
    rbox(parent, name + ' スライダー', 6, 4, 9, M.plastic, 1.2).position.copy(at);
    const a = at.clone().add(dir.clone().multiplyScalar(5)), b = a.clone().add(dir.clone().multiplyScalar(16));
    add(parent, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a, a.clone().lerp(b, 0.5).add(V(1, 0.5, 0)), b]), 16, 0.9, 6, false), M.cord), name + ' コード');
    const tip = rbox(parent, name + ' 引き手', 5, 4, 12, M.plastic, 1.6); tip.position.copy(b.clone().add(dir.clone().multiplyScalar(6)));
    tip.lookAt(tip.position.clone().add(dir));
  }
  // ふっくらした板（革を外表に縫った袋）：上下の面を中央でふくらませる
  function slab(parent, name, w, len, t, zc, puffTop, puffBot, mat) {
    const g = new RoundedBoxGeometry(w, t, len, 6, t / 2 - 0.3);          // 縁は厚みの半分で丸める（ふっくらした布・革の袋）
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const f = Math.max(0, 1 - Math.pow(x / (w / 2), 2)) * Math.max(0, 1 - Math.pow(z / (len / 2), 2));
      if (y > t / 2 - 2) p.setY(i, y + puffTop * f); else if (y < -t / 2 + 2) p.setY(i, y - puffBot * f);
    }
    g.computeVertexNormals();
    const m = add(parent, new THREE.Mesh(g, mat), name); m.position.set(0, t / 2, zc);
    return m;
  }
  const PF = 1.0, PI_ = 0.6;                                        // ふくらみ（表・内側）
  const puffAt = (x, z, zc, len, amp) => amp * Math.max(0, 1 - Math.pow(x / (W / 2), 2)) * Math.max(0, 1 - Math.pow((z - zc) / (len / 2), 2));

  // ---------------- 前ポーチ（z ∈ [-H, 0]） ----------------
  const pouch = grp('前ポーチ', bag);
  slab(pouch, '前ポーチ本体', W, H, D, -H / 2, PI_, PF, M.fabric);
  const outerY = (x, z) => -puffAt(x, z, -H / 2, H, PF) - 0.3;        // 表の面（机側）
  const innerY = (x, z) => D + puffAt(x, z, -H / 2, H, PI_) + 0.3;    // 内側の面
  // 表：窓ファスナー・ロゴ・縁のステッチ
  const fz = -S.fpTop, fw = S.fpW;
  rbox(pouch, '前ポケットの窓', fw, 0.8, 4, M.teeth, 0.4).position.set(0, outerY(0, fz) + 0.2, fz);
  stitch(pouch, [V(-fw / 2 - 2, outerY(0, fz), fz - 4), V(fw / 2 + 2, outerY(0, fz), fz - 4), V(fw / 2 + 2, outerY(0, fz), fz + 4), V(-fw / 2 - 2, outerY(0, fz), fz + 4), V(-fw / 2 - 2, outerY(0, fz), fz - 4)]);
  puller(pouch, V(-fw / 2 + 3, outerY(0, fz) - 0.6, fz), V(0.15, 0, -1).normalize().multiplyScalar(-1).setY(0), '前ポケット');
  { const lx = W / 2 - 15 - S.logoW / 2, lz = -H + S.logoBottom + S.logoH / 2;
    rbox(pouch, 'ロゴ（型押し）', S.logoW, 0.6, S.logoH, M.label, 0.3).position.set(lx, outerY(lx, lz) + 0.1, lz); }
  for (const y of [-0.2, D + 0.2]) stitch(pouch, [V(-W / 2 + 3, y, -3), V(W / 2 - 3, y, -3), V(W / 2 - 3, y, -H + 3), V(-W / 2 + 3, y, -H + 3)]);
  // 左側面：サイドファスナー（引き手は上＝折り山側）
  for (let z = -H + 6; z < -6; z += 1.6) rbox(pouch, '務歯', 0.8, 1.1, 0.9, M.teeth, 0.2).position.set(-W / 2 - 0.5, D / 2 + ((Math.round(z / 1.6) % 2) ? 0.4 : -0.4), z);
  puller(pouch, V(-W / 2 - 2, D / 2, -14), V(-1, 0, -0.6).normalize(), 'サイド');
  // 内側：スリットポケット2段（下の段ほど浅い）・底バンド・マグネット・ネーム
  const band = S.band;
  S.slipTops.forEach((top, i) => {
    const z0 = -top, z1 = -(H - band), len = z0 - z1, y = innerY(0, (z0 + z1) / 2) + 0.4 + i * 1.3;
    const p = rbox(pouch, 'スリットポケット' + (i + 1), W - 3, 1.2, len, i ? M.fabric : M.fabric2, 0.5); p.position.set(0, y, (z0 + z1) / 2);
    rbox(pouch, 'ポケット口（コバ）', W - 3, 1.6, 1.4, M.webbing, 0.6).position.set(0, y + 0.2, z0 - 0.5);
    stitch(pouch, [V(-W / 2 + 3, y + 0.7, z0 - 4), V(W / 2 - 3, y + 0.7, z0 - 4)]);
  });
  { const y = innerY(0, -H + band / 2) + 3.2;
    rbox(pouch, '底バンド', W - 1, 1.4, band, M.fabric, 0.6).position.set(0, y, -H + band / 2);
    const mg = add(pouch, new THREE.Mesh(new THREE.TorusGeometry(S.magnet / 2, 0.45, 6, 40), M.thread), 'マグネット(凸)の円形ステッチ');
    mg.rotation.x = Math.PI / 2; mg.position.set(0, y + 0.8, -H + band / 2);
    rbox(pouch, 'ネーム', 30, 0.5, 8, M.label, 0.2).position.set(W / 2 - 22, innerY(W / 2 - 22, -S.hingeW - 8), -S.hingeW - 8); }
  // 折り山のテープ（前ポーチ側の半分）と両端の Dカン
  const hw = S.hingeW, ringPos = [];
  rbox(pouch, '折り山の革テープ', W, 1.6, hw, M.webbing, 0.6).position.set(0, innerY(0, -hw / 2) + 0.5, -hw / 2);
  stitch(pouch, [V(-W / 2 + 3, innerY(0, -hw / 2) + 1.4, -hw + 3), V(W / 2 - 3, innerY(0, -hw / 2) + 1.4, -hw + 3)]);
  for (const s of [-1, 1]) {
    rbox(pouch, 'テープの耳', 10, 2.4, hw * 0.55, M.webbing, 1).position.set(s * (W / 2 + 4), D - 1, -hw / 2);
    const ring = add(pouch, new THREE.Mesh(new THREE.TorusGeometry(hw * 0.28, 1.2, 10, 30), M.metal), 'Dカン');
    ring.rotation.y = Math.PI / 2; ring.position.set(s * (W / 2 + 10), D - 1, -hw / 2);
    ringPos.push(ring.position.clone());
  }

  // ---------------- フラップ（z ∈ [0, H]、折り山の軸で回る） ----------------
  const A0 = (D + FT + GAP) / 2;                                    // 閉じたときにフラップの内側が前ポーチの内側に重なる軸の高さ
  const pivot = grp('フラップ（回転軸）', bag); pivot.position.set(0, A0, 0);
  const flap = grp('フラップ', pivot); flap.position.set(0, -A0, 0);
  slab(flap, 'フラップ本体', W, H, FT, H / 2, 0.4, 0.6, M.fabric);
  const fIn = (x, z) => FT + puffAt(x, z, H / 2, H, 0.4) + 0.3;
  const fOut = (x, z) => -puffAt(x, z, H / 2, H, 0.6) - 0.3;
  for (const y of [-0.2, FT + 0.2]) stitch(flap, [V(-W / 2 + 3, y, 3), V(-W / 2 + 3, y, H - 3), V(W / 2 - 3, y, H - 3), V(W / 2 - 3, y, 3)]);
  // 内側：折り山側の押さえ → メッシュポケット → ファスナー → 先端バンド（マグネット）
  const tb = S.topBand, hb = S.hingeBand, mz0 = hb, mz1 = H - tb;
  rbox(flap, 'メッシュ押さえ', W - 1, 1.2, hb, M.fabric2, 0.5).position.set(0, fIn(0, hb / 2) + 0.4, hb / 2);
  rbox(flap, 'メッシュの奥（内側の革）', W - 8, 0.5, mz1 - mz0, M.fabric2, 0.2).position.set(0, fIn(0, H / 2) - 0.1, (mz0 + mz1) / 2);
  { const mp = add(flap, new THREE.Mesh(new THREE.PlaneGeometry(W - 6, mz1 - mz0), M.mesh), 'メッシュポケット');
    mp.rotation.x = -Math.PI / 2; mp.position.set(0, fIn(0, H / 2) + 1.4, (mz0 + mz1) / 2); }
  rbox(flap, '先端バンド', W - 1, 1.2, tb, M.fabric2, 0.5).position.set(0, fIn(0, H - tb / 2) + 0.4, H - tb / 2);
  zipLine(flap, -W / 2 + 7, W / 2 - 7, fIn(0, mz1) + 1.3, mz1, 'x');
  puller(flap, V(-W / 2 + 10, fIn(0, mz1) + 2.4, mz1), V(0.15, 0, 1).normalize(), 'メッシュ');   // 引き手は先端バンド側へ（閉じたとき外にはみ出さない）
  { const mg = add(flap, new THREE.Mesh(new THREE.TorusGeometry(S.magnet / 2, 0.45, 6, 40), M.thread), 'マグネット(凹)の円形ステッチ');
    mg.rotation.x = Math.PI / 2; mg.position.set(0, fIn(0, H - tb / 2) + 1.1, H - tb / 2); }
  rbox(flap, '折り山の革テープ（フラップ側）', W, 1.6, hw / 2, M.webbing, 0.6).position.set(0, fIn(0, hw / 4) + 0.9, hw / 4);
  // 外側：背面ポケット（口は折り山から backPocket）
  { const z0 = S.backPocket, z1 = H - 1, y = fOut(0, (z0 + z1) / 2) - 0.6;
    rbox(flap, '背面ポケット', W - 1, 1.2, z1 - z0, M.fabric2, 0.5).position.set(0, y, (z0 + z1) / 2);
    stitch(flap, [V(-W / 2 + 3, y - 0.7, z0 + 3), V(W / 2 - 3, y - 0.7, z0 + 3)]); }
  // 閉じたときに見える折り山（丸く折れた革）
  const fold = add(bag, new THREE.Mesh(new THREE.CylinderGeometry((FT + GAP) / 2 + 0.6, (FT + GAP) / 2 + 0.6, W - 1, 24), M.fabric), '折り山');
  fold.rotation.z = Math.PI / 2; fold.position.set(0, D + (FT + GAP) / 2, -0.3);

  // ステッチをまとめる
  { const tg = new THREE.CapsuleGeometry(0.28, 1.4, 3, 6);
    for (const s of stitchSets) { const im = new THREE.InstancedMesh(tg, M.thread, s.m.length); s.m.forEach((m, i) => im.setMatrixAt(i, m)); im.name = 'ステッチ'; s.parent.add(im); } }

  // ---------------- 置き方と開閉 ----------------
  const ease = (x) => x * x * (3 - 2 * x);
  let openT = 0, openTarget = 0;
  function applyOpen(t) {                                          // 0：閉じて立てる／1：寝かせて開き、内側が上
    const a = ease(Math.min(1, t * 2)), b = ease(Math.max(0, t * 2 - 1));
    bag.rotation.x = -Math.PI / 2 * (1 - a);                        // 立てる：折り山が上、前ポーチの表が正面
    bag.position.set(0, H * (1 - a), (D + FT + GAP) / 2 * (1 - a));
    pivot.rotation.x = -Math.PI * (1 - b);                          // 閉：フラップを前ポーチの内側に重ねる
    fold.visible = b < 0.04;
    strapUp.visible = t < 0.02; strapFlat.visible = t > 0.98;
  }

  // ---------------- ショルダー（ウェビング） ----------------
  const webMat = new THREE.MeshStandardMaterial({ name: 'ショルダー（ウェビング）', color: 0x1c1d1f, roughness: 0.85, normalMap: weaveN, normalScale: new THREE.Vector2(0.8, 0.8), side: THREE.DoubleSide });
  function ribbon(parent, pts, width, upHint, name) {
    const c = new THREE.CatmullRomCurve3(pts), N = 200, pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const p = c.getPointAt(i / N), tg = c.getTangentAt(i / N), side = tg.clone().cross(upHint).normalize();
      for (const s of [-1, 1]) { const q = p.clone().addScaledVector(side, s * width / 2); pos.push(q.x, q.y, q.z); }
    }
    for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    add(parent, new THREE.Mesh(g, webMat), name); return c;
  }
  const sw = S.strapW;
  const strapUp = grp('ショルダー（肩掛け）', scene), strapFlat = grp('ショルダー（平置き）', scene);
  // 立てた状態の Dカンの位置（bag の立て方の変換をそのまま当てる）
  const standM = new THREE.Matrix4().compose(V(0, H, (D + FT + GAP) / 2), new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -Math.PI / 2), V(1, 1, 1));
  const ringW = ringPos.map(p => p.clone().applyMatrix4(standM));
  const hooksUp = ringW.map(p => { const h = rbox(strapUp, 'ナスカン', 6, 30, 4, M.plastic, 2); h.position.copy(p).add(V(0, 18, 0)); return p.clone().add(V(0, 34, 0)); });
  { const drop = 330, z = ringW[0].z;
    const c = ribbon(strapUp, [hooksUp[0], V(hooksUp[0].x + 5, H + drop * 0.45, z), V(-W * 0.25, H + drop, z), V(W * 0.25, H + drop, z), V(hooksUp[1].x - 5, H + drop * 0.45, z), hooksUp[1]], sw, V(0, 0, 1), 'ショルダー');
    rbox(strapUp, 'コキ', sw + 4, 6, 4, M.plastic, 1.2).position.copy(c.getPointAt(0.82)); }
  // 平置き（写真7）：右のDカンから斜め下へ、左は少しだけ
  { // 平置き：両端のナスカンはDカンに掛けたまま、ウェビングは前ポーチ側（-z）へ1本の輪になって机に置かれる
    const y = 0.6, R = ringPos[1], L = ringPos[0];
    const hookEnd = (ring, s) => {
      const d = V(s * 0.35, 0, -1).normalize(), base = V(ring.x, 2.5, ring.z);
      const h = rbox(strapFlat, 'ナスカン', 6, 4, 26, M.plastic, 2); h.position.copy(base.clone().addScaledVector(d, 15)); h.lookAt(h.position.clone().add(d));
      const e = base.clone().addScaledVector(d, 28); e.y = y; return e;
    };
    const r0 = hookEnd(R, 1), l0 = hookEnd(L, -1), ext = H + 170;
    const c = ribbon(strapFlat, [r0, V(R.x + 22, y, -90), V(R.x + 30, y, -ext + 40), V(R.x - 10, y, -ext - 20), V(0, y, -ext - 35),
      V(L.x + 10, y, -ext - 20), V(L.x - 30, y, -ext + 40), V(L.x - 22, y, -90), l0], sw, V(0, 1, 0), 'ショルダー');
    const k = rbox(strapFlat, 'コキ', sw + 4, 4, 6, M.plastic, 1.2); k.position.copy(c.getPointAt(0.2)); k.position.y = 2.5; }
  applyOpen(0);

  // ---------------- カメラ・操作 ----------------
  const cy = (H + 330) * 0.45;
  const views = { '斜め': [-330, 240, 430], '正面': [0, cy, 1150], '背面': [0, cy, -1150], '側面（ファスナー）': [-1150, cy, 0], '開いた内側': [0, 1100, -260] };
  let lastView = '斜め';
  function setView(k) {
    lastView = k;
    const open = k === '開いた内側';
    openTarget = open ? 1 : 0;                                     // 開いた内側だけ開く。他の視点では閉じる
    const tg = V(0, open ? 0 : (k === '斜め' ? H * 0.62 : cy), open ? -90 : 0), f = Math.max(1, 1.05 / camera.aspect);   // 縦長の画面では引く
    camera.position.copy(tg.clone().add(V(...views[k]).sub(tg).multiplyScalar(f))); controls.target.copy(tg); controls.update();
  }
  const bar = document.getElementById('views');
  for (const k of Object.keys(views)) { const b = document.createElement('button'); b.textContent = k; b.onclick = () => setView(k); bar.appendChild(b); }
  const ob = document.createElement('button'); ob.textContent = '開く／閉じる'; ob.onclick = () => setView(openTarget ? '斜め' : '開いた内側'); bar.appendChild(ob);
  document.getElementById('toggle-rotate').onclick = (e) => { controls.autoRotate = !controls.autoRotate; e.target.setAttribute('aria-pressed', controls.autoRotate); };

  window.__setOpen = (o) => { openTarget = o ? 1 : 0; openT = openTarget; applyOpen(openT); };
  function exportGLB() { return new Promise((res, rej) => new GLTFExporter().parse(scene.getObjectByName(S.name), res, rej, { binary: true })); }
  window.exportGLB = exportGLB;
  const saveBtn = document.getElementById('save-glb');
  if (saveBtn) saveBtn.onclick = async () => {
    const buf = await exportGLB(); const el = document.createElement('a');
    el.href = URL.createObjectURL(new Blob([buf], { type: 'model/gltf-binary' })); el.download = S.id + '.glb'; el.click();
  };
  window.__silhouette = (dir, bodyOnly) => {
    strapUp.visible = !bodyOnly; strapFlat.visible = false;
    const black = new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide });
    scene.traverse(o => { if (o.isMesh && o !== ground) o.material = black; });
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
    if (openT !== openTarget) { openT += Math.sign(openTarget - openT) * 0.025; if (Math.abs(openT - openTarget) < 0.025) openT = openTarget; applyOpen(openT); }
    controls.update(); renderer.render(scene, camera);
  });
  window.__ready = true;
})();
