/* 音声読み上げ（ブラウザ内蔵の音声合成）。読み上げ文は各ページの #tts-data（読み方を直した文） */
(() => {
  const S = window.speechSynthesis, dataEl = document.getElementById("tts-data");
  if (!S || !window.SpeechSynthesisUtterance || !dataEl) return;
  const groups = JSON.parse(dataEl.textContent);
  const blocks = [...document.querySelectorAll("[data-tts]")];
  const q = [], starts = []; groups.forEach((g, gi) => { starts[gi] = q.length; g.forEach(t => q.push([gi, t])); });
  const RATES = [1, 1.25, 1.5, 0.8];
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  let i = 0, playing = false, cur = null, shown = -1, voice = null;
  let rate = RATES.includes(+get("tts-rate")) ? +get("tts-rate") : 1;
  let voices = [];

  // 自然に聞こえる声ほど高い点（Edge のニューラル音声、iPhone/Mac の「プレミアム」「拡張」など）
  const score = v => {
    const n = v.name;
    if (/Natural|Neural/i.test(n)) return 100;
    if (/Online/i.test(n)) return 90;
    if (/Premium|プレミアム/i.test(n)) return 85;
    if (/Enhanced|拡張|高品質/i.test(n)) return 80;
    if (/Siri/i.test(n)) return 70;
    if (/Google/i.test(n)) return 60;
    if (/Compact|コンパクト|eloquence/i.test(n)) return 5;
    return 30;
  };
  const label = v => v.name.replace(/^Microsoft\s+/, "").replace(/\s*[-–(]\s*(Japanese|日本語).*$/i, "").replace(/\s+Online/i, "").replace(/\s*\(Natural\)/i, "（自然な声）").trim() || v.name;
  const loadVoices = () => {
    voices = S.getVoices().filter(v => /^ja/i.test(v.lang)).sort((a, b) => score(b) - score(a));
    const saved = get("tts-voice");
    voice = voices.find(v => v.voiceURI === saved) || voices[0] || null;
    if (typeof fillVoices === "function") fillVoices();
  };

  const css = document.createElement("style");
  css.textContent = `
body{padding-bottom:96px}
.tts-on{outline:2px solid var(--accent);outline-offset:6px;border-radius:12px}
.tts{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:20;display:flex;gap:6px;align-items:center;padding:6px;border:1px solid var(--line);border-radius:999px;background:color-mix(in srgb,var(--bg) 94%,transparent);backdrop-filter:blur(8px);box-shadow:0 4px 18px rgba(0,0,0,.14);max-width:calc(100vw - 32px)}
.tts button{font:inherit;font-size:14.5px;font-weight:700;min-height:44px;min-width:44px;padding:0 14px;border:1.5px solid var(--accent);color:var(--accent);background:var(--bg);border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap}
.tts button:focus-visible{outline:2px solid var(--strong);outline-offset:2px}
.tts svg{width:16px;height:16px;flex:none}
.tts .sub{padding:0 10px;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts[data-state=idle] .sub{display:none}
.tts .opt{padding:0 10px;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts-panel{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100% + 8px);width:min(320px,calc(100vw - 32px));padding:14px;border:1px solid var(--line);border-radius:14px;background:var(--bg);box-shadow:0 6px 24px rgba(0,0,0,.16);display:grid;gap:12px;font-size:14px}
.tts-panel[hidden]{display:none}
.tts-panel label{display:grid;gap:4px;font-weight:700}
.tts-panel select{font:inherit;font-weight:400;min-height:44px;padding:0 10px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);width:100%}
.tts-panel .speeds{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
.tts-panel .speeds button{padding:0;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts-panel .speeds button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);background:var(--tint);font-weight:700}
.tts-panel .hint{margin:0;font-size:12.5px;line-height:1.6;color:var(--sub)}`;
  document.head.appendChild(css);

  const I = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4.5v16H6zM13.5 4H18v16h-4.5z"/></svg>',
    prev: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 5h2.5v14H5zM19 5v14L8.5 12z"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 5H19v14h-2.5zM5 5v14l10.5-7z"/></svg>',
    opt: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>',
    stop: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 6h12v12H6z"/></svg>',
  };
  const bar = document.createElement("div");
  bar.className = "tts"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "音声読み上げ");
  bar.innerHTML = '<div class="tts-panel" id="tts-panel" hidden><label>声<select class="voice"></select></label><div class="speeds" role="group" aria-label="速さ">' + RATES.slice().sort().map(r => '<button type="button" data-r="' + r + '">' + r + '倍</button>').join("") + '</div><p class="hint">iPhone・Mac：設定 → アクセシビリティ → 読み上げコンテンツ → 声 → 日本語 で「拡張」「プレミアム」の声をダウンロードすると自然になります。パソコンは Microsoft Edge で開くと自然な声（Nanami など）が使えます。</p></div><button type="button" class="sub prev" aria-label="前のセクション">' + I.prev + '</button><button type="button" class="main"></button><button type="button" class="sub next" aria-label="次のセクション">' + I.next + '</button><button type="button" class="sub stop" aria-label="停止">' + I.stop + '</button><button type="button" class="opt" aria-label="声と速さの設定" aria-expanded="false" aria-controls="tts-panel">' + I.opt + '</button>';
  document.body.appendChild(bar);
  const bPrev = bar.querySelector(".prev"), bNext = bar.querySelector(".next"), bMain = bar.querySelector(".main"), bStop = bar.querySelector(".stop"), bOpt = bar.querySelector(".opt"), panel = bar.querySelector(".tts-panel"), sel = bar.querySelector(".voice");
  function fillVoices() {
    sel.innerHTML = voices.length ? voices.map((v, k) => '<option value="' + k + '">' + label(v) + (k === 0 ? "（おすすめ）" : "") + "</option>").join("") : "<option>端末の標準の声</option>";
    sel.disabled = !voices.length;
    if (voice) sel.value = voices.indexOf(voice);
  }
  loadVoices(); S.addEventListener?.("voiceschanged", loadVoices); if (!("onvoiceschanged" in S) || !voices.length) setTimeout(loadVoices, 600);

  const render = () => {
    bar.dataset.state = playing ? "playing" : (i > 0 ? "paused" : "idle");
    bMain.innerHTML = playing ? I.pause + "一時停止" : I.play + (i > 0 ? "続きから" : "読み上げ");
    panel.querySelectorAll("[data-r]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.r === rate));
  };
  const highlight = gi => {
    blocks.forEach(b => b.classList.toggle("tts-on", +b.dataset.tts === gi));
    if (gi !== shown && gi >= 0) {
      const b = blocks.find(x => +x.dataset.tts === gi);
      if (b) b.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    }
    shown = gi;
  };
  const speak = () => {
    if (i >= q.length) { stop(); return; }
    const [gi, text] = q[i];
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "ja-JP"; if (voice) u.voice = voice; u.rate = rate;
    u.onend = () => { if (playing && u === cur) { i++; speak(); } };
    u.onerror = e => { if (u !== cur || e.error === "interrupted" || e.error === "canceled") return; playing = false; render(); };
    cur = u; highlight(gi); S.speak(u);
  };
  const play = () => { playing = true; S.cancel(); render(); speak(); };
  const pause = () => { playing = false; cur = null; S.cancel(); render(); };
  const stop = () => { playing = false; cur = null; S.cancel(); i = 0; highlight(-1); render(); };

  // セクション単位で移動：再生中ならそこから続けて読み、止まっていれば位置だけ移す
  const jump = to => {
    i = to;
    if (playing) play(); else { cur = null; S.cancel(); highlight(q[i][0]); render(); }
  };
  const group = () => q[Math.min(i, q.length - 1)][0];
  bPrev.addEventListener("click", () => jump(starts[Math.max(group() - 1, 0)]));
  bNext.addEventListener("click", () => { const g = group() + 1; g < groups.length ? jump(starts[g]) : stop(); });
  bMain.addEventListener("click", () => (playing ? pause() : play()));
  bStop.addEventListener("click", stop);
  const openPanel = on => { panel.hidden = !on; bOpt.setAttribute("aria-expanded", on); };
  bOpt.addEventListener("click", () => openPanel(panel.hidden));
  document.addEventListener("click", e => { if (!panel.hidden && !bar.contains(e.target)) openPanel(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") openPanel(false); });
  panel.querySelectorAll("[data-r]").forEach(b => b.addEventListener("click", () => {
    rate = +b.dataset.r; set("tts-rate", rate); render(); if (playing) play();
  }));
  sel.addEventListener("change", () => {
    voice = voices[+sel.value] || null; if (voice) set("tts-voice", voice.voiceURI); if (playing) play();
  });
  addEventListener("pagehide", () => S.cancel());
  S.cancel(); render();
})();
