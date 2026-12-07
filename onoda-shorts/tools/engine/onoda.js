/* Extra drawings for the Onoda Short — same style rules as chars.js/bg.js:
   outline #3a2a20, flat fills, round joins. Every function: (t, A, c, o) -> svg string.
   t = seconds since the element's `at`, A = Engine helpers, c = {W, H, u}, o = element (params in o.p). */
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix } = X.util, OL = '#3a2a20';

  // ---------------------------------------------------------------- jungle pieces
  function canopy(r, W, yb, col, u, step) {
    let d = `M-60,${yb + 400 * u}L-60,${yb}`, x = -60, y = yb;
    while (x < W + 60) { const w = (step[0] + r() * step[1]) * u, rr = w * 0.62, ny = yb + (r() - 0.5) * 14 * u; d += `A${rr.toFixed(1)},${rr.toFixed(1)} 0 0 1 ${(x + w).toFixed(1)},${ny.toFixed(1)}`; x += w; y = ny; }
    d += `L${W + 60},${yb + 400 * u}Z`;
    return `<path d="${d}" fill="${col}" stroke="${OL}" stroke-width="${3 * u}" stroke-linejoin="round"/>`;
  }
  function fern(len, col, spread, sway) {
    let g = '';
    const n = 7, dark = mix(col, '#000000', 0.28);
    for (let i = 0; i < n; i++) {
      const a = -spread + i * (2 * spread / (n - 1)) + sway * (0.6 + 0.4 * Math.sin(i * 1.7));
      const L = len * (0.78 + 0.22 * ((i * 37) % 5) / 4);
      g += `<g transform="rotate(${a.toFixed(2)})"><path d="M0,0C${L * 0.24},${-L * 0.3} ${L * 0.2},${-L * 0.76} 0,${-L}C${-L * 0.2},${-L * 0.76} ${-L * 0.24},${-L * 0.3} 0,0Z" fill="${col}" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><path d="M0,-4V${-L * 0.9}" stroke="${dark}" stroke-width="2.6"/></g>`;
    }
    return g;
  }
  X.fern = fern;
  const palmSvg = (s) => `<g transform="scale(${s})">${Prop.svg({ type: 'tree', kind: 'palm' })}</g>`;

  // static jungle backdrop: p {hz, seed, palms:[[x, s], ...]}
  X.jungleBack = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, hz = (p.hz || 0.62) * H, r = A.rnd(p.seed || 3);
    let s = '';
    s += canopy(r, W, hz - 150 * u, '#5d9a6a', u, [70, 60]);
    const back = p.backPalms || [[0.12, 1.3], [0.44, 1.5], [0.83, 1.35]];
    back.forEach(([x, k]) => { s += `<g transform="translate(${W * x},${hz - 40 * u})">${palmSvg(k * u)}</g>`; });
    s += canopy(r, W, hz - 70 * u, '#3f7f45', u, [50, 50]);
    const pal = p.palms || [[0.05, 1.1], [0.95, 1.2]];
    pal.forEach(([x, k]) => { s += `<g transform="translate(${W * x},${hz + 14 * u})">${palmSvg(k * u)}</g>`; });
    const bush = p.bushes || [[0.22, 0.8], [0.62, 0.7], [0.78, 0.9]];
    bush.forEach(([x, k], i) => { s += `<g transform="translate(${W * x},${hz + 18 * u}) scale(${k * u})">${fern(110, i % 2 ? '#4f9a44' : '#3f8a3a', 70, 0)}</g>`; });
    return s;
  };
  // swaying foreground leaves in the bottom corners: p {left, right, s}
  X.jungleFront = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, k = (p.s || 1) * u, sw = Math.sin(t * 1.3) * 3;
    let s = '';
    if (p.left !== false) s += `<g transform="translate(${-20 * u},${H + 30 * u}) rotate(28) scale(${1.5 * k})">${fern(210, '#2f7a34', 58, sw)}</g>`;
    if (p.right !== false) s += `<g transform="translate(${W + 20 * u},${H + 30 * u}) rotate(-30) scale(${1.4 * k})">${fern(210, '#3a8a3a', 58, -sw)}</g>`;
    return s;
  };

  // ---------------------------------------------------------------- leaflets falling from the sky
  // p {n, seed, fall, stagger, x0, x1, y1a, y1b, still, s}
  const paper = (s) => `<g transform="scale(${s})"><rect x="-20" y="-14" width="40" height="28" fill="#f7f1de" stroke="${OL}" stroke-width="2.6" stroke-linejoin="round"/><path d="M-13,-6H9M-13,0H12M-13,6H6" stroke="#9a8a6a" stroke-width="2.2"/><circle cx="12" cy="-7" r="3.6" fill="#c62828"/></g>`;
  X.paper = paper;
  X.leaflets = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, r = A.rnd(p.seed || 5), n = p.n || 14, fall = p.fall || 2.2, stg = p.stagger || 0.14;
    let s = '';
    for (let i = 0; i < n; i++) {
      const x0 = W * ((p.x0 != null ? p.x0 : 0.05) + r() * ((p.x1 != null ? p.x1 : 0.95) - (p.x0 != null ? p.x0 : 0.05)));
      const land = H * ((p.y1a || 0.78) + r() * ((p.y1b || 0.95) - (p.y1a || 0.78)));
      const ph = r() * 6.28, sz = (p.s || 1.3) * (0.8 + r() * 0.4) * u, rest = (r() - 0.5) * 50;
      const tt = p.still ? fall : t - i * stg;
      if (tt < 0) continue;
      const k = cl(tt / fall), y = lerp(H * (p.y0 || -0.04) - 30 * u - r() * 60 * u, land, k);
      const x = x0 + Math.sin(tt * 2.6 + ph) * 38 * u * (1 - k);
      const rot = k >= 1 ? rest : Math.sin(tt * 3.4 + ph) * 40;
      s += `<g transform="translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${rot.toFixed(1)})">${paper(sz)}</g>`;
    }
    return s;
  };

  // ---------------------------------------------------------------- thumbs-up icon (centre 0,0, ~60 units)
  const THUMB = 'M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z';
  const thumb = (fill, s = 2.6) => `<g transform="scale(${s}) translate(-12,-11)"><path d="${THUMB}" fill="${fill}" stroke="${OL}" stroke-width="${3 / s}" stroke-linejoin="round"/></g>`;
  X.thumb = thumb;

  // vertical subscribe + like block: p {y, clickAt, likeAt}
  X.subscribeV = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, x = W * 0.5, y = H * (p.y || 0.36);
    const sub = p.clickAt != null && t > p.clickAt, liked = p.likeAt != null && t > p.likeAt;
    const press = (at) => (at != null ? 1 - 0.08 * Math.max(0, 1 - Math.abs(t - at) * 6) : 1);
    const k1 = bo(seg(t, 0, 0.4)), k2 = bo(seg(t, 0.3, 0.4)), k3 = bo(seg(t, 0.5, 0.4));
    let g = '';
    // subscribe button
    g += `<g transform="translate(${x - 56 * u},${y}) scale(${k1 * press(p.clickAt) * u})">` + R(-200, -52, 400, 104, sub ? '#9aa3ad' : '#e53935', 5, 'rx="52"') + T(0, 19, sub ? 'ABONNIERT' : 'ABONNIEREN', 56, '#fff', 'middle', 'none', 0) + '</g>';
    // bell
    const ring = sub ? Math.sin(t * 18) * 14 * Math.exp(-(t - p.clickAt) * 1.5) : 0;
    g += `<g transform="translate(${x + 212 * u},${y}) scale(${1.25 * k2 * u}) rotate(${ring.toFixed(2)})">${X.ICON.bell()}</g>`;
    // like pill
    const ly = y + 150 * u;
    g += `<g transform="translate(${x},${ly}) scale(${k3 * press(p.likeAt) * u})">` + R(-150, -50, 300, 100, liked ? '#1e88e5' : '#ffffff', 5, 'rx="50"') + `<g transform="translate(-64,0)">${thumb(liked ? '#ffffff' : '#3a2a20')}</g>` + T(36, 20, 'LIKE', 54, liked ? '#fff' : OL, 'middle', 'none', 0) + '</g>';
    if (liked) { const kk = seg(t, p.likeAt, 0.9); if (kk < 1) g += `<g opacity="${1 - kk}">${T(x + 140 * u, ly - 50 * u - kk * 70 * u, '+1', 48 * u, '#1e88e5', 'middle', '#fff', 5 * u)}</g>`; }
    // cursor: start bottom-right, go to the subscribe button, then to the like pill
    if (p.clickAt != null) {
      const s0 = [x + 260 * u, y + 420 * u], s1 = [x - 20 * u, y + 18 * u], s2 = [x - 40 * u, ly + 20 * u];
      let cx = s0[0], cy = s0[1];
      const a = ez(seg(t, p.clickAt - 0.75, 0.75)); cx = lerp(s0[0], s1[0], a); cy = lerp(s0[1], s1[1], a);
      if (p.likeAt != null) { const b = ez(seg(t, p.likeAt - 0.6, 0.6)); cx = lerp(cx, s2[0], b); cy = lerp(cy, s2[1], b); }
      g += `<g transform="translate(${cx},${cy}) scale(${u})"><path d="M0,0L0,60L16,46L28,72L38,66L26,42L46,42Z" fill="#fff" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/></g>`;
    }
    return g;
  };
})();
