/* Drawings for "Der Hauptmann von Köpenick" (Shorts). Same style rules as chars.js/bg.js:
   outline #3a2a20, flat fills, round joins. Every function: (t, A, c, o) -> svg string.
   t = seconds since the element's `at`, A = Engine helpers, c = {W, H, u, toScreen?}, o = element (params in o.p).
   Colour code (whole video): Prussian navy + red for uniforms, red brick for the Rathaus, gold for money. */
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix } = X.util, OL = '#3a2a20';
  const K = { navy: '#26324f', navyD: '#1a2238', red: '#c62828', silver: '#dfe3e8', brick: '#b4533a', brickD: '#8e3b28', stone: '#eadcbf', slate: '#4b5160', paper: '#f6efdc', ink: '#2b2a33', gold: '#e3b23c', glass: '#3c4a66' };
  X.KCOL = K;
  const rnd = (s) => { let x = s * 9301 + 49297; return () => { x = (x * 9301 + 49297) % 233280; return x / 233280; }; };
  const HAND = "'Patrick Hand', sans-serif";
  const txt = (x, y, s, size, fill, anchor = 'middle', extra = '') => `<text x="${x}" y="${y}" font-family="${HAND}" font-size="${size}" fill="${fill}" text-anchor="${anchor}" ${extra}>${String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`;
  const star4 = (x, y, r, fill = '#fff') => `<path d="M${x},${y - r}Q${x + r * 0.18},${y - r * 0.18} ${x + r},${y}Q${x + r * 0.18},${y + r * 0.18} ${x},${y + r}Q${x - r * 0.18},${y + r * 0.18} ${x - r},${y}Q${x - r * 0.18},${y - r * 0.18} ${x},${y - r}Z" fill="${fill}"/>`;

  // ---------------------------------------------------------------- Berlin street, Gründerzeit facades (static background)
  X.berlinStreet = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * (p.hz || 0.74), r = rnd(p.seed || 3);
    const night = !!p.night;
    const cols = p.colors || ['#e7d6b1', '#d7c19b', '#cdbfae', '#e2cca3', '#d9cbb8'];
    let s = '', x = -30, i = 0;
    while (x < W + 30) {
      const w = 250 + r() * 70, col = cols[i % cols.length], top = H * (0.05 + r() * 0.12);
      const roofH = 70;
      s += P(`M${x},${top + roofH}L${x + 26},${top}H${x + w - 26}L${x + w},${top + roofH}Z`, night ? '#2f3340' : K.slate, 2.6);
      for (let dx = x + 50; dx < x + w - 40; dx += 90) s += R(dx, top + 18, 30, 36, night ? '#4c5262' : '#6a7080', 2) + P(`M${dx - 4},${top + 20}L${dx + 15},${top + 6}L${dx + 34},${top + 20}Z`, night ? '#4c5262' : '#6a7080', 2);
      s += R(x, top + roofH, w, hz - top - roofH, night ? mix(col, '#1a2033', 0.55) : col, 2.6);
      const gfTop = hz - 150, floorH = 118, ncol = Math.max(2, Math.floor(w / 82)), gap = w / ncol;
      for (let fy = top + roofH + 22; fy + 100 < gfTop; fy += floorH) {
        s += `<rect x="${x}" y="${fy - 14}" width="${w}" height="8" fill="${night ? '#3c4152' : mix(col, '#ffffff', 0.35)}" stroke="${OL}" stroke-width="1.6"/>`;
        for (let k = 0; k < ncol; k++) {
          const wx = x + gap * k + gap / 2 - 19, lit = night && r() < 0.45;
          s += R(wx - 4, fy + 2, 46, 86, night ? '#3c4152' : '#f7f1e3', 2.2) + R(wx, fy + 8, 38, 76, lit ? '#ffd36b' : night ? '#1d2436' : K.glass, 1.8);
          s += `<path d="M${wx + 19},${fy + 8}V${fy + 84}M${wx},${fy + 38}H${wx + 38}" stroke="${night ? '#3c4152' : '#f7f1e3'}" stroke-width="3"/>`;
          if (!lit) s += `<path d="M${wx + 5},${fy + 30}L${wx + 14},${fy + 13}" stroke="#fff" stroke-width="3" opacity=".35" stroke-linecap="round"/>`;
          s += (k + i) % 2 ? P(`M${wx - 8},${fy}L${wx + 19},${fy - 14}L${wx + 46},${fy}Z`, night ? '#3c4152' : mix(col, '#ffffff', 0.3), 1.8) : R(wx - 8, fy - 8, 54, 8, night ? '#3c4152' : mix(col, '#ffffff', 0.3), 1.8);
        }
      }
      // ground floor shop
      const sign = (p.signs || [])[i];
      s += R(x, gfTop, w, 150, night ? '#2a2f3d' : mix(col, '#7a5a3a', 0.25), 2.6);
      s += R(x + 24, gfTop + 46, w * 0.5, 96, night ? '#ffcf6b' : '#5b6d8c', 2.4) + `<path d="M${x + 24 + w * 0.25},${gfTop + 46}V${gfTop + 142}" stroke="${OL}" stroke-width="2.4"/>`;
      s += R(x + w * 0.66, gfTop + 40, 52, 110, '#6b4423', 2.4) + Cc(x + w * 0.66 + 42, gfTop + 98, 3.5, K.gold, 1.4);
      if (sign) s += R(x + 18, gfTop + 6, w - 36, 32, '#24364f', 2.4) + txt(x + w / 2, gfTop + 31, sign, 26, '#f2d27a');
      else { // striped awning
        let aw = ''; for (let k = 0; k < 6; k++) aw += `<rect x="${x + 20 + k * (w * 0.55 / 6)}" y="${gfTop + 10}" width="${w * 0.55 / 12}" height="34" fill="#fff" opacity=".85"/>`;
        s += P(`M${x + 16},${gfTop + 10}H${x + 30 + w * 0.55}L${x + 40 + w * 0.55},${gfTop + 44}H${x + 6}Z`, '#a8342a', 2.4) + aw;
      }
      x += w; i++;
    }
    // sidewalk + cobblestones
    s += R(-10, hz, W + 20, 46, night ? '#5b5f69' : '#bdb7ac', 2.6);
    for (let k = 0; k < W; k += 64) s += `<path d="M${k},${hz}V${hz + 46}" stroke="${OL}" stroke-width="1.4" opacity=".4"/>`;
    s += R(-10, hz + 46, W + 20, 12, night ? '#7b7f88' : '#d9d4ca', 2.4);
    s += `<rect x="0" y="${hz + 58}" width="${W}" height="${H - hz - 58}" fill="${night ? '#3c3f47' : '#8f8a80'}"/>`;
    for (let row = 0, y = hz + 66; y < H; row++, y += 26 + row * 1.5) for (let k = (row % 2) * -22; k < W; k += 44 + row) s += `<rect x="${k + 3}" y="${y}" width="${38 + row}" height="${20 + row * 1.2}" rx="7" fill="${night ? '#4a4d56' : '#a39d92'}" stroke="${OL}" stroke-width="1.2" opacity=".75"/>`;
    // gas lamps
    for (const lx of p.lamps || [0.12, 0.88]) {
      const X0 = W * lx, glow = night ? `<circle cx="${X0}" cy="${hz - 330}" r="90" fill="#ffd36b" opacity=".18"/>` : '';
      s += glow + `<path d="M${X0},${hz + 30}V${hz - 300}" stroke="${OL}" stroke-width="13" stroke-linecap="round"/><path d="M${X0},${hz + 30}V${hz - 300}" stroke="#2f4a3a" stroke-width="8" stroke-linecap="round"/>` + R(X0 - 14, hz + 4, 28, 24, '#2f4a3a', 2) + P(`M${X0 - 22},${hz - 300}L${X0 - 16},${hz - 352}H${X0 + 16}L${X0 + 22},${hz - 300}Z`, night ? '#ffe08a' : '#f4ecd0', 2.6) + P(`M${X0 - 26},${hz - 352}L${X0},${hz - 374}L${X0 + 26},${hz - 352}Z`, '#2f4a3a', 2.4);
    }
    // advertising column
    if (p.litfass != null) {
      const X0 = W * p.litfass, y0 = hz + 24;
      s += R(X0 - 46, y0 - 300, 92, 300, '#3f5a46', 2.6);
      [[0, 30, '#f2d27a'], [56, 40, '#e8e1d0'], [110, 46, '#c9573f'], [170, 40, '#7aa0c8'], [222, 36, '#efe3c2']].forEach(([yy, hh, cc]) => { s += R(X0 - 40, y0 - 290 + yy, 80, hh, cc, 1.6); });
      s += txt(X0, y0 - 254, 'Zirkus!', 22, OL) + txt(X0, y0 - 150, 'Theater', 20, '#fff');
      s += P(`M${X0 - 56},${y0 - 300}C${X0 - 50},${y0 - 340} ${X0 + 50},${y0 - 340} ${X0 + 56},${y0 - 300}Z`, '#3f5a46', 2.6) + R(X0 - 56, y0 - 306, 112, 10, '#2f4536', 2) + R(X0 - 52, y0 - 6, 104, 12, '#2f4536', 2);
    }
    return s;
  };

  // ---------------------------------------------------------------- Rathaus Köpenick (red-brick neo-Gothic, tower)
  X.rathaus = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * (p.hz || 0.8), cx = W * (p.x != null ? p.x : 0.5), s0 = p.s || 1;
    const B = p.night ? mix(K.brick, '#1a2033', 0.45) : K.brick, BD = p.night ? mix(K.brickD, '#1a2033', 0.45) : K.brickD, ST = p.night ? mix(K.stone, '#1a2033', 0.45) : K.stone;
    let s = `<g transform="translate(${cx},${hz}) scale(${s0})">`;
    const w = 760, h = 620; // facade, origin = bottom centre
    // roof
    s += P(`M${-w / 2 - 10},${-h}L${-w / 2 + 60},${-h - 150}H${w / 2 - 60}L${w / 2 + 10},${-h}Z`, '#4b5160', 3);
    // stepped gables
    for (const gx of [-200, 210]) {
      let d = `M${gx - 120},${-h}`; const steps = 5;
      for (let k = 0; k < steps; k++) { const y = -h - (k + 1) * 46, xl = gx - 120 + k * 24; d += `L${xl},${y}L${xl + 24},${y}`; }
      d += `L${gx + 120 - (steps - 1) * 24 - 24},${-h - steps * 46}`;
      for (let k = steps - 1; k >= 0; k--) { const y = -h - (k + 1) * 46, xr = gx + 120 - k * 24; d += `L${xr - 24},${y}L${xr},${y}`; }
      d += `L${gx + 120},${-h}Z`;
      s += P(d, B, 3) + P(`M${gx - 22},${-h - 60}C${gx - 22},${-h - 110} ${gx + 22},${-h - 110} ${gx + 22},${-h - 60}V${-h - 20}H${gx - 22}Z`, K.glass, 2.4);
    }
    s += R(-w / 2, -h, w, h, B, 3);
    // brick texture
    let br = ''; for (let y = -h + 16; y < 0; y += 18) br += `M${-w / 2},${y}H${w / 2}`;
    s += `<path d="${br}" stroke="${BD}" stroke-width="1.4" opacity=".45"/>`;
    // stone bands
    for (const y of [-h + 8, -h * 0.66, -h * 0.34]) s += R(-w / 2, y - 8, w, 14, ST, 2);
    // gothic windows: 3 floors
    const win = (x, y, ww, hh) => P(`M${x - ww / 2},${y}V${y - hh + ww * 0.6}Q${x - ww / 2},${y - hh} ${x},${y - hh - ww * 0.25}Q${x + ww / 2},${y - hh} ${x + ww / 2},${y - hh + ww * 0.6}V${y}Z`, p.night ? '#ffd36b' : K.glass, 2.4) + `<path d="M${x},${y}V${y - hh}" stroke="${ST}" stroke-width="4"/>` + R(x - ww / 2 - 6, y - 2, ww + 12, 9, ST, 1.8);
    for (const [y, hh] of [[-h * 0.7, 120], [-h * 0.38, 120]]) for (const x of [-300, -200, -100, 100, 200, 300]) s += win(x, y, 54, hh);
    for (const x of [-300, -200, 200, 300]) s += win(x, -60, 54, 100);
    // portal
    s += P(`M-90,0V-150Q-90,-250 0,-262Q90,-250 90,-150V0Z`, ST, 3) + P(`M-62,0V-140Q-62,-216 0,-226Q62,-216 62,-140V0Z`, '#5a3520', 2.6) + `<path d="M0,0V-226" stroke="${OL}" stroke-width="2.6"/>` + Cc(-12, -100, 4, K.gold, 1.4) + Cc(12, -100, 4, K.gold, 1.4);
    s += R(-130, -8, 260, 14, '#bdb3a0', 2) + R(-150, 4, 300, 14, '#c9c0ae', 2);
    // tower (left of centre)
    const tx = -40, tw = 120, tTop = -h - 330;
    s += R(tx - tw / 2, tTop, tw, h + 330 - h + 0, B, 3);
    s += `<path d="${(() => { let d = ''; for (let y = tTop + 16; y < -h; y += 18) d += `M${tx - tw / 2},${y}H${tx + tw / 2}`; return d; })()}" stroke="${BD}" stroke-width="1.4" opacity=".45"/>`;
    s += Cc(tx, tTop + 80, 34, '#f4efe2', 3) + `<path d="M${tx},${tTop + 80}V${tTop + 58}M${tx},${tTop + 80}L${tx + 16},${tTop + 88}" stroke="${OL}" stroke-width="4" stroke-linecap="round"/>`;
    s += win(tx, tTop + 230, 40, 90);
    s += R(tx - tw / 2 - 10, tTop - 12, tw + 20, 16, ST, 2);
    s += P(`M${tx - tw / 2 - 6},${tTop - 10}L${tx},${tTop - 250}L${tx + tw / 2 + 6},${tTop - 10}Z`, '#3f6b62', 3);
    for (const dx of [-tw / 2 - 6, tw / 2 + 6]) s += P(`M${tx + dx - 14},${tTop - 10}L${tx + dx},${tTop - 70}L${tx + dx + 14},${tTop - 10}Z`, '#3f6b62', 2.4);
    // flag (black-white-red, imperial)
    if (p.flag !== false) {
      const fx = tx, fy = tTop - 250, wv = (k) => Math.sin(t * 5 - k * 3) * 6 * k;
      s += `<path d="M${fx},${fy}V${fy - 90}" stroke="${OL}" stroke-width="4"/>`;
      ['#1b1b1b', '#f4f4f0', '#c62828'].forEach((col, k) => { const y0 = fy - 90 + k * 16; s += `<path d="M${fx},${y0}C${fx + 30},${y0 + wv(0.4)} ${fx + 60},${y0 + wv(0.8)} ${fx + 90},${y0 + wv(1)}V${y0 + 16 + wv(1)}C${fx + 60},${y0 + 16 + wv(0.8)} ${fx + 30},${y0 + 16 + wv(0.4)} ${fx},${y0 + 16}Z" fill="${col}"/>`; });
      s += `<path d="M${fx},${fy - 90}C${fx + 30},${fy - 90 + wv(0.4)} ${fx + 60},${fy - 90 + wv(0.8)} ${fx + 90},${fy - 90 + wv(1)}V${fy - 42 + wv(1)}C${fx + 60},${fy - 42 + wv(0.8)} ${fx + 30},${fy - 42 + wv(0.4)} ${fx},${fy - 42}Z" fill="none" stroke="${OL}" stroke-width="2.4"/>`;
    }
    s += `</g>`;
    // square in front
    s += `<rect x="0" y="${hz + 18 * s0}" width="${W}" height="${H}" fill="${p.night ? '#3c3f47' : '#a59f94'}"/>`;
    for (let row = 0, y = hz + 26 * s0; y < H; row++, y += 26 + row * 1.5) for (let k = (row % 2) * -22; k < W; k += 44 + row) s += `<rect x="${k + 3}" y="${y}" width="${38 + row}" height="${20 + row * 1.2}" rx="7" fill="${p.night ? '#4a4d56' : '#b5afa4'}" stroke="${OL}" stroke-width="1.2" opacity=".6"/>`;
    return s;
  };

  // ---------------------------------------------------------------- junk shop interior (Trödler)
  X.shop = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, fy = H * (p.floor || 0.8);
    let s = `<rect width="${W}" height="${fy}" fill="#7a5a3c"/>`;
    for (let x = 0; x < W; x += 60) s += `<path d="M${x},0V${fy}" stroke="#5f4329" stroke-width="3"/>`;
    // shelves
    for (const y of [0.2, 0.36]) {
      const Y = H * y;
      s += R(-10, Y, W + 20, 16, '#5a3c22', 2.4);
      const r = rnd(Math.round(y * 100));
      for (let x = 20; x < W - 40; x += 70 + r() * 30) {
        const k = Math.floor(r() * 5);
        if (k === 0) s += Cc(x + 20, Y - 26, 24, '#e8e1d0', 2.4) + `<path d="M${x + 20},${Y - 26}V${Y - 42}M${x + 20},${Y - 26}L${x + 32},${Y - 20}" stroke="${OL}" stroke-width="3"/>`; // clock
        else if (k === 1) s += P(`M${x},${Y}V${Y - 40}C${x},${Y - 54} ${x + 26},${Y - 54} ${x + 26},${Y - 40}V${Y - 16}H${x + 46}V${Y}Z`, '#4a2f1d', 2.4); // boot
        else if (k === 2) s += P(`M${x + 6},${Y}C${x - 4},${Y - 30} ${x + 8},${Y - 46} ${x + 20},${Y - 50}C${x + 32},${Y - 46} ${x + 44},${Y - 30} ${x + 34},${Y}Z`, '#6f8fa8', 2.4); // jug
        else if (k === 3) s += P(`M${x - 4},${Y}C${x},${Y - 36} ${x + 44},${Y - 36} ${x + 48},${Y}Z`, '#2a2a2a', 2.4) + R(x - 10, Y - 6, 64, 6, '#2a2a2a', 2); // bowler hat
        else s += R(x, Y - 34, 40, 34, '#a0703f', 2.4) + R(x + 4, Y - 46, 32, 12, '#8a5a32', 2); // box
      }
    }
    // hanging coats rail
    s += `<path d="M-10,${H * 0.45}H${W + 10}" stroke="${OL}" stroke-width="7"/>`;
    for (const [x, col] of p.coats || [[0.08, '#6b5a48'], [0.2, '#3f4f3f'], [0.92, '#7a4a3a']]) s += `<path d="M${W * x},${H * 0.45}v14" stroke="${OL}" stroke-width="3"/>` + P(`M${W * x - 46},${H * 0.47 + 40}L${W * x - 16},${H * 0.47}H${W * x + 16}L${W * x + 46},${H * 0.47 + 40}L${W * x + 40},${H * 0.47 + 230}H${W * x - 40}Z`, col, 2.6);
    s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#4f3826"/>` + [...Array(12)].map((_, i) => `<path d="M${i * W / 11},${fy}L${i * W / 11 - 60},${H}" stroke="#3e2b1d" stroke-width="3"/>`).join('');
    s += `<circle cx="${W * 0.6}" cy="${H * 0.1}" r="${H * 0.35}" fill="#ffe3a0" opacity=".12"/>`;
    return s;
  };

  // ---------------------------------------------------------------- captain's uniform on a hanger (+ cap, glow, tag)
  function uniformSvg(o = {}) {
    let s = '';
    s += `<path d="M0,-210C0,-236 22,-238 22,-222" fill="none" stroke="#9aa0a8" stroke-width="6" stroke-linecap="round"/>`;
    s += `<path d="M-100,-180Q0,-214 100,-180" stroke="${OL}" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M-100,-180Q0,-214 100,-180" stroke="#9a6a3a" stroke-width="6" fill="none" stroke-linecap="round"/>`;
    // sleeves
    s += P('M-96,-176L-132,40L-96,46L-70,-110Z', K.navy, 3) + P('M96,-176L132,40L96,46L70,-110Z', K.navy, 3);
    s += P('M-132,20L-96,26L-96,48L-134,42Z', K.red, 2.4) + P('M132,20L96,26L96,48L134,42Z', K.red, 2.4);
    // body
    s += P('M-100,-180L-26,-196H26L100,-180L92,170H-92Z', K.navy, 3);
    s += `<path d="M0,-190V170" stroke="${K.red}" stroke-width="4"/>`;
    for (let k = 0; k < 7; k++) s += Cc(12, -150 + k * 42, 6, K.silver, 2);
    // collar + Garde-Litzen
    s += P('M-30,-198H30L26,-170H-26Z', K.red, 2.6) + `<path d="M-20,-186H-6M6,-186H20" stroke="#fff" stroke-width="5" stroke-linecap="round"/>`;
    // shoulder boards (silver)
    s += P('M-96,-186L-52,-196L-50,-178L-94,-168Z', K.silver, 2.4) + P('M96,-186L52,-196L50,-178L94,-168Z', K.silver, 2.4);
    // officer's sash (silver)
    s += R(-92, 40, 184, 20, K.silver, 2.4) + `<path d="M-92,46H92M-92,54H92" stroke="#1b1b1b" stroke-width="1.6" opacity=".55"/>`;
    // cap hanging on hook
    if (o.cap !== false) s += `<g transform="translate(70,-250) rotate(14)">` + P('M-50,-10C-54,-44 54,-44 50,-10L44,14H-44Z', K.navyD, 3) + R(-45, 0, 90, 14, K.red, 2.4) + P('M-30,14H52C46,28 6,30 -30,22Z', '#111', 2.4) + Cc(0, -18, 7, '#fff', 2) + Cc(0, -18, 3, K.red, 0) + `</g>`;
    if (o.tag) s += `<path d="M-60,-150L-140,-124" stroke="#b9a27a" stroke-width="2.4"/><g transform="translate(-200,-114) rotate(-12)">${P('M-80,-28H60L80,0L60,28H-80Z', '#f2e6c8', 2.6)}${Cc(64, 0, 5, '#7a5a3a', 1.6)}${txt(-10, 10, o.tag, 32, OL)}</g>`;
    return s;
  }
  X.uniformSvg = uniformSvg;
  X.uniform = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.5), s0 = (p.s || 1) * bo(seg(t, 0, 0.45));
    let s = '';
    if (p.rays) {
      let rays = ''; for (let k = 0; k < 14; k++) { const a = k * Math.PI / 7 + t * 0.35; rays += `<path d="M0,0L${Math.cos(a - 0.11) * 900},${Math.sin(a - 0.11) * 900}L${Math.cos(a + 0.11) * 900},${Math.sin(a + 0.11) * 900}Z" fill="#ffe7a3"/>`; }
      s += `<g transform="translate(${x},${y})" opacity="${0.16 * cl(t / 0.4)}">${rays}</g><circle cx="${x}" cy="${y}" r="${300 * (p.s || 1)}" fill="#ffe7a3" opacity="${0.18 * cl(t / 0.4)}"/>`;
    }
    if (p.sparkle !== false) for (let k = 0; k < 6; k++) { const ph = (t * 1.3 + k * 0.37) % 1, a = k * 1.1; const sx = x + Math.cos(a) * 190 * (p.s || 1), sy = y + Math.sin(a * 1.7) * 210 * (p.s || 1); s += `<g opacity="${Math.sin(ph * Math.PI)}">${star4(sx, sy, 16 * Math.sin(ph * Math.PI) + 4)}</g>`; }
    s += `<g transform="translate(${x},${y + Math.sin(t * 1.6) * 4}) scale(${s0}) rotate(${Math.sin(t * 1.2) * 2})">${uniformSvg(p)}</g>`;
    return s;
  };

  // ---------------------------------------------------------------- city cash box (opens, coins + notes fly out)
  X.cashbox = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.66), s0 = p.s || 1;
    const op = ez(seg(t, p.openAt || 0.3, 0.45));
    let s = `<g transform="translate(${x},${y}) scale(${s0 * bo(seg(t, 0, 0.4))})">`;
    s += `<ellipse cx="0" cy="${118}" rx="230" ry="20" fill="#000" opacity=".2"/>`;
    // glow when open
    if (op > 0) s += `<ellipse cx="0" cy="-40" rx="${200 * op}" ry="${110 * op}" fill="#ffd54a" opacity="${0.35 * op}"/>`;
    // flying money
    const r = rnd(5);
    for (let k = 0; k < 22; k++) {
      const st = (p.openAt || 0.3) + 0.1 + k * 0.05, tt = t - st; if (tt <= 0) { r(); r(); r(); continue; }
      const vx = (r() - 0.5) * 520, vy = -420 - r() * 360, rot = r() * 360;
      const ph = (tt % 1.6), px = vx * ph, py = -40 + vy * ph + 420 * ph * ph;
      const note = k % 3 === 0;
      s += `<g transform="translate(${px},${py}) rotate(${rot + tt * 200})" opacity="${cl(1.5 - ph)}">` + (note ? R(-34, -17, 68, 34, '#7ea0c8', 2.2) + txt(0, 9, 'Mark', 18, '#1f3550') : Cc(0, 0, 17, K.gold, 2.4) + txt(0, 7, 'M', 18, '#8a5a12')) + `</g>`;
    }
    // body
    s += R(-190, -40, 380, 150, '#4f5d52', 3.2, 'rx="10"');
    s += R(-190, -40, 380, 22, '#3d4940', 2.4);
    for (const rx of [-170, 170]) for (const ry of [-6, 90]) s += Cc(rx, ry, 5, '#9aa59a', 1.6);
    s += R(-110, 6, 220, 52, '#d9b24a', 2.6, 'rx="6"') + txt(0, 44, 'STADTKASSE', 34, '#4a3410');
    s += P('M-10,72a10,10 0 1 1 20,0l-4,22h-12Z', '#222', 1.6);
    // lid
    if (op < 0.5) s += `<g transform="translate(0,-40) scale(1,${cl(1 - op * 2, 0.05, 1)})">${R(-196, -46, 392, 46, '#5c6b5f', 3.2, 'rx="10"')}${R(-30, -30, 60, 14, '#9aa59a', 2)}</g>`;
    else s += P(`M-196,-40L-200,${-40 - 110 * op}H200L196,-40Z`, '#5c6b5f', 3) + R(-30, -40 - 70 * op, 60, 14, '#9aa59a', 2);
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- receipt with animated signature
  X.receipt = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.55), s0 = (p.s || 1) * bo(seg(t, 0, 0.4));
    let s = `<g transform="translate(${x},${y}) scale(${s0}) rotate(-4)">`;
    s += R(-250, -330, 500, 660, '#000', 0, 'opacity=".2" transform="translate(12,14)"');
    s += P('M-250,-330H250V310L230,330L210,310L190,330L170,310L150,330L130,310L110,330L90,310L70,330L50,310L30,330L10,310L-10,330L-30,310L-50,330L-70,310L-90,330L-110,310L-130,330L-150,310L-170,330L-190,310L-210,330L-230,310L-250,330Z', '#f6efdc', 3);
    s += txt(0, -240, 'Quittung', 78, K.ink);
    s += `<path d="M-180,-215H180" stroke="${K.ink}" stroke-width="3"/>`;
    const r = rnd(11), lines = p.lines || 5;
    for (let k = 0; k < lines; k++) {
      const yy = -150 + k * 62, f = cl((t - 0.2 - k * 0.12) / 0.35), len = (k === lines - 1 ? 220 : 340) * f;
      let d = `M-190,${yy}`; for (let xx = 0; xx < len; xx += 16) d += `Q${-190 + xx + 8},${yy - 10 - r() * 8} ${-190 + xx + 16},${yy + (r() - 0.5) * 4}`;
      s += `<path d="${d}" fill="none" stroke="#3d4a7a" stroke-width="3.4" stroke-linecap="round"/>`;
      s += `<path d="M-190,${yy + 14}H190" stroke="#c9bfa8" stroke-width="1.6"/>`;
    }
    if (p.date) s += txt(-190, 190, p.date, 30, '#3d4a7a', 'start');
    // signature
    const sigPts = []; for (let k = 0; k <= 60; k++) { const u = k / 60; sigPts.push([-60 + u * 230 + Math.sin(u * 30) * 14, 262 - Math.sin(u * 15) * 22 - (u < 0.15 ? u * 120 : 0)]); }
    const f = ez(seg(t, p.signAt || 0.9, 1.0)), n = Math.max(1, Math.floor(f * sigPts.length));
    s += `<path d="M-80,280H190" stroke="${K.ink}" stroke-width="2"/>` + txt(-180, 288, 'gez.', 26, K.ink, 'start');
    if (f > 0) {
      s += `<path d="M${sigPts.slice(0, n).map((q) => q.join(',')).join('L')}" fill="none" stroke="#1c2a6b" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>`;
      const q = sigPts[n - 1];
      if (f < 1) s += `<g transform="translate(${q[0]},${q[1]}) rotate(-35)">${P('M0,0L8,-14L14,-150L-14,-150L-8,-14Z', '#2b2b2b', 2.4)}${R(-15, -150, 30, 18, K.gold, 2)}</g>`;
    }
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- prison bars dropping in
  X.bars = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, k = seg(t, 0, 0.45), yo = (1 - (k < 1 ? 1 - Math.pow(1 - k, 3) : 1)) * -H + (k >= 1 ? Math.sin((t - 0.45) * 30) * 10 * Math.max(0, 1 - (t - 0.45) * 3) : 0);
    let s = `<rect width="${W}" height="${H}" fill="#000" opacity="${0.25 * cl(t / 0.4)}"/><g transform="translate(0,${yo})">`;
    for (let x = W * 0.06; x < W; x += W / 7) s += R(x - 13, -40, 26, H + 80, '#3e434b', 3) + `<rect x="${x - 7}" y="-40" width="6" height="${H + 80}" fill="#8a929c" opacity=".55"/>`;
    for (const y of [0.14, 0.86]) s += R(-10, H * y - 18, W + 20, 36, '#3e434b', 3) + `<rect x="-10" y="${H * y - 12}" width="${W + 20}" height="6" fill="#8a929c" opacity=".5"/>`;
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- newspaper spinning in
  X.newspaper = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.44);
    const k = ez(seg(t, 0, 0.75)), rot = (1 - k) * 600 + (p.tilt || -5), sc = (p.s || 1) * (0.05 + 0.95 * k) * (1 + 0.02 * Math.sin(t * 2));
    let s = `<g transform="translate(${x},${y}) rotate(${rot}) scale(${sc})">`;
    s += R(-260, -350, 520, 700, '#000', 0, 'opacity=".25" transform="translate(14,16)"') + R(-260, -350, 520, 700, '#f1ead8', 3);
    s += txt(0, -270, p.title || 'EXTRABLATT', 74, '#1b1b1b', 'middle', 'letter-spacing="4"');
    s += `<path d="M-230,-246H230M-230,-238H230" stroke="#1b1b1b" stroke-width="3"/>`;
    s += txt(0, -232 + 26, p.date || 'Berlin, 17. Oktober 1906', 22, '#444');
    s += `<path d="M-230,-196H230" stroke="#1b1b1b" stroke-width="2"/>`;
    s += txt(0, -132, p.head1 || 'Der Hauptmann', 66, '#1b1b1b') + txt(0, -66, p.head2 || 'von Köpenick!', 66, K.red);
    // picture
    s += R(-230, -30, 230, 280, '#e3d9c2', 2.6);
    const spec = A.cast(p.char || 'voigt');
    s += `<g clip-path="none"><g transform="translate(-115,245) scale(.62)">${A.char(spec, { pose: 'salute', expr: 'happy' })}</g></g>`;
    for (let k2 = 0; k2 < 12; k2++) s += `<path d="M20,${-18 + k2 * 23}H${k2 % 4 === 3 ? 150 : 230}" stroke="#9a9384" stroke-width="7" stroke-linecap="round"/>`;
    for (let k2 = 0; k2 < 3; k2++) s += `<path d="M-230,${280 + k2 * 22}H${k2 === 2 ? 60 : 230}" stroke="#9a9384" stroke-width="7" stroke-linecap="round"/>`;
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- official document + slamming stamp
  X.stampDoc = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.5), s0 = (p.s || 1) * bo(seg(t, 0, 0.4));
    const sa = p.stampAt != null ? p.stampAt : 0.8, ks = seg(t, sa, 0.18), shake = t > sa + 0.18 && t < sa + 0.45 ? Math.sin(t * 90) * 5 * (1 - (t - sa - 0.18) / 0.27) : 0;
    let s = `<g transform="translate(${x + shake},${y}) scale(${s0}) rotate(3)">`;
    s += R(-230, -300, 460, 600, '#000', 0, 'opacity=".2" transform="translate(12,14)"') + R(-230, -300, 460, 600, '#f6efdc', 3);
    s += `<g transform="translate(0,-215)">${A.emblem({ type: 'eagle', color: '#1b1b1b' }, 1.5)}</g>`;
    s += txt(0, -120, p.title || 'Gnadenerlass', 50, K.ink);
    const r = rnd(4);
    for (let k = 0; k < 6; k++) { const yy = -60 + k * 50; let d = `M-180,${yy}`; for (let xx = 0; xx < (k === 5 ? 200 : 360); xx += 16) d += `Q${-180 + xx + 8},${yy - 9 - r() * 7} ${-180 + xx + 16},${yy + (r() - 0.5) * 4}`; s += `<path d="${d}" fill="none" stroke="#3d4a7a" stroke-width="3" stroke-linecap="round"/>`; }
    if (t >= sa) {
      const sc2 = lerp(2.4, 1, ez(ks)), op = cl(ks * 1.4);
      s += `<g transform="translate(20,170) rotate(-14) scale(${sc2})" opacity="${op * 0.92}">${R(-190, -52, 380, 104, 'none', 0, `rx="14" stroke="${K.red}" stroke-width="9"`)}${R(-176, -40, 352, 80, 'none', 0, `rx="8" stroke="${K.red}" stroke-width="3"`)}${txt(0, 24, p.stamp || 'BEGNADIGT', 64, K.red, 'middle', 'letter-spacing="3"')}</g>`;
    }
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- dictionary card
  X.dictCard = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), y = H * (p.y != null ? p.y : 0.42), s0 = (p.s || 1) * bo(seg(t, 0, 0.45));
    let s = `<g transform="translate(${x},${y}) scale(${s0}) rotate(-2)">`;
    s += R(-300, -170, 600, 340, '#000', 0, 'opacity=".25" transform="translate(12,14)"') + R(-300, -170, 600, 340, '#fbf6ea', 3, 'rx="10"');
    s += R(-300, -170, 600, 62, '#2c4f8f', 3, 'rx="10"') + R(-300, -130, 600, 22, '#2c4f8f', 0) + txt(0, -126, p.head || 'Wörterbuch', 36, '#fff');
    const ta = p.typeAt != null ? p.typeAt : 0.3, w1 = p.word || 'Köpenickiade', n = Math.floor(cl((t - ta) / 0.6) * w1.length);
    if (t < ta) s += `<path d="M-270,-50H120" stroke="#c9bfa8" stroke-width="4" stroke-dasharray="14 10"/>` + txt(140, -40, '?', 60, '#c9bfa8', 'start');
    s += txt(-270, -30, w1.slice(0, n), 78, K.red, 'start');
    s += `<g opacity="${cl((t - ta - 0.5) / 0.3)}">${txt(-270, 20, p.syl || 'Kö|pe|ni|cki|a|de, die', 32, '#555', 'start')}</g>`;
    const d0 = p.defAt != null ? p.defAt : ta + 0.7;
    (p.def || ['frecher Streich, bei dem jemand', 'mit falscher Uniform oder falschem', 'Amt die Leute täuscht']).forEach((ln, k) => { s += `<g opacity="${cl((t - d0 - k * 0.15) / 0.3)}">${txt(-270, 72 + k * 34, ln, 30, K.ink, 'start')}</g>`; });
    s += `</g>`;
    return s;
  };

  // ---------------------------------------------------------------- comic speed lines (focus burst)
  X.speedLines = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, cx = W * (p.cx != null ? p.cx : 0.5), cy = H * (p.cy != null ? p.cy : 0.45), r = rnd(Math.floor(t * 12) + 1);
    let s = '';
    for (let k = 0; k < 46; k++) { const a = k / 46 * Math.PI * 2 + r() * 0.08, r0 = 260 + r() * 160, r1 = 1300; s += `<path d="M${cx + Math.cos(a) * r0},${cy + Math.sin(a) * r0}L${cx + Math.cos(a - 0.018) * r1},${cy + Math.sin(a - 0.018) * r1}L${cx + Math.cos(a + 0.018) * r1},${cy + Math.sin(a + 0.018) * r1}Z" fill="${p.color || '#fff'}" opacity="${0.55 + r() * 0.4}"/>`; }
    return s;
  };

  // ---------------------------------------------------------------- radial burst background (flat colour + rays)
  X.burst = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, cx = W * (p.cx != null ? p.cx : 0.5), cy = H * (p.cy != null ? p.cy : 0.45);
    let s = `<rect width="${W}" height="${H}" fill="${p.c1 || '#f2c94c'}"/>`;
    for (let k = 0; k < 18; k++) { const a = k / 18 * Math.PI * 2 + t * (p.spin || 0.25); s += `<path d="M${cx},${cy}L${cx + Math.cos(a) * 1600},${cy + Math.sin(a) * 1600}L${cx + Math.cos(a + Math.PI / 18) * 1600},${cy + Math.sin(a + Math.PI / 18) * 1600}Z" fill="${p.c2 || '#f6d56b'}"/>`; }
    return s;
  };

  // ---------------------------------------------------------------- floating "HA HA" laughs
  X.haha = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, r = rnd(p.seed || 8);
    let s = '';
    for (let k = 0; k < (p.n || 9); k++) {
      const st = k * 0.16, tt = t - st, x0 = W * (0.1 + r() * 0.8), y0 = H * ((p.y0 || 0.62) + r() * 0.2), sz = 34 + r() * 26, rot = (r() - 0.5) * 30, word = r() < 0.5 ? 'HA HA' : 'HAHA!';
      if (tt <= 0) continue;
      const k2 = bo(cl(tt / 0.3)), yy = y0 - tt * 40;
      s += `<g transform="translate(${x0},${yy}) rotate(${rot + Math.sin(tt * 8) * 6}) scale(${k2})" opacity="${cl(2.2 - tt * 0.5)}">${txt(0, 0, word, sz, p.color || '#f2c230', 'middle', `paint-order="stroke" stroke="${OL}" stroke-width="6" stroke-linejoin="round"`)}</g>`;
    }
    return s;
  };

  // ---------------------------------------------------------------- question mark that gets crossed out
  X.noQuestion = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.72), y = H * (p.y != null ? p.y : 0.3), s0 = (p.s || 1) * bo(seg(t, 0, 0.35));
    let s = `<g transform="translate(${x},${y}) scale(${s0})">` + P('M-80,-70H80V50H-10L-40,90L-36,50H-80Z', '#fff', 4) + txt(0, 30, '?', 120, OL);
    const kx = ez(seg(t, p.crossAt || 0.5, 0.25));
    if (kx > 0) s += `<g transform="scale(${lerp(1.8, 1, kx)})" opacity="${kx}">${X.ICON.x('#e0483e').replace(/-34/g, '-60').replace(/34/g, '60')}</g>`;
    return s + `</g>`;
  };

  // ---------------------------------------------------------------- spotlight cone from above
  X.spot = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, x = W * (p.x != null ? p.x : 0.5), k = cl(t / 0.3);
    return `<path d="M${x - 70},0L${x + 70},0L${x + 300},${H}L${x - 300},${H}Z" fill="#fff2c4" opacity="${0.16 * k}"/><ellipse cx="${x}" cy="${H * (p.fy || 0.9)}" rx="300" ry="50" fill="#fff2c4" opacity="${0.22 * k}"/>`;
  };

  // ---------------------------------------------------------------- vignette (darken edges)
  X.vignette = (t, A, c, o) => { const W = c.W, H = c.H, p = o.p || {}; return `<defs><radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="${p.a || 0.55}"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#vig)"/>`; };
})();

