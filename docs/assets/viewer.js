// 型紙の寸法（window.SPEC3D, 単位 mm）から組み上がり形状を作る。y が上、原点は底面中央。
// 本体は「角を丸めた筒」を1枚のメッシュで作り、ふくらみ・しわ・革のシボを加えて柔らかく見せる。
(function () {
  const { THREE, OrbitControls, GLTFExporter, RoomEnvironment, RoundedBoxGeometry } = window.T3;
  const S = window.SPEC3D;
  const W = S.W, H = S.H, G = S.G, T = S.thickness;

  // ---------- 乱数・ノイズ（再現性のため固定シード） ----------
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  function hash2(i, j, p) { i = ((i % p) + p) % p; j = ((j % p) + p) % p; let h = (i * 374761393 + j * 668265263 + 1013904223) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; }
  function vnoise(x, y, p) { // 周期 p の値ノイズ（テクスチャを継ぎ目なく繰り返すため）
    const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j;
    const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const a = hash2(i, j, p), b = hash2(i + 1, j, p), c = hash2(i, j + 1, p), d = hash2(i + 1, j + 1, p);
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
  }
  function noise3(x, y, z) { return vnoise(x + z * 17.3, y - z * 23.1, 1 << 20) * 2 - 1; }

  // ---------- 革のテクスチャ（色・凹凸・ツヤ）をその場で生成 ----------
  // 細かいマットなシボ（シュリンクレザー風）：ランダムなセルの境目を谷にした粒状の凹凸
  function leatherMaps(N, base, light, cells) {
    const pts = new Float32Array(cells * cells * 3);                 // 各セルの種点と粒の高さ
    for (let j = 0; j < cells; j++) for (let i = 0; i < cells; i++) {
      const k = (j * cells + i) * 3; pts[k] = i + hash2(i, j, cells); pts[k + 1] = j + hash2(i + 97, j + 31, cells); pts[k + 2] = hash2(i + 7, j + 213, cells);
    }
    const hgt = new Float32Array(N * N), sc = cells / N;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const fx = x * sc, fy = y * sc, ci = Math.floor(fx), cj = Math.floor(fy);
      let d1 = 1e9, d2 = 1e9, hv = 0;
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
        const ii = ci + di, jj = cj + dj, wi = ((ii % cells) + cells) % cells, wj = ((jj % cells) + cells) % cells, k = (wj * cells + wi) * 3;
        const px = pts[k] + (ii - wi), py = pts[k + 1] + (jj - wj);
        const d = (px - fx) * (px - fx) + (py - fy) * (py - fy);
        if (d < d1) { d2 = d1; d1 = d; hv = pts[k + 2]; } else if (d < d2) d2 = d;
      }
      const edge = Math.sqrt(d2) - Math.sqrt(d1);                     // 粒の境目ほど 0
      const bump = Math.min(1, edge / 0.22);
      hgt[y * N + x] = Math.pow(bump, 0.55) * (0.75 + 0.25 * hv)       // 丸みのある粒
        + 0.12 * vnoise(x / N * 6, y / N * 6, 6);                      // ごくゆるいうねり
    }
    const col = document.createElement('canvas'), nor = document.createElement('canvas'), rgh = document.createElement('canvas');
    for (const c of [col, nor, rgh]) { c.width = c.height = N; }
    const ci_ = col.getContext('2d').createImageData(N, N), ni = nor.getContext('2d').createImageData(N, N), ri = rgh.getContext('2d').createImageData(N, N);
    const at = (x, y) => hgt[((y + N) % N) * N + ((x + N) % N)];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4, h = at(x, y);
      const dx = (at(x + 1, y) - at(x - 1, y)) * 2.0, dy = (at(x, y + 1) - at(x, y - 1)) * 2.0;
      const l = Math.hypot(dx, dy, 1);
      ni.data[i] = (-dx / l * 0.5 + 0.5) * 255; ni.data[i + 1] = (dy / l * 0.5 + 0.5) * 255; ni.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; ni.data[i + 3] = 255;
      const m = vnoise(x / N * 4, y / N * 4, 4);                       // ごく弱い色ムラ
      const k = Math.min(1, 0.25 * m + 0.35 * h);                      // 谷は暗く、粒の頂は少し明るく
      for (let c = 0; c < 3; c++) ci_.data[i + c] = base[c] + (light[c] - base[c]) * k;
      ci_.data[i + 3] = 255;
      const r = 0.86 - 0.06 * h;                                       // マット（谷ほど粗い）
      ri.data[i] = ri.data[i + 1] = ri.data[i + 2] = r * 255; ri.data[i + 3] = 255;
    }
    col.getContext('2d').putImageData(ci_, 0, 0); nor.getContext('2d').putImageData(ni, 0, 0); rgh.getContext('2d').putImageData(ri, 0, 0);
    const tex = (c, srgb) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
    return { map: tex(col, true), normalMap: tex(nor), roughnessMap: tex(rgh) };
  }
  // 写真のような使い込んだオイルレザー：大きな色ムラ・浅く柔らかいシワ・ごく細かい肌理
  function smoothLeather(N, base, light) {
    const hgt = new Float32Array(N * N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      let v = 0, amp = 1, f = 6, sum = 0;
      for (let o = 0; o < 5; o++) { v += vnoise(x / N * f, y / N * f, f) * amp; sum += amp; amp *= 0.5; f *= 2; }
      hgt[y * N + x] = v / sum * 0.8 + vnoise(x / N * 160, y / N * 160, 160) * 0.06;
    }
    for (let k = 0; k < 18; k++) {                                   // シワ：長く浅い谷
      let cx = rnd() * N, cy = rnd() * N, ang = (rnd() - 0.5) * 1.6 + 0.6;
      const len = 120 + rnd() * 300, depth = 0.03 + rnd() * 0.04;
      for (let t = 0; t < len; t++) {
        ang += (rnd() - 0.5) * 0.08; cx += Math.cos(ang); cy += Math.sin(ang);
        for (let dy = -6; dy <= 6; dy++) for (let dx = -6; dx <= 6; dx++) {
          const px = ((Math.round(cx) + dx) % N + N) % N, py = ((Math.round(cy) + dy) % N + N) % N;
          hgt[py * N + px] -= depth * Math.exp(-(dx * dx + dy * dy) / 14) * Math.sin(Math.PI * t / len);
        }
      }
    }
    const col = document.createElement('canvas'), nor = document.createElement('canvas'), rgh = document.createElement('canvas');
    for (const c of [col, nor, rgh]) { c.width = c.height = N; }
    const ci = col.getContext('2d').createImageData(N, N), ni = nor.getContext('2d').createImageData(N, N), ri = rgh.getContext('2d').createImageData(N, N);
    const at = (x, y) => hgt[((y + N) % N) * N + ((x + N) % N)];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4, h = at(x, y);
      const dx = (at(x + 1, y) - at(x - 1, y)) * 4, dy = (at(x, y + 1) - at(x, y - 1)) * 4, l = Math.hypot(dx, dy, 1);
      ni.data[i] = (-dx / l * 0.5 + 0.5) * 255; ni.data[i + 1] = (dy / l * 0.5 + 0.5) * 255; ni.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; ni.data[i + 3] = 255;
      const m = vnoise(x / N * 3, y / N * 3, 3) * 0.6 + vnoise(x / N * 9, y / N * 9, 9) * 0.4;
      const k = Math.min(1, Math.max(0, (m - 0.3) * 0.55 + (h - 0.45) * 0.35));
      for (let c = 0; c < 3; c++) ci.data[i + c] = base[c] + (light[c] - base[c]) * k;
      ci.data[i + 3] = 255;
      const r = 0.55 + (0.5 - h) * 0.3;
      ri.data[i] = ri.data[i + 1] = ri.data[i + 2] = Math.max(0, Math.min(1, r)) * 255; ri.data[i + 3] = 255;
    }
    col.getContext('2d').putImageData(ci, 0, 0); nor.getContext('2d').putImageData(ni, 0, 0); rgh.getContext('2d').putImageData(ri, 0, 0);
    const tex = (c, srgb) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
    return { map: tex(col, true), normalMap: tex(nor), roughnessMap: tex(rgh) };
  }
  function fabricMap(N) {
    const c = document.createElement('canvas'); c.width = c.height = N;
    const ctx = c.getContext('2d'), im = ctx.createImageData(N, N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4, tw = ((x + y) % 6 < 3 ? 1 : 0) * 6 + vnoise(x / 4, y / 4, N / 4) * 6;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = 18 + tw; im.data[i + 3] = 255;
    }
    ctx.putImageData(im, 0, 0);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  // ---------- シーン ----------
  const wrap = document.getElementById('view');
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  wrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  function syncBg() {   // 3D の背景：枠に色があればそれ、なければページの背景
    const own = getComputedStyle(wrap).backgroundColor, body = getComputedStyle(document.body).backgroundColor;
    scene.background = new THREE.Color(own && own !== 'rgba(0, 0, 0, 0)' && own !== 'transparent' ? own : (body || '#eceef0'));
  }
  syncBg();
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', syncBg); } catch (e) {}
  new MutationObserver(syncBg).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.9;

  const camera = new THREE.PerspectiveCamera(30, 1, 1, 5000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = !matchMedia('(prefers-reduced-motion: reduce)').matches;

  const key = new THREE.DirectionalLight(0xffffff, 1.5);
  key.position.set(-320, 620, 520);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.radius = 6;
  Object.assign(key.shadow.camera, { left: -320, right: 320, top: 320, bottom: -320, near: 10, far: 1600 });
  const rimL = new THREE.DirectionalLight(0xffffff, 0.9);
  rimL.position.set(420, 260, -480);
  scene.add(key, rimL, new THREE.HemisphereLight(0xffffff, 0x9a9a9a, 0.45));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.ShadowMaterial({ opacity: 0.2 }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -T * 2.2; ground.receiveShadow = true;
  scene.add(ground);

  // ---------- 材質 ----------
  const TEX_MM = S.finish === 'matte_grain' ? 110 : 220;   // テクスチャ1枚が覆う長さ（mm）
  const PHOTO = S.finish !== 'matte_grain';
  const lm = PHOTO ? smoothLeather(512, [47, 47, 48], [118, 118, 117])                      // 写真どおり：なめらかなチャコール、柔らかいシワ
                   : leatherMaps(1024, [20, 20, 22], [40, 41, 44], Math.round(TEX_MM / 1.0));   // 細かいマットなシボ（粒 約1mm）
  const leather = (name, extra = {}) => new THREE.MeshPhysicalMaterial(Object.assign({
    name, map: lm.map, normalMap: lm.normalMap, normalScale: PHOTO ? new THREE.Vector2(0.22, 0.22) : new THREE.Vector2(0.75, 0.75), roughnessMap: lm.roughnessMap,
    roughness: PHOTO ? 0.62 : 1, metalness: 0, clearcoat: PHOTO ? 0.35 : 0, clearcoatRoughness: 0.4, sheen: 0.18, sheenRoughness: 0.8,
    sheenColor: new THREE.Color(0x6e6e6e),
  }, extra));
  const fab = fabricMap(128);
  const M = {
    leather: leather('表革', { side: THREE.FrontSide }),
    leatherIn: leather('見返し', { side: THREE.BackSide }),
    edge: leather('ヘリ返し', { roughness: 0.95 }),
    lining: new THREE.MeshStandardMaterial({ name: '裏地', map: fab, roughness: 0.95, side: THREE.BackSide }),
    liningFlat: new THREE.MeshStandardMaterial({ name: '裏地', map: fab, roughness: 0.95, side: THREE.DoubleSide }),
    metal: new THREE.MeshStandardMaterial({ name: 'シルバー金具', color: 0xdadadf, roughness: 0.2, metalness: 1 }),
    gold: new THREE.MeshStandardMaterial({ name: 'ゴールド金具', color: 0xd9b15f, roughness: 0.25, metalness: 1 }),
    tape: new THREE.MeshStandardMaterial({ name: 'ファスナーテープ', color: 0x101010, roughness: 0.9, side: THREE.DoubleSide }),
    label: new THREE.MeshStandardMaterial({ name: 'タグ', color: 0xd9d9d9, roughness: 0.85 }),
    thread: new THREE.MeshStandardMaterial({ name: 'ステッチ糸', color: 0x2e2f33, roughness: 0.45 }),
  };

  const bag = new THREE.Group(); bag.name = S.name; scene.add(bag);
  function group(name) { const g = new THREE.Group(); g.name = name; bag.add(g); return g; }
  function add(parent, mesh, name) { mesh.name = name; mesh.castShadow = mesh.receiveShadow = true; parent.add(mesh); return mesh; }
  function rbox(parent, name, w, h, d, mat, r) {
    return add(parent, new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat), name);
  }
  // ステッチ：線ではなく糸目を1針ずつ立体で置く（針目 2.3mm・ピッチ 3.6mm）
  const stitchMats = [];
  const PITCH = 3.0, LEN = 2.0, threadGeo = new THREE.CapsuleGeometry(0.3, LEN - 0.6, 3, 8);
  function stitch(parent, pts) {
    const d = [0];
    for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + pts[i].distanceTo(pts[i - 1]));
    const L = d[d.length - 1];
    const at = (t) => { let i = 1; while (i < d.length - 1 && d[i] < t) i++; const f = (t - d[i - 1]) / Math.max(1e-6, d[i] - d[i - 1]); return pts[i - 1].clone().lerp(pts[i], Math.min(1, Math.max(0, f))); };
    const n = Math.floor((L - LEN) / PITCH) + 1, start = (L - (n - 1) * PITCH - LEN) / 2;
    const up = new THREE.Vector3(0, 1, 0);
    for (let k = 0; k < n; k++) {
      const t0 = start + k * PITCH, a = at(t0), b = at(t0 + LEN);
      const dir = b.clone().sub(a); if (dir.lengthSq() < 1e-8) continue;
      const m = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5),
        new THREE.Quaternion().setFromUnitVectors(up, dir.normalize()), new THREE.Vector3(1, 1, 1));
      stitchMats.push(m);
    }
  }
  function finishStitches() {
    const im = new THREE.InstancedMesh(threadGeo, M.thread, stitchMats.length);
    stitchMats.forEach((m, i) => im.setMatrixAt(i, m));
    im.name = 'ステッチ'; im.castShadow = false; im.receiveShadow = true;
    bag.add(im);
  }

  // ---------- 本体の外周（角を丸めた長方形）とふくらみ ----------
  const RC = 3;                                   // 角の丸み（外表の合わせ目。写真に合わせてシャープに）
  const fw = W - 2 * RC, fg = G - 2 * RC, arc = Math.PI * RC / 2;
  const P = 2 * fw + 2 * fg + 4 * arc;
  // 周の並び：前面（左→右）→ 角 → 右マチ（前→後）→ 角 → 背面（右→左）→ 角 → 左マチ（後→前）→ 角
  const segs = [
    { kind: 'face', face: 'front', len: fw, p0: [-fw / 2, G / 2], d: [1, 0], n: [0, 1] },
    { kind: 'arc', len: arc, c: [fw / 2, fg / 2], a0: Math.PI / 2, a1: 0 },
    { kind: 'face', face: 'right', len: fg, p0: [W / 2, fg / 2], d: [0, -1], n: [1, 0] },
    { kind: 'arc', len: arc, c: [fw / 2, -fg / 2], a0: 0, a1: -Math.PI / 2 },
    { kind: 'face', face: 'back', len: fw, p0: [fw / 2, -G / 2], d: [-1, 0], n: [0, -1] },
    { kind: 'arc', len: arc, c: [-fw / 2, -fg / 2], a0: -Math.PI / 2, a1: -Math.PI },
    { kind: 'face', face: 'left', len: fg, p0: [-W / 2, -fg / 2], d: [0, 1], n: [-1, 0] },
    { kind: 'arc', len: arc, c: [-fw / 2, fg / 2], a0: Math.PI, a1: Math.PI / 2 },
  ];
  function perim(s) {
    s = ((s % P) + P) % P;
    for (const g of segs) {
      if (s <= g.len + 1e-9) {
        if (g.kind === 'face') return { x: g.p0[0] + g.d[0] * s, z: g.p0[1] + g.d[1] * s, nx: g.n[0], nz: g.n[1], face: g.face, u: s / g.len };
        const a = g.a0 + (g.a1 - g.a0) * (s / g.len);
        return { x: g.c[0] + RC * Math.cos(a), z: g.c[1] + RC * Math.sin(a), nx: Math.cos(a), nz: Math.sin(a), face: 'corner', u: 0 };
      }
      s -= g.len;
    }
    return perim(0);
  }
  // 面ごとのふくらみ（mm、外向き＋）
  function bulge(p, y) {
    const v = Math.min(1, Math.max(0, y / H));
    let d = 0;
    if (p.face === 'front' || p.face === 'back') {
      d = 3.2 * Math.sin(Math.PI * p.u) * Math.pow(Math.sin(Math.PI * Math.min(1, v * 1.05)), 0.7);
      d -= 1.6 * Math.exp(-Math.pow((v - 0.93) / 0.06, 2)) * Math.sin(Math.PI * p.u);   // 口の少し下のへこみ
      for (const [ua, vb, w, dep] of [[0.28, 0.35, 0.05, 0.9], [0.62, 0.62, 0.04, 0.7], [0.15, 0.8, 0.035, 0.5]]) {
        const dist = (p.u - ua) * 0.8 + (v - vb) * 0.6;                                   // 斜めの折りじわ
        d -= dep * Math.exp(-dist * dist / (w * w)) * Math.sin(Math.PI * p.u);
      }
    } else if (p.face === 'left' || p.face === 'right') {
      const pinch = p.face === 'left' ? 7 : 2.5;   // マチは口に向かって内側へ入る（ファスナー側は控えめ）
      d = -pinch * Math.sin(Math.PI * p.u) * Math.pow(v, 1.6) + 1.2 * Math.sin(Math.PI * p.u) * Math.sin(Math.PI * v)
        + (S.gussetFlare ?? 2.4) * Math.sin(Math.PI * p.u) * Math.exp(-Math.pow((v - 0.07) / 0.08, 2));   // 底の少し上で外へふくらんでから底へ回り込む
    }
    const s = p.x * 0.9 + p.z * 1.1;               // 革のたわみ（大きめのうねり）
    const fade = Math.min(1, y / 6);
    d += fade * (0.9 * noise3(s / 38, y / 46, 1) + 0.45 * noise3(s / 15, y / 19, 2));
    return d;
  }
  const RB = 4; // 底の角の丸み
  function surf(s, y, off = 0) {
    const p = perim(s);
    let inset = 0;
    if (y < RB) inset = RB - Math.sqrt(Math.max(0, RB * RB - (RB - y) * (RB - y)));
    const d = bulge(p, y) - inset + off;
    return new THREE.Vector3(p.x + p.nx * d, y, p.z + p.nz * d);
  }
  function sleeve(y0, y1, off, mat, name, parent, rowsN = 80) {
    const cols = 520, pos = [], uv = [], idx = [];
    const ys = []; for (let r = 0; r <= rowsN; r++) { const t = r / rowsN; ys.push(y0 + (y1 - y0) * (y0 === 0 ? Math.pow(t, 1.3) : t)); }
    for (let r = 0; r <= rowsN; r++) for (let c = 0; c <= cols; c++) {
      const s = P * c / cols, v = surf(s, ys[r], off);
      pos.push(v.x, v.y, v.z); uv.push(s / TEX_MM, ys[r] / TEX_MM);
    }
    for (let r = 0; r < rowsN; r++) for (let c = 0; c < cols; c++) {
      const a = r * (cols + 1) + c, b = a + 1, d = a + cols + 1, e = d + 1;
      idx.push(a, b, d, b, e, d);   // 外向きの面
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals();
    return add(parent, new THREE.Mesh(g, mat), name);
  }
  const faceStart = {}; { let acc = 0; for (const g of segs) { if (g.kind === 'face') faceStart[g.face] = acc; acc += g.len; } }
  const sAt = (face, u) => faceStart[face] + u * segs.find(g => g.face === face).len;
  const sAtX = (face, x) => face === 'front' ? sAt('front', (x + fw / 2) / fw) : sAt('back', (fw / 2 - x) / fw);

  // ---------- 本体 ----------
  const body = group('本体');
  sleeve(0, H, 0, M.leather, '本体（前・マチ・後）', body);
  const bshape = new THREE.Shape();
  const bw = W / 2 - RB, bg = G / 2 - RB, br = RC;
  bshape.moveTo(bw, -bg + br);
  bshape.absarc(bw - br, bg - br, br, 0, Math.PI / 2); bshape.absarc(-bw + br, bg - br, br, Math.PI / 2, Math.PI);
  bshape.absarc(-bw + br, -bg + br, br, Math.PI, Math.PI * 1.5); bshape.absarc(bw - br, -bg + br, br, -Math.PI / 2, 0);
  const bottom = add(body, new THREE.Mesh(new THREE.ShapeGeometry(bshape, 8), M.edge), '底');
  bottom.rotation.x = Math.PI / 2; bottom.position.y = 0.05;
  { const uv = bottom.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / TEX_MM, uv.getY(i) / TEX_MM); }
  stitch(body, [new THREE.Vector3(-W / 2 + 6, -0.2, 0), new THREE.Vector3(W / 2 - 6, -0.2, 0)]);   // 底中心の縫い目
  const rimPts = []; for (let c = 0; c < 260; c++) rimPts.push(surf(P * c / 260, H - 1.4, -1.1));
  add(body, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rimPts, true), 520, 1.6, 8, true), M.edge), '口の折り山');
  const FD = S.facing;
  sleeve(H - FD, H - 1, -T * 1.3, M.leatherIn, '見返し', body, 10);
  const lin = group('裏地（内袋）');
  sleeve(3, H - FD, -T * 3.2, M.lining, '内袋', lin, 40);
  const lb = add(lin, new THREE.Mesh(new THREE.PlaneGeometry(W - 12, G - 12), M.liningFlat), '内袋 底');
  lb.rotation.x = -Math.PI / 2; lb.position.y = 3;
  const winU = (S.zipGap / 2 + 4) / fg;                         // ファスナー窓（マチ中央）の幅を u で
  for (const [face, u0, u1] of [['front', 0.02, 0.98], ['back', 0.02, 0.98], ['left', 0.04, 0.96], ['right', 0.04, 0.5 - winU], ['right', 0.5 + winU, 0.96]]) {
    const pts = []; for (let k = 0; k <= 60; k++) pts.push(surf(sAt(face, u0 + (u1 - u0) * k / 60), H - S.stitch, 0.2));
    stitch(body, pts);                                          // 口のステッチ
  }
  const seamS = []; { let acc = 0; for (const g of segs) { if (g.kind === 'arc') seamS.push(acc + g.len / 2); acc += g.len; } }
  for (const s0 of seamS) {                                   // 角の合わせ目とステッチ
    const ridge = []; for (let k = 0; k <= 40; k++) ridge.push(surf(s0, 3 + (H - 5) * k / 40, 0.9));
    add(body, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(ridge), 80, 1.2, 6, false), M.edge), '角の合わせ目');
    for (const ds of [-arc / 2 - S.stitch, arc / 2 + S.stitch]) {   // 角の合わせ目から型紙のステッチ幅
      const pts = []; for (let k = 0; k <= 60; k++) pts.push(surf(s0 + ds, 5 + (H - 10) * k / 60, 0.2)); stitch(body, pts);
    }
  }
  for (const face of ['left', 'right']) {                     // マチの底の折り山（底へ回り込む段）
    const pts = []; for (let k = 0; k <= 40; k++) pts.push(surf(sAt(face, 0.03 + 0.94 * k / 40), 2.2, 0.6));
    add(body, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 1.5, 8, false), M.edge), 'マチ底の折り山');
  }
  for (const sx of [-1, 1]) {                                 // マチの底への回り込み代
    const f = rbox(body, '回り込み代', S.flap, 1.2, G - 4, M.edge, 0.5);
    f.position.set(sx * (W / 2 - S.flap / 2 - 1), -0.8, 0);
    stitch(body, [new THREE.Vector3(sx * (W / 2 - S.flap + 2), -1.5, -G / 2 + 4), new THREE.Vector3(sx * (W / 2 - S.flap + 2), -1.5, G / 2 - 4)]);
  }

  // ---------- マチのファスナー ----------
  const zip = group('ファスナー');
  const zt = S.zipLen, gap = S.zipGap, zs = sAt('right', 0.5);
  const onR = (y, off, dz = 0) => { const v = surf(zs, y, off); v.z += dz; return v; };
  { // 窓の中のテープ：マチの面に沿わせ、口より上へは出さない
    const tp = [], ti = [], NT = 40;
    for (let i = 0; i <= NT; i++) { const y = H - 2.5 - (zt - 2.5) * i / NT; for (const dz of [-(gap / 2 + 1), gap / 2 + 1]) { const v = onR(y, 0.12, dz); tp.push(v.x, v.y, v.z); } }
    for (let i = 0; i < NT; i++) { const a_ = i * 2; ti.push(a_, a_ + 1, a_ + 2, a_ + 1, a_ + 3, a_ + 2); }
    const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(tp, 3)); tg.setIndex(ti); tg.computeVertexNormals();
    add(zip, new THREE.Mesh(tg, M.tape), 'ファスナーの窓');
  }
  for (let y = H - zt + 2, i = 0; y < H - 2; y += 2.1, i++) {
    const t = rbox(zip, '務歯', 1.3, 1.4, 2.8, M.metal, 0.4); t.position.copy(onR(y, 0.7, (i % 2 ? 0.7 : -0.7)));
  }
  const sy = S.zipSlider === 'top' ? H - 9 : H - zt + 7;     // 閉じた状態のスライダー位置（写真2：上端）
  const slider = rbox(zip, 'スライダー', 4, 10, 6.5, M.metal, 1.4); slider.position.copy(onR(sy, 2.4));
  const pull = rbox(zip, '引き手', 1.8, 22, 10, M.metal, 1.2); pull.position.copy(onR(sy - 15, 4.6)); pull.rotation.z = -0.1;
  if ((S.zipSliders || 1) > 1) {                              // 両開き：2つ目のスライダーがすぐ下に並ぶ（写真2）
    const s2 = rbox(zip, 'スライダー2', 4, 10, 6.5, M.metal, 1.4); s2.position.copy(onR(sy - 12, 2.4));
    const p2 = rbox(zip, '引き手2', 1.8, 22, 10, M.metal, 1.2); p2.position.copy(onR(sy - 27, 4.0)); p2.rotation.z = 0.08;
  }
  // 下止め革：細い帯の上端を丸め、ファスナーの端を覆う。周りにU字ステッチ
  const stW = Math.min(S.stopW, 12), stTop = H - zt + 4;
  const stopT = rbox(zip, '下止め革', 2.4, S.stopL, stW, M.edge, 2.4); stopT.position.copy(onR(stTop - S.stopL / 2, 1.4));
  { const pts = []; const yb = stTop - S.stopL + S.stitch;
    for (let k = 0; k <= 12; k++) pts.push(onR(stTop - 3 - (stTop - 3 - yb) * k / 12, 2.8, -(stW / 2 - S.stitch)));
    for (let k = 0; k <= 12; k++) pts.push(onR(yb + (stTop - 3 - yb) * k / 12, 2.8, stW / 2 - S.stitch));
    stitch(zip, pts); }
  stitch(zip, [[H - 3, -gap / 2 - S.stitch], [H - zt - S.stitch, -gap / 2 - S.stitch], [H - zt - S.stitch, gap / 2 + S.stitch], [H - 3, gap / 2 + S.stitch]].map(([y, dz]) => onR(y, 0.3, dz)));

  // ---------- 内ポケット（見返しの下端） ----------
  const pz = -G / 2 + T * 3.4 + 0.6, py = H - FD;
  add(lin, new THREE.Mesh(new THREE.PlaneGeometry(S.pocketW + 6, 4.5), M.tape), '内ポケット テープ').position.set(0, py, pz);
  for (let x = -S.pocketW / 2 + 1, i = 0; x < S.pocketW / 2; x += 1.6, i++) {
    const t = rbox(lin, '内ポケット 務歯', 1.0, 1.1, 0.9, M.metal, 0.3); t.position.set(x, py + (i % 2 ? 0.5 : -0.5), pz + 0.4);
  }
  rbox(lin, '内ポケット 引き手', 5, 8, 1.2, M.metal, 0.6).position.set(-S.pocketW / 2 + 5, py - 5, pz + 1);
  rbox(lin, 'タグ', 40, 12, 0.5, M.label, 0.2).position.set(0, py - 19, pz + 0.2);

  // ---------- 持ち手・タブ ----------
  const hd = group('持ち手');
  const A = S.tabAbove, Sw = S.tabSewn, tw = S.tabW, td = 3.2;
  const xs = S.tabRatio.map(t => -W / 2 + W * t);
  const a = (xs[1] - xs[0]) / 2;
  const vis = S.sleeveLen || (S.handleLen - 2 * S.flatEnd);      // 見えている弧＝巻き革の長さ
  let b = 40;
  for (let i = 0; i < 60; i++) {
    let L = 0, px = a, pyy = 0;
    for (let k = 1; k <= 200; k++) { const t = Math.PI * k / 200; const nx = a * Math.cos(t), ny = b * Math.sin(t); L += Math.hypot(nx - px, ny - pyy); px = nx; pyy = ny; }
    b += (vis - L) * 0.6;
  }
  // 根革（タブ）：本体の面に沿って口まで上がり、口から上は持ち手の方へ傾けて細くなり、上端は丸く閉じる1本の帯
  function tabStrip(side, x) {
    const sg = side === 'front' ? 1 : -1, s = sAtX(side, x);
    const y0 = H - Sw, yTop = H + A, N = 56, K = 28;
    const zr = surf(s, H, td / 2 + 0.2).z;
    const tl = Math.tan((S.handleLean || 0) * Math.PI / 180 * 0.5);   // 口より上のタブも持ち手につられて少し外へ
    const wrapK = () => 0;                                           // ベルトは平らなまま巻き革の中へ入る
    const sleeve = (y) => wrapK(y) * (S.handleW / 2 + 1.2 - td / 2);
    const centre = (y) => y <= H ? surf(s, y, td / 2 + 0.2) : new THREE.Vector3(x, y, zr + sg * (y - H) * tl + sg * sleeve(y));
    const width = (y) => {
      let w = tw;
      if (y > H + 3) w = tw - (tw * 0.24) * Math.min(1, (y - H - 3) / (A - 9));
      const yc = yTop - 6; if (y > yc) w *= Math.sqrt(Math.max(0, 1 - Math.pow((y - yc) / 6, 2)));   // 上端を丸く
      const rb = 2.5; if (y < y0 + rb) w -= 2 * (rb - Math.sqrt(Math.max(0, rb * rb - Math.pow(y0 + rb - y, 2))));  // 下端の角
      return Math.max(0.01, w);
    };
    const samples = [];
    for (let i = 0; i <= N; i++) {
      const y = y0 + (yTop - y0) * i / N, c = centre(y);
      const c2 = centre(Math.min(yTop, y + 0.5)), c1 = centre(Math.max(y0, y - 0.5));
      const tng = c2.sub(c1).normalize();
      const nrm = new THREE.Vector3(0, -tng.z, tng.y); if (nrm.z * sg < 0) nrm.negate();
      samples.push({ c, n: nrm, w: width(y), y });
    }
    // 断面：角を丸めた長方形（幅 w × 厚み td）
    const ring = (hw, ht) => {
      const r = Math.min(1.1, hw, ht), pts = [];
      const cs = [[hw - r, ht - r, 0], [-(hw - r), ht - r, Math.PI / 2], [-(hw - r), -(ht - r), Math.PI], [hw - r, -(ht - r), Math.PI * 1.5]];
      for (const [cx, cy, a0] of cs) for (let k = 0; k < K / 4; k++) { const a = a0 + (Math.PI / 2) * k / (K / 4 - 1); pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
      return pts;
    };
    const pos = [], uv = [], idx = [];
    const thick = (y) => td / 2 + wrapK(y) * (S.handleW / 2 + 1.2 - td / 2);
    samples.forEach((sm, i) => ring(sm.w / 2, thick(sm.y)).forEach(([u, v], j) => {
      const p_ = sm.c.clone().add(new THREE.Vector3(u, 0, 0)).addScaledVector(sm.n, v);
      pos.push(p_.x, p_.y, p_.z); uv.push((u + 10) / 60, sm.y / 60);
    }));
    for (let i = 0; i < N; i++) for (let j = 0; j < K; j++) {
      const a_ = i * K + j, b_ = i * K + (j + 1) % K, c_ = a_ + K, d_ = b_ + K;
      idx.push(a_, c_, b_, b_, c_, d_);
    }
    const cIdx = pos.length / 3; pos.push(samples[0].c.x, samples[0].c.y, samples[0].c.z); uv.push(0.5, 0);
    for (let j = 0; j < K; j++) idx.push(cIdx, j, (j + 1) % K);                         // 下端のふた
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals();
    const mesh = add(hd, new THREE.Mesh(g, M.edge), '根革（タブ）');
    // ステッチ：両脇と下端（U字）。口より上は幅に合わせて内側へ
    const surfAt = (sm, dx) => sm.c.clone().add(new THREE.Vector3(dx, 0, 0)).addScaledVector(sm.n, thick(sm.y) + 0.15);
    const top = samples.filter(sm => sm.y <= yTop - 10);
    const e_ = S.stitch;
    const left = top.map(sm => surfAt(sm, -(sm.w / 2 - e_))).reverse();
    const right = top.map(sm => surfAt(sm, sm.w / 2 - e_));
    const yb = y0 + e_, sb = samples.find(sm => sm.y >= yb);
    stitch(hd, [...left.filter(p_ => p_.y >= yb), surfAt(sb, -(tw / 2 - e_)), surfAt(sb, tw / 2 - e_), ...right.filter(p_ => p_.y >= yb)]);
    // 持ち手の差し込み位置（タブの上端から少し下、帯の厚みの中）
    return centre(yTop - 6);                                         // 巻き革はベルト上端に 6mm かぶる
  }
  for (const side of ['front', 'back']) {
    const sg = side === 'front' ? 1 : -1;
    const tabTop = xs.map(x => tabStrip(side, x));
    const lean = (S.handleLean || 0) * Math.PI / 180, pts = [];   // 半楕円。持ち手は前後へ外向きに倒れる（写真の重ね合わせで決めた角度）
    for (let k = 0; k <= 48; k++) {
      const t = Math.PI * k / 48, yy = b * Math.sin(t);
      pts.push(new THREE.Vector3((xs[0] + xs[1]) / 2 - a * Math.cos(t), tabTop[0].y + yy * Math.cos(lean), tabTop[0].z + sg * yy * Math.sin(lean)));
    }
    pts.unshift(pts[0].clone().add(new THREE.Vector3(0, -9, sg * 1.2)));                // 端はタブの中へ差し込む
    pts.push(pts[pts.length - 1].clone().add(new THREE.Vector3(0, -9, sg * 1.2)));
    const curve = new THREE.CatmullRomCurve3(pts);
    // 持ち手：芯の入った丸い断面。両端の芯なし部分（型紙の差込 ）は平たくしてタブの中へ
    const Lc = curve.getLength(), NS = 160, KS = 24, frames = curve.computeFrenetFrames(NS, false);
    const flatLen = 12;                                              // タブの筒に隠れる長さ（ステッチを出さない範囲）
    const prof = () => [S.handleT / 2, S.handleW / 2];               // 平たい帯（厚み×幅）
    const hpos = [], huv = [], hidx = [];
    for (let i = 0; i <= NS; i++) {
      const t = i / NS, P_ = curve.getPointAt(t), [ra, rb_] = prof(t);
      for (let j = 0; j < KS; j++) {
        const ph = 2 * Math.PI * j / KS, c_ = Math.cos(ph), s_ = Math.sin(ph);
        // 丸い筒の巻き革。長さ方向に寄せじわ（細かいうねり）を入れる
        const wr = 1 + 0.018 * noise3(t * Lc / 2.2, j / KS * 6, 3) + 0.012 * Math.sin(t * Lc / 1.6 + j * 0.7);   // 細かい寄せじわ
        const q = P_.clone().addScaledVector(frames.normals[i], ra * wr * c_).addScaledVector(frames.binormals[i], rb_ * wr * s_);
        hpos.push(q.x, q.y, q.z); huv.push(j / KS * 0.2, t * Lc / 60);
      }
    }
    for (let i = 0; i < NS; i++) for (let j = 0; j < KS; j++) { const a_ = i * KS + j, b_ = i * KS + (j + 1) % KS; hidx.push(a_, b_, a_ + KS, b_, b_ + KS, a_ + KS); }
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.Float32BufferAttribute(hpos, 3)); hg.setAttribute('uv', new THREE.Float32BufferAttribute(huv, 2));
    hg.setIndex(hidx); hg.computeVertexNormals();
    add(hd, new THREE.Mesh(hg, M.leather), '持ち手');
    for (const sgn of [0]) {                                         // 巻き革を合わせた内周側の1本ステッチ
      const sp = [];
      for (let i = 0; i <= NS; i++) {
        const t = i / NS, dEnd = Math.min(t, 1 - t) * Lc; if (dEnd < 4) continue;
        const [ra] = prof(t);
        sp.push(curve.getPointAt(t).addScaledVector(frames.normals[i], ra + 0.3));
      }
      stitch(hd, sp);
    }
  }

  // ---------- クロシェット ----------
  const cl = group('クロシェット');
  const bwid = S.bellW, bh = S.bellH, topW = bwid * 0.75, sh = bh * 0.35;
  const shape = new THREE.Shape();
  // 写真2：下は直線、側面はわずかにすぼまり、上はとがったアーチ
  shape.moveTo(-bwid / 2, 0); shape.lineTo(bwid / 2, 0); shape.lineTo(bwid * 0.42, bh * 0.55);
  shape.quadraticCurveTo(bwid * 0.38, bh * 0.92, 0, bh); shape.quadraticCurveTo(-bwid * 0.38, bh * 0.92, -bwid * 0.42, bh * 0.55); shape.lineTo(-bwid / 2, 0);
  const bellGeo = new THREE.ExtrudeGeometry(shape, { depth: 3, bevelEnabled: true, bevelSize: 1, bevelThickness: 1, bevelSegments: 3 });
  { const uv = bellGeo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / TEX_MM, uv.getY(i) / TEX_MM); }
  const cTop = H - S.bellDrop, cx = xs[1] + 4, cBase = surf(sAtX('front', cx), cTop - bh / 2, 0);
  const bell = add(cl, new THREE.Mesh(bellGeo, M.edge), 'クロシェット本体');
  bell.position.set(cx, cTop - bh, cBase.z + 3.5); bell.rotation.z = 0.06;
  const ring = add(cl, new THREE.Mesh(new THREE.TorusGeometry(4.2, 1.4, 16, 40), M.gold), 'カシメ');
  ring.position.set(cx + 0.8, cTop - bh + S.rivetFromBottom, cBase.z + 8.2);
  // ひも：二つ折りにしてタブの口の位置に結び、2本並んでクロシェットまで垂れる
  const knotC = surf(sAtX('front', xs[1]), H, td + 1.2); knotC.y = H + 8; knotC.z += 8 * Math.tan((S.handleLean || 0) * Math.PI / 360);   // 口の少し上でベルトに結ぶ
  rbox(cl, 'ひもの結び目', tw + 3, 6, 4, M.edge, 1.8).position.copy(knotC);
  for (const dx of [-2.2, 2.2]) {
    const sp = [knotC.clone().add(new THREE.Vector3(dx * 1.6, -2, 1.2)), new THREE.Vector3(xs[1] + dx * 1.2, H - 30, knotC.z + 1.5),
      new THREE.Vector3(cx + dx, cTop + 14, cBase.z + 4.5), new THREE.Vector3(cx + dx * 0.6, cTop - 2, cBase.z + 4.5)];
    add(cl, new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sp), 40, 1.5, 8, false), M.edge), 'クロシェットひも');
  }

  // ---------- カメラ・操作 ----------
  const top = H + A + b + 7, cy = top * 0.47;
  const views = {
    '斜め': [-470, cy + 230, 640], '正面': [0, cy, 900], '側面（ファスナー）': [900, cy, 0],
    '上から': [0, 900, 40], '底': [0, -620, 300],
  };
  let lastView = '斜め';
  function setView(k) {
    lastView = k;
    const tg = new THREE.Vector3(0, k === '上から' ? H * 0.5 : cy, 0), f = Math.max(1, 1.05 / camera.aspect);   // 縦長の画面では引く
    camera.position.copy(tg.clone().add(new THREE.Vector3(...views[k]).sub(tg).multiplyScalar(f))); controls.target.copy(tg); controls.update();
  }
  setView('斜め');
  const bar = document.getElementById('views');
  for (const k of Object.keys(views)) { const bt = document.createElement('button'); bt.textContent = k; bt.onclick = () => setView(k); bar.appendChild(bt); }
  document.getElementById('toggle-rotate').onclick = (e) => { controls.autoRotate = !controls.autoRotate; e.target.setAttribute('aria-pressed', controls.autoRotate); };

  function exportGLB() { return new Promise((res, rej) => new GLTFExporter().parse(bag, res, rej, { binary: true })); }
  window.exportGLB = exportGLB;
  const saveBtn = document.getElementById('save-glb');
  if (saveBtn) saveBtn.onclick = async () => {
    const buf = await exportGLB();
    const el = document.createElement('a');
    el.href = URL.createObjectURL(new Blob([buf], { type: 'model/gltf-binary' })); el.download = S.id + '.glb'; el.click();
  };

  function resize() { const w = wrap.clientWidth, h = wrap.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  window.addEventListener('resize', () => { resize(); setView(lastView); });
  resize(); setView(lastView);
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
  finishStitches();
  // 比較用：ほぼ正投影（遠くから狭い画角）で、白背景に真っ黒なシルエットを描く
  window.__silhouette = (dir, bodyOnly) => {
    for (const g of bag.children) if (['持ち手', 'クロシェット', 'ステッチ'].includes(g.name)) g.visible = !bodyOnly;
    const black = new THREE.MeshBasicMaterial({ color: 0x000000 });
    bag.traverse(o => { if (o.isMesh && o.parent && o.parent.name !== '裏地（内袋）') { o.userData.m = o.material; o.material = black; } });
    scene.background = new THREE.Color(0xffffff); ground.visible = false; renderer.toneMapping = THREE.NoToneMapping;
    camera.fov = 3; camera.near = 100; camera.far = 20000; camera.updateProjectionMatrix();
    const D = 9000, cyy = (H + A + b) / 2;
    const pos = { front: [0, cyy, D], back: [0, cyy, -D], right: [D, cyy, 0], left: [-D, cyy, 0] }[dir];
    camera.position.set(...pos); controls.target.set(0, cyy, 0); controls.enableDamping = false; controls.update();
  };
  window.__view = (pos, tgt) => { camera.position.set(...pos); controls.target.set(...tgt); controls.update(); };
  window.__ready = true;
})();
