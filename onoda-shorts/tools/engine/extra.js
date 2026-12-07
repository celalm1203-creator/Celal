/* Extra drawings for "Warum haben die Emirate kein Wasser?" — same style rules as chars.js/bg.js:
   outline #3a2a20, flat fills, round joins. Every function: (t, A, c, o) -> svg string.
   t = seconds since the element's `at`, A = Engine helpers, c = {W, H, u, toScreen?}, o = element (params in o.p).
   Colour code (whole video): water bright blue, sand gold, salt/brine white-grey, danger red, UAE flag colours. */
(function () {
  const OL = '#3a2a20';
  const COL = {
    water: '#2e9bf0', waterL: '#8fd6ff', waterD: '#1565c0', sand: '#e6b450', sandD: '#c8923a', salt: '#eef1f4', saltD: '#b9c0c8',
    danger: '#e0483e', green: '#4caf50', uaeRed: '#ce1126', uaeGreen: '#00843d', black: '#151515', white: '#ffffff', oil: '#1d1b1a',
  };
  const X = {};
  window.X = X; window.XCOL = COL;
  const P = (d, f, w = 2.6, extra = '') => `<path d="${d}" fill="${f}" stroke="${OL}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
  const R = (x, y, w, h, f, sw = 2.4, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="${OL}" stroke-width="${sw}" ${extra}/>`;
  const Cc = (x, y, r, f, sw = 2.4, extra = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke="${OL}" stroke-width="${sw}" ${extra}/>`;
  const T = (x, y, s, size, fill = '#fff', anchor = 'middle', stroke = 'rgba(40,28,18,.8)', sw = 5) => `<text x="${x}" y="${y}" font-family="'Patrick Hand', sans-serif" font-size="${size}" fill="${fill}" text-anchor="${anchor}" paint-order="stroke" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round">${String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ez = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
  const bo = (x) => 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2);
  const lerp = (a, b, k) => a + (b - a) * k;
  const seg = (t, a, d) => cl((t - a) / d);
  const mix = (c1, c2, k) => { const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); const a = h(c1), b = h(c2); return '#' + a.map((v, i) => Math.round(lerp(v, b[i], k)).toString(16).padStart(2, '0')).join(''); };
  X.util = { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL };

  // ---------------------------------------------------------------- small icons (centred at 0,0, ~100 units)
  const ICON = {
    drop: (c = COL.water) => P('M0,-46C14,-24 30,-4 30,16A30,30 0 0 1 -30,16C-30,-4 -14,-24 0,-46Z', c, 3) + `<path d="M-14,8C-16,20 -8,30 2,32" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>`,
    flame: () => P('M0,-50C22,-24 34,-6 30,16C26,36 -26,36 -30,16C-34,-6 -10,-14 -8,-34C2,-20 4,-14 0,-50Z', '#3d8bfd', 3) + P('M0,-18C10,-4 16,6 14,18C12,28 -12,28 -14,18C-16,6 -6,0 0,-18Z', '#bfe3ff', 2),
    pylon: () => `<g fill="none" stroke="${OL}" stroke-width="4" stroke-linejoin="round"><path d="M-24,46L-6,-46H6L24,46M-16,10H16M-10,-16H10M-24,46L10,-16M24,46L-10,-16M-36,-30H36M-30,-6H30"/></g><circle cx="-36" cy="-26" r="4" fill="${OL}"/><circle cx="36" cy="-26" r="4" fill="${OL}"/><circle cx="-30" cy="-2" r="4" fill="${OL}"/><circle cx="30" cy="-2" r="4" fill="${OL}"/>`,
    warning: () => P('M0,-46L44,36H-44Z', '#f2c230', 4) + `<path d="M0,-18V10" stroke="${OL}" stroke-width="9" stroke-linecap="round"/><circle cx="0" cy="24" r="5.5" fill="${OL}"/>`,
    tractor: () => R(-34, -18, 40, 26, '#c62828') + R(-4, -40, 26, 30, '#c62828') + R(0, -36, 18, 18, '#bfe3ff', 2) + Cc(-24, 18, 20, '#333', 3) + Cc(-24, 18, 8, '#ccc', 2) + Cc(24, 24, 13, '#333', 3) + Cc(24, 24, 5, '#ccc', 2) + `<path d="M-30,-18V-34" stroke="${OL}" stroke-width="5"/>`,
    faucet: () => R(-40, -40, 50, 18, '#b9c3cc') + R(-2, -40, 20, 40, '#b9c3cc') + R(-30, -54, 20, 14, '#8d99a5') + `<path d="M8,0V40" stroke="${COL.water}" stroke-width="10" stroke-linecap="round"/>`,
    park: () => R(-4, 0, 8, 40, '#7a4b2a') + `<g fill="#4caf50" stroke="${OL}" stroke-width="3"><circle cx="0" cy="-18" r="26"/><circle cx="-22" cy="2" r="16"/><circle cx="22" cy="2" r="16"/></g>` + P('M-44,40H44', 'none', 4),
    salt: () => P('M-40,30C-34,-6 -14,-30 0,-34C14,-30 34,-6 40,30Z', COL.salt, 3) + [[-14, 0], [6, -14], [16, 10], [-4, 18], [-22, 20]].map(([x, y]) => `<rect x="${x}" y="${y}" width="7" height="7" fill="#fff" stroke="${COL.saltD}" stroke-width="1.5" transform="rotate(20 ${x} ${y})"/>`).join(''),
    algae: () => `<g fill="#c0392b" stroke="${OL}" stroke-width="2.5">${[[-20, 0, 14], [10, -14, 12], [18, 14, 10], [-6, 20, 11], [-26, -20, 8]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('')}</g><g fill="#fff" opacity=".6">${[[-24, -4], [7, -18], [15, 10]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3"/>`).join('')}</g>`,
    oilslick: () => P('M-46,4C-50,-18 -20,-30 0,-22C20,-34 50,-20 44,2C52,22 20,34 0,24C-24,36 -54,24 -46,4Z', COL.oil, 3) + `<path d="M-20,-8C-6,-14 10,-12 22,-4" stroke="#7b6fd0" stroke-width="4" fill="none" opacity=".7"/>`,
    target: () => Cc(0, 0, 44, '#c0392b', 3) + `<circle r="32" fill="#fff"/><circle r="21" fill="#c0392b"/><circle r="10" fill="#fff"/><circle r="4" fill="#d4a72c"/>` + `<path d="M40,-40L4,-4" stroke="${OL}" stroke-width="5"/><path d="M40,-40L52,-44L48,-52M40,-40L44,-52" stroke="${OL}" stroke-width="4" fill="none"/>`,
    recycle: () => `<g fill="none" stroke="${COL.water}" stroke-width="10" stroke-linecap="round"><path d="M-30,10A32,32 0 0 1 10,-30"/><path d="M30,-10A32,32 0 0 1 -10,30"/></g><path d="M6,-44L26,-30L4,-18Z" fill="${COL.water}"/><path d="M-6,44L-26,30L-4,18Z" fill="${COL.water}"/>`,
    shield: () => P('M0,-46L38,-32V0C38,24 18,40 0,48C-18,40 -38,24 -38,0V-32Z', '#4a7fc1', 3) + ICON.drop(COL.waterL).replace('<path', '<path transform="scale(.55) translate(0,8)"'),
    question: () => Cc(0, 0, 42, '#fff', 3) + T(0, 18, '?', 60, OL, 'middle', 'none', 0),
    bell: () => P('M-30,24C-24,10 -24,-14 -18,-24C-10,-38 10,-38 18,-24C24,-14 24,10 30,24Z', '#fff', 3) + Cc(0, 30, 7, '#fff', 3),
    comment: () => P('M-46,-30H46V22H-6L-26,40L-22,22H-46Z', '#fff', 4) + `<path d="M-30,-12H30M-30,4H14" stroke="${OL}" stroke-width="5" stroke-linecap="round"/>`,
    phone: () => R(-22, -40, 44, 80, '#2b2b2b', 3, 'rx="8"') + R(-17, -32, 34, 60, '#8fd6ff', 2) + Cc(0, 34, 3.5, '#666', 1.5),
    clock: () => Cc(0, 0, 40, '#fff', 3) + `<path d="M0,0V-26M0,0L18,8" stroke="${OL}" stroke-width="5" stroke-linecap="round"/>`,
    money: () => R(-46, -26, 92, 52, '#6fbf73', 3, 'rx="6"') + Cc(0, 0, 15, '#a5d6a7', 2.5) + T(0, 8, '$', 24, OL, 'middle', 'none', 0),
    fish: (sad) => P('M-34,0C-20,-22 16,-22 30,0C16,22 -20,22 -34,0Z', '#f39c3d', 3) + P('M30,0L48,-16V16Z', '#f39c3d', 3) + `<circle cx="-18" cy="-4" r="4" fill="${OL}"/>` + (sad ? `<path d="M-30,10Q-24,4 -18,10" stroke="${OL}" stroke-width="2.5" fill="none"/>` : ''),
    x: (c = COL.danger) => `<path d="M-34,-34L34,34M34,-34L-34,34" stroke="${OL}" stroke-width="20" stroke-linecap="round"/><path d="M-34,-34L34,34M34,-34L-34,34" stroke="${c}" stroke-width="13" stroke-linecap="round"/>`,
    check: () => `<path d="M-30,0L-8,22L32,-24" stroke="${OL}" stroke-width="18" stroke-linecap="round" fill="none"/><path d="M-30,0L-8,22L32,-24" stroke="#4caf50" stroke-width="11" stroke-linecap="round" fill="none"/>`,
    plane: () => P('M-46,0C-40,-8 30,-10 46,-2C30,6 -40,8 -46,0Z', '#e9eef3', 3) + P('M-6,-4L-20,-34H-8L12,-4Z', '#cfd8e0', 2.5) + P('M-6,4L-20,30H-8L12,4Z', '#cfd8e0', 2.5) + P('M-40,-2L-48,-22H-38L-30,-4Z', '#cfd8e0', 2.5),
    house: () => P('M-30,0L0,-26L30,0V30H-30Z', '#f3e2c0', 3) + R(-8, 10, 16, 20, '#8a5a32', 2),
    gas: () => R(-20, -40, 40, 80, '#c9d3dc', 3, 'rx="18"') + T(0, 10, 'GAS', 18, OL, 'middle', 'none', 0),
    star7: (c = COL.uaeGreen) => { let d = ''; for (let i = 0; i < 14; i++) { const a = -Math.PI / 2 + i * Math.PI / 7, r = i % 2 ? 0.45 : 1; d += (i ? 'L' : 'M') + (Math.cos(a) * r * 30).toFixed(1) + ',' + (Math.sin(a) * r * 30).toFixed(1); } return `<path d="${d}Z" fill="${c}"/>`; },
  };
  X.ICON = ICON;
  X.icon = (t, A, c, o) => { const p = o.p || {}; const k = bo(seg(t, 0, 0.35)); const pos = p.pos && c.toScreen ? c.toScreen(p.pos) : [p.x * c.W, p.y * c.H]; const s = (p.s || 1) * (c.u || 1) * k * (p.pulse ? 1 + 0.06 * Math.sin(t * 6) : 1); const f = ICON[p.icon]; return `<g transform="translate(${pos[0]},${pos[1]}) scale(${s}) rotate(${p.rot || 0})">${f ? f(p.arg) : ''}</g>`; };

  // ---------------------------------------------------------------- flags (origin = top of the pole attachment; w x h)
  function flagShape(kind, w, h, t, sway = 1) {
    const wv = (x) => Math.sin(x / w * Math.PI * 1.8 - t * 5) * h * 0.07 * (x / w) * sway;
    const band = (x0, x1, y0, y1, fill) => {
      let d = '', n = 10;
      for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n) * w; d += (i ? 'L' : 'M') + x.toFixed(1) + ',' + (y0 * h + wv(x)).toFixed(1); }
      for (let i = n; i >= 0; i--) { const x = lerp(x0, x1, i / n) * w; d += 'L' + x.toFixed(1) + ',' + (y1 * h + wv(x)).toFixed(1); }
      return `<path d="${d}Z" fill="${fill}"/>`;
    };
    let s = '';
    if (kind === 'uae') s = band(0.25, 1, 0, 1 / 3, COL.uaeGreen) + band(0.25, 1, 1 / 3, 2 / 3, '#fff') + band(0.25, 1, 2 / 3, 1, COL.black) + band(0, 0.25, 0, 1, COL.uaeRed);
    else if (kind === 'trucial') { s = band(0, 1, 0, 1 / 3, '#d22630') + band(0, 1, 1 / 3, 2 / 3, '#fff') + band(0, 1, 2 / 3, 1, '#d22630'); const cx = w * 0.5, cy = h * 0.5 + wv(w * 0.5); s += `<g transform="translate(${cx},${cy}) scale(${h / 230})">${ICON.star7('#1f8a3a')}</g>`; }
    else if (kind === 'uk') s = band(0, 1, 0, 1, '#1f3f8f') + `<path d="M0,${wv(0)}L${w},${h + wv(w)}M0,${h + wv(0)}L${w},${wv(w)}" stroke="#fff" stroke-width="${h * 0.16}"/><path d="M0,${wv(0)}L${w},${h + wv(w)}M0,${h + wv(0)}L${w},${wv(w)}" stroke="#c8102e" stroke-width="${h * 0.06}"/><path d="M${w / 2},${wv(w / 2)}V${h + wv(w / 2)}M0,${h / 2}H${w}" stroke="#fff" stroke-width="${h * 0.26}"/><path d="M${w / 2},${wv(w / 2)}V${h + wv(w / 2)}M0,${h / 2}H${w}" stroke="#c8102e" stroke-width="${h * 0.14}"/>`;
    // outline
    let o = '';
    const n = 10; for (let i = 0; i <= n; i++) { const x = i / n * w; o += (i ? 'L' : 'M') + x.toFixed(1) + ',' + wv(x).toFixed(1); }
    for (let i = n; i >= 0; i--) { const x = i / n * w; o += 'L' + x.toFixed(1) + ',' + (h + wv(x)).toFixed(1); }
    return s + `<path d="${o}Z" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linejoin="round"/>`;
  }
  X.flagShape = flagShape;
  // anim: {p:{kind, x,y | pos:[lon,lat], w, morphTo, morphAt, pole:true}}
  X.flag = (t, A, c, o) => {
    const p = o.p || {}, u = c.u || 1;
    const pos = p.pos && c.toScreen ? c.toScreen(p.pos) : [p.x * c.W, p.y * c.H];
    const w = (p.w || 90) * u, h = w * 0.55, ph = h * 2.4;
    const k = bo(seg(t, 0, 0.4));
    let fl;
    if (p.morphTo && t >= p.morphAt) {
      const m = seg(t, p.morphAt, 0.6), sx = Math.abs(Math.cos(m * Math.PI));
      fl = `<g transform="scale(${Math.max(0.02, sx)},1)">${flagShape(m < 0.5 ? p.kind : p.morphTo, w, h, t)}</g>`;
    } else fl = flagShape(p.kind, w, h, t);
    const pole = p.pole === false ? '' : `<path d="M0,${-ph}V0" stroke="${OL}" stroke-width="${6 * u}" stroke-linecap="round"/><path d="M0,${-ph}V0" stroke="#d9d2c4" stroke-width="${3 * u}" stroke-linecap="round"/><circle cx="0" cy="${-ph - 3 * u}" r="${5 * u}" fill="#e3b23c" stroke="${OL}" stroke-width="2"/>`;
    return `<g transform="translate(${pos[0]},${pos[1]}) scale(${k})">${pole}<g transform="translate(${2 * u},${-ph})">${fl}</g></g>`;
  };

  // ---------------------------------------------------------------- DUBAI skyline at night
  // p: {hz, seed, sinkAt, sinkDur, dryAt, golf:true, ski:true, pipe:false, day:false}
  function dubaiCity(t, A, c, p) {
    const W = c.W, H = c.H, hz = H * (p.hz || 0.64), r = A.rnd(p.seed || 11);
    const sink = p.sinkAt != null ? ez(cl((t - p.sinkAt) / (p.sinkDur || 2.6))) : 0;
    const dry = p.dryAt != null ? ez(cl((t - p.dryAt) / 1.6)) : 0;
    const lakeH = H * 0.12, lakeY = hz;
    const dy = (hh) => hh * sink; // buildings move down into sand
    let s = `<defs><radialGradient id="dglow"><stop offset="0" stop-color="#f3a35c" stop-opacity=".5"/><stop offset="1" stop-color="#f3a35c" stop-opacity="0"/></radialGradient>
      <linearGradient id="bkG" x1="0" x2="1"><stop offset="0" stop-color="#b4c6dc"/><stop offset=".5" stop-color="#93a9c6"/><stop offset=".5" stop-color="#6f86a6"/><stop offset="1" stop-color="#5c7394"/></linearGradient></defs>`;
    if (!p.day) s += `<ellipse cx="${W * 0.52}" cy="${hz}" rx="${W * 0.62}" ry="${H * 0.3}" fill="url(#dglow)"/>`;
    s += `<g clip-path="url(#cityClip)"><clipPath id="cityClip"><rect x="0" y="0" width="${W}" height="${hz + 1}"/></clipPath>`;
    // far row
    for (let x = -10; x < W; x += 30 + r() * 26) {
      const h = 50 + r() * 120, w = 24 + r() * 28, y = hz - h + dy(h);
      s += `<rect x="${x}" y="${y}" width="${w}" height="${h + 4}" fill="#1c2948"/>`;
      for (let yy = y + 8; yy < hz - 6; yy += 12) if (r() < 0.5) s += `<rect x="${x + 4 + r() * (w - 10)}" y="${yy}" width="3" height="4" fill="#ffd86b" opacity=".55"/>`;
    }
    // Burj Khalifa
    const bx = W * 0.52, Ht = (hz - H * 0.035);
    const segs = [[66, 0.2], [56, 0.17], [47, 0.15], [38, 0.13], [30, 0.11], [22, 0.09], [15, 0.07], [9, 0.05]];
    let y = hz + dy(Ht);
    for (const [w, f] of segs) { const hh = Ht * f * 0.93; s += `<rect x="${bx - w / 2}" y="${y - hh}" width="${w}" height="${hh + 2}" fill="url(#bkG)" stroke="${OL}" stroke-width="1.6"/>`; for (let yy = y - hh + 6; yy < y - 2; yy += 9) s += `<path d="M${bx - w / 2 + 3},${yy}H${bx + w / 2 - 3}" stroke="#eaf3ff" stroke-width="1.1" opacity="${0.25 + 0.2 * Math.sin(yy * 0.7 + t * 2)}"/>`; y -= hh; }
    s += `<path d="M${bx},${y}V${y - Ht * 0.07}" stroke="${OL}" stroke-width="4"/><path d="M${bx},${y}V${y - Ht * 0.07}" stroke="#c9d6e6" stroke-width="2"/><circle cx="${bx}" cy="${y - Ht * 0.07}" r="3.5" fill="#ff4d4d" opacity="${0.4 + 0.6 * Math.abs(Math.sin(t * 2.2))}"/>`;
    // front towers
    const pal = ['#2c4470', '#35507f', '#27395e', '#3f5f8f', '#2f4a6e'];
    const towers = [[0.02, 0.3, 54], [0.085, 0.42, 46], [0.15, 0.26, 60], [0.215, 0.36, 40], [0.3, 0.5, 26, 'tri'], [0.338, 0.45, 24, 'tri'], [0.4, 0.33, 48], [0.635, 0.38, 46], [0.7, 0.28, 58, 'round'], [0.765, 0.46, 36], [0.83, 0.31, 52], [0.96, 0.34, 50]];
    towers.forEach(([fx, fh, w, top], i) => {
      const h = H * fh, x = W * fx, yy = hz - h + dy(h), col = top === 'tri' ? '#8a9bb5' : pal[i % pal.length];
      if (top === 'tri') s += P(`M${x},${hz + 2}V${yy + 26}L${x + w},${yy}V${hz + 2}Z`, col, 2);
      else if (top === 'round') s += P(`M${x},${hz + 2}V${yy + 20}Q${x + w / 2},${yy - 14} ${x + w},${yy + 20}V${hz + 2}Z`, col, 2);
      else s += R(x, yy, w, h + 4, col, 2) + (r() < 0.5 ? `<path d="M${x + w * 0.6},${yy}V${yy - 18}" stroke="${OL}" stroke-width="2.5"/>` : '');
      for (let wy = yy + 30; wy < hz - 8; wy += 13) for (let wx = x + 6; wx < x + w - 6; wx += 10) if (r() < 0.42) s += `<rect x="${wx}" y="${wy}" width="5" height="7" fill="${['#ffd86b', '#fff1b8', '#9fd8ff'][Math.floor(r() * 3)]}"/>`;
    });
    // Burj al Arab (sail) on its island
    const ax = W * 0.905, ah = H * 0.4, ay = hz + dy(ah);
    s += P(`M${ax},${ay}V${ay - ah}C${ax - 46},${ay - ah * 0.75} ${ax - 74},${ay - ah * 0.35} ${ax - 52},${ay}Z`, '#eef3f8', 2.4) + `<path d="M${ax - 8},${ay - ah * 0.9}C${ax - 40},${ay - ah * 0.65} ${ax - 58},${ay - ah * 0.3} ${ax - 44},${ay}" stroke="#9fb7cf" stroke-width="2" fill="none"/><path d="M${ax},${ay - ah}V${ay - ah - 30}" stroke="${OL}" stroke-width="3"/>` + (p.day ? '' : `<path d="M${ax},${ay}V${ay - ah}C${ax - 46},${ay - ah * 0.75} ${ax - 74},${ay - ah * 0.35} ${ax - 52},${ay}Z" fill="#7fc8ff" opacity="${0.25 + 0.1 * Math.sin(t * 1.5)}"/>`);
    s += `</g>`;
    // sand rising (rewind): a dune band that grows up to the horizon
    if (sink > 0) s += `<path d="M0,${hz + 4}C${W * 0.3},${hz - 30 * sink} ${W * 0.7},${hz + 10 - 26 * sink} ${W},${hz - 20 * sink}V${H}H0Z" fill="${COL.sand}" opacity="${cl(sink * 2)}"/>`;
    // lake (dries to sand)
    const lake = mix('#13305a', COL.sand, dry);
    s += `<rect x="0" y="${lakeY}" width="${W}" height="${lakeH}" fill="${lake}"/>`;
    if (dry < 1) {
      for (const [fx, , w] of towers) s += `<rect x="${W * fx + 4}" y="${lakeY + 4}" width="${w - 8}" height="${lakeH * 0.7}" fill="#ffd86b" opacity="${0.12 * (1 - dry)}"/>`;
      s += `<rect x="${bx - 20}" y="${lakeY + 2}" width="40" height="${lakeH * 0.9}" fill="#cfe3ff" opacity="${0.18 * (1 - dry)}"/>`;
      for (let i = 0; i < 18; i++) { const x = (i * 97 + 31) % W, yy = lakeY + 8 + ((i * 37) % (lakeH - 12)); s += `<path d="M${x + Math.sin(t + i) * 6},${yy}q8,-4 16,0q8,-4 16,0" stroke="#5f8fc9" stroke-width="2" fill="none" opacity="${0.8 * (1 - dry)}"/>`; }
    }
    // promenade
    const py = lakeY + lakeH;
    s += `<rect x="0" y="${py}" width="${W}" height="${H - py}" fill="${p.day ? '#b9b2a4' : '#3b3f4c'}"/><path d="M0,${py}H${W}" stroke="${OL}" stroke-width="3"/>`;
    for (let x = 30; x < W; x += 90) s += `<path d="M${x},${py}L${x - 40},${H}" stroke="${p.day ? '#a39c8e' : '#33363f'}" stroke-width="2"/>`;
    for (let i = 0; i < 9; i++) { const x = W * (0.06 + i * 0.115); s += `<g transform="translate(${x},${py + 6}) scale(0.32)">${Prop.svg({ type: 'tree', kind: 'palm' })}</g>`; }
    if (p.golf !== false) {
      s += P(`M-10,${H + 10}L-10,${H * 0.86}C${W * 0.08},${H * 0.8} ${W * 0.2},${H * 0.81} ${W * 0.33},${H * 0.92}L${W * 0.37},${H + 10}Z`, '#46b04a', 2.6);
      for (let i = 0; i < 4; i++) s += `<path d="M${W * (0.02 + i * 0.08)},${H}L${W * (0.06 + i * 0.08)},${H * 0.83}" stroke="#5fc963" stroke-width="16" opacity=".6"/>`;
      s += `<ellipse cx="${W * 0.165}" cy="${H * 0.885}" rx="9" ry="3.5" fill="#1b1b1b"/><path d="M${W * 0.165},${H * 0.885}V${H * 0.885 - 62}" stroke="${OL}" stroke-width="3"/>`;
      s += P(`M${W * 0.165},${H * 0.885 - 62}L${W * 0.165 + 32 + 3 * Math.sin(t * 4)},${H * 0.885 - 52}L${W * 0.165},${H * 0.885 - 42}Z`, '#e53935', 2);
      if (!p.day) s += `<ellipse cx="${W * 0.16}" cy="${H * 0.9}" rx="${W * 0.16}" ry="${H * 0.08}" fill="#d7ff9e" opacity=".12"/>`;
    }
    if (p.ski !== false) {
      const x0 = W * 0.66, x1 = W * 1.02, yb = H * 0.985;
      s += P(`M${x0},${yb}V${H * 0.875}L${x1},${H * 0.64}V${yb}Z`, '#c3cdd8', 2.6);
      for (let i = 1; i < 8; i++) { const x = lerp(x0, x1, i / 8), yt = lerp(H * 0.875, H * 0.64, i / 8); s += `<path d="M${x},${yt}V${yb}" stroke="#9aa7b4" stroke-width="2"/>`; }
      s += P(`M${x0 + 10},${H * 0.92}L${x1},${H * 0.7}V${H * 0.76}L${x0 + 10},${H * 0.955}Z`, '#e9f6ff', 2);
      s += `<g transform="translate(${W * 0.86},${H * 0.86}) scale(1.1)"><g stroke="#4a90d9" stroke-width="5" stroke-linecap="round"><path d="M0,-22V22M-19,-11L19,11M-19,11L19,-11"/></g><g stroke="#fff" stroke-width="2.5" stroke-linecap="round"><path d="M0,-22V22M-19,-11L19,11M-19,11L19,-11"/></g></g>`;
    }
    if (p.pipe) s += X.seaPipe(t, A, c, { p: { y: H * 0.93, from: W * 1.02, to: W * 0.38, flowAt: p.pipeAt || 0 } });
    if (sink > 0) { // everything modern disappears under the sand
      const k = cl(sink * 1.25);
      s += `<path d="M0,${hz - 2}C${W * 0.25},${hz - 22} ${W * 0.55},${hz + 8} ${W},${hz - 12}V${H}H0Z" fill="${COL.sand}" opacity="${k}"/>`;
      s += `<path d="M0,${H * 0.82}C${W * 0.3},${H * 0.76} ${W * 0.6},${H * 0.86} ${W},${H * 0.8}V${H}H0Z" fill="#d9a548" opacity="${k}"/>`;
      for (let i = 0; i < 12; i++) s += `<path d="M${(i * 113) % W},${H * (0.74 + (i % 4) * 0.06)}q14,-6 28,0" stroke="${COL.sandD}" stroke-width="2.4" fill="none" opacity="${k}"/>`;
    }
    return s;
  }
  X.dubai = (t, A, c, o) => dubaiCity(t, A, c, o.p || {});

  // fountains in the lake: p {hz, stopAt, burstAt, x0, x1, n}
  X.fountains = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * (p.hz || 0.64), base = hz + H * 0.075;
    const n = p.n || 9, x0 = W * (p.x0 || 0.37), x1 = W * (p.x1 || 0.67);
    const stop = p.stopAt != null ? ez(cl((t - p.stopAt) / 0.9)) : 0;
    const burst = p.burstAt != null ? Math.exp(-Math.pow((t - p.burstAt - 0.5) / 0.7, 2)) : 0;
    let s = `<defs><linearGradient id="jetG" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e8fbff" stop-opacity=".95"/><stop offset=".7" stop-color="#bdeeff" stop-opacity=".8"/><stop offset="1" stop-color="#9fe3ff" stop-opacity=".2"/></linearGradient></defs>`;
    for (let i = 0; i < n; i++) {
      const x = lerp(x0, x1, i / (n - 1));
      let h = H * (0.13 + 0.09 * (i % 3 === 1) + 0.05 * (i === (n >> 1))) * (0.78 + 0.22 * Math.sin(t * 1.7 + i * 0.9)) * (1 + 0.45 * burst);
      h *= 1 - stop;
      if (h > 2) {
        const sw = Math.sin(t * 1.3 + i) * 10;
        s += `<path d="M${x - 6},${base}C${x - 4},${base - h * 0.5} ${x + sw - 2},${base - h * 0.85} ${x + sw},${base - h}C${x + sw + 2},${base - h * 0.85} ${x + 4},${base - h * 0.5} ${x + 6},${base}Z" fill="url(#jetG)"/>`;
        for (let k = 0; k < 4; k++) s += `<circle cx="${x + sw + Math.sin(t * 3 + k * 2 + i) * 12}" cy="${base - h + 6 + k * 6}" r="${5 - k}" fill="#e8fbff" opacity=".55"/>`;
      }
      s += `<ellipse cx="${x}" cy="${base}" rx="${14 * (1 - stop * 0.7)}" ry="3.5" fill="#cfefff" opacity="${0.55 * (1 - stop * 0.8)}"/>`;
      if (stop > 0 && stop < 1) for (let k = 0; k < 4; k++) { const dd = seg(t, p.stopAt + k * 0.1, 0.7); if (dd > 0 && dd < 1) s += `<circle cx="${x + (k - 1.5) * 5}" cy="${lerp(base - H * 0.18, base, dd)}" r="3" fill="#bdeeff" opacity="${1 - dd}"/>`; }
    }
    return s;
  };
  // twinkling sparkles on the skyline: p {n, seed, x0,x1,y0,y1}
  X.sparkles = (t, A, c, o) => {
    const p = o.p || {}, r = A.rnd(p.seed || 5), W = c.W, H = c.H; let s = '';
    for (let i = 0; i < (p.n || 22); i++) {
      const x = W * lerp(p.x0 || 0.02, p.x1 || 0.98, r()), y = H * lerp(p.y0 || 0.15, p.y1 || 0.62, r()), ph = r() * 6;
      const k = Math.max(0, Math.sin(t * 4 + ph)), sz = (6 + r() * 8) * k;
      if (sz > 0.5) s += `<path d="M${x},${y - sz * 1.8}L${x + sz * 0.35},${y - sz * 0.35}L${x + sz * 1.8},${y}L${x + sz * 0.35},${y + sz * 0.35}L${x},${y + sz * 1.8}L${x - sz * 0.35},${y + sz * 0.35}L${x - sz * 1.8},${y}L${x - sz * 0.35},${y - sz * 0.35}Z" fill="${p.color || '#fff8d0'}" opacity=".95"/>`;
    }
    return s;
  };
  // pipe under the promenade bringing sea water to the city, with a pump + flow dashes
  X.seaPipe = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, y = p.y || H * 0.93, x0 = p.from || W, x1 = p.to || W * 0.4;
    const k = ez(seg(t, p.flowAt || 0, 1.2));
    let s = `<rect x="0" y="${y - 26}" width="${W}" height="${H - y + 40}" fill="#6b4f36" opacity=".92"/><path d="M0,${y - 26}H${W}" stroke="${OL}" stroke-width="2.5"/>`;
    const xe = lerp(x0, x1, k);
    s += `<path d="M${x0},${y}H${xe}" stroke="${OL}" stroke-width="22" stroke-linecap="round"/><path d="M${x0},${y}H${xe}" stroke="#9aa7b4" stroke-width="16" stroke-linecap="round"/><path d="M${x0},${y}H${xe}" stroke="${COL.water}" stroke-width="8" stroke-dasharray="18 12" stroke-dashoffset="${t * 60}"/>`;
    if (k >= 1) s += `<path d="M${x1},${y}V${y - 40}" stroke="${OL}" stroke-width="14"/><path d="M${x1},${y}V${y - 40}" stroke="#9aa7b4" stroke-width="9"/>`;
    s += `<g transform="translate(${lerp(x0, x1, 0.45)},${y - 2})">${R(-26, -22, 52, 40, '#c9d3dc', 2.4, 'rx="6"')}<g transform="rotate(${t * 220})"><path d="M0,-12V12M-12,0H12" stroke="${OL}" stroke-width="4" stroke-linecap="round"/></g>${Cc(0, 0, 3, OL, 1)}</g>`;
    return s;
  };

  // ---------------------------------------------------------------- simple concept pieces
  // one cloud, one drop: p {cx, cy, dropAt, groundY, s}
  X.oneDrop = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, cx = W * (p.cx || 0.5) + Math.sin(t * 0.6) * 6, cy = H * (p.cy || 0.22), gy = H * (p.groundY || 0.8), sc = p.s || 1.6;
    let s = `<g transform="translate(${cx},${cy}) scale(${sc})">${P('M-62,10C-78,10 -80,-14 -60,-18C-60,-40 -30,-48 -16,-34C-8,-56 30,-56 36,-30C58,-36 72,-12 58,6C56,12 48,12 44,12Z', '#ffffff', 3)}</g>`;
    const d = seg(t, p.dropAt || 0.8, 1.0);
    if (d > 0 && d < 1) { const y = lerp(cy + 18 * sc, gy - 14, d * d); s += `<g transform="translate(${cx},${y}) scale(.45)">${ICON.drop()}</g>`; }
    if (d >= 1) {
      const e = seg(t, (p.dropAt || 0.8) + 1.0, 0.9);
      s += `<ellipse cx="${cx}" cy="${gy}" rx="${10 + 26 * e}" ry="${3 + 6 * e}" fill="none" stroke="${COL.water}" stroke-width="3" opacity="${1 - e}"/>`;
      s += `<ellipse cx="${cx}" cy="${gy}" rx="${12 * (1 - e)}" ry="${4 * (1 - e)}" fill="${COL.water}" opacity="${1 - e}"/>`;
      for (let k = 0; k < 3; k++) s += `<path d="M${cx - 14 + k * 14},${gy - 10 - e * 40}q-6,-8 0,-16q6,-8 0,-16" stroke="#fff" stroke-width="3" fill="none" opacity="${e * (1 - e) * 2.2}"/>`;
    }
    return s;
  };
  // empty glass to put in a hand (person units)
  X.glassSvg = (fill = 0) => `<g transform="translate(4,-24)"><path d="M-15,-28H15L11,22H-11Z" fill="#e6f6ff" fill-opacity=".55" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/>${fill > 0 ? `<path d="M${-11 - 4 * fill},${22 - 48 * fill}H${11 + 4 * fill}L11,22H-11Z" fill="${COL.water}" opacity=".85"/>` : ''}<path d="M-10,-22L-7,14" stroke="#fff" stroke-width="3" opacity=".8" stroke-linecap="round"/></g>`;

  // VHS-like rewind overlay with a backwards clock: p {dur}
  X.rewind = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, d = p.dur || 3;
    const a = cl(t / 0.3) * cl((d - t) / 0.4);
    let s = `<g opacity="${a}">`;
    for (let i = 0; i < 4; i++) { const y = ((t * 520 + i * 260) % (H + 80)) - 40; s += `<rect x="0" y="${y}" width="${W}" height="${10 + i * 4}" fill="#fff" opacity=".14"/>`; }
    for (let i = 0; i < 40; i++) { const y = (i * 53 + Math.floor(t * 30) * 17) % H; s += `<rect x="${(i * 131 + Math.floor(t * 30) * 71) % W}" y="${y}" width="${30 + (i % 5) * 20}" height="2" fill="#fff" opacity=".25"/>`; }
    s += `<g transform="translate(${120 * u},${86 * u}) scale(${u})"><path d="M10,-26L-22,0L10,26ZM44,-26L12,0L44,26Z" fill="#fff" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/></g>`;
    s += `<g transform="translate(${230 * u},${86 * u}) scale(${0.62 * u})">${Cc(0, 0, 40, '#fff', 3)}<g transform="rotate(${-t * 720})"><path d="M0,0V-28" stroke="${OL}" stroke-width="5" stroke-linecap="round"/></g><g transform="rotate(${-t * 60})"><path d="M0,0L18,0" stroke="${OL}" stroke-width="6" stroke-linecap="round"/></g></g>`;
    return s + '</g>';
  };
  // big centred date plate: p {text, y, size}
  X.bigDate = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = c.u || 1, size = (p.size || 64) * u;
    const w = String(p.text).length * size * 0.47 + 60 * u, h = size * 1.45, k = bo(seg(t, 0, 0.4));
    return `<g transform="translate(${W * (p.x || 0.5)},${H * (p.y || 0.5)}) scale(${k})"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${6 * u}" fill="#5e5446" fill-opacity=".92" stroke="#e8dcc4" stroke-width="${3 * u}"/>${T(0, size * 0.33, p.text, size, '#fff', 'middle', 'none', 0)}</g>`;
  };
  // title background: big nearly empty drop above cracked earth
  X.titleDrop = (t, A, c, o) => {
    const W = c.W, H = c.H; let s = '';
    s += `<path d="M0,${H * 0.78}C${W * 0.3},${H * 0.75} ${W * 0.7},${H * 0.8} ${W},${H * 0.76}V${H}H0Z" fill="${COL.sand}" stroke="${OL}" stroke-width="3"/>`;
    const cr = A.rnd(9); for (let i = 0; i < 16; i++) { let x = cr() * W, y = H * 0.82 + cr() * H * 0.15, d = `M${x},${y}`; for (let k = 0; k < 4; k++) { x += (cr() - 0.5) * 60; y += (cr() - 0.3) * 18; d += `L${x},${y}`; } s += `<path d="${d}" stroke="${COL.sandD}" stroke-width="3" fill="none"/>`; }
    const k = 1 + 0.03 * Math.sin(t * 2);
    s += `<g transform="translate(${W * 0.5},${H * 0.3}) scale(${2.1 * k})"><path d="M0,-46C14,-24 30,-4 30,16A30,30 0 0 1 -30,16C-30,-4 -14,-24 0,-46Z" fill="#ffffff" fill-opacity=".08" stroke="#8fd6ff" stroke-width="3" stroke-dasharray="7 6"/><clipPath id="tdc"><path d="M0,-46C14,-24 30,-4 30,16A30,30 0 0 1 -30,16C-30,-4 -14,-24 0,-46Z"/></clipPath><rect clip-path="url(#tdc)" x="-32" y="${36 + 2 * Math.sin(t * 3)}" width="64" height="20" fill="${COL.water}"/></g>`;
    return s;
  };
})();

