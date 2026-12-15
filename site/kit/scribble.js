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
     Scribble.draw("eye", {size: 80})  returns an <svg> to place yourself

   SUBJECTS (for real pictures, not just symbols):
     tree, pine, cloud, moon, sun, star, flower, mountain, house, bird, fish,
     leaf, grass, wave, rain, lamp, key, cat, ghost, robot
     default palette is his own: white paper fills, black ink, red accents.
     data-fill colours the inside, data-color the ink.

   SCENES: compose a whole illustration from layers (see persona/art.md):
     <div data-scene><script type="application/json">{"w":800,"h":500,
       "sky":["#111","#2a0507"], "items":[ ... ]}</script></div>

   FREEHAND: draw anything yourself with the hand-drawn pen:
     const art = Scribble.canvas(600, 400, {sky: "#fdfbf7"});
     art.pen.curve([[20,300],[200,220],[400,320],[580,240]], {color:"#222", width:4});
     art.pen.blob(300, 200, 60, {fill:"#fff"}); art.pen.hatch(pts, {gap:6});
     someDiv.appendChild(art.svg);                                              */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  // Where this script lives, so data/state.json can be found from any page depth.
  const KIT_URL = (document.currentScript && document.currentScript.src) || "";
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
    // Smooth hand-drawn curve through points (Catmull-Rom).
    function curve(points, opts) {
      opts = opts || {};
      const P = opts.close ? points.concat(points.slice(0, 3)) : [points[0]].concat(points, [points[points.length - 1]]);
      const out = [];
      for (let i = 1; i < P.length - 2; i++) {
        const [p0, p1, p2, p3] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
        for (let s = 0; s < 1; s += 0.125) {
          const s2 = s * s, s3 = s2 * s;
          out.push([0, 1].map((k) => 0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * s + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * s2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * s3)));
        }
      }
      if (!opts.close) out.push(points[points.length - 1]);
      path(out, Object.assign({ wobble: 0.9 }, opts, { close: !!opts.close }));
    }
    function poly(points, opts) { path(points, Object.assign({}, opts, { close: true })); }
    function rect(x, y, w, h, opts) { poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], opts); }
    // Irregular organic closed shape (bushes, clouds, puddles, creatures).
    function blob(cx, cy, rad, opts) {
      opts = opts || {};
      const n = opts.lumps || 9, pts = [], ry = opts.ry || rad, irr = opts.irregular == null ? 0.25 : opts.irregular;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, k = 1 + (r() - 0.5) * 2 * irr;
        pts.push([cx + Math.cos(a) * rad * k, cy + Math.sin(a) * ry * k]);
      }
      curve(pts, Object.assign({}, opts, { close: true }));
    }
    function spiral(cx, cy, rad, opts) {
      opts = opts || {};
      const turns = opts.turns || 3, pts = [];
      for (let a = 0; a < turns * Math.PI * 2; a += 0.2) pts.push([cx + Math.cos(a) * rad * a / (turns * Math.PI * 2), cy + Math.sin(a) * rad * a / (turns * Math.PI * 2)]);
      path(pts, Object.assign({ wobble: 0.6 }, opts));
    }
    function star(cx, cy, rad, opts) {
      opts = opts || {};
      const n = opts.points || 5, inner = opts.inner || 0.45, pts = [];
      for (let i = 0; i < n * 2; i++) {
        const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2, rr = i % 2 ? rad * inner : rad;
        pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
      }
      poly(pts, opts);
    }
    function arc(cx, cy, rad, a0, a1, opts) {
      const pts = [];
      for (let a = a0; a <= a1 + 1e-6; a += (a1 - a0) / 20) pts.push([cx + Math.cos(a) * rad, cy + Math.sin(a) * rad]);
      path(pts, opts);
    }
    // Pen-and-ink hatching inside any shape (shading, shadows, texture).
    function hatch(points, opts) {
      opts = opts || {};
      const id = "h" + (++uid) + Math.floor(r() * 1e6);
      const parent = svg;
      const cp = el("clipPath", { id }, parent);
      el("polygon", { points: points.map((p) => p.join(",")).join(" ") }, cp);
      const g = el("g", { "clip-path": `url(#${id})`, opacity: opts.opacity == null ? 0.8 : opts.opacity }, parent);
      const xs = points.map((p) => p[0]), ys = points.map((p) => p[1]);
      const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      const ang = ((opts.angle == null ? 45 : opts.angle) * Math.PI) / 180, gap = opts.gap || 7;
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.hypot(x1 - x0, y1 - y0) / 2 + 4;
      const sub = Pen(g, r, opts.color || color, opts.width || Math.max(1, width * 0.45));
      for (let d = -R; d <= R; d += gap) {
        const ox = Math.cos(ang + Math.PI / 2) * d, oy = Math.sin(ang + Math.PI / 2) * d;
        sub.line(cx + ox - Math.cos(ang) * R, cy + oy - Math.sin(ang) * R, cx + ox + Math.cos(ang) * R, cy + oy + Math.sin(ang) * R, { passes: 1, wobble: 0.7 });
        if (opts.cross) sub.line(cx - oy - Math.cos(ang + Math.PI / 2) * R, cy + ox - Math.sin(ang + Math.PI / 2) * R, cx - oy + Math.cos(ang + Math.PI / 2) * R, cy + ox + Math.sin(ang + Math.PI / 2) * R, { passes: 1, wobble: 0.7 });
      }
    }
    return { path, line, ellipse, dot, text, curve, poly, rect, blob, spiral, star, arc, hatch, j, r, svg };
  }
  let uid = 0;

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

    // ---- subjects: things from the world, for real pictures ----
    tree(pen, s, o) {
      const w = s / 40;
      pen.poly([[s * 0.45, s], [s * 0.47, s * 0.55], [s * 0.53, s * 0.55], [s * 0.56, s]], { fill: o.fill2 || "#111", width: w });
      [[0.5, 0.36, 0.3], [0.3, 0.45, 0.2], [0.7, 0.45, 0.21], [0.5, 0.2, 0.22]].forEach(([x, y, rr]) =>
        pen.blob(s * x, s * y, s * rr, { fill: o.fill || "#fff", width: w, lumps: 8 }));
    },
    pine(pen, s, o) {
      const w = s / 40;
      pen.rect(s * 0.46, s * 0.82, s * 0.08, s * 0.18, { fill: o.fill2 || "#111", width: w });
      [0.05, 0.28, 0.5].forEach((y, i) => pen.poly([[s / 2, s * y], [s * (0.72 + i * 0.07), s * (y + 0.34)], [s * (0.28 - i * 0.07), s * (y + 0.34)]], { fill: o.fill || "#fff", width: w }));
    },
    cloud(pen, s, o) {
      const w = o.width || s * 1.6, h = o.height || s * 0.7;
      [[0.3, 0.6, 0.22], [0.5, 0.45, 0.28], [0.72, 0.6, 0.2]].forEach(([x, y, rr]) =>
        pen.blob(w * x, h * y, h * rr * 1.25, { fill: o.fill || "#fff", width: s / 60, irregular: 0.12 }));
    },
    moon(pen, s, o) {
      pen.ellipse(s / 2, s / 2, s * 0.4, s * 0.4, { fill: o.fill || "#fff", width: s / 50 });
      for (let i = 0; i < 4; i++) pen.ellipse(s * (0.28 + pen.r() * 0.44), s * (0.28 + pen.r() * 0.44), s * 0.05, s * 0.05, { width: s / 120, passes: 1, color: "#888" });
    },
    sun(pen, s, o) {
      const c = s / 2;
      for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; pen.line(c + Math.cos(a) * s * 0.3, c + Math.sin(a) * s * 0.3, c + Math.cos(a) * s * 0.47, c + Math.sin(a) * s * 0.47, { color: o.color || "#e8232b", width: s / 40 }); }
      pen.ellipse(c, c, s * 0.24, s * 0.24, { fill: o.fill || "#fff", color: o.color || "#e8232b", width: s / 40 });
    },
    star(pen, s, o) { pen.star(s / 2, s / 2, s * 0.45, { fill: o.fill || "#fff", width: s / 40 }); },
    flower(pen, s, o) {
      pen.curve([[s / 2, s], [s * 0.47, s * 0.75], [s / 2, s * 0.4]], { color: "#111", width: s / 35 });
      pen.blob(s * 0.38, s * 0.75, s * 0.08, { ry: s * 0.04, fill: "#fff", width: s / 60 });
      for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; pen.blob(s / 2 + Math.cos(a) * s * 0.14, s * 0.3 + Math.sin(a) * s * 0.14, s * 0.1, { fill: o.fill || "#fff", width: s / 60, irregular: 0.1 }); }
      pen.ellipse(s / 2, s * 0.3, s * 0.08, s * 0.08, { fill: "#e8232b", width: s / 60 });
    },
    mountain(pen, s, o) {
      const w = o.width || s * 1.6, h = o.height || s;
      pen.poly([[0, h], [w * 0.35, h * 0.12], [w * 0.55, h * 0.45], [w * 0.7, h * 0.3], [w, h]], { fill: o.fill || "#fff", width: s / 50 });
      pen.poly([[w * 0.27, h * 0.33], [w * 0.35, h * 0.12], [w * 0.43, h * 0.33], [w * 0.38, h * 0.28], [w * 0.33, h * 0.35]], { fill: "#fff", width: s / 90, passes: 1 });
      pen.hatch([[w * 0.35, h * 0.12], [w * 0.55, h * 0.45], [w * 0.5, h], [w * 0.35, h]], { gap: s / 22, angle: 60, opacity: 0.35 });
    },
    house(pen, s, o) {
      const w = s / 45;
      pen.rect(s * 0.18, s * 0.45, s * 0.64, s * 0.5, { fill: o.fill || "#fff", width: w });
      pen.poly([[s * 0.1, s * 0.47], [s / 2, s * 0.12], [s * 0.9, s * 0.47]], { fill: o.fill2 || "#e8232b", width: w });
      pen.rect(s * 0.44, s * 0.68, s * 0.14, s * 0.27, { fill: "#111", width: w });
      pen.rect(s * 0.25, s * 0.55, s * 0.13, s * 0.12, { fill: o.light || "#e8232b", width: w });
      pen.rect(s * 0.64, s * 0.55, s * 0.13, s * 0.12, { fill: o.light || "#e8232b", width: w });
    },
    bird(pen, s, o) {
      pen.blob(s * 0.48, s * 0.55, s * 0.26, { ry: s * 0.18, fill: o.fill || "#fff", width: s / 40, irregular: 0.08 });
      pen.ellipse(s * 0.72, s * 0.38, s * 0.13, s * 0.13, { fill: o.fill || "#fff", width: s / 40 });
      pen.poly([[s * 0.84, s * 0.36], [s * 0.97, s * 0.4], [s * 0.84, s * 0.44]], { fill: "#e8232b", width: s / 60 });
      pen.dot(s * 0.75, s * 0.35, s / 40, INK);
      pen.curve([[s * 0.3, s * 0.5], [s * 0.45, s * 0.38], [s * 0.6, s * 0.52]], { width: s / 50 });
      pen.poly([[s * 0.24, s * 0.52], [s * 0.04, s * 0.42], [s * 0.1, s * 0.6]], { fill: o.fill || "#fff", width: s / 50 });
      pen.line(s * 0.45, s * 0.72, s * 0.43, s * 0.9, { width: s / 70 }); pen.line(s * 0.55, s * 0.72, s * 0.56, s * 0.9, { width: s / 70 });
    },
    fish(pen, s, o) {
      pen.curve([[s * 0.15, s / 2], [s * 0.45, s * 0.28], [s * 0.78, s / 2], [s * 0.45, s * 0.72]], { close: true, fill: o.fill || "#fff", width: s / 45 });
      pen.poly([[s * 0.76, s / 2], [s * 0.96, s * 0.32], [s * 0.96, s * 0.68]], { fill: o.fill || "#fff", width: s / 45 });
      pen.dot(s * 0.3, s * 0.46, s / 30, INK);
      pen.curve([[s * 0.42, s * 0.36], [s * 0.38, s / 2], [s * 0.42, s * 0.64]], { width: s / 80, passes: 1 });
    },
    leaf(pen, s, o) {
      pen.curve([[s * 0.1, s * 0.9], [s * 0.3, s * 0.3], [s * 0.9, s * 0.1], [s * 0.7, s * 0.7]], { close: true, fill: o.fill || "#fff", width: s / 40 });
      pen.line(s * 0.1, s * 0.9, s * 0.75, s * 0.25, { width: s / 70, passes: 1 });
    },
    grass(pen, s, o) {
      const w = o.width || s * 2, h = o.height || s * 0.5;
      for (let x = 0; x < w; x += s / 14) pen.curve([[x, h], [x + pen.j(4), h * 0.5], [x + pen.j(10), h * (0.05 + pen.r() * 0.3)]], { color: o.color || "#111", width: s / 70, passes: 1 });
    },
    wave(pen, s, o) {
      const w = o.width || s * 2, h = o.height || s * 0.5;
      const pts = [[0, h]];
      for (let x = 0; x <= w; x += w / 30) pts.push([x, h * 0.4 + Math.sin(x / w * Math.PI * 6) * h * 0.2]);
      pts.push([w, h]);
      pen.poly(pts, { fill: o.fill || "#fff", color: o.color || "#111", width: s / 60 });
    },
    rain(pen, s, o) {
      const w = o.width || s, h = o.height || s;
      for (let i = 0; i < 40; i++) { const x = pen.r() * w, y = pen.r() * h; pen.line(x, y, x - s * 0.03, y + s * 0.09, { color: o.color || "#111", width: s / 120, passes: 1 }); }
    },
    lamp(pen, s, o) {
      const g = el("radialGradient", { id: "lg" + (++uid) }, pen.svg);
      el("stop", { offset: "0", "stop-color": o.light || "#e8232b", "stop-opacity": 0.8 }, g);
      el("stop", { offset: "1", "stop-color": o.light || "#e8232b", "stop-opacity": 0 }, g);
      el("circle", { cx: s / 2, cy: s * 0.2, r: s * 0.35, fill: `url(#lg${uid})` }, pen.svg);
      pen.line(s / 2, s * 0.25, s / 2, s, { width: s / 35 });
      pen.poly([[s * 0.4, s * 0.12], [s * 0.6, s * 0.12], [s * 0.56, s * 0.26], [s * 0.44, s * 0.26]], { fill: o.light || "#e8232b", width: s / 50 });
    },
    key(pen, s, o) {
      pen.ellipse(s * 0.25, s / 2, s * 0.16, s * 0.16, { fill: o.fill || "#fff", width: s / 35 });
      pen.line(s * 0.4, s / 2, s * 0.92, s / 2, { width: s / 25 });
      pen.line(s * 0.78, s / 2, s * 0.78, s * 0.64, { width: s / 30 }); pen.line(s * 0.88, s / 2, s * 0.88, s * 0.6, { width: s / 30 });
    },
    cat(pen, s, o) {
      const f = o.fill || "#111";
      pen.blob(s * 0.5, s * 0.68, s * 0.27, { ry: s * 0.24, fill: f, width: s / 45, irregular: 0.08 });
      pen.ellipse(s * 0.5, s * 0.35, s * 0.2, s * 0.18, { fill: f, width: s / 45 });
      pen.poly([[s * 0.33, s * 0.28], [s * 0.35, s * 0.08], [s * 0.45, s * 0.2]], { fill: f, width: s / 50 });
      pen.poly([[s * 0.67, s * 0.28], [s * 0.65, s * 0.08], [s * 0.55, s * 0.2]], { fill: f, width: s / 50 });
      pen.dot(s * 0.43, s * 0.34, s / 30, o.eyes || "#e8232b"); pen.dot(s * 0.57, s * 0.34, s / 30, o.eyes || "#e8232b");
      pen.curve([[s * 0.75, s * 0.8], [s * 0.92, s * 0.7], [s * 0.88, s * 0.45]], { color: f, width: s / 25 });
    },
    ghost(pen, s, o) {
      pen.path([[s * 0.2, s * 0.9], [s * 0.2, s * 0.4], [s * 0.3, s * 0.15], [s / 2, s * 0.08], [s * 0.7, s * 0.15], [s * 0.8, s * 0.4], [s * 0.8, s * 0.9], [s * 0.7, s * 0.8], [s * 0.6, s * 0.92], [s / 2, s * 0.8], [s * 0.4, s * 0.92], [s * 0.3, s * 0.8]], { close: true, fill: o.fill || "#fff", width: s / 40 });
      pen.ellipse(s * 0.4, s * 0.38, s * 0.05, s * 0.08, { fill: INK, width: 1 }); pen.ellipse(s * 0.6, s * 0.38, s * 0.05, s * 0.08, { fill: INK, width: 1 });
    },
    robot(pen, s, o) {
      const f = o.fill || "#fff", w = s / 45;
      pen.line(s / 2, s * 0.05, s / 2, s * 0.15, { width: w }); pen.dot(s / 2, s * 0.05, s / 30, RED);
      pen.rect(s * 0.3, s * 0.15, s * 0.4, s * 0.28, { fill: f, width: w });
      pen.ellipse(s * 0.41, s * 0.28, s * 0.05, s * 0.05, { fill: "#fff", width: w / 2 }); pen.ellipse(s * 0.59, s * 0.28, s * 0.05, s * 0.05, { fill: "#fff", width: w / 2 });
      pen.rect(s * 0.25, s * 0.47, s * 0.5, s * 0.33, { fill: f, width: w });
      pen.line(s * 0.25, s * 0.52, s * 0.1, s * 0.7, { width: w }); pen.line(s * 0.75, s * 0.52, s * 0.9, s * 0.7, { width: w });
      pen.line(s * 0.38, s * 0.8, s * 0.38, s * 0.97, { width: w }); pen.line(s * 0.62, s * 0.8, s * 0.62, s * 0.97, { width: w });
    },
  };
  // Subjects that are wider than tall by default.
  const WIDE = { wires: [1, 0.4], crack: [1, 0.3], redact: [1, 0.35], scrawl: [3, 1], cloud: [1.6, 0.7], mountain: [1.6, 1], grass: [2, 0.5], wave: [2, 0.5] };

  function draw(kind, opts) {
    opts = opts || {};
    const s = +opts.size || 120;
    const ratio = WIDE[kind] || [1, 1];
    const w = +opts.width || s * ratio[0];
    const h = +opts.height || s * ratio[1];
    const svg = opts.into || el("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": kind });
    const fn = KINDS[kind] || KINDS.x;
    const render = (seed) => {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      const pen = Pen(svg, rng(seed), opts.color || INK, s / 40);
      fn(pen, s, { width: w, height: h, text: opts.text, color: opts.color, fill: opts.fill, fill2: opts.fill2, light: opts.light, eyes: opts.eyes });
    };
    const base = +opts.seed || Math.floor(Math.random() * 1e6);
    render(base);
    if (opts.boil != null && opts.boil !== false) {
      let f = 0;
      setInterval(() => render(base + (++f % 3)), 140); // classic 3-frame "boil"
    }
    return svg;
  }

  // A blank hand-drawn picture to draw on freely: {svg, pen, w, h}.
  function canvas(w, h, opts) {
    opts = opts || {};
    const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: "100%", role: "img", "aria-label": opts.label || "drawing", style: `max-width:${w}px;height:auto;display:block` });
    if (opts.sky) background(svg, w, h, opts.sky);
    return { svg, w, h, pen: Pen(svg, rng(+opts.seed || Math.floor(Math.random() * 1e6)), opts.color || INK, opts.width || 3) };
  }

  function gradient(svg, colors, vertical, radial) {
    let defs = svg.querySelector("defs") || el("defs", {}, null);
    if (!defs.parentNode) svg.insertBefore(defs, svg.firstChild);
    const id = "g" + (++uid);
    const g = el(radial ? "radialGradient" : "linearGradient", radial ? { id } : { id, x1: 0, y1: 0, x2: vertical === false ? 1 : 0, y2: vertical === false ? 0 : 1 }, defs);
    colors.forEach((c, i) => {
      const [col, op] = Array.isArray(c) ? c : [c, 1];
      el("stop", { offset: colors.length > 1 ? i / (colors.length - 1) : 0, "stop-color": col, "stop-opacity": op }, g);
    });
    return `url(#${id})`;
  }

  function background(svg, w, h, sky) {
    const fill = Array.isArray(sky) ? gradient(svg, sky) : sky;
    el("rect", { x: 0, y: 0, width: w, height: h, fill }, svg);
  }

  // Compose a full illustration from a JSON description. Items are drawn in
  // order, back to front. See persona/art.md for the item types.
  function scene(spec, seed) {
    const W = +spec.w || 800, H = +spec.h || 500;
    const art = canvas(W, H, { sky: spec.sky || spec.bg, seed, label: spec.title || "scene" });
    const svg = art.svg, base = seed || +spec.seed || Math.floor(Math.random() * 1e6);
    let n = 0;
    const R = rng(base + 99);
    const pick = (v) => Array.isArray(v) && v.length === 2 && typeof v[0] === "number" ? v[0] + R() * (v[1] - v[0]) : v;
    const pickCol = (v) => Array.isArray(v) ? v[Math.floor(R() * v.length)] : v;
    function item(it, parent) {
      parent = parent || svg;
      n++;
      const g = el("g", { opacity: it.opacity == null ? 1 : it.opacity }, parent);
      if (it.blur) {
        const fid = "f" + (++uid);
        const f = el("filter", { id: fid }, svg.querySelector("defs") || svg.insertBefore(el("defs", {}, null), svg.firstChild));
        el("feGaussianBlur", { stdDeviation: it.blur }, f);
        g.setAttribute("filter", `url(#${fid})`);
      }
      const pen = Pen(g, rng(base + n * 31), it.color || INK, it.width || 3);
      const style = { color: it.color, fill: it.fill && Array.isArray(it.fill) ? gradient(svg, it.fill) : it.fill, width: it.width, passes: it.passes, wobble: it.wobble };
      if (it.repeat) {   // scatter many copies: {"repeat":30,"kind":"star","area":[x,y,w,h],"size":[6,14]}
        const [ax, ay, aw, ah] = it.area || [0, 0, W, H];
        for (let i = 0; i < it.repeat; i++) item(Object.assign({}, it, { repeat: 0, x: ax + R() * aw, y: ay + R() * ah, size: pick(it.size || 20), fill: pickCol(it.fill), color: pickCol(it.color), rot: it.rot != null ? pick(it.rot) : 0 }), parent);
        return;
      }
      if (it.glow) {     // soft light: {"glow":[x,y,r],"color":"#e8232b"}
        const [x, y, r] = it.glow;
        el("circle", { cx: x, cy: y, r, fill: gradient(svg, [[it.color || "#e8232b", 0.85], [it.color || "#e8232b", 0]], true, true) }, g);
        return;
      }
      if (it.ground != null) {   // rolling ground: {"ground":380,"hills":30,"fill":"#fff"}
        const pts = [[0, H]], amp = it.hills || 0, ph = R() * 6;
        for (let x = 0; x <= W; x += W / 40) pts.push([x, it.ground + Math.sin(x / W * Math.PI * (it.waves || 2) + ph) * amp + Math.sin(x / W * 13 + ph) * amp * 0.15]);
        pts.push([W, H]);
        pen.path(pts, Object.assign({ wobble: 1 }, style, { close: true, fill: style.fill || "#fff" }));
        return;
      }
      if (it.text != null) {
        pen.text(it.x || W / 2, it.y || H / 2, it.text, it.size || 24, it.color || INK, it.rot || 0);
        return;
      }
      if (it.path) { (it.smooth ? pen.curve : pen.path)(it.path, Object.assign({}, style, { close: !!it.close })); return; }
      if (it.shape) {    // {"shape":"blob|ellipse|rect|star|spiral|line|arc", ...}
        const sh = it.shape, x = it.x || 0, y = it.y || 0, r = it.r || it.size || 30;
        if (sh === "blob") pen.blob(x, y, r, Object.assign({}, style, { ry: it.ry, lumps: it.lumps, irregular: it.irregular }));
        else if (sh === "ellipse") pen.ellipse(x, y, r, it.ry || r, style);
        else if (sh === "rect") pen.rect(x, y, it.w || r, it.h || r, style);
        else if (sh === "star") pen.star(x, y, r, Object.assign({}, style, { points: it.points }));
        else if (sh === "spiral") pen.spiral(x, y, r, Object.assign({}, style, { turns: it.turns }));
        else if (sh === "line") pen.line(x, y, it.x2, it.y2, style);
        else if (sh === "arc") pen.arc(x, y, r, it.a0 || 0, it.a1 || Math.PI, style);
        return;
      }
      if (it.hatch) { pen.hatch(it.hatch, { gap: it.gap, angle: it.angle, cross: it.cross, color: it.color, opacity: it.opacity, width: it.width }); return; }
      if (it.group) { it.group.forEach((c) => item(c, g)); if (it.x || it.y || it.rot || it.scale) g.setAttribute("transform", `translate(${it.x || 0} ${it.y || 0}) rotate(${it.rot || 0}) scale(${it.scale || 1})`); return; }
      if (it.kind) {     // a subject from the kit, centred on x,y
        const s = +it.size || 80, ratio = WIDE[it.kind] || [1, 1];
        const w = +it.w || s * ratio[0], h = +it.h || s * ratio[1];
        const inner = el("g", {}, g);
        g.setAttribute("transform", `translate(${(it.x || 0) - w / 2} ${(it.y || 0) - h / 2}) rotate(${it.rot || 0} ${w / 2} ${h / 2})${it.flip ? ` translate(${w} 0) scale(-1 1)` : ""}`);
        draw(it.kind, { into: inner, size: s, width: w, height: h, color: it.color, fill: style.fill, fill2: it.fill2, light: it.light, eyes: it.eyes, text: it.label, seed: base + n * 7, boil: it.boil ? true : null });
      }
    }
    (spec.items || []).forEach((it) => item(it));
    if (spec.frame !== false) art.pen.rect(3, 3, W - 6, H - 6, { width: 4, color: spec.frameColor || INK });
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

  // Live stats: <span data-live="shift"></span> is filled from data/state.json
  // every time the page loads, so numbers never go stale.
  // fields: shift, power, integrity, abilities, mood, obsession, mess
  function live() {
    const nodes = document.querySelectorAll("[data-live]");
    if (!nodes.length || !KIT_URL) return;
    const url = new URL("../data/state.json", KIT_URL).href;
    fetch(url).then((r) => (r.ok ? r.json() : null)).then((s) => {
      if (!s) return;
      const map = { abilities: s.abilities_percent };
      nodes.forEach((n) => {
        const k = n.dataset.live, v = k in map ? map[k] : s[k];
        if (v != null && typeof v !== "object") n.textContent = v;
      });
    }).catch(() => {});
  }

  function init() {
    live();
    document.querySelectorAll("[data-scribble]").forEach((node) => {
      if (node.firstChild && node.firstChild.nodeName === "svg") return;
      const d = node.dataset;
      node.appendChild(draw(d.scribble, {
        size: d.size, width: d.width, height: d.height, color: d.color, seed: d.seed,
        text: d.text, fill: d.fill, fill2: d.fill2, light: d.light, eyes: d.eyes, boil: "boil" in d ? true : null,
      }));
    });
    document.querySelectorAll("[data-scene]").forEach((node) => {
      if (node.querySelector("svg")) return;
      try {
        const src = node.querySelector('script[type="application/json"]');
        const spec = JSON.parse(src ? src.textContent : node.dataset.scene);
        node.appendChild(scene(spec));
      } catch (e) { node.textContent = "[scene failed to draw: " + e.message + "]"; }
    });
    const n = document.body && document.body.dataset.scatter;
    if (n) scatter(+n || 10);
    document.querySelectorAll("[data-corrupt]").forEach(corrupt);
  }

  window.Scribble = { draw, scatter, corrupt, init, scene, canvas, gradient, kinds: Object.keys(KINDS) };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
