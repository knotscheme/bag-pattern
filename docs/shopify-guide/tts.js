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

  const pickVoice = () => {
    const ja = S.getVoices().filter(v => /^ja/i.test(v.lang));
    voice = ja.find(v => /Google/.test(v.name)) || ja.find(v => /Kyoko|O-ren|Nanami|Haruka|Ayumi/.test(v.name)) || ja[0] || null;
  };
  pickVoice(); S.addEventListener?.("voiceschanged", pickVoice);

  const css = document.createElement("style");
  css.textContent = `
body{padding-bottom:96px}
.tts-on{outline:2px solid var(--accent);outline-offset:6px;border-radius:12px}
.tts{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:20;display:flex;gap:6px;align-items:center;padding:6px;border:1px solid var(--line);border-radius:999px;background:color-mix(in srgb,var(--bg) 94%,transparent);backdrop-filter:blur(8px);box-shadow:0 4px 18px rgba(0,0,0,.14);max-width:calc(100vw - 32px)}
.tts button{font:inherit;font-size:14.5px;font-weight:700;min-height:44px;min-width:44px;padding:0 14px;border:1.5px solid var(--accent);color:var(--accent);background:var(--bg);border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap}
.tts button:focus-visible{outline:2px solid var(--strong);outline-offset:2px}
.tts svg{width:16px;height:16px;flex:none}
.tts .sub{padding:0 10px;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts[data-state=idle] .sub{display:none}`;
  document.head.appendChild(css);

  const I = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4.5v16H6zM13.5 4H18v16h-4.5z"/></svg>',
    prev: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 5h2.5v14H5zM19 5v14L8.5 12z"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 5H19v14h-2.5zM5 5v14l10.5-7z"/></svg>',
    stop: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 6h12v12H6z"/></svg>',
  };
  const bar = document.createElement("div");
  bar.className = "tts"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "音声読み上げ");
  bar.innerHTML = '<button type="button" class="sub prev" aria-label="前のセクション">' + I.prev + '</button><button type="button" class="main"></button><button type="button" class="sub next" aria-label="次のセクション">' + I.next + '</button><button type="button" class="sub stop" aria-label="停止">' + I.stop + '</button><button type="button" class="sub rate" aria-label="読み上げの速さ"></button>';
  document.body.appendChild(bar);
  const bPrev = bar.querySelector(".prev"), bNext = bar.querySelector(".next"), bMain = bar.querySelector(".main"), bStop = bar.querySelector(".stop"), bRate = bar.querySelector(".rate");

  const render = () => {
    bar.dataset.state = playing ? "playing" : (i > 0 ? "paused" : "idle");
    bMain.innerHTML = playing ? I.pause + "一時停止" : I.play + (i > 0 ? "続きから" : "読み上げ");
    bRate.textContent = rate.toFixed(rate % 1 ? 2 : 1).replace(/0$/, "") + "倍";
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
  bRate.addEventListener("click", () => {
    rate = RATES[(RATES.indexOf(rate) + 1) % RATES.length]; set("tts-rate", rate); render();
    if (playing) play();
  });
  addEventListener("pagehide", () => S.cancel());
  S.cancel(); render();
})();
