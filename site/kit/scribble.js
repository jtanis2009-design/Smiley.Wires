/* Smiley.Wires art kit: hand-drawn scribble drawings, made from code.
   Link with: <script src="../kit/scribble.js"></script>  (from site/rooms/)

   Easiest use: put placeholders in your HTML and they draw themselves:
     <span data-scribble="face" data-size="200"></span>
     <span data-scribble="eye"  data-size="80" data-boil></span>
   kinds: face, eye, warn, x, claws, wires, crack, redact, percent, circle, scrawl
   options (data-*): size, width, height, color, ink, seed, boil (wobbles like
   hand-drawn animation), text (for scrawl/percent)

   Other helpers:
     <body data-scatter="12">  sprinkles 12 random red marks (eyes, %, warnings)
     <p data-corrupt>text</p>  letters sometimes glitch into % ! 0 █
     Scribble.draw("eye", {size: 80})  returns an <svg> to place yourself      */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const RED = "#e8232b", INK = "#111";

  function rng(seed) {
    let a = seed >>> 0 || 1;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function el(name, attrs, parent) {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  // A pen that draws wobbly, double-stroked lines.
  function Pen(svg, r, color, width) {
    const j = (n) => (r() - 0.5) * 2 * n;
    function path(points, opts) {
      opts = opts || {};
      const passes = opts.passes || 2;
      const wob = opts.wobble == null ? 1.6 : opts.wobble;
      for (let p = 0; p < passes; p++) {
        let d = "";
        points.forEach(([x, y], i) => {
          d += (i ? " L" : "M") + (x + j(wob)).toFixed(1) + " " + (y + j(wob)).toFixed(1);
        });
        if (opts.close) d += " Z";
        el("path", {
          d, fill: p === 0 && opts.fill ? opts.fill : "none",
          stroke: opts.color || color, "stroke-width": (opts.width || width) * (p ? 0.6 : 1),
          "stroke-linecap": "round", "stroke-linejoin": "round",
        }, svg);
      }
    }
    function line(x1, y1, x2, y2, opts) {
      const n = Math.max(2, Math.round(Math.hypot(x2 - x1, y2 - y1) / 12));
      const pts = [];
      for (let i = 0; i <= n; i++) pts.push([x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n]);
      path(pts, opts);
    }
    function ellipse(cx, cy, rx, ry, opts) {
      opts = opts || {};
      const pts = [], start = r() * Math.PI * 2, over = 0.25 + r() * 0.3;
      for (let a = 0; a <= Math.PI * 2 + over; a += 0.1) {
        const k = 1 + j(0.015);
        pts.push([cx + Math.cos(start + a) * rx * k, cy + Math.sin(start + a) * ry * k]);
      }
      path(pts, opts);
    }
    function dot(x, y, rad, c) { el("circle", { cx: x + j(1), cy: y + j(1), r: rad, fill: c || color }, svg); }
    function text(x, y, str, size, c, rot) {
      const t = el("text", {
        x, y, fill: c || color, "font-size": size, "text-anchor": "middle",
        "font-family": '"Segoe Print","Bradley Hand","Comic Sans MS",cursive',
        transform: `rotate(${rot == null ? j(8) : rot} ${x} ${y})`,
      }, svg);
      t.textContent = str;
    }
    return { path, line, ellipse, dot, text, j, r };
  }

  const KINDS = {
    face(pen, s) {
      const c = s / 2, R = s * 0.44;
      pen.ellipse(c, c, R, R * 0.96, { fill: "#fff", width: s / 45 });
      pen.dot(c - R * 0.38, c - R * 0.22, s / 32, INK);
      pen.dot(c + R * 0.3, c - R * 0.27, s / 32, INK);
      // the grin
      const L = [c - R * 0.82, c + R * 0.08], Rt = [c + R * 0.86, c - R * 0.12];
      const mouth = [];
      for (let i = 0; i <= 16; i++) {
        const t = i / 16, x = L[0] + (Rt[0] - L[0]) * t;
        const y = L[1] + (Rt[1] - L[1]) * t + Math.sin(t * Math.PI) * R * 0.55;
        mouth.push([x, y]);
      }
      const top = mouth.map(([x, y], i) => [x, y - Math.sin((i / 16) * Math.PI) * R * 0.32]);
      pen.path(top.concat(mouth.slice().reverse()), { fill: "#fff", close: true, width: s / 55 });
      const teeth = [];
      for (let i = 0; i <= 16; i++) teeth.push(i % 2 ? mouth[i] : top[i]);
      pen.path(teeth, { width: s / 90, wobble: 0.8, passes: 1 });
    },
    eye(pen, s) {
      const c = s / 2, w = s * 0.46, h = s * 0.24;
      pen.path([[c - w, c], [c - w * 0.4, c - h], [c + w * 0.4, c - h], [c + w, c], [c + w * 0.4, c + h], [c - w * 0.4, c + h], [c - w, c]], { color: RED, width: s / 28 });
      pen.ellipse(c, c, h * 0.85, h * 0.85, { fill: RED, color: RED, width: s / 40 });
      pen.dot(c + h * 0.25, c - h * 0.3, s / 26, "#fff");
    },
    warn(pen, s) {
      const p = s * 0.1;
      pen.path([[s / 2, p], [s - p, s - p], [p, s - p]], { close: true, color: RED, width: s / 22 });
      pen.line(s / 2, s * 0.35, s / 2, s * 0.65, { color: RED, width: s / 16 });
      pen.dot(s / 2, s * 0.77, s / 22, RED);
    },
    x(pen, s) {
      const p = s * 0.12;
      for (let i = 0; i < 2; i++) {
        pen.line(p, p, s - p, s - p, { color: RED, width: s / 14 });
        pen.line(s - p, p, p, s - p, { color: RED, width: s / 14 });
      }
    },
    claws(pen, s) {
      for (let i = 0; i < 5; i++) {
        const x = s * (0.14 + i * 0.18);
        pen.line(x, s * 0.05, x + pen.j(3), s * 0.22, { color: RED, width: s / 50 });
        const tip = [x - s * 0.07, s * 0.95], pts = [];
        for (let t = 0; t <= 1; t += 0.1) pts.push([x - s * 0.06 + (tip[0] - x + s * 0.06) * t * t, s * 0.22 + (tip[1] - s * 0.22) * t]);
        for (let t = 1; t >= 0; t -= 0.1) pts.push([x + s * 0.06 + (tip[0] - x - s * 0.06) * t, s * 0.22 + (tip[1] - s * 0.22) * t]);
        pen.path(pts, { fill: "#fff", close: true, width: s / 60, wobble: 0.6 });
      }
    },
    wires(pen, s, o) {
      const w = o.width || s, h = o.height || s * 0.4;
      for (let k = 0; k < 4; k++) {
        const pts = [], y0 = h * (0.2 + k * 0.2), amp = h * 0.12;
        for (let x = 0; x <= w; x += w / 24) pts.push([x, y0 + Math.sin(x / w * 7 + k) * amp]);
        pen.path(pts, { color: k % 2 ? INK : RED, width: Math.max(2, s / 90), passes: 1 });
      }
    },
    crack(pen, s, o) {
      const w = o.width || s, h = o.height || s * 0.3;
      const pts = [];
      for (let x = 0; x <= w; x += w / 14) pts.push([x, h / 2 + pen.j(h * 0.4)]);
      pen.path(pts, { color: o.color || INK, width: Math.max(2, s / 100) });
    },
    redact(pen, s, o) {
      const w = o.width || s, h = o.height || s * 0.35;
      el("rect", { x: 0, y: 0, width: w, height: h, fill: RED, opacity: 0.85 }, pen.svg);
      const cl = (v, m) => Math.max(2, Math.min(m - 2, v));
      for (let i = 0; i < 60; i++) {
        const x = pen.r() * w, y = pen.r() * h;
        pen.line(x, y, cl(x + pen.j(w * 0.2), w), cl(y + pen.j(h * 0.5), h), { color: i % 3 ? "#b0121a" : "#fff", width: 1.5, passes: 1, wobble: 0.5 });
      }
      if (o.text) pen.text(w / 2, h * 0.65, o.text, h * 0.45, "#fff", -2);
    },
    percent(pen, s, o) { pen.text(s / 2, s * 0.75, o.text || "%", s * 0.8, RED); },
    scrawl(pen, s, o) {
      const w = o.width || s * 3, h = o.height || s;
      pen.text(w / 2, h * 0.7, o.text || "FATAL ERROR", h * 0.55, o.color || RED);
    },
    circle(pen, s) { pen.ellipse(s / 2, s / 2, s * 0.42, s * 0.4, { color: RED, width: s / 25 }); },
  };

  function draw(kind, opts) {
    opts = opts || {};
    const s = +opts.size || 120;
    const w = +opts.width || (["wires", "crack", "redact", "scrawl"].includes(kind) ? (kind === "scrawl" ? s * 3 : s) : s);
    const h = +opts.height || ({ wires: s * 0.4, crack: s * 0.3, redact: s * 0.35, scrawl: s }[kind] || s);
    const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": kind });
    const fn = KINDS[kind] || KINDS.x;
    const render = (seed) => {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      const pen = Pen(svg, rng(seed), opts.color || INK, s / 40);
      pen.svg = svg;
      fn(pen, s, { width: w, height: h, text: opts.text, color: opts.color });
    };
    const base = +opts.seed || Math.floor(Math.random() * 1e6);
    render(base);
    if (opts.boil != null && opts.boil !== false) {
      let f = 0;
      setInterval(() => render(base + (++f % 3)), 140); // classic 3-frame "boil"
    }
    return svg;
  }

  function scatter(n) {
    const kinds = ["eye", "warn", "percent", "x", "percent", "warn"];
    const layer = document.createElement("div");
    layer.style.cssText = "position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden";
    for (let i = 0; i < n; i++) {
      const box = document.createElement("div");
      box.style.cssText = `position:absolute;left:${Math.random() * 92}%;top:${Math.random() * 90}%;opacity:${0.35 + Math.random() * 0.5};transform:rotate(${(Math.random() - 0.5) * 40}deg)`;
      box.appendChild(draw(kinds[i % kinds.length], { size: 30 + Math.random() * 50, boil: Math.random() < 0.3 ? true : null }));
      layer.appendChild(box);
    }
    document.body.prepend(layer);
  }

  function corrupt(node) {
    const original = node.textContent, junk = "%!0█▓#?";
    setInterval(() => {
      if (Math.random() < 0.6) { node.textContent = original; return; }
      const chars = original.split("");
      for (let k = 0; k < 1 + Math.random() * 3; k++) {
        const i = Math.floor(Math.random() * chars.length);
        if (chars[i] !== " ") chars[i] = junk[Math.floor(Math.random() * junk.length)];
      }
      node.textContent = chars.join("");
    }, 260);
  }

  function init() {
    document.querySelectorAll("[data-scribble]").forEach((node) => {
      if (node.firstChild && node.firstChild.nodeName === "svg") return;
      const d = node.dataset;
      node.appendChild(draw(d.scribble, {
        size: d.size, width: d.width, height: d.height, color: d.color, seed: d.seed,
        text: d.text, boil: "boil" in d ? true : null,
      }));
    });
    const n = document.body && document.body.dataset.scatter;
    if (n) scatter(+n || 10);
    document.querySelectorAll("[data-corrupt]").forEach(corrupt);
  }

  window.Scribble = { draw, scatter, corrupt, init };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
