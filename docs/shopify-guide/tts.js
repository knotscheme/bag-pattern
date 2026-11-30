/* 音声読み上げ。セクションごとの音声（VOICEVOX で作成、tools/shopify_guide_tts.py --voice）を順に再生する */
(() => {
  const dataEl = document.getElementById("tts-data");
  if (!dataEl) return;
  const data = JSON.parse(dataEl.textContent);
  const files = data.a || [];
  if (!files.length) return;
  const blocks = [...document.querySelectorAll("[data-tts]")];
  const RATES = [0.8, 1, 1.25, 1.5];
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  let gi = 0, playing = false, started = false, shown = -1;
  let rate = RATES.includes(+get("tts-rate")) ? +get("tts-rate") : 1;
  const audio = new Audio();
  audio.preload = "none";
  if ("preservesPitch" in audio) audio.preservesPitch = true;

  const css = document.createElement("style");
  css.textContent = `
body{padding-bottom:96px}
.tts-on{outline:2px solid var(--accent);outline-offset:6px;border-radius:12px}
.tts{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:20;display:flex;gap:6px;align-items:center;padding:6px;border:1px solid var(--line);border-radius:999px;background:color-mix(in srgb,var(--bg) 94%,transparent);backdrop-filter:blur(8px);box-shadow:0 4px 18px rgba(0,0,0,.14);max-width:calc(100vw - 32px)}
.tts button{font:inherit;font-size:14.5px;font-weight:700;min-height:44px;min-width:44px;padding:0 14px;border:1.5px solid var(--accent);color:var(--accent);background:var(--bg);border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap}
.tts button:focus-visible{outline:2px solid var(--strong);outline-offset:2px}
.tts svg{width:16px;height:16px;flex:none}
.tts .sub,.tts .opt{padding:0 10px;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts[data-state=idle] .sub{display:none}
.tts-panel{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100% + 8px);width:min(300px,calc(100vw - 32px));padding:14px;border:1px solid var(--line);border-radius:14px;background:var(--bg);box-shadow:0 6px 24px rgba(0,0,0,.16);display:grid;gap:10px;font-size:14px}
.tts-panel[hidden]{display:none}
.tts-panel .speeds{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
.tts-panel .speeds button{padding:0;font-weight:500;border-color:var(--line);color:var(--ink)}
.tts-panel .speeds button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);background:var(--tint);font-weight:700}
.tts-panel .credit{margin:0;font-size:12.5px;color:var(--sub)}
.tts-credit{text-align:center;font-size:12px;color:var(--mute);margin:0 0 24px}`;
  document.head.appendChild(css);

  const I = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4.5v16H6zM13.5 4H18v16h-4.5z"/></svg>',
    prev: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 5h2.5v14H5zM19 5v14L8.5 12z"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 5H19v14h-2.5zM5 5v14l10.5-7z"/></svg>',
    stop: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 6h12v12H6z"/></svg>',
    opt: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>',
  };
  const credit = data.credit ? "読み上げ音声：" + data.credit : "";
  const bar = document.createElement("div");
  bar.className = "tts"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "音声読み上げ");
  bar.innerHTML =
    '<div class="tts-panel" id="tts-panel" hidden><b>速さ</b><div class="speeds" role="group" aria-label="速さ">' +
    RATES.map(r => '<button type="button" data-r="' + r + '">' + r + '倍</button>').join("") +
    '</div>' + (credit ? '<p class="credit">' + credit + '</p>' : "") + '</div>' +
    '<button type="button" class="sub prev" aria-label="前のセクション">' + I.prev + '</button>' +
    '<button type="button" class="main"></button>' +
    '<button type="button" class="sub next" aria-label="次のセクション">' + I.next + '</button>' +
    '<button type="button" class="sub stop" aria-label="停止">' + I.stop + '</button>' +
    '<button type="button" class="opt" aria-label="速さの設定" aria-expanded="false" aria-controls="tts-panel">' + I.opt + '</button>';
  document.body.appendChild(bar);
  if (credit) {
    const p = document.createElement("p"); p.className = "tts-credit"; p.textContent = credit;
    (document.querySelector("main") || document.body).appendChild(p);
  }
  const $ = s => bar.querySelector(s);
  const bPrev = $(".prev"), bNext = $(".next"), bMain = $(".main"), bStop = $(".stop"), bOpt = $(".opt"), panel = $(".tts-panel");

  const render = () => {
    bar.dataset.state = playing ? "playing" : (started ? "paused" : "idle");
    bMain.innerHTML = playing ? I.pause + "一時停止" : I.play + (started ? "続きから" : "読み上げ");
    panel.querySelectorAll("[data-r]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.r === rate));
  };
  const highlight = g => {
    blocks.forEach(b => b.classList.toggle("tts-on", +b.dataset.tts === g));
    if (g !== shown && g >= 0) {
      const b = blocks.find(x => +x.dataset.tts === g);
      if (b) b.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    }
    shown = g;
  };
  const start = () => { audio.playbackRate = rate; audio.play().catch(() => { playing = false; render(); }); };
  // g 番目のセクションを読み込む（再生中なら続けて再生）
  const load = g => {
    gi = g; started = true;
    audio.src = files[gi];
    highlight(gi); render();
    if (playing) start();
  };
  const play = () => {
    playing = true;
    if (!started) load(gi); else { start(); highlight(gi); render(); }
  };
  const pause = () => { playing = false; audio.pause(); render(); };
  const stop = () => {
    playing = false; started = false; audio.pause(); audio.removeAttribute("src"); audio.load();
    gi = 0; highlight(-1); render();
  };

  audio.addEventListener("ended", () => { if (gi + 1 < files.length) load(gi + 1); else stop(); });
  bMain.addEventListener("click", () => (playing ? pause() : play()));
  bStop.addEventListener("click", stop);
  // 前へ：セクションの冒頭3秒以内なら1つ前へ、それ以降はそのセクションの最初から
  bPrev.addEventListener("click", () => load(audio.currentTime > 3 ? gi : Math.max(gi - 1, 0)));
  bNext.addEventListener("click", () => (gi + 1 < files.length ? load(gi + 1) : stop()));

  const openPanel = on => { panel.hidden = !on; bOpt.setAttribute("aria-expanded", on); };
  bOpt.addEventListener("click", () => openPanel(panel.hidden));
  document.addEventListener("click", e => { if (!panel.hidden && !bar.contains(e.target)) openPanel(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") openPanel(false); });
  panel.querySelectorAll("[data-r]").forEach(b => b.addEventListener("click", () => {
    rate = +b.dataset.r; set("tts-rate", rate); audio.playbackRate = rate; render();
  }));
  addEventListener("pagehide", () => audio.pause());
  render();
})();
