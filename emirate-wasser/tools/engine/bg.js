/* Backgrounds and props in the same flat cartoon style.
   Bg.svg(bg, W, H) -> string.  Prop.svg(prop) -> string in local coords (ground at y=0).
   bg = { sky, backdrop, ground, interior, flat, horizon (0..1), seed, color overrides }
*/
(function () {
  const OL = '#3a2a20', sw = 2.6;
  const shade = (c, k) => Char.shade(c, k);
  function rnd(seed) { let s = (seed * 16807 + 11) % 2147483647; if (s <= 0) s += 2147483646; return () => (s = s * 16807 % 2147483647) / 2147483647; }
  const P = (d, f, w = sw, extra = '') => `<path d="${d}" fill="${f}" stroke="${OL}" stroke-width="${w}" stroke-linejoin="round" ${extra}/>`;
  const R = (x, y, w, h, f, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="${OL}" stroke-width="${sw}" ${extra}/>`;

  const SKY = {
    day: ['#86c3ea', '#d9eff7'], desert: ['#f1c46c', '#f7e2a8'], sunset: ['#e5844f', '#f5c983'], dusk: ['#4f5a8c', '#e0a07e'],
    night: ['#0d1b36', '#2c3f6a'], overcast: ['#8f9aa1', '#ccd3d6'], dawn: ['#f2b9a0', '#f8e3c4'], storm: ['#4a535c', '#7d8790'],
  };
  const GROUND = { desert: '#dcb879', grass: '#8db45a', snow: '#eef2f5', mud: '#7d6b50', stone: '#aaa49b', sand: '#e8cf98', steppe: '#c3b26a', dirt: '#a08058', water: '#2f6fae' };

  let UID = 0;
  function sky(kind, W, H, hz, r) {
    const [a, b] = SKY[kind] || SKY.day; const gid = 'skyg' + (UID++);
    let s = `<defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#${gid})"/>`;
    if (kind === 'night') {
      for (let i = 0; i < 80; i++) s += `<circle cx="${r() * W}" cy="${r() * hz * 0.9}" r="${0.6 + r() * 1.4}" fill="#fff" opacity="${0.4 + r() * 0.6}"/>`;
      s += `<circle cx="${W * 0.78}" cy="${H * 0.16}" r="${H * 0.05}" fill="#f4f1dc"/><circle cx="${W * 0.78 + H * 0.02}" cy="${H * 0.15}" r="${H * 0.045}" fill="${a}"/>`;
    } else if (kind === 'sunset' || kind === 'dawn') {
      s += `<circle cx="${W * 0.7}" cy="${hz - H * 0.06}" r="${H * 0.09}" fill="#fbe1a0" opacity=".9"/>`;
      for (let i = 0; i < 6; i++) s += `<path d="M${r() * W},${H * (0.1 + r() * 0.25)}q4,-4 8,0q4,-4 8,0" stroke="#5a3a2a" stroke-width="1.6" fill="none"/>`; // birds
    } else if (kind !== 'overcast' && kind !== 'storm') {
      s += `<circle cx="${W * 0.8}" cy="${H * 0.14}" r="${H * 0.045}" fill="#fff6d0"/>`;
    }
    if (kind === 'day' || kind === 'overcast' || kind === 'storm') {
      const n = kind === 'day' ? 4 : 8, cc = kind === 'day' ? '#ffffff' : kind === 'storm' ? '#5d666e' : '#e3e7e9';
      for (let i = 0; i < n; i++) { const x = r() * W, y = H * (0.06 + r() * 0.22), k = 0.6 + r() * 0.8; s += cloud(x, y, k * H / 720, cc); }
    }
    return s;
  }
  function cloud(x, y, k, c) {
    return `<g transform="translate(${x},${y}) scale(${k})" fill="${c}"><ellipse cx="0" cy="0" rx="46" ry="22"/><circle cx="-24" cy="-8" r="20"/><circle cx="6" cy="-18" r="26"/><circle cx="32" cy="-6" r="18"/></g>`;
  }

  function wave(W, y, amp, len, r, fill, bottom, w = sw) {
    let d = `M0,${bottom}L0,${y}`; const ph = r() * 6;
    for (let x = 0; x <= W + 20; x += 20) d += `L${x},${y + Math.sin(x / len + ph) * amp + Math.sin(x / (len * 0.37) + ph * 2) * amp * 0.3}`;
    d += `L${W},${bottom}Z`;
    return `<path d="${d}" fill="${fill}" stroke="${OL}" stroke-width="${w}" stroke-linejoin="round" opacity="1"/>`;
  }

  // ------------------------------------------------ backdrops (sit on the horizon line hz)
  function cityOrient(W, H, hz, r, o) {
    const k = H / 720, wallC = o.wall || '#e9d7ad', wallD = shade(wallC, -0.12);
    let s = '';
    const wy = hz - 52 * k;
    // buildings behind wall
    for (let x = W * 0.05; x < W * 0.97; x += (30 + r() * 40) * k) {
      const h = (30 + r() * 60) * k, w = (26 + r() * 30) * k;
      s += R(x, wy - h, w, h + 10, r() < 0.5 ? wallC : shade(wallC, 0.15), `stroke-width="2"`);
      if (r() < 0.6) s += `<rect x="${x + w * 0.35}" y="${wy - h * 0.6}" width="${w * 0.3}" height="${h * 0.25}" fill="#3a5a7a" rx="2"/>`;
      if (r() < 0.25) { const dc = r() < 0.4 ? '#9ba7b3' : wallC; s += P(`M${x + 2},${wy - h}A${w / 2 - 2},${w / 2 - 2} 0 0 1 ${x + w - 2},${wy - h}Z`, dc, 2); }
    }
    // big gold dome
    if (o.goldDome !== false) {
      const cx = W * (o.domeX || 0.6), dw = 62 * k;
      s += R(cx - dw * 1.4, wy - 70 * k, dw * 2.8, 75 * k, '#f1e7d0') + [...Array(9)].map((_, i) => `<rect x="${cx - dw * 1.2 + i * dw * 0.3}" y="${wy - 50 * k}" width="${dw * 0.14}" height="${24 * k}" rx="${dw * 0.07}" fill="#2a5a9a"/>`).join('');
      s += R(cx - dw * 0.8, wy - 92 * k, dw * 1.6, 24 * k, '#f1e7d0') + P(`M${cx - dw * 0.85},${wy - 92 * k}C${cx - dw * 0.85},${wy - 150 * k} ${cx + dw * 0.85},${wy - 150 * k} ${cx + dw * 0.85},${wy - 92 * k}Z`, o.domeColor || '#f2c230') + `<path d="M${cx},${wy - 134 * k}v${-14 * k}" stroke="${OL}" stroke-width="2.4"/>`;
    }
    // minarets
    for (const mx of o.minarets || [0.32, 0.8]) { const x = W * mx; s += R(x - 7 * k, wy - 120 * k, 14 * k, 125 * k, '#efe2c4', 'stroke-width="2"') + P(`M${x - 10 * k},${wy - 120 * k}L${x},${wy - 146 * k}L${x + 10 * k},${wy - 120 * k}Z`, '#9ba7b3', 2) + R(x - 11 * k, wy - 96 * k, 22 * k, 6 * k, '#efe2c4', 'stroke-width="2"'); }
    // wall with crenellations and towers
    let d = `M0,${hz + 4}V${wy}`;
    for (let x = 0; x < W; x += 16 * k) d += `H${x + 8 * k}V${wy - 8 * k}H${x + 16 * k}V${wy}`;
    d += `V${hz + 4}Z`;
    s += P(d, wallC, 2.4);
    s += `<rect x="0" y="${wy + 6 * k}" width="${W}" height="${hz - wy}" fill="${wallD}" opacity=".3"/>`;
    for (const tx of [0.08, 0.27, 0.47, 0.7, 0.9]) { const x = W * tx, tw = 34 * k; let td = `M${x - tw / 2},${hz + 4}V${wy - 26 * k}`; for (let i = 0; i < 4; i++) td += `h${tw / 8}v${-7 * k}h${tw / 8}v${7 * k}`; td += `V${hz + 4}Z`; s += P(td, shade(wallC, 0.05), 2.4); }
    // cypress trees
    for (const cx of [0.16, 0.4, 0.55, 0.86]) { const x = W * cx; s += P(`M${x},${wy - 60 * k}C${x + 10 * k},${wy - 30 * k} ${x + 9 * k},${wy} ${x},${wy + 4 * k}C${x - 9 * k},${wy} ${x - 10 * k},${wy - 30 * k} ${x},${wy - 60 * k}Z`, '#3f6b3a', 2); }
    return s;
  }
  function cityEU(W, H, hz, r, o) {
    const k = H / 720, wc = o.wall || '#cfc6b6'; let s = '';
    const wy = hz - 44 * k;
    for (let x = W * 0.02; x < W; x += (34 + r() * 30) * k) {
      const h = (40 + r() * 60) * k, w = (30 + r() * 24) * k;
      s += R(x, wy - h, w, h + 8, r() < 0.5 ? '#efe4d0' : '#e0cfb2', 'stroke-width="2"') + P(`M${x - 3},${wy - h}L${x + w / 2},${wy - h - 26 * k}L${x + w + 3},${wy - h}Z`, r() < 0.6 ? '#a8432e' : '#6b6f78', 2);
      s += `<path d="M${x},${wy - h * 0.5}H${x + w}M${x + w / 2},${wy - h}V${wy}" stroke="#6b4a2a" stroke-width="2"/>`;
    }
    const cx = W * (o.churchX || 0.62);
    s += R(cx - 22 * k, wy - 150 * k, 44 * k, 160 * k, '#d8d0c2') + P(`M${cx - 26 * k},${wy - 150 * k}L${cx},${wy - 230 * k}L${cx + 26 * k},${wy - 150 * k}Z`, '#6b6f78') + `<path d="M${cx - 8 * k},${wy - 100 * k}a8,10 0 0 1 ${16 * k},0v${20 * k}h${-16 * k}z" fill="#2a3a5a"/>`;
    let d = `M0,${hz + 4}V${wy}`; for (let x = 0; x < W; x += 18 * k) d += `H${x + 9 * k}V${wy - 9 * k}H${x + 18 * k}V${wy}`; d += `V${hz + 4}Z`;
    s += P(d, wc, 2.4);
    for (const tx of [0.1, 0.35, 0.82]) { const x = W * tx; s += R(x - 20 * k, wy - 40 * k, 40 * k, hz - wy + 44 * k, shade(wc, 0.06)) + P(`M${x - 24 * k},${wy - 40 * k}L${x},${wy - 84 * k}L${x + 24 * k},${wy - 40 * k}Z`, '#6b6f78'); }
    return s;
  }
  function cityModern(W, H, hz, r, o) {
    const k = H / 720; let s = '';
    for (let x = 0; x < W; x += (50 + r() * 40) * k) {
      const h = (60 + r() * 120) * k, w = (46 + r() * 40) * k, c = ['#b5654a', '#c9b89a', '#8d8f96', '#a65a3e'][Math.floor(r() * 4)];
      s += R(x, hz - h, w, h + 6, c, 'stroke-width="2"');
      for (let yy = hz - h + 10 * k; yy < hz - 14 * k; yy += 18 * k) for (let xx = x + 8 * k; xx < x + w - 10 * k; xx += 14 * k) s += `<rect x="${xx}" y="${yy}" width="${7 * k}" height="${10 * k}" fill="#36475e"/>`;
      if (r() < 0.4) { s += R(x + w * 0.7, hz - h - 24 * k, 8 * k, 24 * k, '#7a4a3a', 'stroke-width="2"'); if (o.smoke) s += `<circle cx="${x + w * 0.74}" cy="${hz - h - 40 * k}" r="${12 * k}" fill="#8a8a8a" opacity=".5"/><circle cx="${x + w * 0.8}" cy="${hz - h - 60 * k}" r="${16 * k}" fill="#8a8a8a" opacity=".35"/>`; }
    }
    return s;
  }
  function ruins(W, H, hz, r) {
    const k = H / 720; let s = '';
    for (let x = 0; x < W; x += (60 + r() * 60) * k) {
      const h = (40 + r() * 140) * k, w = (40 + r() * 60) * k;
      let d = `M${x},${hz + 4}V${hz - h * 0.7}L${x + w * 0.3},${hz - h}L${x + w * 0.5},${hz - h * 0.6}L${x + w * 0.7},${hz - h * 0.85}L${x + w},${hz - h * 0.4}V${hz + 4}Z`;
      s += P(d, r() < 0.5 ? '#8f8579' : '#a79b8b', 2);
      for (let i = 0; i < 3; i++) s += `<rect x="${x + w * (0.15 + i * 0.28)}" y="${hz - h * 0.5}" width="${8 * k}" height="${12 * k}" fill="#2b2b2b"/>`;
    }
    for (let i = 0; i < 3; i++) { const x = r() * W; s += `<path d="M${x},${hz}C${x - 30 * k},${hz - 120 * k} ${x + 40 * k},${hz - 200 * k} ${x + 10 * k},${hz - 320 * k}" stroke="#5d5d5d" stroke-width="${40 * k}" stroke-linecap="round" fill="none" opacity=".35"/>`; }
    return s;
  }
  function castle(W, H, hz, r, o) {
    const k = H / 720, c = o.wall || '#b9b2a6', x0 = W * (o.castleX || 0.62); let s = '';
    s += P(`M${x0 - 260 * k},${hz + 4}C${x0 - 180 * k},${hz - 70 * k} ${x0 + 180 * k},${hz - 70 * k} ${x0 + 260 * k},${hz + 4}Z`, '#8fa864', 2.4);
    const by = hz - 60 * k;
    s += R(x0 - 120 * k, by - 70 * k, 240 * k, 80 * k, c);
    for (const tx of [-130, -40, 40, 130]) { const x = x0 + tx * k, h = (tx === -40 || tx === 40 ? 150 : 110) * k; let d = `M${x - 22 * k},${by + 10}V${by - h}`; for (let i = 0; i < 4; i++) d += `h${5.5 * k}v${-8 * k}h${5.5 * k}v${8 * k}`; d += `V${by + 10}Z`; s += P(d, shade(c, 0.05)) + `<rect x="${x - 4 * k}" y="${by - h + 26 * k}" width="${8 * k}" height="${14 * k}" fill="#2b2b2b"/>`; }
    s += `<path d="M${x0 - 16 * k},${by + 10}V${by - 22 * k}a${16 * k},${16 * k} 0 0 1 ${32 * k},0V${by + 10}Z" fill="#3a2a20"/>`;
    if (o.flag) s += `<path d="M${x0 + 40 * k},${by - 150 * k}v${-40 * k}" stroke="${OL}" stroke-width="3"/>` + P(`M${x0 + 40 * k},${by - 190 * k}h${34 * k}v${20 * k}h${-34 * k}Z`, o.flag, 2);
    return s;
  }
  function camp(W, H, hz, r, o, military) {
    const k = H / 720; let s = '';
    const tents = o.tents || [0.06, 0.22, 0.78, 0.94];
    tents.forEach((tx, i) => {
      const x = W * tx, y = hz + (14 + (i % 2) * 18) * k, s2 = (0.9 + (i % 3) * 0.12) * k;
      if (military) s += `<g transform="translate(${x},${y}) scale(${s2})">${Prop.svg({ type: 'tent', style: 'military', color: o.tentColor })}</g>`;
      else s += `<g transform="translate(${x},${y}) scale(${s2})">${Prop.svg({ type: 'tent', color: o.tentColor || '#f4efe6', stripe: o.stripe || '#c0392b' })}</g>`;
    });
    (o.flags || [0.36, 0.64]).forEach((fx) => { s += `<g transform="translate(${W * fx},${hz + 6 * k}) scale(${k})">${Prop.svg({ type: 'flagpole', color: o.flagColor || '#fff', emblem: o.flagEmblem || { type: 'cross', color: '#c62828' } })}</g>`; });
    return s;
  }
  function sea(W, H, hz, r) {
    const k = H / 720;
    return `<rect x="0" y="${hz - 40 * k}" width="${W}" height="${H}" fill="#3d7fbf"/>` + [...Array(10)].map(() => { const x = r() * W, y = hz - 30 * k + r() * 40 * k; return `<path d="M${x},${y}q8,-5 16,0q8,-5 16,0" stroke="#d6ecff" stroke-width="2" fill="none"/>`; }).join('');
  }

  // ------------------------------------------------ interiors (full frame)
  function interior(kind, W, H, o) {
    const k = H / 720, fy = H * (o.floor || 0.78); let s = '';
    if (kind === 'tent') {
      const a = o.color || '#8e2b2b', b = o.color2 || '#d9b77c';
      for (let x = 0, i = 0; x < W; x += 70 * k, i++) s += `<rect x="${x}" y="0" width="${70 * k}" height="${fy}" fill="${i % 2 ? b : a}"/>`;
      s += `<path d="M0,0H${W}V${40 * k}C${W * 0.75},${70 * k} ${W * 0.25},${70 * k} 0,${40 * k}Z" fill="${shade(a, -0.2)}"/>`;
      s += `<defs><radialGradient id="lampg${UID}"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".45"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs><circle cx="${W * (o.lampX || 0.6)}" cy="${H * 0.2}" r="${H * 0.3}" fill="url(#lampg${UID++})"/><path d="M${W * (o.lampX || 0.6)},0V${H * 0.17}" stroke="${OL}" stroke-width="2"/><circle cx="${W * (o.lampX || 0.6)}" cy="${H * 0.19}" r="${9 * k}" fill="#ffd166" stroke="${OL}" stroke-width="2"/>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#5c4632"/><rect x="0" y="${fy}" width="${W}" height="${6 * k}" fill="#3e2e20"/>`;
    } else if (kind === 'palace') {
      const wc = o.color || '#ecdcb8';
      s += `<rect width="${W}" height="${fy}" fill="${wc}"/>`;
      for (let x = W * 0.04; x < W; x += 190 * k) s += `<path d="M${x},${fy}V${H * 0.32}a${60 * k},${70 * k} 0 0 1 ${120 * k},0V${fy}Z" fill="${shade(wc, -0.35)}" stroke="${OL}" stroke-width="2.4"/><rect x="${x + 128 * k}" y="${H * 0.18}" width="${22 * k}" height="${fy - H * 0.18}" fill="${shade(wc, 0.1)}" stroke="${OL}" stroke-width="2.4"/>`;
      s += `<rect x="0" y="0" width="${W}" height="${H * 0.12}" fill="${shade(wc, -0.1)}" stroke="${OL}" stroke-width="2.4"/>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#b89a6a"/><path d="M${W * 0.3},${H}L${W * 0.4},${fy}H${W * 0.6}L${W * 0.7},${H}Z" fill="${o.carpet || '#8e2b2b'}" stroke="${OL}" stroke-width="2"/>`;
    } else if (kind === 'hall') {
      const wc = o.color || '#9c968c';
      s += `<rect width="${W}" height="${fy}" fill="${wc}"/>`;
      for (let y = 0, row = 0; y < fy; y += 36 * k, row++) for (let x = (row % 2) * -40 * k; x < W; x += 80 * k) s += `<rect x="${x}" y="${y}" width="${80 * k}" height="${36 * k}" fill="none" stroke="${shade(wc, -0.2)}" stroke-width="2"/>`;
      for (const bx of o.bannersX || [0.2, 0.8]) s += `<g transform="translate(${W * bx},${H * 0.08}) scale(${k})">${P('M-40,0H40V170L0,140L-40,170Z', o.banner || '#8e2b2b')}<g transform="translate(0,70)">${Char.emblem(o.bannerEmblem || { type: 'lion', color: '#f2c230' }, 1.4)}</g></g>`;
      for (const tx of [0.35, 0.65]) s += `<g transform="translate(${W * tx},${H * 0.36}) scale(${k})">${Prop.svg({ type: 'torch-wall' })}</g>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#6b4f36"/>`;
    } else if (kind === 'war-room' || kind === 'office') {
      const wc = o.color || (kind === 'office' ? '#d8cbb0' : '#bfb49c');
      s += `<rect width="${W}" height="${fy}" fill="${wc}"/><rect x="0" y="${fy - 30 * k}" width="${W}" height="${30 * k}" fill="${shade(wc, -0.25)}"/>`;
      if (kind === 'war-room') s += `<rect x="${W * 0.3}" y="${H * 0.1}" width="${W * 0.4}" height="${H * 0.36}" fill="#e9dfc4" stroke="${OL}" stroke-width="3"/><path d="M${W * 0.33},${H * 0.3}C${W * 0.4},${H * 0.15} ${W * 0.5},${H * 0.4} ${W * 0.6},${H * 0.2}C${W * 0.64},${H * 0.3} ${W * 0.66},${H * 0.38} ${W * 0.68},${H * 0.4}" fill="none" stroke="#7a9a6a" stroke-width="${10 * k}"/><path d="M${W * 0.4},${H * 0.36}L${W * 0.55},${H * 0.22}" stroke="#c62828" stroke-width="4" marker-end="url(#ah)"/>`;
      else s += `<rect x="${W * 0.62}" y="${H * 0.12}" width="${W * 0.22}" height="${H * 0.36}" fill="#a9d1ea" stroke="${OL}" stroke-width="3"/><path d="M${W * 0.73},${H * 0.12}V${H * 0.48}M${W * 0.62},${H * 0.3}H${W * 0.84}" stroke="${OL}" stroke-width="3"/>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#6b4f36"/>`;
    } else if (kind === 'church') {
      s += `<rect width="${W}" height="${fy}" fill="#b3a998"/>`;
      for (const x of [0.25, 0.5, 0.75]) s += `<path d="M${W * x - 40 * k},${H * 0.5}V${H * 0.2}a${40 * k},${50 * k} 0 0 1 ${80 * k},0V${H * 0.5}Z" fill="#3a6aa8" stroke="${OL}" stroke-width="3"/><path d="M${W * x},${H * 0.14}V${H * 0.5}M${W * x - 40 * k},${H * 0.32}H${W * x + 40 * k}" stroke="${OL}" stroke-width="3"/>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#7d7468"/>`;
    } else if (kind === 'trench') {
      s += sky(o.sky || 'overcast', W, H, H * 0.3, rnd(3)) + `<path d="M0,${H * 0.3}H${W}V${H}H0Z" fill="#6e5b43"/>`;
      s += P(`M0,${H * 0.28}H${W}V${H * 0.42}C${W * 0.7},${H * 0.44} ${W * 0.3},${H * 0.4} 0,${H * 0.44}Z`, '#7d6a4f');
      for (let x = 0; x < W; x += 60 * k) s += `<ellipse cx="${x + 30 * k}" cy="${H * 0.3}" rx="${32 * k}" ry="${14 * k}" fill="#b8a27a" stroke="${OL}" stroke-width="2"/>`;
      s += `<path d="M0,${H * 0.22}${[...Array(30)].map((_, i) => `L${i * W / 29},${H * (0.22 + (i % 2) * 0.03)}`).join('')}" stroke="#444" stroke-width="2" fill="none"/>`;
      for (let x = 0; x < W; x += 80 * k) s += `<rect x="${x}" y="${H * 0.5}" width="${14 * k}" height="${H * 0.3}" fill="#6b4f36" stroke="${OL}" stroke-width="2"/>`;
      s += `<rect x="0" y="${fy}" width="${W}" height="${H - fy}" fill="#5a4a36"/>` + [...Array(20)].map((_, i) => `<rect x="${i * W / 20}" y="${fy + 6 * k}" width="${W / 20 - 6 * k}" height="${14 * k}" fill="#8a6a46" stroke="${OL}" stroke-width="1.6"/>`).join('');
    }
    return s;
  }

  function svg(bg, W, H) {
    bg = bg || {};
    const r = rnd(bg.seed || 7);
    if (bg.flat) return `<rect width="${W}" height="${H}" fill="${bg.flat}"/>`;
    if (bg.interior) return interior(bg.interior, W, H, bg);
    const hz = H * (bg.horizon || 0.62);
    let s = sky(bg.sky || 'day', W, H, hz, r);
    const back = bg.backdrop || 'none', gk = bg.ground || 'grass', gc = bg.groundColor || GROUND[gk] || GROUND.grass;
    // far terrain
    if (back === 'mountains') { s += wave(W, hz - H * 0.22, H * 0.06, 90, r, '#a7b8c9', H, 2) + wave(W, hz - H * 0.12, H * 0.05, 60, r, '#8aa0b0', H, 2); }
    if (back === 'dunes' || (gk === 'desert' && back === 'none')) s += wave(W, hz - H * 0.07, H * 0.03, 110, r, shade(gc, 0.18), H, 2.2) + wave(W, hz - H * 0.02, H * 0.025, 80, r, shade(gc, 0.08), H, 2.2);
    if (back === 'hills' || (gk === 'grass' && back === 'none')) s += wave(W, hz - H * 0.06, H * 0.035, 120, r, shade(gc, 0.12), H, 2.2);
    if (back === 'forest') { s += wave(W, hz - H * 0.03, H * 0.02, 100, r, shade(gc, 0.1), H, 2); for (let x = 0; x < W; x += 26 * H / 720) s += `<g transform="translate(${x + r() * 10},${hz - H * 0.02}) scale(${(0.5 + r() * 0.3) * H / 720})">${Prop.svg({ type: 'tree', kind: r() < 0.5 ? 'pine' : 'oak' })}</g>`; }
    if (back === 'sea') s += sea(W, H, hz, r);
    if (back === 'city-orient') s += cityOrient(W, H, hz, r, bg);
    if (back === 'city-eu') s += cityEU(W, H, hz, r, bg);
    if (back === 'city-modern') s += cityModern(W, H, hz, r, bg);
    if (back === 'ruins') s += ruins(W, H, hz, r);
    if (back === 'castle') s += castle(W, H, hz, r, bg);
    // ground
    s += wave(W, hz, H * 0.012, 140, r, gc, H, 2.4);
    if (gk === 'grass' || gk === 'steppe') for (let i = 0; i < 40; i++) { const x = r() * W, y = hz + r() * (H - hz); s += `<path d="M${x},${y}l-3,-8M${x},${y}l0,-10M${x},${y}l3,-8" stroke="${shade(gc, -0.25)}" stroke-width="1.6"/>`; }
    if (gk === 'desert' || gk === 'sand') for (let i = 0; i < 14; i++) { const x = r() * W, y = hz + H * 0.05 + r() * (H - hz) * 0.8; s += `<path d="M${x},${y}q12,-5 24,0" stroke="${shade(gc, -0.18)}" stroke-width="2" fill="none"/>`; }
    if (gk === 'mud') for (let i = 0; i < 8; i++) { const x = r() * W, y = hz + H * 0.06 + r() * (H - hz) * 0.7; s += `<ellipse cx="${x}" cy="${y}" rx="${30 + r() * 40}" ry="${6 + r() * 6}" fill="${shade(gc, -0.25)}"/>`; }
    if (back === 'camp-medieval') s += camp(W, H, hz, r, bg, false);
    if (back === 'camp-military') s += camp(W, H, hz, r, bg, true);
    if (bg.tint) s += `<rect width="${W}" height="${H}" fill="${bg.tint}" opacity="${bg.tintOpacity || 0.25}"/>`;
    return s;
  }

  // ------------------------------------------------ props (ground at y=0, ~human scale: a person is 400 tall)
  const Prop = {
    svg(p) {
      const c = p.color;
      switch (p.type) {
        case 'table-map': return R(-140, -170, 280, 22, '#a8743e') + R(-120, -148, 16, 148, '#8a5a32') + R(104, -148, 16, 148, '#8a5a32') + P('M-120,-176L-96,-196H112L130,-176Z', '#f2e6c8') + `<path d="M-80,-186H70" stroke="#c0392b" stroke-width="3"/><ellipse cx="78" cy="-186" rx="14" ry="5" fill="#3d7fbf"/>`;
        case 'table': return R(-140, -170, 280, 22, c || '#a8743e') + R(-120, -148, 16, 148, '#8a5a32') + R(104, -148, 16, 148, '#8a5a32');
        case 'throne': return P('M-60,-330C-60,-360 60,-360 60,-330V-150H-60Z', c || '#8e2b2b') + R(-80, -160, 160, 40, '#c9a24a') + R(-80, -120, 20, 120, '#c9a24a') + R(60, -120, 20, 120, '#c9a24a') + P('M-70,-150V-300H-60V-150Z', '#c9a24a') + P('M70,-150V-300H60V-150Z', '#c9a24a');
        case 'tent': if (p.style === 'military') return P('M-120,0L-80,-150H80L120,0Z', c || '#6b6a3a') + P('M-80,-150L-100,0H-60Z', Char.shade(c || '#6b6a3a', -0.2)) + `<path d="M0,-150V0" stroke="${OL}" stroke-width="2.6"/><path d="M-20,0L0,-80L20,0Z" fill="#2b2b2b"/>`;
          return P('M-110,0L0,-190L110,0Z', c || '#f4efe6') + [...Array(5)].map((_, i) => `<path d="M${-88 + i * 44},0L0,-190L${-66 + i * 44},0Z" fill="${p.stripe || '#c0392b'}" opacity="${i % 2 ? 0 : 1}"/>`).join('') + P('M-110,0L0,-190L110,0Z', 'none') + `<path d="M0,-190v-40" stroke="${OL}" stroke-width="3"/>` + P('M0,-230h30v14h-30Z', p.stripe || '#c0392b', 2) + P('M-22,0L0,-70L22,0Z', '#3a2a20');
        case 'flagpole': { const fc = c || '#ffffff', e = p.emblem;
          return `<path d="M0,0V-260" stroke="${OL}" stroke-width="5"/>` + P('M2,-258C30,-268 60,-248 90,-258V-198C60,-188 30,-208 2,-198Z', fc) + (e ? `<g transform="translate(46,-228)">${Char.emblem(e, 0.75)}</g>` : '') + `<circle cy="-262" r="5" fill="#c9a24a" stroke="${OL}" stroke-width="2"/>`; }
        case 'campfire': return P('M-40,0L40,-14M-40,-14L40,0', 'none', 4) + `<path d="M-40,-4L40,-14M-40,-14L40,-4" stroke="#6b4a2a" stroke-width="10" stroke-linecap="round"/>` + P('M-26,-10C-30,-50 -8,-60 0,-100C8,-60 30,-50 26,-10Z', '#f59e0b') + `<path d="M-12,-12C-14,-36 -2,-44 0,-64C2,-44 14,-36 12,-12Z" fill="#fde68a"/>`;
        case 'cannon': return P('M-90,-70L70,-96L74,-72L-86,-48Z', c || '#3b3b3b') + `<circle cx="-30" cy="-40" r="40" fill="#8a5a32" stroke="${OL}" stroke-width="${sw}"/><circle cx="-30" cy="-40" r="8" fill="${OL}"/>` + [...Array(8)].map((_, i) => `<path d="M-30,-40L${-30 + 36 * Math.cos(i * 0.785)},${-40 + 36 * Math.sin(i * 0.785)}" stroke="${OL}" stroke-width="2.4"/>`).join('');
        case 'catapult': return R(-100, -40, 200, 24, '#8a5a32') + `<circle cx="-70" cy="-12" r="18" fill="#6b4a2a" stroke="${OL}" stroke-width="${sw}"/><circle cx="70" cy="-12" r="18" fill="#6b4a2a" stroke="${OL}" stroke-width="${sw}"/>` + P('M-20,-40L0,-130L20,-40Z', '#8a5a32') + `<path d="M0,-110L-90,-190" stroke="${OL}" stroke-width="12" stroke-linecap="round"/><path d="M0,-110L-90,-190" stroke="#a8743e" stroke-width="7" stroke-linecap="round"/>` + `<circle cx="-96" cy="-196" r="16" fill="#8d8d8d" stroke="${OL}" stroke-width="${sw}"/>`;
        case 'ship': { const sc = p.sail || '#f4efe6';
          if (p.style === 'warship') return P('M-260,-40L240,-40L200,30H-230Z', c || '#6d7680') + R(-120, -90, 160, 50, '#8a939c') + R(-40, -150, 40, 60, '#8a939c') + `<path d="M100,-70L200,-80" stroke="${OL}" stroke-width="10"/><path d="M-200,-60L-140,-64" stroke="${OL}" stroke-width="8"/>`;
          if (p.style === 'galley') return P('M-200,-40C-120,0 120,0 220,-50L190,-10C100,20 -120,20 -190,-14Z', c || '#8a5a32') + [...Array(9)].map((_, i) => `<path d="M${-150 + i * 34},-10L${-170 + i * 34},40" stroke="${OL}" stroke-width="4"/>`).join('') + `<path d="M0,-30V-230" stroke="${OL}" stroke-width="6"/>` + P('M-70,-220H70L60,-80H-60Z', sc) + (p.emblem ? `<g transform="translate(0,-150)">${Char.emblem(p.emblem, 1.4)}</g>` : '');
          return P('M-170,-60H180L140,0H-140Z', c || '#8a5a32') + `<path d="M-10,-60V-300M90,-60V-240" stroke="${OL}" stroke-width="6"/>` + P('M-90,-290C-60,-250 -60,-120 -90,-80H70C40,-120 40,-250 70,-290Z', sc) + P('M40,-230C60,-200 60,-120 40,-90H140C120,-120 120,-200 140,-230Z', sc) + (p.emblem ? `<g transform="translate(-10,-190)">${Char.emblem(p.emblem, 1.4)}</g>` : '') + (p.flag ? P('M-10,-300h40v24h-40Z', p.flag, 2) : ''); }
        case 'tank': { const tc = c || '#5b6340';
          return P('M-160,-20C-170,-40 -160,-70 -140,-70H140C160,-70 170,-40 160,-20C150,0 -150,0 -160,-20Z', '#3b3b3b') + [...Array(8)].map((_, i) => `<circle cx="${-126 + i * 36}" cy="-34" r="16" fill="#6b6b6b" stroke="${OL}" stroke-width="2.4"/>`).join('') + P('M-150,-70L-130,-110H130L150,-70Z', tc) + P('M-70,-110L-50,-160H60L80,-110Z', tc) + R(70, -146, 150, 14, Char.shade(tc, -0.1)) + (p.emblem ? `<g transform="translate(-10,-88)">${Char.emblem(p.emblem, 0.8)}</g>` : ''); }
        case 'plane': { const pc = c || '#6b7a50';
          return `<g>` + P('M-160,-10C-140,-30 120,-36 170,-14C150,4 -140,8 -160,-10Z', pc) + P('M-20,-20L-60,-110H-20L40,-20Z', Char.shade(pc, -0.1)) + P('M-20,0L-60,90H-20L40,0Z', Char.shade(pc, -0.15)) + P('M-150,-14L-176,-60H-150L-130,-18Z', pc) + `<circle cx="174" cy="-12" r="8" fill="#555" stroke="${OL}" stroke-width="2"/><path d="M178,-50V26" stroke="#666" stroke-width="5" opacity=".7"/>` + P('M60,-30C70,-46 100,-46 110,-30Z', '#a9d1ea', 2) + (p.emblem ? `<g transform="translate(-30,-62)">${Char.emblem(p.emblem, 0.8)}</g>` : '') + `</g>`; }
        case 'truck': return R(-150, -150, 190, 110, c || '#5b6340') + P('M40,-110H110L140,-70V-40H40Z', c || '#5b6340') + P('M60,-104H100L120,-72H60Z', '#a9d1ea', 2) + `<circle cx="-100" cy="-30" r="26" fill="#333" stroke="${OL}" stroke-width="${sw}"/><circle cx="90" cy="-30" r="26" fill="#333" stroke="${OL}" stroke-width="${sw}"/>`;
        case 'target': return `<circle r="100" fill="#c0392b" stroke="${OL}" stroke-width="${sw}" cy="-200"/><circle r="74" cy="-200" fill="#fff"/><circle r="50" cy="-200" fill="#c0392b"/><circle r="26" cy="-200" fill="#fff"/><circle r="12" cy="-200" fill="#d4a72c"/>`;
        case 'chest': return R(-60, -70, 120, 70, '#8a5a32') + P('M-60,-70C-60,-110 60,-110 60,-70Z', '#a8743e') + R(-10, -80, 20, 20, '#c9a24a') + (p.gold ? `<ellipse cx="0" cy="-88" rx="44" ry="12" fill="#f2c230" stroke="${OL}" stroke-width="2"/>` : '');
        case 'tree': {
          if (p.kind === 'palm') return `<path d="M0,0C-6,-80 6,-160 0,-230" stroke="${OL}" stroke-width="16" fill="none"/><path d="M0,0C-6,-80 6,-160 0,-230" stroke="#8a5a32" stroke-width="11" fill="none"/>` + [-150, -110, -60, -20, 20].map(a => P(`M0,-230C${80 * Math.cos(a * Math.PI / 180) * 0.5},${-230 + 80 * Math.sin(a * Math.PI / 180) * 0.5 - 30} ${90 * Math.cos(a * Math.PI / 180)},${-230 + 90 * Math.sin(a * Math.PI / 180)} ${100 * Math.cos(a * Math.PI / 180)},${-230 + 100 * Math.sin(a * Math.PI / 180) + 30}C${60 * Math.cos(a * Math.PI / 180)},${-230 + 40 * Math.sin(a * Math.PI / 180)} 20,-230 0,-230Z`, '#4f8a3a', 2)).join('');
          if (p.kind === 'cypress') return R(-5, -30, 10, 30, '#6b4a2a') + P('M0,-260C30,-160 28,-60 0,-24C-28,-60 -30,-160 0,-260Z', '#3f6b3a');
          if (p.kind === 'pine') return R(-6, -40, 12, 40, '#6b4a2a') + P('M0,-220L50,-100H24L66,-40H-66L-24,-100H-50Z', '#3f6b3a');
          return R(-10, -90, 20, 90, '#7a4b2a') + `<g fill="#5d9a45" stroke="${OL}" stroke-width="${sw}"><circle cx="0" cy="-150" r="70"/><circle cx="-50" cy="-110" r="44"/><circle cx="52" cy="-112" r="44"/></g>`;
        }
        case 'barbed-wire': return [...Array(6)].map((_, i) => `<path d="M${-150 + i * 60},0L${-130 + i * 60},-60M${-130 + i * 60},0L${-150 + i * 60},-60" stroke="#6b4a2a" stroke-width="5"/>`).join('') + `<path d="M-160,-20Q-120,-60 -80,-20T0,-20T80,-20T160,-20M-160,-44Q-120,-80 -80,-44T0,-44T80,-44T160,-44" stroke="#555" stroke-width="2.4" fill="none"/>`;
        case 'sandbags': return [...Array(3)].map((_, r) => [...Array(5 - r)].map((_, i) => `<ellipse cx="${-120 + r * 30 + i * 60}" cy="${-14 - r * 26}" rx="34" ry="15" fill="#b8a27a" stroke="${OL}" stroke-width="2.4"/>`).join('')).join('');
        case 'crate': return R(-40, -80, 80, 80, '#a8743e') + `<path d="M-40,-80L40,0M40,-80L-40,0" stroke="${OL}" stroke-width="2.4"/>`;
        case 'well': return R(-60, -70, 120, 70, '#a9a39a') + `<path d="M-50,-70V-170M50,-70V-170" stroke="${OL}" stroke-width="8"/>` + P('M-70,-170L0,-210L70,-170Z', '#a8432e');
        case 'cart': return R(-110, -110, 200, 60, '#a8743e') + `<circle cx="-60" cy="-40" r="40" fill="none" stroke="${OL}" stroke-width="8"/><circle cx="50" cy="-40" r="40" fill="none" stroke="${OL}" stroke-width="8"/><path d="M90,-90L190,-70" stroke="${OL}" stroke-width="8"/>`;
        case 'siege-tower': return P('M-70,0L-50,-420H50L70,0Z', '#8a5a32') + [...Array(6)].map((_, i) => `<path d="M-64,${-60 - i * 64}H64" stroke="${OL}" stroke-width="3"/>`).join('') + `<circle cx="-40" cy="-10" r="22" fill="#6b4a2a" stroke="${OL}" stroke-width="2.6"/><circle cx="40" cy="-10" r="22" fill="#6b4a2a" stroke="${OL}" stroke-width="2.6"/>`;
        case 'ladder': return `<path d="M-30,0L-10,-360M30,0L50,-360" stroke="${OL}" stroke-width="8"/>` + [...Array(9)].map((_, i) => `<path d="M${-28 + i * 2.2},${-30 - i * 38}H${32 + i * 2.2}" stroke="#8a5a32" stroke-width="6"/>`).join('');
        case 'torch-wall': return R(-6, -10, 12, 60, '#6b4a2a') + P('M0,-60C-16,-40 -14,-20 0,-14C14,-20 16,-40 0,-60Z', '#f59e0b') + `<circle cy="-30" r="60" fill="#ffd166" opacity=".18"/>`;
        case 'horse': return Char.horse(p, 0, '');
        case 'body': return `<g transform="rotate(-90)">${Char.svg(p.spec || {}, { pose: 'idle', blink: 1 })}</g>`;
        case 'smoke': return `<g fill="#6d6d6d" opacity=".45"><circle cx="0" cy="-40" r="40"/><circle cx="30" cy="-100" r="54"/><circle cx="-10" cy="-170" r="66"/></g>`;
        case 'fire': return P('M-60,0C-70,-80 -20,-90 0,-170C20,-90 70,-80 60,0Z', '#f59e0b') + `<path d="M-26,0C-30,-50 -6,-60 0,-100C6,-60 30,-50 26,0Z" fill="#fde68a"/>`;
        case 'svg': return p.svg || '';
        case 'anim': { if (p.draw && window.X && window.X[p.draw]) return window.X[p.draw](p._t || 0, window.Engine.AH, { prop: true }, p) || ''; if (p.fn) { const f = new Function('return (' + p.fn + ')')(); return f(p._t || 0, window.Engine.AH, { prop: true }, p) || ''; } return ''; }
        default: return '';
      }
    },
  };

  window.Bg = { svg, sky, cloud, GROUND, SKY, rnd };
  window.Prop = Prop;
})();