// =================================================================== CHAPTER 1+ : maps, animals, sections
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  // ---------------- map helpers (screen space via c.toScreen)
  // lines drawn on: p {lines:[[[lon,lat]...]], dur, color, width, fadeAt, stagger}
  X.mapLines = (t, A, c, o) => {
    const p = o.p || {}, u = c.u || 1; let s = '';
    const fade = p.fadeAt != null ? 1 - cl((t - p.fadeAt) / (p.fadeDur || 1.2)) : 1;
    if (fade <= 0) return '';
    (p.lines || []).forEach((ln, i) => {
      const f = ez(cl((t - i * (p.stagger || 0.25)) / (p.dur || 1.4))); if (f <= 0) return;
      const pts = A.partial(A.smoothPts(ln.map(c.toScreen), 60), f);
      if (pts.length < 2) return;
      const d = A.line(pts), w = (p.width || 4) * u;
      s += `<path d="${d}" fill="none" stroke="${p.edge || '#0d47a1'}" stroke-width="${w + 3 * u}" stroke-linecap="round" stroke-linejoin="round" opacity="${0.7 * fade}"/><path d="${d}" fill="none" stroke="${p.color || COL.water}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${fade}"/>`;
      if (p.flow) s += `<path d="${d}" fill="none" stroke="#dff4ff" stroke-width="${w * 0.4}" stroke-dasharray="${8 * u} ${14 * u}" stroke-dashoffset="${-t * 40 * u}" stroke-linecap="round" opacity="${0.8 * fade}"/>`;
    });
    return s;
  };
  function blobPath(cx, cy, rx, ry, seed, wob = 0.14) {
    const r = Bg.rnd(seed), n = 16, pts = [];
    const k = [...Array(n)].map(() => 1 - wob + r() * wob * 2);
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; pts.push([cx + Math.cos(a) * rx * k[i], cy + Math.sin(a) * ry * k[i]]); }
    let d = ''; for (let i = 0; i < n; i++) { const p0 = pts[i], p1 = pts[(i + 1) % n]; const m = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2]; d += (i ? '' : `M${((pts[n - 1][0] + p0[0]) / 2).toFixed(1)},${((pts[n - 1][1] + p0[1]) / 2).toFixed(1)}`) + `Q${p0[0].toFixed(1)},${p0[1].toFixed(1)} ${m[0].toFixed(1)},${m[1].toFixed(1)}`; }
    return d + 'Z';
  }
  X.blobPath = blobPath;
  // lakes: p {blobs:[{c:[lon,lat], rx, ry (deg), seed}], dryAt, dryDur, grow}
  X.mapBlobs = (t, A, c, o) => {
    const p = o.p || {}, u = c.u || 1; let s = '';
    const g = p.grow === false ? 1 : ez(cl(t / 0.8));
    const dry = p.dryAt != null ? ez(cl((t - p.dryAt) / (p.dryDur || 2))) : 0;
    (p.blobs || []).forEach((b, i) => {
      const cc = c.toScreen(b.c), ex = c.toScreen([b.c[0] + b.rx, b.c[1]]), ey = c.toScreen([b.c[0], b.c[1] + b.ry]);
      const rx = Math.abs(ex[0] - cc[0]) * g * (1 - dry * 0.85), ry = Math.abs(ey[1] - cc[1]) * g * (1 - dry * 0.85);
      if (rx < 0.5) return;
      const d = blobPath(cc[0], cc[1], rx, ry, (b.seed || 3) + i);
      if (dry > 0) s += `<path d="${blobPath(cc[0], cc[1], Math.abs(ex[0] - cc[0]) * g, Math.abs(ey[1] - cc[1]) * g, (b.seed || 3) + i)}" fill="#f1d9a0" stroke="#c8923a" stroke-width="${1.5 * u}" stroke-dasharray="${5 * u} ${4 * u}" opacity="${dry}"/>`;
      s += `<path d="${d}" fill="${b.color || COL.water}" stroke="#bfeaff" stroke-width="${2.5 * u}" opacity="${1 - dry * 0.6}"/>`;
      if (p.glow) s += `<path d="${d}" fill="none" stroke="#fff" stroke-width="${(2 + 2 * Math.abs(Math.sin(t * 3))) * u}" opacity=".7"/>`;
    });
    return s;
  };
  // icons pinned on the map: p {items:[{pos, icon, s}], fadeAt, stagger}
  X.mapIcons = (t, A, c, o) => {
    const p = o.p || {}, u = c.u || 1; let s = '';
    const fade = p.fadeAt != null ? 1 - cl((t - p.fadeAt) / 0.6) : 1;
    (p.items || []).forEach((it, i) => {
      const k = bo(cl((t - i * (p.stagger || 0.15)) / 0.35)); if (k <= 0 || fade <= 0) return;
      const q = c.toScreen(it.pos), sc = (it.s || 0.35) * u * k;
      const f = X.ICON[it.icon] ? X.ICON[it.icon](it.arg) : X.SMALL[it.icon] ? X.SMALL[it.icon]() : '';
      s += `<g transform="translate(${q[0]},${q[1]}) scale(${sc})" opacity="${fade}">${f}</g>`;
    });
    return s;
  };

  // ---------------- animals & plants (person units: ~400 = person height, feet at y=0, facing +x)
  function gazelle(t, run, col = '#c98a4b') {
    const ph = run ? t * 9 : 0, leg = (x, y0, a) => { const ang = Math.sin(ph + a) * (run ? 0.6 : 0.05); const x2 = x + Math.sin(ang) * 84, y2 = y0 + Math.cos(ang) * 84; return `<path d="M${x},${y0}L${x2},${y2}" stroke="${OL}" stroke-width="9" stroke-linecap="round"/><path d="M${x},${y0}L${x2},${y2}" stroke="${col}" stroke-width="5" stroke-linecap="round"/>`; };
    const bob = run ? Math.abs(Math.sin(ph)) * -10 : 0;
    return `<g transform="translate(0,${bob})">` + leg(-40, -96, 0) + leg(38, -96, 1.6) +
      P('M-58,-112C-62,-140 -30,-150 10,-148C44,-146 66,-136 62,-110C56,-90 -50,-86 -58,-112Z', col, 3.2) +
      `<path d="M-52,-104C-20,-92 30,-92 58,-106C40,-96 -20,-94 -52,-104Z" fill="#fff"/><path d="M-50,-116C-10,-110 30,-110 56,-118" stroke="#5a3a24" stroke-width="5" fill="none"/>` +
      P('M40,-140C52,-160 60,-186 66,-200L84,-194C80,-176 70,-150 58,-128Z', col, 3) +
      P('M64,-206C70,-216 92,-214 104,-200C108,-192 100,-186 92,-188L70,-190Z', col, 3) + `<circle cx="82" cy="-202" r="3" fill="${OL}"/>` +
      `<path d="M72,-210C62,-240 66,-262 80,-276M80,-208C74,-236 80,-256 94,-266" stroke="${OL}" stroke-width="4.5" fill="none" stroke-linecap="round"/>` + P('M64,-208L54,-226L70,-212Z', col, 2.4) +
      P('M-58,-120L-70,-108L-60,-104Z', '#3a2a20', 2) + leg(-30, -96, 3.1) + leg(46, -96, 4.7) + `</g>`;
  }
  function ostrich(t, run) {
    const ph = run ? t * 8 : 0, lg = (a) => { const ang = Math.sin(ph + a) * (run ? 0.5 : 0.04); return `<path d="M0,-150L${Math.sin(ang) * 70},${-150 + Math.cos(ang) * 75}L${Math.sin(ang) * 40},0" stroke="${OL}" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M0,-150L${Math.sin(ang) * 70},${-150 + Math.cos(ang) * 75}L${Math.sin(ang) * 40},0" stroke="#e3a59a" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`; };
    return lg(0) + P('M-70,-190C-90,-230 -20,-250 30,-236C70,-224 70,-180 40,-160C0,-140 -60,-150 -70,-190Z', '#2b2522', 3.2) + P('M-70,-200C-100,-210 -104,-180 -84,-170C-80,-180 -74,-188 -64,-186Z', '#fff', 2.6) +
      `<path d="M40,-220C60,-260 50,-300 62,-330" stroke="${OL}" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M40,-220C60,-260 50,-300 62,-330" stroke="#e3a59a" stroke-width="8" fill="none" stroke-linecap="round"/>` + P('M54,-342C62,-352 80,-348 86,-336L96,-330L82,-326C74,-324 58,-326 54,-342Z', '#e3a59a', 2.6) + `<circle cx="70" cy="-338" r="3" fill="${OL}"/>` + lg(2.8);
  }
  function acacia() { return `<path d="M0,0C-4,-60 4,-110 -10,-170M-6,-120C20,-150 40,-160 60,-176M-8,-140C-30,-160 -50,-170 -70,-180" stroke="${OL}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M0,0C-4,-60 4,-110 -10,-170M-6,-120C20,-150 40,-160 60,-176M-8,-140C-30,-160 -50,-170 -70,-180" stroke="#8a5a32" stroke-width="10" fill="none" stroke-linecap="round"/>` + P('M-150,-170C-150,-206 -60,-228 0,-226C70,-228 160,-210 150,-172C120,-160 -110,-158 -150,-170Z', '#6aa84f', 3.2) + `<path d="M-120,-178C-60,-170 60,-170 120,-180" stroke="#4f8a3a" stroke-width="5" fill="none"/>`; }
  function donkey(t, walk, cans) {
    const ph = walk ? t * 6 : 0, col = '#9b9590', leg = (x, a) => { const ang = Math.sin(ph + a) * (walk ? 0.35 : 0); return `<path d="M${x},-100L${x + Math.sin(ang) * 96},${-100 + Math.cos(ang) * 96}" stroke="${OL}" stroke-width="15" stroke-linecap="round"/><path d="M${x},-100L${x + Math.sin(ang) * 96},${-100 + Math.cos(ang) * 96}" stroke="${col}" stroke-width="10" stroke-linecap="round"/>`; };
    const can = (x) => R(x - 26, -176, 52, 64, '#d9534f', 2.6, 'rx="6"') + R(x - 8, -190, 16, 14, '#b03a36', 2) + `<path d="M${x - 18},-160H${x + 18}" stroke="#fff" stroke-width="3" opacity=".6"/>`;
    return leg(-56, 0) + leg(54, 1.5) + P('M-90,-110C-100,-160 -40,-176 20,-172C70,-170 96,-150 90,-110C80,-86 -80,-84 -90,-110Z', col, 3.4) + `<path d="M-80,-104C-30,-94 40,-94 84,-108" stroke="#d8d2cc" stroke-width="10" fill="none"/>` +
      P('M66,-160C80,-190 96,-216 112,-230L140,-214C130,-190 110,-160 92,-132Z', col, 3.2) + P('M108,-236C118,-254 150,-250 168,-222C176,-208 166,-196 150,-198L122,-204Z', col, 3.2) + `<ellipse cx="164" cy="-208" rx="8" ry="10" fill="#6b6560"/><circle cx="132" cy="-226" r="3.5" fill="${OL}"/>` +
      P('M112,-236L100,-292L122,-244Z', col, 2.8) + P('M124,-238L130,-292L136,-240Z', col, 2.8) + P('M-92,-136C-104,-130 -110,-100 -104,-80', 'none', 4) + leg(-44, 3) + leg(66, 4.5) +
      (cans ? `<path d="M-40,-176C-20,-186 20,-186 40,-176" stroke="${OL}" stroke-width="5" fill="none"/>` + can(-30) + can(30) : '');
  }
  function goat(t) { return P('M-60,-90C-64,-120 -20,-128 20,-126C50,-124 60,-110 56,-90C50,-76 -54,-72 -60,-90Z', '#f2efe9', 3) + [[-44], [-30], [30], [44]].map(([x]) => `<path d="M${x},-82V0" stroke="${OL}" stroke-width="8" stroke-linecap="round"/>`).join('') + P('M40,-120C50,-150 66,-160 80,-156C92,-146 90,-130 80,-126L56,-108Z', '#f2efe9', 3) + `<path d="M66,-156C60,-176 70,-186 82,-188" stroke="${OL}" stroke-width="4" fill="none"/><circle cx="78" cy="-144" r="3" fill="${OL}"/><path d="M84,-128L86,-116" stroke="${OL}" stroke-width="3"/>`; }
  function fish(t, sad, col = '#f39c3d') { const w = Math.sin(t * 6) * 6; return P(`M-60,0C-36,-34 30,-34 50,0C30,34 -36,34 -60,0Z`, col, 3.2) + P(`M48,0L82,${-24 + w}V${24 + w}Z`, col, 3) + `<circle cx="-34" cy="-6" r="6" fill="${OL}"/><circle cx="-32" cy="-8" r="2" fill="#fff"/>` + (sad ? `<path d="M-52,16Q-44,8 -36,16" stroke="${OL}" stroke-width="3" fill="none"/><path d="M-40,-14L-28,-18" stroke="${OL}" stroke-width="3"/>` : `<path d="M-52,10Q-44,18 -36,10" stroke="${OL}" stroke-width="3" fill="none"/>`) + `<path d="M-10,-20C0,-6 0,6 -10,20" stroke="${mix(col, '#000000', 0.25)}" stroke-width="3" fill="none"/>`; }
  function coral(bleach) { const c1 = bleach ? '#e9e4dc' : '#ff7f7f', c2 = bleach ? '#d8d2c8' : '#ff9f6b'; return `<path d="M0,0C-4,-40 -30,-60 -40,-100M-14,-50C10,-70 20,-90 18,-120M-24,-70C-50,-80 -60,-96 -70,-110" stroke="${OL}" stroke-width="18" fill="none" stroke-linecap="round"/><path d="M0,0C-4,-40 -30,-60 -40,-100M-14,-50C10,-70 20,-90 18,-120M-24,-70C-50,-80 -60,-96 -70,-110" stroke="${c1}" stroke-width="12" fill="none" stroke-linecap="round"/>` + `<g fill="${c2}" stroke="${OL}" stroke-width="3"><circle cx="40" cy="-30" r="22"/><circle cx="60" cy="-14" r="16"/><circle cx="24" cy="-12" r="14"/></g>`; }
  function palm(h = 1) { return `<g transform="scale(${h})">${Prop.svg({ type: 'tree', kind: 'palm' })}</g>`; }
  X.SMALL = { gazelle: () => `<g transform="translate(-30,60) scale(.55)">${gazelle(0, false)}</g>`, tree: () => `<g transform="translate(0,60) scale(.45)">${acacia()}</g>`, palm: () => `<g transform="translate(0,70) scale(.4)">${palm()}</g>`, person: () => `<g transform="translate(0,70) scale(.3)">${Char.svg({ skin: 'brown', hair: 'long', hairColor: 'black', garment: 'tunic', color: '#a87a4a' }, { pose: 'idle' })}</g>`, ostrich: () => `<g transform="translate(0,70) scale(.4)">${ostrich(0)}</g>`, goat: () => `<g transform="translate(0,50) scale(.5)">${goat(0)}</g>`, donkey: () => `<g transform="translate(-20,60) scale(.4)">${donkey(0, false, true)}</g>`, fish: () => fish(0, false), sadfish: () => fish(0, true) };
  X.animal = { gazelle, ostrich, acacia, donkey, goat, fish, coral, palm };
  // anim prop: {type:'anim', draw:'beast', kind, run, x, y, scale, moveX}
  X.beast = (t, A, c, o) => { const k = o.kind || (o.p && o.p.kind); const run = o.run || (o.p && o.p.run); switch (k) { case 'gazelle': return gazelle(t, run, o.color); case 'ostrich': return ostrich(t, run); case 'acacia': return acacia(); case 'donkey': return donkey(t, run, o.cans); case 'goat': return goat(t); case 'fish': return fish(t, o.sad, o.color); case 'coral': return coral(o.bleach); case 'palm': return palm(o.h || 1); default: return ''; } };

  // ---------------- orbit concept: p {shiftAt}
  X.orbit = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, sx = W * 0.5, sy = H * 0.54;
    const sh = ez(cl((t - (p.shiftAt || 1)) / 2.2));
    let s = '';
    const rr = A.rnd(4); for (let i = 0; i < 90; i++) s += `<circle cx="${rr() * W}" cy="${rr() * H}" r="${0.6 + rr() * 1.5}" fill="#fff" opacity="${0.3 + rr() * 0.6}"/>`;
    const ell = (rot, dx, col, dash, w) => `<ellipse cx="${sx + dx}" cy="${sy}" rx="${W * 0.34}" ry="${H * 0.26}" transform="rotate(${rot} ${sx} ${sy})" fill="none" stroke="${col}" stroke-width="${w}" ${dash ? 'stroke-dasharray="10 9"' : ''}/>`;
    s += ell(0, 0, '#7f8fb0', true, 3) + ell(-9 * sh, 22 * sh, '#f2c230', false, 4);
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + t * 0.3; s += `<path d="M${sx + Math.cos(a) * 62},${sy + Math.sin(a) * 62}L${sx + Math.cos(a) * 84},${sy + Math.sin(a) * 84}" stroke="#ffd54f" stroke-width="6" stroke-linecap="round"/>`; }
    s += Cc(sx, sy, 52, '#ffcf3f', 3.2) + `<circle cx="${sx - 14}" cy="${sy - 14}" r="16" fill="#fff3b0" opacity=".7"/>`;
    const a = t * 0.9 - 1.2, rot = -9 * sh * Math.PI / 180, ex = Math.cos(a) * W * 0.34, ey = Math.sin(a) * H * 0.26;
    const ex2 = sx + 22 * sh + ex * Math.cos(rot) - ey * Math.sin(rot), ey2 = sy + ex * Math.sin(rot) + ey * Math.cos(rot);
    s += `<g transform="translate(${ex2},${ey2})">${Cc(0, 0, 26, '#2e7dd7', 3)}<path d="M-14,-10C-4,-18 8,-12 6,-2C4,6 -10,4 -14,-10ZM4,8C12,4 18,12 12,18C6,20 2,14 4,8Z" fill="#4caf50"/><path d="M-10,-34L10,34" stroke="${OL}" stroke-width="3"/></g>`;
    return s;
  };

  // ---------------- big dunes with a tiny person for scale: p {barAt}
  X.bigDunes = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H; let s = '';
    s += P(`M0,${H * 0.75}C${W * 0.12},${H * 0.7} ${W * 0.2},${H * 0.36} ${W * 0.38},${H * 0.3}C${W * 0.5},${H * 0.34} ${W * 0.58},${H * 0.6} ${W * 0.72},${H * 0.62}C${W * 0.82},${H * 0.5} ${W * 0.9},${H * 0.44} ${W},${H * 0.5}V${H}H0Z`, '#e7b862', 3);
    s += `<path d="M${W * 0.38},${H * 0.3}C${W * 0.42},${H * 0.45} ${W * 0.5},${H * 0.6} ${W * 0.62},${H * 0.75}V${H}H${W * 0.3}C${W * 0.32},${H * 0.6} ${W * 0.36},${H * 0.4} ${W * 0.38},${H * 0.3}Z" fill="#d39b45" opacity=".55"/>`;
    s += P(`M0,${H * 0.86}C${W * 0.3},${H * 0.8} ${W * 0.6},${H * 0.88} ${W},${H * 0.82}V${H}H0Z`, '#eecb85', 2.6);
    for (let i = 0; i < 10; i++) s += `<path d="M${(i * 137) % W},${H * (0.88 + (i % 3) * 0.03)}q14,-6 28,0" stroke="#c8923a" stroke-width="2" fill="none"/>`;
    // tiny person at dune foot + height bar
    s += `<g transform="translate(${W * 0.47},${H * 0.85}) scale(0.12)">${Char.svg({ skin: 'tan', headwear: { type: 'keffiyeh' }, garment: 'robe', color: '#f7f6f1' }, { pose: 'idle' })}</g>`;
    const k = ez(cl((t - (p.barAt || 0)) / 1.2));
    if (k > 0) { const y0 = H * 0.85, y1 = lerp(y0, H * 0.3, k), x = W * 0.25; s += `<path d="M${x},${y0}V${y1}" stroke="#fff" stroke-width="5"/><path d="M${x - 14},${y0}H${x + 14}M${x - 14},${y1}H${x + 14}" stroke="#fff" stroke-width="5"/>`; }
    return s;
  };
  // blowing sand streaks
  X.sandBlow = (t, A, c, o) => { const W = c.W, H = c.H, r = A.rnd(7); let s = ''; for (let i = 0; i < 46; i++) { const y = H * (0.3 + r() * 0.62), sp = 220 + r() * 320, x = ((r() * W + t * sp) % (W + 200)) - 100, l = 20 + r() * 50; s += `<path d="M${x},${y}h${l}" stroke="#fff3d6" stroke-width="${1.5 + r() * 2}" stroke-linecap="round" opacity="${0.25 + r() * 0.4}"/>`; } return s; };

  // ---------------- ground cross-section (the workhorse for groundwater stories)
  // p: {surf, aqTop, aqBot, seep:{at,dur,n}, fillAt, thin:{at,dur,to}, salty:{at,dur}, pumps:[{x,at}], glow:{at,until}, depthAt,
  //     sea:{x0} (sea on the right), rain:{at,until}, runoff:{at}, evap:{at}, inject:{at,x:[...]}, oldLabel}
  X.section = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, u = 1;
    const sy = H * (p.surf || 0.42), aT0 = H * (p.aqTop || 0.66), aB = H * (p.aqBot || 0.84);
    const thin = p.thin ? ez(cl((t - p.thin.at) / (p.thin.dur || 3))) : 0;
    const aT = lerp(aT0, aB - (aB - aT0) * (p.thin ? p.thin.to : 1), thin);
    const fill = p.fillAt != null ? ez(cl((t - p.fillAt) / 1.6)) : 1;
    const salty = p.salty ? ez(cl((t - p.salty.at) / (p.salty.dur || 2))) : 0;
    const seaX = p.sea ? W * p.sea.x0 : W + 10;
    let s = '';
    // layers
    const dune = `M0,${sy}C${W * 0.1},${sy - 18} ${W * 0.2},${sy - 30} ${W * 0.3},${sy - 6}C${W * 0.42},${sy + 6} ${W * 0.5},${sy - 34} ${W * 0.62},${sy - 10}C${W * 0.72},${sy + 4} ${W * 0.82},${sy - 22} ${Math.min(W, seaX)},${sy}`;
    s += `<path d="${dune}V${H}H0Z" fill="${COL.sand}" stroke="${OL}" stroke-width="3"/>`;
    s += `<path d="M0,${sy + H * 0.1}C${W * 0.3},${sy + H * 0.09} ${W * 0.6},${sy + H * 0.12} ${Math.min(W, seaX)},${sy + H * 0.1}V${H}H0Z" fill="#b8875a" stroke="${OL}" stroke-width="2.4"/>`;
    for (let i = 0; i < 3; i++) s += `<path d="M0,${sy + H * (0.13 + i * 0.03)}C${W * 0.3},${sy + H * (0.12 + i * 0.03)} ${W * 0.6},${sy + H * (0.15 + i * 0.03)} ${Math.min(W, seaX)},${sy + H * (0.13 + i * 0.03)}" stroke="#9c714a" stroke-width="2" fill="none"/>`;
    // aquifer
    const aqCol = mix(COL.water, '#c9d0d6', salty * 0.65);
    const xr = Math.min(W, seaX);
    s += `<rect x="0" y="${aT}" width="${xr}" height="${Math.max(0, aB - aT)}" fill="#8b6a48"/>`;
    if (fill > 0) {
      const ft = lerp(aB, aT, fill);
      s += `<path d="M0,${ft}C${W * 0.25},${ft - 6} ${W * 0.5},${ft + 6} ${xr},${ft - 2}V${aB}H0Z" fill="${aqCol}" stroke="${OL}" stroke-width="2.4"/>`;
      const rr = A.rnd(12); for (let i = 0; i < 60; i++) { const x = rr() * xr, y = lerp(ft + 6, aB - 4, rr()); s += `<circle cx="${x}" cy="${y}" r="${2 + rr() * 3}" fill="#bfe6ff" opacity=".55"/>`; }
      if (salty > 0) { const r2 = A.rnd(21); for (let i = 0; i < 50; i++) { const x = r2() * xr, y = lerp(ft + 4, aB - 4, r2()); s += `<rect x="${x}" y="${y}" width="5" height="5" fill="#fff" stroke="#9aa3ad" stroke-width="1" opacity="${salty}" transform="rotate(25 ${x} ${y})"/>`; } }
    }
    s += `<rect x="0" y="${aB}" width="${xr}" height="${H - aB}" fill="#6e5540" stroke="${OL}" stroke-width="2.4"/>`;
    if (p.glow && t >= p.glow.at && t <= (p.glow.until || 1e9)) s += `<rect x="3" y="${aT}" width="${xr - 6}" height="${aB - aT}" fill="none" stroke="#fff" stroke-width="${3 + 3 * Math.abs(Math.sin(t * 4))}" opacity=".85" rx="6"/>`;
    // sea on the right
    if (p.sea) { s += P(`M${seaX},${sy}C${seaX + 30},${sy + 80} ${seaX + 40},${H * 0.75} ${seaX + 60},${H}H${W + 10}V${sy + 6}Z`, '#a88660', 2.4) + `<rect x="${seaX + 4}" y="${sy + 6}" width="${W - seaX}" height="${H * 0.2}" fill="${COL.water}" opacity=".9"/>` + `<path d="M${seaX},${sy + 6}H${W}" stroke="#bfeaff" stroke-width="3"/>`; s += `<path d="M${seaX + 4},${sy + 6}C${seaX + 30},${sy + 60} ${seaX + 30},${sy + H * 0.2} ${seaX + 30},${sy + H * 0.2}H${W}V${sy + 6}Z" fill="${COL.water}"/>`; }
    // seeping drops
    if (p.seep) { const n = p.seep.n || 14, r3 = A.rnd(31); for (let i = 0; i < n; i++) { const x = W * (0.06 + r3() * 0.88), d0 = p.seep.at + r3() * (p.seep.dur || 2.5), f = (t - d0) / 1.6; if (f > 0 && f < 1) { const y = lerp(sy - 4, aT + 10, f); s += `<g transform="translate(${x},${y}) scale(.22)">${X.ICON.drop()}</g>`; } } }
    // rain
    if (p.rain && t >= p.rain.at && t <= (p.rain.until || 1e9)) { const r4 = A.rnd(41); for (let i = 0; i < 70; i++) { const x = r4() * W, ph = r4(), y = ((t * 1.2 + ph) % 1) * sy; s += `<path d="M${x},${y}l-4,16" stroke="${COL.waterL}" stroke-width="3" stroke-linecap="round" opacity=".85"/>`; } }
    // run-off arrows over the surface to the sea
    if (p.runoff) { const k = ez(cl((t - p.runoff.at) / 1.2)); if (k > 0) for (let i = 0; i < 3; i++) { const y = sy - 30 - i * 14, x0 = W * (0.1 + i * 0.16), x1 = lerp(x0, seaX + 40, k); s += `<path d="M${x0},${y}C${(x0 + x1) / 2},${y + 10} ${(x0 + x1) / 2},${y - 10} ${x1},${y + 4}" stroke="#0d47a1" stroke-width="16" fill="none" stroke-linecap="round" opacity=".7"/><path d="M${x0},${y}C${(x0 + x1) / 2},${y + 10} ${(x0 + x1) / 2},${y - 10} ${x1},${y + 4}" stroke="${COL.water}" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="20 10" stroke-dashoffset="${-t * 60}"/>`; } }
    // evaporation
    if (p.evap && t >= p.evap.at) { const k = cl((t - p.evap.at) / 0.6); for (let i = 0; i < 6; i++) { const x = W * (0.12 + i * 0.13), y = sy - 50 - ((t * 40 + i * 30) % 90); s += `<path d="M${x},${y}q-10,-14 0,-28q10,-14 0,-28" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="${0.8 * k}"/>`; } }
    // pumps
    (p.pumps || []).forEach((pm) => { const k = cl((t - (pm.at || 0)) / 0.5); if (k <= 0) return; const x = W * pm.x; s += `<g opacity="${k}"><path d="M${x},${sy - 10}V${aB - 6}" stroke="${OL}" stroke-width="12"/><path d="M${x},${sy - 10}V${aB - 6}" stroke="#aab4be" stroke-width="7"/>` + R(x - 22, sy - 54, 44, 44, '#d0d6dc', 2.6, 'rx="5"') + `<g transform="translate(${x},${sy - 32}) rotate(${t * 300})"><path d="M0,-12V12M-12,0H12" stroke="${OL}" stroke-width="4"/></g>`; for (let j = 0; j < 4; j++) { const f = ((t * 0.8 + j / 4) % 1); s += `<circle cx="${x}" cy="${lerp(aB - 10, sy - 10, f)}" r="4" fill="${COL.water}"/>`; } s += `</g>`; });
    // injection (reserve): pipeline at surface, water goes down; p.inject {at, x:[...]}
    if (p.inject) { const k = cl((t - p.inject.at) / 0.8); if (k > 0) { const xs = p.inject.x || [0.3, 0.5, 0.7]; s += `<path d="M0,${sy - 40}H${W * xs[xs.length - 1]}" stroke="${OL}" stroke-width="16" opacity="${k}"/><path d="M0,${sy - 40}H${W * xs[xs.length - 1]}" stroke="#aab4be" stroke-width="10" opacity="${k}"/><path d="M0,${sy - 40}H${W * xs[xs.length - 1]}" stroke="${COL.water}" stroke-width="5" stroke-dasharray="14 10" stroke-dashoffset="${-t * 50}" opacity="${k}"/>`; xs.forEach((fx) => { const x = W * fx; s += `<g opacity="${k}"><path d="M${x},${sy - 40}V${aT + 10}" stroke="${OL}" stroke-width="12"/><path d="M${x},${sy - 40}V${aT + 10}" stroke="#aab4be" stroke-width="7"/>`; for (let j = 0; j < 4; j++) { const f = ((t * 0.8 + j / 4) % 1); s += `<circle cx="${x}" cy="${lerp(sy - 40, aT + 12, f)}" r="4" fill="${COL.water}"/>`; } s += `<path d="M${x - 14},${aT + 30}L${x},${aT + 46}L${x + 14},${aT + 30}" stroke="#fff" stroke-width="5" fill="none"/></g>`; }); } }
    // depth arrow
    if (p.depthAt != null && t >= p.depthAt) { const k = ez(cl((t - p.depthAt) / 0.8)), x = W * (p.depthX || 0.86), y1 = lerp(sy, aT, k); s += `<path d="M${x},${sy}V${y1}" stroke="#fff" stroke-width="5" stroke-dasharray="10 7"/><path d="M${x - 12},${y1 - 14}L${x},${y1}L${x + 12},${y1 - 14}" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>`; }
    return s;
  };
})();