// ---------------------------------------------------------------- small card backgrounds (300 x 400 card space)
(function () {
  const X = window.X, { P, R, Cc } = X.util;
  X.cobbler = (t, A, c, o) => {
    const W = c.W, H = c.H;
    let s = `<rect width="${W}" height="${H}" fill="#8a6a46"/>` + [...Array(6)].map((_, i) => `<path d="M${i * 60},0V${H}" stroke="#76583a" stroke-width="3"/>`).join('');
    s += R(-5, 120, W + 10, 10, '#5a3c22', 2);
    for (const x of [30, 110, 190, 250]) s += P(`M${x},120V84C${x},74 ${x + 18},74 ${x + 18},84V104H${x + 34}V120Z`, '#4a2f1d', 2);
    s += `<rect x="0" y="${H * 0.82}" width="${W}" height="${H * 0.18}" fill="#5c4632"/>`;
    s += `<g transform="translate(240,300) rotate(-30)">${R(-5, -40, 10, 60, '#8a5a32', 2)}${R(-18, -52, 36, 14, '#666', 2)}</g>`;
    return s;
  };
  X.cell = (t, A, c, o) => { const W = c.W, H = c.H; let s = `<rect width="${W}" height="${H}" fill="#8b8f96"/>`; for (let y = 0; y < H; y += 34) for (let x = (y / 34 % 2) * -30; x < W; x += 60) s += `<rect x="${x}" y="${y}" width="60" height="34" fill="none" stroke="#6f737a" stroke-width="2"/>`; return s + `<rect x="0" y="${H * 0.8}" width="${W}" height="${H * 0.2}" fill="#5f636a"/>`; };
})();
