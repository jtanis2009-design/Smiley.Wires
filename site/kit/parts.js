/* Smiley.Wires art kit: interactive parts. Link after scribble.js:
     <script src="../kit/parts.js"></script>
   Every part is plain HTML with data-* attributes. Nothing loads from outside.

   TERMINAL   <div data-terminal data-prompt="0067>" data-welcome="type help">
                <script type="application/json">{"hello": "hi.", "open door": "the door is already open."}</script>
              </div>
              (commands are case-insensitive; "help" lists them; "clear" clears)
   DOOR       <div data-door data-label="DOOR 3"> ...what's behind it... </div>
              (click to open; data-locked="0067" asks for a code first)
   HIDDEN     <span data-hidden="you found me.">.</span>
              (invisible until hovered, click reveals a note)
   FILES      <div data-files>
                <script type="application/json">[{"name": "log_01.txt", "text": "..."}, {"name": "photo.jpg", "img": "../kit/img/smiley-drawing.webp"}]</script>
              </div>
   KEYPAD     <div data-keypad="0067" data-unlocks="#secret"></div>   <div id="secret" hidden>...</div>
   LIGHTS     <body data-lights="flicker">  (or "out": dark room, a torch follows the cursor)
   TYPEWRITER <p data-typewriter data-speed="40">text that types itself</p>
   EYE        <span data-eye data-size="90"></span>   (follows the cursor)
   SOUND      <button data-sound="beep">  sounds: beep, error, static, hum, door, knock
              (sounds start only after the visitor clicks; browsers require that)
   ONCE       data-once="key" on a door/keypad remembers it was opened (per visitor)
   COUNTER    <span data-visits></span>  how many times this visitor has been in this room
*/
(function () {
  "use strict";
  const RED = "#e8232b";
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const store = {
    get(k) { try { return localStorage.getItem("sw:" + k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem("sw:" + k, v); } catch {} },
  };
  function css(text) { const s = document.createElement("style"); s.textContent = text; document.head.appendChild(s); }
  function jsonChild(el, fallback) {
    const s = el.querySelector('script[type="application/json"]');
    if (!s) return fallback;
    try { return JSON.parse(s.textContent); } catch { return fallback; }
  }

  css(`
  .sw-term{background:#050505;color:#e8e8e8;font:14px/1.5 "Courier New",monospace;border:2px solid ${RED};border-radius:10px 4px 12px 3px;padding:.8rem 1rem;max-width:640px;width:100%;min-height:200px;max-height:420px;overflow:auto;text-align:left;cursor:text}
  .sw-term .out{white-space:pre-wrap}.sw-term .err{color:${RED}}.sw-term .row{display:flex;gap:.5em}
  .sw-term input{flex:1;background:none;border:0;color:#fff;font:inherit;outline:none}
  .sw-door{position:relative;display:inline-block;min-width:180px;min-height:240px;perspective:900px;cursor:pointer}
  .sw-door .leaf{position:absolute;inset:0;background:#f4f1ea;border:3px solid #111;border-radius:6px 10px 4px 8px;transform-origin:left;transition:transform .9s cubic-bezier(.3,.1,.2,1);display:flex;align-items:center;justify-content:center;font-family:var(--hand,cursive);z-index:2;box-shadow:inset -10px 0 0 rgba(0,0,0,.05)}
  .sw-door .leaf::after{content:"";position:absolute;right:14px;top:50%;width:12px;height:12px;border-radius:50%;background:${RED}}
  .sw-door.open .leaf{transform:rotateY(-105deg)}
  .sw-door .behind{position:absolute;inset:0;background:#000;color:#ddd;border:3px solid #111;border-radius:6px 10px 4px 8px;padding:.8rem;overflow:auto;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
  .sw-hidden{opacity:0;cursor:help;transition:opacity .4s}.sw-hidden:hover{opacity:.5}.sw-hidden.found{opacity:1}
  .sw-note{position:fixed;left:50%;bottom:2rem;transform:translateX(-50%) rotate(-1.5deg);background:#fffbe0;color:#222;font-family:var(--hand,cursive);padding:.8rem 1.1rem;box-shadow:4px 5px 0 rgba(0,0,0,.3);z-index:9999;max-width:min(26rem,90vw);animation:sw-pop .3s}
  @keyframes sw-pop{from{transform:translateX(-50%) scale(.6) rotate(-6deg);opacity:0}}
  .sw-files{border:2px solid #111;background:#fff;color:#111;border-radius:4px 12px 6px 10px;max-width:520px;width:100%;text-align:left;font-family:"Courier New",monospace}
  .sw-files .bar{background:#111;color:#fff;padding:.3rem .6rem;font-size:.8rem}
  .sw-files button{display:flex;gap:.6rem;width:100%;background:none;border:0;border-bottom:1px dashed #ccc;padding:.45rem .7rem;font:inherit;text-align:left;cursor:pointer;color:inherit}
  .sw-files button:hover{background:${RED};color:#fff}
  .sw-modal{position:fixed;inset:0;background:rgba(0,0,0,.75);display:flex;align-items:center;justify-content:center;z-index:9998;padding:1rem}
  .sw-modal .win{background:#fff;color:#111;max-width:640px;width:100%;max-height:80vh;overflow:auto;border:3px solid ${RED};border-radius:6px 14px 8px 12px;padding:1rem 1.2rem;font-family:"Courier New",monospace;white-space:pre-wrap;position:relative}
  .sw-modal .win img{max-width:100%}.sw-modal .x{position:absolute;right:.6rem;top:.4rem;background:none;border:0;font-size:1.3rem;cursor:pointer;color:${RED}}
  .sw-keypad{display:inline-grid;grid-template-columns:repeat(3,52px);gap:6px;padding:12px;background:#111;border:3px solid #333;border-radius:8px}
  .sw-keypad .scr{grid-column:1/-1;background:#0b1a0b;color:#7f7;font:20px "Courier New",monospace;text-align:center;padding:.3rem;letter-spacing:.3em;min-height:1.6em}
  .sw-keypad button{height:46px;font:18px "Courier New",monospace;background:#2a2a2a;color:#eee;border:0;border-radius:6px;cursor:pointer}.sw-keypad button:active{background:${RED}}
  .sw-keypad.bad{animation:sw-shake .35s}.sw-keypad.good .scr{color:#fff;background:${RED}}
  @keyframes sw-shake{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
  .sw-dark{position:fixed;inset:0;pointer-events:none;z-index:9990;background:radial-gradient(circle 130px at var(--x,50%) var(--y,50%),transparent 0,rgba(0,0,0,.96) 100%)}
  .sw-flick{position:fixed;inset:0;pointer-events:none;z-index:9990;background:#000;opacity:0}
  `);

  // ---------------------------------------------------------------- sound
  let ctx = null;
  function audio() { if (!ctx) { try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch { return null; } } return ctx; }
  function tone(freq, dur, type, vol, slide) {
    const a = audio(); if (!a) return;
    const o = a.createOscillator(), g = a.createGain();
    o.type = type || "square"; o.frequency.value = freq;
    if (slide) o.frequency.exponentialRampToValueAtTime(slide, a.currentTime + dur);
    g.gain.setValueAtTime(vol || 0.06, a.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, a.currentTime + dur);
    o.connect(g).connect(a.destination); o.start(); o.stop(a.currentTime + dur);
  }
  function noise(dur, vol) {
    const a = audio(); if (!a) return;
    const b = a.createBuffer(1, a.sampleRate * dur, a.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    const s = a.createBufferSource(), g = a.createGain(); g.gain.value = vol || 0.05;
    s.buffer = b; s.connect(g).connect(a.destination); s.start();
  }
  const SOUNDS = {
    beep: () => tone(880, 0.12), error: () => { tone(200, 0.25, "sawtooth", 0.07, 90); },
    static: () => noise(0.5, 0.05), knock: () => { tone(120, 0.08, "sine", 0.3); setTimeout(() => tone(110, 0.08, "sine", 0.3), 180); },
    door: () => { tone(90, 0.7, "sawtooth", 0.04, 60); noise(0.3, 0.02); },
    hum: () => tone(55, 2.5, "sine", 0.08),
    type: () => tone(1200 + Math.random() * 300, 0.02, "square", 0.015),
  };
  function sound(name) { (SOUNDS[name] || SOUNDS.beep)(); }

  function note(text) {
    $$(".sw-note").forEach(n => n.remove());
    const n = document.createElement("div"); n.className = "sw-note"; n.textContent = text;
    document.body.appendChild(n); setTimeout(() => n.remove(), 5000);
  }
  function modal(content) {
    const m = document.createElement("div"); m.className = "sw-modal";
    const w = document.createElement("div"); w.className = "win";
    const x = document.createElement("button"); x.className = "x"; x.textContent = "✕";
    w.appendChild(x); w.appendChild(content); m.appendChild(w);
    m.onclick = e => { if (e.target === m || e.target === x) m.remove(); };
    document.body.appendChild(m);
  }

  // ---------------------------------------------------------------- parts
  function terminal(el) {
    const cmds = {};
    for (const [k, v] of Object.entries(jsonChild(el, {}))) cmds[k.toLowerCase().trim()] = v;
    const prompt = el.dataset.prompt || "0067>";
    el.classList.add("sw-term"); el.innerHTML = "";
    const out = document.createElement("div"); out.className = "out";
    const row = document.createElement("div"); row.className = "row";
    row.innerHTML = `<span class="red">${prompt.replace(/</g, "&lt;")}</span>`;
    const input = document.createElement("input"); input.setAttribute("aria-label", "terminal input"); input.autocomplete = "off";
    row.appendChild(input); el.appendChild(out); el.appendChild(row);
    const print = (t, cls) => { const d = document.createElement("div"); if (cls) d.className = cls; d.textContent = t; out.appendChild(d); el.scrollTop = el.scrollHeight; };
    print(el.dataset.welcome || "type help.");
    el.onclick = () => input.focus();
    input.onkeydown = e => {
      if (e.key !== "Enter") return;
      const raw = input.value.trim(); input.value = ""; if (!raw) return;
      print(prompt + " " + raw);
      const c = raw.toLowerCase();
      if (c === "clear") { out.innerHTML = ""; return; }
      if (c === "help") { print("commands: " + Object.keys(cmds).concat(["help", "clear"]).join(", ")); return; }
      const r = cmds[c];
      if (r == null) { print("unknown command. the wires don't know '" + raw + "'.", "err"); sound("error"); return; }
      sound("beep"); print(Array.isArray(r) ? r[Math.floor(Math.random() * r.length)] : String(r));
    };
  }

  function door(el) {
    const inner = el.innerHTML; el.innerHTML = "";
    el.classList.add("sw-door");
    const behind = document.createElement("div"); behind.className = "behind"; behind.innerHTML = inner;
    const leaf = document.createElement("div"); leaf.className = "leaf"; leaf.textContent = el.dataset.label || "";
    el.appendChild(behind); el.appendChild(leaf);
    const key = el.dataset.once && "door:" + el.dataset.once;
    const open = () => { el.classList.add("open"); sound("door"); if (key) store.set(key, "1"); };
    if (key && store.get(key)) el.classList.add("open");
    leaf.onclick = () => {
      if (el.classList.contains("open")) return;
      const code = el.dataset.locked;
      if (code) {
        const tried = prompt("the door asks for a code:");
        if (tried == null) return;
        if (tried.trim() !== code) { sound("error"); note(el.dataset.wrong || "wrong. the door smiles anyway."); return; }
      }
      sound("knock"); setTimeout(open, 350);
    };
  }

  function hidden(el) {
    el.classList.add("sw-hidden");
    el.onclick = () => { el.classList.add("found"); sound("beep"); note(el.dataset.hidden || "..."); };
  }

  function files(el) {
    const list = jsonChild(el, []);
    el.classList.add("sw-files"); el.innerHTML = `<div class="bar">${(el.dataset.title || "C:/0067/files").replace(/</g, "&lt;")}</div>`;
    for (const f of list) {
      const b = document.createElement("button");
      b.innerHTML = `<span>${f.img ? "🖼" : f.locked ? "🔒" : "📄"}</span><span></span>`;
      b.lastChild.textContent = f.name || "file";
      b.onclick = () => {
        if (f.locked) {
          const t = prompt("this file is locked. code?");
          if (t == null) return;
          if (t.trim() !== String(f.locked)) { sound("error"); note("access denied. %"); return; }
        }
        sound("beep");
        const c = document.createElement("div");
        if (f.img) { const i = document.createElement("img"); i.src = f.img; i.alt = f.name || ""; c.appendChild(i); }
        if (f.text) { const p = document.createElement("div"); p.textContent = f.text; c.appendChild(p); }
        modal(c);
      };
      el.appendChild(b);
    }
  }

  function keypad(el) {
    const code = String(el.dataset.keypad || "0067"); let typed = "";
    el.classList.add("sw-keypad"); el.innerHTML = '<div class="scr"></div>';
    const scr = el.firstChild;
    const key = el.dataset.once && "keypad:" + el.dataset.once;
    const win = () => {
      el.classList.add("good"); scr.textContent = "OPEN";
      const t = el.dataset.unlocks && $(el.dataset.unlocks); if (t) { t.hidden = false; t.style.display = ""; }
      if (key) store.set(key, "1");
    };
    "123456789C0⏎".split("").forEach(k => {
      const b = document.createElement("button"); b.textContent = k;
      b.onclick = () => {
        if (el.classList.contains("good")) return;
        sound("type");
        if (k === "C") typed = ""; else if (k === "⏎") {
          if (typed === code) { sound("door"); win(); return; }
          sound("error"); el.classList.add("bad"); setTimeout(() => el.classList.remove("bad"), 400); typed = "";
        } else if (typed.length < 8) typed += k;
        scr.textContent = "•".repeat(typed.length);
      };
      el.appendChild(b);
    });
    if (key && store.get(key)) win();
  }

  function typewriter(el) {
    const text = el.textContent; el.textContent = "";
    const speed = +el.dataset.speed || 45; let i = 0;
    const go = () => { if (i <= text.length) { el.textContent = text.slice(0, i++); setTimeout(go, speed + Math.random() * speed); } };
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); go(); } });
    io.observe(el);
  }

  function eye(el) {
    const s = +el.dataset.size || 80;
    el.style.display = "inline-block";
    el.innerHTML = `<svg width="${s}" height="${s * 0.6}" viewBox="0 0 100 60"><path d="M4 30 Q50 -8 96 30 Q50 68 4 30Z" fill="#fff" stroke="${RED}" stroke-width="4"/><g class="pupil"><circle cx="50" cy="30" r="13" fill="${RED}"/><circle cx="54" cy="26" r="3.5" fill="#fff"/></g></svg>`;
    const pupil = el.querySelector(".pupil");
    window.addEventListener("pointermove", e => {
      const r = el.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
      const d = Math.hypot(dx, dy) || 1, m = Math.min(1, d / 300);
      pupil.setAttribute("transform", `translate(${(dx / d) * 22 * m} ${(dy / d) * 9 * m})`);
    });
  }

  function lights(mode) {
    if (mode === "out") {
      const d = document.createElement("div"); d.className = "sw-dark"; document.body.appendChild(d);
      window.addEventListener("pointermove", e => { d.style.setProperty("--x", e.clientX + "px"); d.style.setProperty("--y", e.clientY + "px"); });
    } else {
      const f = document.createElement("div"); f.className = "sw-flick"; document.body.appendChild(f);
      (function loop() {
        setTimeout(() => {
          f.style.opacity = 0.85; setTimeout(() => { f.style.opacity = 0; if (Math.random() < 0.5) setTimeout(() => { f.style.opacity = 0.6; setTimeout(() => f.style.opacity = 0, 60); }, 90); }, 70);
          loop();
        }, 2500 + Math.random() * 6000);
      })();
    }
  }

  function init() {
    $$("[data-terminal]").forEach(terminal);
    $$("[data-door]").forEach(door);
    $$("[data-hidden]").forEach(hidden);
    $$("[data-files]").forEach(files);
    $$("[data-keypad]").forEach(keypad);
    $$("[data-typewriter]").forEach(typewriter);
    $$("[data-eye]").forEach(eye);
    $$("[data-sound]").forEach(el => el.addEventListener("click", () => sound(el.dataset.sound)));
    const room = location.pathname.split("/").pop() || "index";
    const visits = (+store.get("visits:" + room) || 0) + 1; store.set("visits:" + room, visits);
    $$("[data-visits]").forEach(el => el.textContent = visits);
    if (document.body.dataset.lights) lights(document.body.dataset.lights);
  }

  window.Parts = { sound, note, modal, init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