(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  // card content (card space 300x400): timeline 11.000 -> 5.500 years ago
  X.timelineCard = (t, A, c, o) => {
    const k = ez(cl((t - 0.3) / 1.4)); let s = '';
    s += `<path d="M30,220H270" stroke="${OL}" stroke-width="6" stroke-linecap="round"/>`;
    for (const [x, lab] of [[40, '11.000'], [160, '5.500'], [260, 'heute']]) s += `<path d="M${x},208V232" stroke="${OL}" stroke-width="4"/>` + T(x, 262, lab, 24, OL, 'middle', 'none', 0);
    s += `<rect x="40" y="206" width="${120 * k}" height="28" rx="8" fill="#4caf50" stroke="${OL}" stroke-width="3"/>`;
    if (k > 0.95) s += `<g transform="translate(100,150) scale(.5)">${X.animal.acacia()}</g>` + `<g transform="translate(210,180) scale(.9)">${X.ICON.drop(COL.sand).replace(/#2e9bf0/g, COL.sand)}</g>`;
    s += T(150, 320, 'Jahre vor heute', 22, '#6b5a48', 'middle', 'none', 0);
    return s;
  };
})();

// =================================================================== CHAPTER 2 + 3
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  X.ICON.raincloud = () => P('M-46,6C-60,6 -62,-14 -46,-18C-46,-36 -22,-42 -12,-30C-6,-48 24,-48 28,-26C46,-30 56,-10 44,6Z', '#eef3f7', 3) + [-24, 0, 24].map((x) => `<path d="M${x},16l-6,16" stroke="${COL.water}" stroke-width="6" stroke-linecap="round"/>`).join('');
  X.ICON.sun = () => [...Array(10)].map((_, i) => { const a = i * Math.PI / 5; return `<path d="M${Math.cos(a) * 34},${Math.sin(a) * 34}L${Math.cos(a) * 48},${Math.sin(a) * 48}" stroke="#f6a623" stroke-width="6" stroke-linecap="round"/>`; }).join('') + Cc(0, 0, 26, '#ffcf3f', 3);
  X.ICON.plant = () => R(-34, -20, 68, 40, '#d0d6dc', 3, 'rx="4"') + R(-24, -44, 14, 24, '#aab4be', 2.5) + `<circle cx="-17" cy="-54" r="7" fill="#ddd" opacity=".8"/>` + R(4, -34, 22, 14, '#fff', 2) + `<path d="M34,0H50" stroke="${COL.water}" stroke-width="7"/>`;
  X.ICON.unesco = () => Cc(0, 0, 46, '#1f5fa8', 3) + Cc(0, 0, 36, 'none', 2.5).replace('stroke="#3a2a20"', 'stroke="#fff"') + `<path d="M-20,14H20M-16,14V-6M-6,14V-6M6,14V-6M16,14V-6M-22,-6H22L0,-22Z" stroke="#fff" stroke-width="4" fill="none" stroke-linejoin="round"/>`;
  X.ICON.flagpin = (k) => `<g transform="translate(-2,-40) scale(.9)">${X.flagShape(k || 'uae', 60, 33, 0)}</g><path d="M-2,-40V30" stroke="${OL}" stroke-width="5"/>`;
  // map: arrows pointing down along a latitude band: p {lons, lat, len, color}
  X.mapDown = (t, A, c, o) => { const p = o.p || {}, u = c.u || 1; let s = ''; (p.lons || []).forEach((lon, i) => { const k = ez(cl((t - i * 0.12) / 0.5)); if (k <= 0) return; const a = c.toScreen([lon, p.lat + p.len]), b = c.toScreen([lon, p.lat]); const off = ((t * 0.6 + i * 0.3) % 1); const y0 = lerp(a[1], b[1], off * 0.35); const y1 = lerp(a[1], b[1], 0.65 + off * 0.35); s += `<g opacity="${k}"><path d="M${a[0]},${y0}V${y1}" stroke="${OL}" stroke-width="${12 * u}" stroke-linecap="round"/><path d="M${a[0]},${y0}V${y1}" stroke="${p.color || '#fff'}" stroke-width="${7 * u}" stroke-linecap="round"/><path d="M${a[0] - 13 * u},${y1 - 10 * u}L${a[0]},${y1 + 6 * u}L${a[0] + 13 * u},${y1 - 10 * u}Z" fill="${p.color || '#fff'}" stroke="${OL}" stroke-width="${2.5 * u}" stroke-linejoin="round"/></g>`; }); return s; };
  // stage concept: sinking air over the curved earth; p {cloudsGoneAt, hotAt}
  X.airSink = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H; let s = '';
    s += `<path d="M-40,${H}C${W * 0.2},${H * 0.66} ${W * 0.8},${H * 0.66} ${W + 40},${H}Z" fill="${COL.sand}" stroke="${OL}" stroke-width="3.4"/>`;
    s += `<path d="M${W * 0.1},${H * 0.86}C${W * 0.35},${H * 0.73} ${W * 0.65},${H * 0.73} ${W * 0.9},${H * 0.86}" stroke="${COL.danger}" stroke-width="22" fill="none" opacity=".35"/>`;
    for (let i = 0; i < 7; i++) { const x = W * (0.12 + i * 0.127); for (let j = 0; j < 2; j++) { const f = (t * 0.45 + j * 0.5 + i * 0.13) % 1, y = lerp(H * 0.08, H * 0.62, f), a = Math.sin(f * Math.PI); s += `<g opacity="${a}"><path d="M${x},${y - 60}V${y}" stroke="${OL}" stroke-width="14" stroke-linecap="round"/><path d="M${x},${y - 60}V${y}" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/><path d="M${x - 16},${y - 6}L${x},${y + 14}L${x + 16},${y - 6}Z" fill="#fff" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/></g>`; } }
    const cg = p.cloudsGoneAt != null ? cl((t - p.cloudsGoneAt) / 1.2) : 0;
    for (const [fx, fy, k] of [[0.22, 0.3, 1], [0.55, 0.22, 1.2], [0.8, 0.34, 0.9]]) if (cg < 1) s += `<g opacity="${1 - cg}" transform="translate(${W * fx},${H * fy}) scale(${k * (1 - cg * 0.6)})">${X.ICON.raincloud().replace(/<path d="M-?\d+,16l-6,16"[^>]*>/g, '')}</g>`;
    const hk = p.hotAt != null ? cl((t - p.hotAt) / 0.6) : 0;
    if (hk > 0) for (let i = 0; i < 5; i++) { const x = W * (0.25 + i * 0.12), y = H * 0.76 - ((t * 30 + i * 13) % 40); s += `<path d="M${x},${y}q-8,-10 0,-20q8,-10 0,-20" stroke="${COL.danger}" stroke-width="4" fill="none" opacity="${hk * 0.8}" stroke-linecap="round"/>`; }
    return s;
  };
  // card: rain gauge; p {mm, max, at, color}
  X.gaugeCard = (t, A, c, o) => {
    const p = o.p || {}, k = ez(cl((t - (p.at || 0.3)) / 1.6)), lvl = (p.mm / p.max) * k;
    const x = 110, y0 = 340, h = 270, w = 80; let s = '';
    s += R(x, y0 - h, w, h, '#eef8ff', 3, 'rx="10" fill-opacity=".8"');
    s += `<rect x="${x + 3}" y="${y0 - h * lvl}" width="${w - 6}" height="${h * lvl - 3}" rx="6" fill="${p.color || COL.water}"/>`;
    for (let i = 1; i < 8; i++) s += `<path d="M${x},${y0 - h * i / 8}h16" stroke="${OL}" stroke-width="2.5"/>` + (i % 2 === 0 ? T(x - 8, y0 - h * i / 8 + 7, (p.max * i / 8).toLocaleString('de-DE'), 18, OL, 'end', 'none', 0) : '');
    s += P(`M${x - 24},${y0 - h - 30}H${x + w + 24}L${x + w},${y0 - h}H${x}Z`, '#cfd8e0', 3);
    s += T(150, 60, (p.prefix || '~') + Math.round(p.mm * k).toLocaleString('de-DE') + ' mm', 40, p.textColor || OL, 'middle', 'none', 0);
    return s;
  };
  // calendar: months; rain icon on rainy months; p {rainAt, months:[idx]}
  X.calendar = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, M = ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'], rainy = p.months || [0, 1, 2, 11];
    let s = R(W * 0.12, H * 0.2, W * 0.76, H * 0.64, '#fffaf0', 3.4, 'rx="14"') + `<rect x="${W * 0.12}" y="${H * 0.2}" width="${W * 0.76}" height="${H * 0.1}" rx="14" fill="${COL.danger}" stroke="${OL}" stroke-width="3.4"/>` + T(W * 0.5, H * 0.272, 'Ein Jahr in den Emiraten', 34, '#fff', 'middle', 'none', 0);
    M.forEach((m, i) => { const col = i % 6, row = Math.floor(i / 6), x = W * (0.15 + col * 0.12), y = H * (0.34 + row * 0.25), w = W * 0.1, h = H * 0.2; const isR = rainy.includes(i); const k = bo(cl((t - (p.rainAt || 0) - rainy.indexOf(i) * 0.15) / 0.4)); s += R(x, y, w, h, isR && k > 0 ? '#e3f3ff' : '#f7eedb', 2.4, 'rx="8"') + T(x + w / 2, y + 30, m, 26, OL, 'middle', 'none', 0); if (isR && k > 0) s += `<g transform="translate(${x + w / 2},${y + h * 0.66}) scale(${0.55 * k})">${X.ICON.raincloud()}</g>`; else if (!isR) s += `<g transform="translate(${x + w / 2},${y + h * 0.66}) scale(.45)">${X.ICON.sun()}</g>`; });
    return s;
  };
  // thermometer + evaporating puddle; p {stops:[[at,val]], evapAt}
  X.thermo = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H; let v = 20;
    for (const [at, val] of p.stops || []) { const k = ez(cl((t - at) / 1.2)); v = lerp(v, val, k); }
    const x = W * 0.3, top = H * 0.12, bot = H * 0.76, max = 55, y = lerp(bot, top + 20, v / max);
    let s = R(x - 26, top, 52, bot - top + 10, '#fff', 3.4, 'rx="26"') + Cc(x, bot + 20, 42, COL.danger, 3.4) + `<rect x="${x - 13}" y="${y}" width="26" height="${bot - y + 20}" fill="${COL.danger}"/>`;
    for (let g = 0; g <= 50; g += 10) { const yy = lerp(bot, top + 20, g / max); s += `<path d="M${x + 26},${yy}h18" stroke="${OL}" stroke-width="3"/>` + T(x + 52, yy + 8, g + '°', 24, OL, 'start', 'none', 0); }
    s += T(x, top - 18, Math.round(v) + ' °C', 54, COL.danger, 'middle', '#fff', 6);
    for (let i = 0; i < 4; i++) { const xx = W * (0.08 + i * 0.05), yy = H * 0.5 - ((t * 40 + i * 25) % 90); s += `<path d="M${xx},${yy}q-8,-12 0,-24q8,-12 0,-24" stroke="#fff" stroke-width="4" fill="none" opacity=".5"/>`; }
    // puddle
    const ev = p.evapAt != null ? cl((t - p.evapAt) / 3.5) : 0, px = W * 0.68, py = H * 0.8;
    s += `<ellipse cx="${px}" cy="${py}" rx="${150 * (1 - ev * 0.85)}" ry="${30 * (1 - ev * 0.85)}" fill="${COL.water}" stroke="${OL}" stroke-width="3"/>`;
    if (ev > 0) for (let i = 0; i < 5; i++) { const xx = px - 100 + i * 50, f = (t * 0.9 + i * 0.2) % 1, yy = py - 30 - f * 200; s += `<g opacity="${Math.sin(f * Math.PI)}"><path d="M${xx},${yy + 40}q-12,-14 0,-28q12,-14 0,-28" stroke="${OL}" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M${xx},${yy + 40}q-12,-14 0,-28q12,-14 0,-28" stroke="${COL.waterL}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M${xx - 10},${yy - 6}L${xx},${yy - 22}L${xx + 10},${yy - 6}" stroke="${COL.waterL}" stroke-width="6" fill="none" stroke-linecap="round"/></g>`; }
    return s;
  };
  // card: column (rain vs evaporation); p {kind, at}
  X.columnCard = (t, A, c, o) => {
    const p = o.p || {}, k = ez(cl((t - (p.at || 0.2)) / 1.4)); let s = '';
    s += `<path d="M30,350H270" stroke="${OL}" stroke-width="5"/>`;
    if (p.kind === 'rain') { s += `<rect x="110" y="${350 - 14 * k}" width="80" height="${14 * k}" fill="${COL.water}" stroke="${OL}" stroke-width="3"/>` + `<g transform="translate(150,120) scale(1.2)">${X.ICON.raincloud()}</g>` + T(150, 300, '0,1 m', 36, OL, 'middle', 'none', 0); }
    else { const h = 280 * k; s += `<rect x="110" y="${350 - h}" width="80" height="${h}" fill="#bfe6ff" stroke="${OL}" stroke-width="3" stroke-dasharray="10 6"/>`; for (let i = 0; i < 3; i++) { const f = (t * 0.7 + i / 3) % 1, y = 350 - f * h; s += `<path d="M${130 + i * 20},${y}l0,-26M${122 + i * 20},${y - 18}l8,-10l8,10" stroke="${COL.danger}" stroke-width="5" fill="none" stroke-linecap="round" opacity="${Math.sin(f * Math.PI)}"/>`; } s += `<g transform="translate(240,60) scale(.8)">${X.ICON.sun()}</g>` + T(150, 40, '2–3 m', 40, COL.danger, 'middle', 'none', 0); }
    return s;
  };
  // wadi valley: p {floodAt, dryAt}
  X.wadi = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H; let s = '';
    s += P(`M-10,${H * 0.35}C${W * 0.12},${H * 0.22} ${W * 0.22},${H * 0.3} ${W * 0.36},${H * 0.5}L${W * 0.42},${H}H-10Z`, '#9c7b5e', 3);
    s += P(`M${W + 10},${H * 0.3}C${W * 0.86},${H * 0.2} ${W * 0.76},${H * 0.32} ${W * 0.64},${H * 0.5}L${W * 0.6},${H}H${W + 10}Z`, '#8f6f52', 3);
    s += P(`M-10,${H * 0.55}C${W * 0.1},${H * 0.45} ${W * 0.2},${H * 0.55} ${W * 0.3},${H * 0.62}L${W * 0.36},${H}H-10Z`, '#b08c6a', 3);
    s += P(`M${W * 0.36},${H * 0.5}L${W * 0.64},${H * 0.5}L${W * 0.86},${H}H${W * 0.16}Z`, '#d9c29a', 2.6);
    const rr = A.rnd(5); for (let i = 0; i < 26; i++) { const f = rr(), x = lerp(lerp(W * 0.38, W * 0.2, f), lerp(W * 0.62, W * 0.82, f), rr()), y = lerp(H * 0.52, H * 0.98, f); s += `<ellipse cx="${x}" cy="${y}" rx="${4 + f * 10}" ry="${3 + f * 5}" fill="#a8977f" stroke="${OL}" stroke-width="1.5"/>`; }
    const fk = p.floodAt != null ? ez(cl((t - p.floodAt) / 1.0)) : 0, dk = p.dryAt != null ? ez(cl((t - p.dryAt) / 1.4)) : 0, lvl = fk * (1 - dk);
    if (lvl > 0.01) { const yT = lerp(H * 0.5, H * 0.5, 0); const half = (f) => lerp(W * 0.13, W * 0.33, f) * lvl; s += `<path d="M${W * 0.5 - W * 0.13 * lvl},${H * 0.5}L${W * 0.5 + W * 0.13 * lvl},${H * 0.5}L${W * 0.5 + W * 0.33 * lvl},${H}H${W * 0.5 - W * 0.33 * lvl}Z" fill="#8a6a3e" opacity=".9"/><path d="M${W * 0.5 - W * 0.12 * lvl},${H * 0.5}L${W * 0.5 + W * 0.12 * lvl},${H * 0.5}L${W * 0.5 + W * 0.3 * lvl},${H}H${W * 0.5 - W * 0.3 * lvl}Z" fill="#b38b55" opacity=".85"/>`; for (let i = 0; i < 12; i++) { const f = ((t * 0.7 + i / 12) % 1), y = lerp(H * 0.52, H, f), hw = lerp(W * 0.1, W * 0.26, f) * lvl, x = W * 0.5 + (((i * 37) % 10) / 10 - 0.5) * 2 * hw; s += `<path d="M${x - 14 * (0.5 + f)},${y}q${10 * (0.5 + f)},-6 ${20 * (0.5 + f)},0" stroke="#efe0c0" stroke-width="${2 + f * 3}" fill="none" opacity="${lvl}"/>`; } }
    if (dk > 0.6) { const ck = cl((dk - 0.6) / 0.4); for (let i = 0; i < 8; i++) { let x = W * (0.42 + (i % 4) * 0.05), y = H * (0.62 + Math.floor(i / 4) * 0.18), d = `M${x},${y}`; for (let k = 0; k < 3; k++) { x += ((i * 7 + k * 13) % 11 - 5) * 5; y += 14; d += `L${x},${y}`; } s += `<path d="${d}" stroke="#8a7458" stroke-width="2.4" fill="none" opacity="${ck}"/>`; } }
    return s;
  };

  // ---------------- Falaj cross-section: p {tunnelAt, gwAt, flowAt, noEvapAt}
  X.falaj = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H; let s = '';
    const surf = (x) => lerp(H * 0.5, H * 0.56, x / W);
    // mountain
    s += P(`M-20,${H * 0.62}L-20,${H * 0.12}L${W * 0.08},${H * 0.06}L${W * 0.16},${H * 0.14}L${W * 0.24},${H * 0.1}L${W * 0.34},${H * 0.36}L${W * 0.4},${H * 0.5}L${W * 0.4},${H * 0.62}Z`, '#8d7a6a', 3.4);
    s += `<path d="M${W * 0.08},${H * 0.06}L${W * 0.12},${H * 0.2}L${W * 0.16},${H * 0.14}M${W * 0.24},${H * 0.1}L${W * 0.27},${H * 0.26}" stroke="#6f5e50" stroke-width="3" fill="none"/>`;
    // ground body
    s += `<path d="M${W * 0.38},${surf(W * 0.38)}L${W},${surf(W)}V${H}H-20V${H * 0.62}L${W * 0.4},${H * 0.62}Z" fill="#c79a62" stroke="${OL}" stroke-width="3"/>`;
    s += `<path d="M${W * 0.38},${surf(W * 0.38)}L${W},${surf(W)}" stroke="${COL.sand}" stroke-width="16"/><path d="M${W * 0.38},${surf(W * 0.38) - 8}L${W},${surf(W) - 8}" stroke="${OL}" stroke-width="3"/>`;
    s += `<rect x="-20" y="${H * 0.62}" width="${W * 0.42}" height="${H * 0.38}" fill="#a98563"/>`;
    // groundwater in the mountain foot
    const gk = p.gwAt != null ? cl((t - p.gwAt) / 0.8) : 1;
    s += `<path d="M-20,${H * 0.66}C${W * 0.1},${H * 0.62} ${W * 0.25},${H * 0.64} ${W * 0.36},${H * 0.68}L${W * 0.36},${H * 0.86}H-20Z" fill="${COL.water}" opacity="${0.85 * gk}" stroke="${OL}" stroke-width="2.4"/>`;
    if (p.gwAt != null && t > p.gwAt && t < p.gwAt + 3) s += `<path d="M-20,${H * 0.66}C${W * 0.1},${H * 0.62} ${W * 0.25},${H * 0.64} ${W * 0.36},${H * 0.68}L${W * 0.36},${H * 0.86}H-20Z" fill="none" stroke="#fff" stroke-width="${3 + 3 * Math.abs(Math.sin(t * 4))}"/>`;
    // tunnel (gentle slope up to the oasis)
    const tk = p.tunnelAt != null ? ez(cl((t - p.tunnelAt) / 2.2)) : 1;
    const tx0 = W * 0.3, ty0 = H * 0.74, tx1 = W * 0.84, ty1 = surf(W * 0.84) - 4;
    const ex = lerp(tx0, tx1, tk), ey = lerp(ty0, ty1, tk);
    s += `<path d="M${tx0},${ty0}L${ex},${ey}" stroke="${OL}" stroke-width="20" stroke-linecap="round"/><path d="M${tx0},${ty0}L${ex},${ey}" stroke="#5a4030" stroke-width="14" stroke-linecap="round"/>`;
    for (let i = 1; i < 7; i++) { const f = i / 7; if (f > tk) break; const x = lerp(tx0, tx1, f), y = lerp(ty0, ty1, f), sy = surf(x) - 8; s += `<path d="M${x},${sy}V${y}" stroke="${OL}" stroke-width="10"/><path d="M${x},${sy}V${y}" stroke="#5a4030" stroke-width="6"/>` + P(`M${x - 26},${sy + 2}C${x - 22},${sy - 16} ${x - 8},${sy - 14} ${x - 6},${sy}M${x + 6},${sy}C${x + 8},${sy - 14} ${x + 22},${sy - 16} ${x + 26},${sy + 2}`, '#d7b37a', 2.4); }
    // water flow in the tunnel
    const fk = p.flowAt != null ? cl((t - p.flowAt) / 0.5) : 0;
    if (fk > 0) s += `<path d="M${tx0},${ty0}L${ex},${ey}" stroke="${COL.water}" stroke-width="8" stroke-linecap="round" opacity="${fk}"/><path d="M${tx0},${ty0}L${ex},${ey}" stroke="#dff4ff" stroke-width="3" stroke-dasharray="10 16" stroke-dashoffset="${-t * 50}" opacity="${fk}"/>`;
    // oasis
    s += `<path d="M${tx1},${ty1}L${W + 10},${surf(W) - 6}" stroke="${COL.water}" stroke-width="${10 * fk + 0.01}" opacity="${fk}"/>`;
    for (const [fx, sc] of [[0.86, 0.5], [0.92, 0.6], [0.98, 0.45], [0.8, 0.42]]) s += `<g transform="translate(${W * fx},${surf(W * fx) - 6}) scale(${sc})">${X.animal.palm()}</g>`;
    s += `<rect x="${W * 0.78}" y="${surf(W * 0.8) - 8}" width="${W * 0.24}" height="10" fill="#6aa84f"/>`;
    // no-evaporation sign over the tunnel
    if (p.noEvapAt != null && t >= p.noEvapAt) { const k = bo(cl((t - p.noEvapAt) / 0.4)), x = W * 0.6, y = H * 0.3; s += `<g transform="translate(${x},${y}) scale(${k})"><g transform="translate(-60,0) scale(.7)">${X.ICON.sun()}</g><path d="M-20,10q-8,-12 0,-24q8,-12 0,-24M0,10q-8,-12 0,-24q8,-12 0,-24" stroke="${COL.waterL}" stroke-width="5" fill="none"/><g transform="translate(-10,-12) scale(.7)">${X.ICON.x()}</g></g>`; }
    return s;
  };
  // card: open channel (evaporates) vs tunnel (keeps water); p {kind}
  X.channelCard = (t, A, c, o) => {
    const p = o.p || {}; let s = `<rect x="0" y="230" width="300" height="170" fill="#c79a62"/><path d="M0,230H300" stroke="${OL}" stroke-width="3"/><rect x="0" y="222" width="300" height="10" fill="${COL.sand}"/>`;
    s += `<g transform="translate(70,80) scale(.9)">${X.ICON.sun()}</g>`;
    if (p.kind === 'open') { s += `<rect x="20" y="214" width="260" height="18" fill="${COL.water}" stroke="${OL}" stroke-width="2.4"/>`; for (let i = 0; i < 4; i++) { const f = (t * 0.8 + i / 4) % 1, x = 60 + i * 60, y = 205 - f * 90; s += `<path d="M${x},${y}q-8,-10 0,-20q8,-10 0,-20" stroke="${COL.danger}" stroke-width="5" fill="none" opacity="${Math.sin(f * Math.PI)}"/>`; } }
    else { s += `<path d="M20,300H280" stroke="${OL}" stroke-width="18" stroke-linecap="round"/><path d="M20,300H280" stroke="${COL.water}" stroke-width="11" stroke-linecap="round"/><path d="M20,300H280" stroke="#dff4ff" stroke-width="3" stroke-dasharray="10 14" stroke-dashoffset="${-t * 40}"/>` + `<g transform="translate(200,140) scale(.9)">${X.ICON.check()}</g>`; }
    return s;
  };
  // trench being dug (Iron Age): p {}
  X.trench = (t, A, c, o) => { const W = c.W, H = c.H, y = H * 0.82; let s = P(`M${W * 0.05},${y}L${W * 0.12},${y + 60}H${W * 0.88}L${W * 0.95},${y}Z`, '#7a5a3a', 3) + `<path d="M${W * 0.12},${y + 46}H${W * 0.88}" stroke="${COL.water}" stroke-width="10" opacity=".9"/>`; for (let i = 0; i < 14; i++) s += `<ellipse cx="${W * (0.08 + i * 0.065)}" cy="${y - 4}" rx="22" ry="10" fill="#b8a48a" stroke="${OL}" stroke-width="2"/>`; for (let i = 0; i < 6; i++) s += P(`M${W * (0.1 + i * 0.16) - 40},${y - 6}C${W * (0.1 + i * 0.16) - 30},${y - 40} ${W * (0.1 + i * 0.16) + 30},${y - 40} ${W * (0.1 + i * 0.16) + 40},${y - 6}Z`, '#c9a26a', 2.4); return s; };
  // irrigation channel with flowing water (palm garden foreground)
  X.channel = (t, A, c, o) => { const W = c.W, H = c.H, y = H * (o.p && o.p.y || 0.86); return R(-10, y - 18, W + 20, 36, '#b5a38a', 3) + `<rect x="-10" y="${y - 10}" width="${W + 20}" height="20" fill="${COL.water}"/><path d="M-10,${y}H${W + 10}" stroke="#dff4ff" stroke-width="3" stroke-dasharray="20 18" stroke-dashoffset="${-t * 60}"/>`; };
  // spring / water hole that appears: p {x,y,r,at}
  X.spring = (t, A, c, o) => { const p = o.p || {}, W = c.W, H = c.H, k = ez(cl(t / 0.8)), x = W * p.x, y = H * p.y, r = (p.r || 90) * k; let s = `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.28}" fill="${p.color || COL.water}" stroke="${OL}" stroke-width="3"/>`; for (let i = 0; i < 2; i++) { const f = (t * 0.6 + i * 0.5) % 1; s += `<ellipse cx="${x}" cy="${y}" rx="${r * 0.8 * f}" ry="${r * 0.22 * f}" fill="none" stroke="#dff4ff" stroke-width="2.5" opacity="${1 - f}"/>`; } return s; };
  // hole dug in the sand, water seeps in: p {x, y, fillAt}
  X.hole = (t, A, c, o) => { const p = o.p || {}, W = c.W, H = c.H, x = W * p.x, y = H * p.y, f = p.fillAt != null ? ez(cl((t - p.fillAt) / 2)) : 0; return P(`M${x - 130},${y}C${x - 120},${y - 30} ${x - 70},${y - 34} ${x - 60},${y - 6}Z`, '#e8c784', 2.4) + `<ellipse cx="${x}" cy="${y}" rx="80" ry="22" fill="#8a6a3e" stroke="${OL}" stroke-width="3"/>` + (f > 0 ? `<ellipse cx="${x}" cy="${y + 4}" rx="${66 * f}" ry="${15 * f}" fill="${mix(COL.water, '#9fb0a0', 0.35)}"/>` : ''); };
  // card: brackish glass; p {}
  X.brackCard = (t, A, c, o) => `<g transform="translate(150,300) scale(3)">${X.glassSvg(0.7)}</g>` + [[120, 190], [170, 210], [140, 240], [185, 170], [130, 150]].map(([x, y], i) => `<rect x="${x}" y="${y + Math.sin(t * 2 + i) * 4}" width="12" height="12" fill="#fff" stroke="#9aa3ad" stroke-width="2" transform="rotate(25 ${x} ${y})"/>`).join('') + T(150, 70, '+ Salz', 40, '#6b7680', 'middle', 'none', 0);
  // dhow (lateen sail boat), person units
  X.dhowSvg = (sail = '#f4ead6') => P('M-200,-40C-120,6 120,6 200,-60L180,-40C120,-10 -120,-10 -190,-30Z', '#8a5a32', 3) + `<path d="M-180,-34H170" stroke="#6b4423" stroke-width="3"/><path d="M-10,-30V-260" stroke="${OL}" stroke-width="7"/><path d="M-150,-90L120,-290" stroke="${OL}" stroke-width="6"/>` + P('M-140,-100L110,-280L60,-60Z', sail, 3);
  X.boat = (t, A, c, o) => `<g transform="translate(0,${Math.sin(t * 1.4 + (o.ph || 0)) * 6}) rotate(${Math.sin(t * 1.1 + (o.ph || 0)) * 2})">${X.dhowSvg(o.sail)}</g>`;
  // tools / held items (person units, used via weapon svg)
  X.HOLD = {
    pick: `<g transform="rotate(-30)"><rect x="-4" y="-110" width="8" height="120" fill="#8a5a32" stroke="${OL}" stroke-width="2.4"/><path d="M-40,-112C-20,-126 20,-126 40,-112L36,-104C16,-114 -16,-114 -36,-104Z" fill="#b87333" stroke="${OL}" stroke-width="2.4"/></g>`,
    basket: `<g transform="translate(0,6)"><path d="M-34,-40H34L26,20H-26Z" fill="#c99a5b" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><path d="M-30,-20H30M-28,0H28" stroke="#8a6a3e" stroke-width="3"/><path d="M-30,-40C-30,-70 30,-70 30,-40" fill="none" stroke="${OL}" stroke-width="4"/></g>`,
    spade: `<g transform="rotate(-15)"><rect x="-4" y="-130" width="8" height="130" fill="#8a5a32" stroke="${OL}" stroke-width="2.4"/><path d="M-18,0H18L14,40C6,52 -6,52 -14,40Z" fill="#9aa3ad" stroke="${OL}" stroke-width="2.4"/></g>`,
    fish: `<g transform="translate(14,10) rotate(80) scale(.55)">${X.animal.fish(0, false, '#9fb7c9')}</g>`,
    rope: `<path d="M0,0C10,40 -6,90 4,140" stroke="#c9a46a" stroke-width="5" fill="none"/><path d="M-14,140H22L18,170H-10Z" fill="#8d8d8d" stroke="${OL}" stroke-width="2.6"/>`,
    phone: `<g transform="translate(4,-20)">${R(-12, -22, 24, 44, '#2b2b2b', 2.4, 'rx="5"')}<rect x="-9" y="-18" width="18" height="34" fill="#8fd6ff"/></g>`,
    dagger: `<g transform="rotate(10)"><path d="M-4,-8C-12,20 -4,40 12,48C4,30 6,14 4,-8Z" fill="#c9a24a" stroke="${OL}" stroke-width="2.4"/></g>`,
    jerry: `<g transform="translate(0,20)">${R(-20, -30, 40, 50, '#d9534f', 2.4, 'rx="5"')}${R(-6, -40, 12, 10, '#b03a36', 2)}</g>`,
  };
  X.held = (k) => X.HOLD[k] || '';
})();
(function () { const X = window.X; X.datePalm = (t) => `<g>${X.animal.palm(1)}</g>` + [[-30, -214], [26, -210], [0, -206]].map(([x, y]) => `<g fill="#c46a2b" stroke="#3a2a20" stroke-width="2">${[0, 1, 2, 3, 4].map((k) => `<circle cx="${x + (k % 3 - 1) * 7}" cy="${y + Math.floor(k / 3) * 9 + 10}" r="5"/>`).join('')}</g>`).join(''); })();
// ===================================================================== Kapitel 4 drawings
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  // oil derrick with gusher: p {x, y (ground), s, gushAt}
  X.gusher = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x || 0.5), y = H * (p.y || 0.8), s = p.s || 1;
    let g = `<g transform="translate(${x},${y}) scale(${s})"><g fill="none" stroke="${OL}" stroke-width="7" stroke-linejoin="round"><path d="M-90,0L-18,-380H18L90,0"/>` + [-300, -220, -140, -60].map((yy) => { const w = 18 + (yy + 380) / 380 * 72; return `<path d="M${-w},${yy}H${w}"/>`; }).join('') + `<path d="M-74,-80L56,-220M74,-80L-56,-220M-60,-140L40,-300M60,-140L-40,-300"/></g><g fill="none" stroke="#7a6a5a" stroke-width="3.5"><path d="M-90,0L-18,-380H18L90,0"/></g>` + R(-30, -400, 60, 22, '#7a6a5a', 3) + R(-120, -10, 240, 14, '#5d4a3a', 3);
    const k = p.gushAt != null ? cl((t - p.gushAt) / 0.8) : 0;
    if (k > 0) {
      const hgt = 380 * ez(k);
      g += `<path d="M-14,-400C-20,${-400 - hgt * 0.5} -10,${-400 - hgt} 0,${-400 - hgt}C10,${-400 - hgt} 20,${-400 - hgt * 0.5} 14,-400Z" fill="${COL.oil}" stroke="${OL}" stroke-width="3"/>`;
      for (let i = 0; i < 26; i++) {
        const ph = ((t - p.gushAt) * 0.9 + i / 26) % 1, side = i % 2 ? 1 : -1, sp = 60 + (i * 37 % 140);
        if (t - p.gushAt < ph) continue;
        const dx = side * sp * ph * 2.2, dy = -400 - hgt + ph * ph * 700 - ph * 200;
        g += `<ellipse cx="${dx}" cy="${dy}" rx="${10 + i % 4 * 3}" ry="${14 + i % 3 * 3}" fill="${COL.oil}"/>`;
      }
      g += `<ellipse cx="0" cy="2" rx="${220 * ez(cl((t - p.gushAt) / 3))}" ry="22" fill="${COL.oil}" opacity=".85"/>`;
    }
    return g + '</g>';
  };
  // treasure chest: p {x,y,s,openAt}
  X.chest = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.8), s = (p.s || 1) * bo(seg(t, 0, 0.4));
    const op = p.openAt != null ? ez(cl((t - p.openAt) / 0.6)) : 0;
    let g = `<g transform="translate(${x},${y}) scale(${s})">` + R(-110, -120, 220, 120, '#8a5a32', 4, 'rx="8"') + R(-110, -70, 220, 16, '#d4a72c', 3) + R(-20, -86, 40, 44, '#d4a72c', 3, 'rx="5"') + `<circle cx="0" cy="-64" r="6" fill="${OL}"/>`;
    if (op > 0) {
      for (let i = 0; i < 18; i++) g += `<ellipse cx="${-90 + (i * 47 % 180)}" cy="${-122 - (i % 3) * 14 * op}" rx="16" ry="9" fill="#f2c230" stroke="${OL}" stroke-width="2.4"/>`;
      for (let i = 0; i < 6; i++) { const a = t * 2 + i; g += `<path d="M${-80 + i * 32},${-170 - 30 * op + Math.sin(a) * 8}l6,-14l6,14l-6,14z" fill="#fff" opacity="${0.5 + 0.5 * Math.sin(a * 2)}"/>`; }
    }
    g += `<g transform="translate(0,-120) rotate(${-op * 70} -110 0)">` + P('M-110,0C-110,-60 110,-60 110,0Z', '#9a6a3a', 4) + `<path d="M-110,-4H110" stroke="#d4a72c" stroke-width="10"/></g>`;
    return g + '</g>';
  };
  // balance scale: oil barrel vs water drop, p {x,y,s, tilt (deg, swings to 0)}
  X.balance = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.8), s = (p.s || 1) * bo(seg(t, 0, 0.45));
    const a = (p.tilt || 12) * Math.cos(t * 2.2) * Math.exp(-t * 0.7);
    const arm = 200, ca = Math.cos(a * Math.PI / 180), sa = Math.sin(a * Math.PI / 180);
    const pan = (sx, inner) => { const px = sx * arm * ca, py = -360 + sx * arm * sa; return `<path d="M${px},${py}L${px - 70},${py + 120}M${px},${py}L${px + 70},${py + 120}" stroke="${OL}" stroke-width="3"/>` + P(`M${px - 90},${py + 120}H${px + 90}C${px + 80},${py + 150} ${px - 80},${py + 150} ${px - 90},${py + 120}Z`, '#d4a72c', 3) + `<g transform="translate(${px},${py + 118})">${inner}</g>`; };
    const barrel = R(-38, -100, 76, 100, '#2b2b2b', 3, 'rx="8"') + `<path d="M-38,-66H38M-38,-34H38" stroke="#555" stroke-width="5"/>` + T(0, -42, 'ÖL', 26, '#f2c230', 'middle', 'none', 0);
    const drop = `<g transform="translate(0,-58) scale(1.2)">${X.ICON.drop()}</g>`;
    return `<g transform="translate(${x},${y}) scale(${s})">` + P('M-70,0H70L40,-24H-40Z', '#8a5a32', 3) + R(-9, -362, 18, 340, '#b98a3e', 3) + `<g transform="rotate(${a} 0 -360)">${R(-arm - 10, -370, 2 * arm + 20, 20, '#d4a72c', 3, 'rx="8"')}</g>` + Cc(0, -360, 14, '#f2c230', 3) + pan(-1, barrel) + pan(1, drop) + '</g>';
  };
  // ship moving along a map path: p {path:[[lon,lat]...], dur, s}
  X.mapShip = (t, A, c, o) => {
    const p = o.p || {}, pts = p.path.map(c.toScreen); let L = 0; const d = [];
    for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); d.push(l); L += l; }
    const k = ez(cl(t / (p.dur || 4))); let want = k * L, i = 0; while (i < d.length - 1 && want > d[i]) { want -= d[i]; i++; }
    const f = d[i] ? want / d[i] : 0, x = lerp(pts[i][0], pts[i + 1][0], f), y = lerp(pts[i][1], pts[i + 1][1], f), dir = pts[i + 1][0] < pts[i][0] ? -1 : 1;
    let trail = `M${pts[0][0]},${pts[0][1]}`; for (let j = 1; j <= i; j++) trail += `L${pts[j][0]},${pts[j][1]}`; trail += `L${x},${y}`;
    const sc = (p.s || 0.3) * (c.u || 1);
    return `<path d="${trail}" fill="none" stroke="#fff" stroke-width="${5 * (c.u || 1)}" stroke-dasharray="${14 * (c.u || 1)} ${10 * (c.u || 1)}" opacity=".9"/>` +
      `<g transform="translate(${x},${y + Math.sin(t * 3) * 2}) scale(${sc * dir},${sc})">` + P('M-120,-20H120L90,30H-90Z', '#5a6b7a', 3) + R(-60, -70, 80, 50, '#e9eef3', 3) + R(30, -100, 26, 80, '#c0392b', 3) + R(-110, -40, 50, 20, '#8a5a32', 2.4) + '</g>';
  };
  // 1962 desalination plant on the beach: p {x, y, s, heatAt, runAt, fixAt}
  X.plant62 = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.84), s = p.s || 1;
    const heat = p.heatAt != null && t > p.heatAt && (p.runAt == null || t < p.runAt) ? 1 : 0, run = p.runAt != null ? cl((t - p.runAt) / 0.6) : 0;
    let g = `<g transform="translate(${x},${y}) scale(${s})">`;
    g += R(-260, -220, 300, 220, '#d7d2c4', 4) + `<path d="M-270,-220H50L20,-250H-240Z" fill="#9aa3ad" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>` + R(-220, -170, 60, 50, '#bfe3ff', 3) + R(-130, -170, 60, 50, '#bfe3ff', 3) + R(-40, -120, 50, 120, '#8a5a32', 3);
    g += R(-200, -380, 40, 160, '#b3aca0', 3) + `<path d="M-200,-370H-160" stroke="#c0392b" stroke-width="10"/>`;
    for (let i = 0; i < 4; i++) { const f = ((t * 0.35) + i / 4) % 1; g += `<circle cx="${-180 + Math.sin(f * 6 + i) * 14 + f * 50}" cy="${-390 - f * 160}" r="${20 + f * 30}" fill="${heat ? '#6b6b6b' : '#ffffff'}" opacity="${(1 - f) * 0.75}"/>`; }
    // tank + pipes
    g += R(90, -200, 130, 200, '#c9d3dc', 4, 'rx="14"') + `<path d="M40,-80H90" stroke="${OL}" stroke-width="16"/><path d="M40,-80H90" stroke="#9aa3ad" stroke-width="10"/>`;
    const lvl = run * 160; if (lvl > 0) g += `<rect x="96" y="${-6 - lvl}" width="118" height="${lvl}" fill="${COL.water}" opacity=".9"/>`;
    g += R(90, -200, 130, 200, 'none', 4, 'rx="14"') + T(155, -100, 'H₂O', 30, run > 0.5 ? '#fff' : '#6b7680', 'middle', 'none', 0);
    // intake pipe to the sea (left)
    g += `<path d="M-260,-40H-${700}" stroke="${OL}" stroke-width="20"/><path d="M-260,-40H-700" stroke="#7d8894" stroke-width="13"/>`;
    if (run > 0) g += `<path d="M-700,-40H-260" stroke="${COL.waterL}" stroke-width="5" stroke-dasharray="18 16" stroke-dashoffset="${-t * 80}"/>`;
    if (heat) { g += `<g transform="translate(-110,-300)">${X.ICON.warning()}</g>`; for (let i = 0; i < 5; i++) g += `<path d="M${-240 + i * 60},${-250 - ((t * 60 + i * 30) % 60)}c10,-10 -10,-20 0,-30" stroke="#e0483e" stroke-width="4" fill="none" opacity=".8"/>`; }
    if (run > 0) g += `<circle cx="0" cy="-200" r="14" fill="#4caf50" stroke="${OL}" stroke-width="3" opacity="${run}"/>`;
    return g + '</g>';
  };
  // Qasr al-Hosn fort: p {x,y,s}
  X.fort = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.7), s = p.s || 1, wall = '#ece3d0';
    const crenel = (x0, x1, yy) => { let d = ''; for (let xx = x0; xx < x1 - 10; xx += 26) d += R(xx, yy - 16, 14, 16, wall, 2.4); return d; };
    let g = `<g transform="translate(${x},${y}) scale(${s})">`;
    g += R(-260, -170, 520, 170, wall, 4) + crenel(-260, 260, -170);
    g += R(160, -300, 110, 300, wall, 4) + crenel(160, 270, -300) + R(195, -250, 18, 36, '#5d4a3a', 2) + R(195, -170, 18, 36, '#5d4a3a', 2);
    g += P('M-300,0V-260C-300,-290 -200,-290 -200,-260V0Z', wall, 4) + crenel(-300, -200, -270);
    g += P('M-40,0V-90C-40,-130 40,-130 40,-90V0Z', '#8a5a32', 3.4) + [-150, 90].map((xx) => R(xx, -120, 16, 30, '#5d4a3a', 2)).join('');
    g += `<path d="M-250,0V-270" stroke="${OL}" stroke-width="4"/>` + `<g transform="translate(-250,-370)">${X.flagShape ? X.flagShape('trucial', 120, 70, t) : ''}</g>`;
    return g + '</g>';
  };
  // oil price chart: p {at0, jump1, jump2}
  X.priceChart = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x0 = W * 0.14, x1 = W * 0.88, y0 = H * 0.82, y1 = H * 0.2;
    const yr = (y) => x0 + (y - 1965) / (1985 - 1965) * (x1 - x0), pr = (v) => y0 - v / 40 * (y0 - y1);
    const data = [[1965, 1.8], [1970, 1.8], [1972, 2.5], [1973, 3.3], [1974, 11.6], [1975, 11.5], [1978, 13], [1979, 30], [1980, 36], [1981, 34], [1983, 29], [1985, 27]];
    let g = R(x0 - 60, y1 - 60, x1 - x0 + 120, y0 - y1 + 150, '#fbf6ea', 4, 'rx="18"');
    g += `<path d="M${x0},${y1 - 10}V${y0}H${x1 + 10}" stroke="${OL}" stroke-width="5" fill="none"/>`;
    for (const yv of [1965, 1970, 1975, 1980, 1985]) g += T(yr(yv), y0 + 44, yv, 30, OL, 'middle', 'none', 0);
    for (const v of [10, 20, 30, 40]) g += `<path d="M${x0},${pr(v)}H${x1}" stroke="#d8ccb0" stroke-width="2" stroke-dasharray="8 8"/>` + T(x0 - 14, pr(v) + 10, v + ' $', 26, '#6b5a4a', 'end', 'none', 0);
    g += T(x0 + 10, y1 - 20, 'Ölpreis pro Barrel', 34, OL, 'start', 'none', 0);
    const k = ez(cl(t / (p.dur || 5))), xe = lerp(1965, 1985, k);
    let d = ''; for (let i = 0; i < data.length; i++) { const [yv, v] = data[i]; if (yv > xe) { const [py, pv] = data[i - 1]; const f = (xe - py) / (yv - py); d += `L${yr(xe)},${pr(lerp(pv, v, f))}`; break; } d += (i ? 'L' : 'M') + yr(yv) + ',' + pr(v); }
    g += `<path d="${d}" stroke="${OL}" stroke-width="13" fill="none" stroke-linejoin="round"/><path d="${d}" stroke="${COL.danger}" stroke-width="8" fill="none" stroke-linejoin="round"/>`;
    if (xe > 1973.6) g += `<g opacity="${cl((xe - 1973.6) * 2)}"><path d="M${yr(1973.5)},${pr(5)}L${yr(1973.5) - 40},${pr(20)}" stroke="${OL}" stroke-width="3"/>` + T(yr(1973.5) - 50, pr(21), '1973', 40, COL.danger, 'middle', '#fff', 6) + `</g>`;
    return g;
  };
  // growing city (day): p {hz, growAt, dur, from}
  X.growCity = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * (p.hz || 0.72), r = A.rnd(p.seed || 5);
    const k = lerp(p.from || 0.05, 1, ez(cl((t - (p.growAt || 0)) / (p.dur || 5))));
    let g = ''; const pal = ['#8fa8c8', '#a7b9d1', '#7f97b8', '#b8c7da', '#9bb0cc'];
    const items = []; for (let x = 10; x < W - 40; x += 60 + r() * 60) items.push([x, 40 + r() * 60, 0.15 + r() * 0.5, r()]);
    items.forEach(([x, w, hf, rr], i) => {
      const order = ((i * 7) % items.length) / items.length, kk = cl((k - order * 0.6) / 0.4), h = 30 + H * hf * kk;
      if (kk <= 0) { g += R(x, hz - 30, w, 30, '#efe6d2', 2.4); return; }
      g += R(x, hz - h, w, h + 2, pal[i % pal.length], 2.6);
      for (let wy = hz - h + 14; wy < hz - 14; wy += 18) for (let wx = x + 8; wx < x + w - 8; wx += 14) g += `<rect x="${wx}" y="${wy}" width="6" height="9" fill="#e9f4ff" opacity=".8"/>`;
      if (rr > 0.7 && kk > 0.8) g += `<path d="M${x + w / 2},${hz - h}V${hz - h - 40}" stroke="${OL}" stroke-width="3"/><path d="M${x + w / 2},${hz - h - 40}H${x + w / 2 + 60}" stroke="#f2c230" stroke-width="5"/>`;
    });
    return g;
  };
})();
// ===================================================================== Kapitel 5 + 6 drawings
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  // modern RO plant (Taweelah): p {x,y,s, flame, pylons, outfall:{at}, glowAt, night}
  X.taweelah = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.8), s = p.s || 1;
    let g = `<g transform="translate(${x},${y}) scale(${s})">`;
    // long halls
    g += R(-520, -200, 600, 200, '#eef1f4', 4) + `<path d="M-530,-200H90L60,-236H-500Z" fill="#c9d3dc" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
    for (let i = 0; i < 9; i++) g += R(-500 + i * 64, -160, 44, 34, '#9fd8ff', 2.4);
    g += `<path d="M-520,-80H80" stroke="${COL.water}" stroke-width="12"/>`;
    for (let i = 0; i < 4; i++) g += R(-500 + i * 140, -60, 110, 60, '#d7dde3', 2.6) + `<path d="M${-500 + i * 140},-30H${-390 + i * 140}" stroke="#9aa3ad" stroke-width="4"/>`;
    // membrane racks (blue tubes)
    for (let i = 0; i < 6; i++) g += R(110 + i * 34, -150, 24, 150, '#5aa9e6', 2.4, 'rx="10"');
    // tanks
    for (let i = 0; i < 3; i++) g += R(330 + i * 120, -170, 100, 170, '#e9eef3', 4, 'rx="12"') + `<rect x="${336 + i * 120}" y="-110" width="88" height="104" fill="${COL.water}" opacity=".85"/>` + R(330 + i * 120, -170, 100, 170, 'none', 4, 'rx="12"');
    g += T(-210, -246, 'Umkehrosmose', 44, OL, 'middle', '#fff', 6);
    // intake from sea (left, below)
    g += `<path d="M-520,-20H-${900}" stroke="${OL}" stroke-width="22"/><path d="M-520,-20H-900" stroke="#7d8894" stroke-width="15"/><path d="M-900,-20H-520" stroke="${COL.waterL}" stroke-width="5" stroke-dasharray="20 16" stroke-dashoffset="${-t * 90}"/>`;
    if (p.flame != null && t >= p.flame) { const k = bo(seg(t, p.flame, 0.4)); g += R(-30, -330, 60, 100, '#b3aca0', 3) + `<g transform="translate(0,-380) scale(${1.1 * k})">${X.ICON.flame()}</g>` + T(0, -450, 'Gas', 44, OL, 'middle', '#fff', 6); }
    if (p.pylons) { const k = cl((t - p.pylons) / 0.5); for (let i = 0; i < 3; i++) g += `<g transform="translate(${620 + i * 180},${-170 - i * 10}) scale(${1.8 * k})">${X.ICON.pylon()}</g>`; if (k > 0) g += `<path d="M580,-250Q660,-220 760,-250T940,-260T1140,-270" stroke="${OL}" stroke-width="3" fill="none" opacity="${k}"/>`; }
    if (p.outfall) {
      const k = cl((t - p.outfall.at) / 2.5);
      g += `<path d="M80,-10H${520}V60H${980}" stroke="${OL}" stroke-width="22" fill="none"/><path d="M80,-10H520V60H980" stroke="#aab4be" stroke-width="15" fill="none"/>`;
      if (k > 0) { g += `<ellipse cx="${1000 + 140 * k}" cy="120" rx="${60 + 260 * k}" ry="${30 + 70 * k}" fill="#f2f4f6" opacity=".85" stroke="#c9d0d6" stroke-width="3"/>`; const r = A.rnd(5); for (let i = 0; i < 26; i++) { const xx = 980 + r() * 360 * k, yy = 80 + r() * 90 * k; g += `<rect x="${xx}" y="${yy}" width="9" height="9" fill="#fff" stroke="#9aa3ad" stroke-width="1.5" transform="rotate(25 ${xx} ${yy})"/>`; } }
    }
    return g + '</g>';
  };
  // membrane concept: p {pushAt}
  X.membrane = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, mx = W * 0.56, top = H * 0.24, bot = H * 0.86;
    const push = ez(cl((t - (p.pushAt || 0)) / 1.2));
    let g = R(W * 0.06, top, W * 0.88, bot - top, '#e8f4fb', 4, 'rx="20"');
    g += `<rect x="${W * 0.06 + 4}" y="${top + 60}" width="${mx - W * 0.06 - 4}" height="${bot - top - 64}" fill="${mix(COL.water, '#c9d0d6', 0.3)}" opacity=".9"/><rect x="${mx}" y="${top + 60}" width="${W * 0.94 - mx - 4}" height="${bot - top - 64}" fill="${COL.water}" opacity="${0.3 + 0.6 * push}"/>`;
    // piston
    const px = lerp(W * 0.1, W * 0.18, push);
    g += R(px - 30, top + 64, 30, bot - top - 72, '#9aa3ad', 3) + `<path d="M${px - 30},${(top + bot) / 2 + 30}H${W * 0.02}" stroke="${OL}" stroke-width="16"/>`;
    for (let i = 0; i < 3; i++) g += `<path d="M${px + 20 + i * 60 + (t * 60 % 60)},${(top + bot) / 2 + 30}l30,0m-12,-14l14,14l-14,14" stroke="#c0392b" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>`;
    // membrane
    g += `<path d="M${mx},${top + 60}V${bot - 4}" stroke="${OL}" stroke-width="12" stroke-dasharray="14 10"/><path d="M${mx},${top + 60}V${bot - 4}" stroke="#f2c230" stroke-width="6" stroke-dasharray="14 10"/>`;
    // salt grains (stop at membrane) & drops (go through)
    const r = A.rnd(8);
    for (let i = 0; i < 26; i++) {
      const y0 = lerp(top + 90, bot - 30, r()), x0 = lerp(W * 0.22, mx - 70, r()), sp = 0.4 + r() * 0.6;
      const xs = Math.min(mx - 18, x0 + push * 300 * sp + Math.sin(t * 2 + i) * 6);
      g += `<rect x="${xs}" y="${y0}" width="18" height="18" fill="#fff" stroke="#8d97a1" stroke-width="2.4" transform="rotate(25 ${xs} ${y0})"/>`;
    }
    for (let i = 0; i < 16; i++) {
      const y0 = lerp(top + 100, bot - 40, r()), ph = r(), f = ((t * 0.25 + ph) % 1);
      const xs = push > 0.2 ? lerp(W * 0.24, W * 0.9, f) : lerp(W * 0.24, mx - 60, ph);
      g += `<g transform="translate(${xs},${y0}) scale(.36)">${X.ICON.drop()}</g>`;
    }
    g += T(W * 0.32, top + 46, 'Meerwasser', 44, OL, 'middle', 'none', 0) + T(mx, top + 46, 'Membran', 40, '#b8860b', 'middle', 'none', 0) + T(W * 0.78, top + 46, 'Süßwasser', 44, '#1565c0', 'middle', 'none', 0);
    return g;
  };
  // water share bars (card space 300x400): p {at:[a,b,c]}
  X.shareCard = (t, A, c, o) => {
    const p = o.p || {}, at = p.at || [0, 1, 2];
    const rows = [['Grundwasser', 46, '#8b6a48', 'tractor', '~46 %'], ['Entsalzung', 42, COL.water, 'faucet', '~42 %'], ['Abwasser', 12, '#4caf50', 'park', 'Rest']];
    let g = '';
    rows.forEach(([n, v, col, ic, lab], i) => {
      const k = ez(cl((t - at[i]) / 0.8)); const y = 50 + i * 120;
      g += `<g opacity="${cl((t - at[i]) * 4)}"><g transform="translate(36,${y + 40}) scale(.42)">${X.ICON[ic]()}</g>` + T(80, y + 18, n, 26, OL, 'start', 'none', 0) + R(80, y + 32, 190 * v / 46 * k, 40, col, 2.6, 'rx="6"') + T(86 + 190 * v / 46 * k, y + 98, lab, 28, OL, 'end', 'none', 0) + '</g>';
    });
    return g;
  };
  // drops per litre card (card space): p {l, per, at}
  X.litreCard = (t, A, c, o) => {
    const p = o.p || {}, n = Math.round(p.l / (p.per || 25)); let g = '';
    for (let i = 0; i < n; i++) { const k = bo(seg(t, (p.at || 0) + i * 0.06, 0.3)); g += `<g transform="translate(${50 + (i % 5) * 50},${360 - Math.floor(i / 5) * 62}) scale(${0.42 * k})">${X.ICON.drop()}</g>`; }
    return g;
  };
  // sprinklers on grass / field: p {n, y}
  X.sprinklers = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, y = H * (p.y || 0.82), n = p.n || 4; let g = '';
    for (let i = 0; i < n; i++) { const x = W * (0.12 + i * 0.76 / Math.max(1, n - 1)); g += R(x - 6, y - 30, 12, 30, '#7d8894', 2.4); for (let j = 0; j < 7; j++) { const a = -Math.PI / 2 + (j - 3) * 0.32 + Math.sin(t * 2 + i) * 0.15; const L = 140 + 20 * Math.sin(t * 5 + j); g += `<path d="M${x},${y - 30}Q${x + Math.cos(a) * L * 0.6},${y - 30 + Math.sin(a) * L * 0.9} ${x + Math.cos(a) * L},${y - 10}" stroke="${COL.waterL}" stroke-width="4" fill="none" stroke-dasharray="8 8" stroke-dashoffset="${-t * 60}" opacity=".9"/>`; } }
    return g;
  };
  // kitchen sink with faucet & glass filling: p {x,y,s,fillAt}
  X.sink = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.6), y = c.H * (p.y || 0.7), s = p.s || 1, k = ez(cl((t - (p.fillAt || 0)) / 2.5));
    return `<g transform="translate(${x},${y}) scale(${s})">` + R(-260, 0, 520, 60, '#d7c4a3', 4) + R(-160, 0, 320, 34, '#c9d3dc', 3, 'rx="8"') + `<path d="M120,0V-170H20V-140" stroke="${OL}" stroke-width="22" fill="none" stroke-linejoin="round"/><path d="M120,0V-170H20V-140" stroke="#c9d3dc" stroke-width="15" fill="none" stroke-linejoin="round"/>` + R(100, -60, 50, 22, '#8d99a5', 2.6) +
      `<path d="M20,-136V${-80}" stroke="${COL.water}" stroke-width="10" stroke-linecap="round"/>` + `<g transform="translate(20,0) scale(2.4)">${X.glassSvg(k)}</g>` + '</g>';
  };
  // gas trade arrows on a map: p {flipAt}
})();
// ===================================================================== Kapitel 7 + Finale drawings
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  const CL = [[-120, 20, 70], [-40, -20, 90], [60, -10, 80], [130, 30, 60], [0, 40, 80]];
  const cloud = (x, y, s, col = '#f4f6f8') => `<g transform="translate(${x},${y}) scale(${s})">` + CL.map(([a, b, r]) => `<circle cx="${a}" cy="${b}" r="${r + 3.5}" fill="${OL}"/>`).join('') + `<rect x="-194" y="16" width="394" height="94" rx="47" fill="${OL}"/>` + CL.map(([a, b, r]) => `<circle cx="${a}" cy="${b}" r="${r}" fill="${col}"/>`).join('') + `<rect x="-190" y="20" width="386" height="86" rx="43" fill="${col}"/></g>`;
  X.cloudSvg = cloud;
  // King-Air-style twin turboprop, side view, facing right (~520 wide)
  X.kingAir = (t) => {
    const pr = Math.sin(t * 60) * 30;
    return P('M-260,-10C-250,-40 -150,-52 120,-50C200,-48 250,-30 262,-6C250,16 200,20 120,22C-100,24 -240,20 -260,-10Z', '#f4f6f8', 4) +
      `<path d="M-250,-6H250" stroke="#c0392b" stroke-width="7"/>` + P('M-250,-14L-300,-110H-250L-200,-30Z', '#f4f6f8', 4) + P('M-300,-112H-210L-214,-96H-296Z', '#f4f6f8', 3) +
      [-40, 0, 40, 80, 120].map((x) => R(x, -38, 24, 16, '#8fd6ff', 2.4, 'rx="5"')).join('') + P('M190,-44C210,-44 236,-30 244,-16H190Z', '#8fd6ff', 3) +
      P('M-40,8L60,8L90,60L40,60Z', '#d9dee3', 3) + R(40, -8, 90, 30, '#c9d0d6', 3, 'rx="12"') + `<ellipse cx="134" cy="7" rx="8" ry="${Math.abs(pr) + 6}" fill="#555" opacity=".55"/>` +
      `<g>${R(-10, 30, 70, 14, '#8d8d8d', 2.4, 'rx="5"')}</g>`; // flare rack under wing
  };
  // plane flying through cloud firing flares: p {x0,x1,y,dur,flareAt,s, cloudX}
  X.seedPlane = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, k = cl(t / (p.dur || 6)), x = lerp(W * (p.x0 ?? -0.2), W * (p.x1 ?? 1.2), k), y = H * (p.y || 0.48) + Math.sin(t * 1.6) * 8, s = p.s || 0.7;
    let g = '';
    if (p.flareAt != null && t > p.flareAt) {
      for (let i = 0; i < 10; i++) { const t0 = p.flareAt + i * 0.35; if (t < t0) continue; const age = t - t0; const fx = lerp(W * (p.x0 ?? -0.2), W * (p.x1 ?? 1.2), cl(t0 / (p.dur || 6))) + 20 * s; const fy = y + 40 * s + age * 40; g += `<path d="M${fx},${fy - 60}L${fx - age * 30},${fy}" stroke="#ffcf6b" stroke-width="5" opacity="${cl(1 - age / 3)}"/><circle cx="${fx - age * 30}" cy="${fy}" r="${9 + 4 * Math.sin(age * 20)}" fill="#fff6c9" stroke="#ff9f1a" stroke-width="3" opacity="${cl(1 - age / 3)}"/>`; for (let j = 0; j < 5; j++) g += `<rect x="${fx - age * 30 - 30 + j * 14}" y="${fy + 10 + j * 6 * age}" width="6" height="6" fill="#fff" stroke="#9aa3ad" stroke-width="1" opacity="${cl(1 - age / 3)}"/>`; }
    }
    return g + `<g transform="translate(${x},${y}) scale(${s})">${X.kingAir(t)}</g>`;
  };
  // big clouds layer: p {n, y, dark}
  X.clouds = (t, A, c, o) => { const p = o.p || {}, W = c.W, H = c.H, col = p.dark ? '#8e99a6' : '#f4f6f8'; return (p.list || [[0.2, 0.36, 1.4], [0.6, 0.3, 1.8], [0.95, 0.4, 1.3]]).map(([x, y, s], i) => cloud(W * x + Math.sin(t * 0.3 + i) * 10, H * y, s, col)).join(''); };
  // droplet growth around salt grain: p {growAt, fallAt}
  X.seedDrop = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, cx = W * 0.5, g0 = p.growAt || 0, k = ez(cl((t - g0) / 3)), fall = p.fallAt != null ? Math.max(0, t - p.fallAt) : 0;
    let g = cloud(W * 0.5, H * 0.26, 2.6, '#e9eef3');
    const cy = H * 0.42 + fall * fall * 260;
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + t * 0.4, ph = ((t - g0) * 0.5 + i / 14) % 1; if (t < g0 || k > 0.95) continue; const rr = lerp(260, 60, ph); g += `<g transform="translate(${cx + Math.cos(a) * rr},${cy + Math.sin(a) * rr}) scale(.18)">${X.ICON.drop(COL.waterL)}</g>`; }
    const dr = lerp(0.2, 1.5, k);
    g += `<g transform="translate(${cx},${cy}) scale(${dr})">${X.ICON.drop()}</g>`;
    g += `<rect x="${cx - 12}" y="${cy - 4}" width="22" height="22" fill="#fff" stroke="#6b7680" stroke-width="3" transform="rotate(25 ${cx} ${cy + 6})" opacity="${1 - k * 0.6}"/>`;
    if (t < g0 + 0.8) g += T(cx + 60, cy - 30, 'Salzkorn', 40, OL, 'start', '#fff', 6);
    return g;
  };
  // flooded street: p {riseAt, x0}
  X.flood = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, k = ez(cl((t - (p.riseAt || 0)) / 1.8)), wy = lerp(H * 1.02, H * 0.74, k);
    let g = '';
    const car = (x, col, ph) => { const yy = wy - 14 + Math.sin(t * 1.5 + ph) * 6; return `<g transform="translate(${x + Math.sin(t * 0.4 + ph) * 20},${yy}) rotate(${Math.sin(t * 1.2 + ph) * 5})">` + P('M-90,0V-36L-60,-40L-36,-74H40L66,-40L90,-34V0Z', col, 3.4) + R(-28, -66, 30, 24, '#bfe3ff', 2.4) + R(10, -66, 26, 24, '#bfe3ff', 2.4) + '</g>'; };
    g += car(W * 0.18, '#e0483e', 0) + car(W * 0.5, '#f2c230', 1.7) + car(W * 0.8, '#ffffff', 3.1);
    g += `<rect x="0" y="${wy}" width="${W}" height="${H - wy + 4}" fill="#6b8a9a" opacity=".93"/><path d="M0,${wy}C${W * 0.2},${wy - 8} ${W * 0.3},${wy + 8} ${W * 0.5},${wy}S${W * 0.8},${wy + 8} ${W},${wy}" stroke="#d6eef8" stroke-width="5" fill="none"/>`;
    for (let i = 0; i < 6; i++) g += `<path d="M${(W * (i / 6) + t * 50) % W},${wy + 40 + i * 14}h60" stroke="#c9e3ee" stroke-width="3" opacity=".6"/>`;
    return g;
  };
  // big weather system swirl (concept): p {}
  X.storm = (t, A, c, o) => { const p = o.p || {}, x = c.W * (p.x || 0.62), y = c.H * (p.y || 0.36), s = p.s || 1; let g = `<g transform="translate(${x},${y}) scale(${s}) rotate(${-t * 12})">`; for (let i = 0; i < 4; i++) g += `<path d="M0,0C${80 + i * 20},-40 ${160 + i * 40},${40 + i * 10} ${120 + i * 60},${160 + i * 40}" stroke="#e9eef3" stroke-width="${46 - i * 6}" fill="none" stroke-linecap="round" transform="rotate(${i * 90})"/><path d="M0,0C${80 + i * 20},-40 ${160 + i * 40},${40 + i * 10} ${120 + i * 60},${160 + i * 40}" stroke="#9aa8b6" stroke-width="4" fill="none" transform="rotate(${i * 90})"/>`; return g + Cc(0, 0, 40, '#f4f6f8', 3) + '</g>'; };
  // subscribe button + bell + comment: p {clickAt, commentAt}
  X.subscribe = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * 0.5, y = H * 0.5, k = bo(seg(t, 0, 0.4)), cl2 = p.clickAt != null && t > p.clickAt;
    const press = p.clickAt != null ? 1 - 0.08 * Math.max(0, 1 - Math.abs(t - p.clickAt) * 6) : 1;
    let g = `<g transform="translate(${x - 120},${y}) scale(${k * press})">` + R(-260, -70, 520, 140, cl2 ? '#9aa3ad' : '#e53935', 5, 'rx="70"') + T(0, 22, cl2 ? 'ABONNIERT' : 'ABONNIEREN', 66, '#fff', 'middle', 'none', 0) + '</g>';
    g += `<g transform="translate(${x + 260},${y}) scale(${1.3 * bo(seg(t, 0.4, 0.4))}) rotate(${cl2 ? Math.sin(t * 18) * 12 * Math.exp(-(t - p.clickAt) * 1.5) : 0})">${X.ICON.bell()}</g>`;
    if (p.commentAt != null) g += `<g transform="translate(${x + 440},${y}) scale(${1.4 * bo(seg(t, p.commentAt, 0.4))})">${X.ICON.comment()}</g>`;
    if (p.clickAt != null) { const ck = seg(t, p.clickAt - 0.8, 0.8); g += `<g transform="translate(${lerp(x + 300, x - 80, ez(ck))},${lerp(y + 260, y + 30, ez(ck))})"><path d="M0,0L0,60L16,46L28,72L38,66L26,42L46,42Z" fill="#fff" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/></g>`; }
    return g;
  };
})();
