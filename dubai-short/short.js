/* Extra drawings for the Shorts "Dubai hat keinen einzigen Fluss" (vertical 720x1280 logical).
   Same style rules as chars.js / extra.js: outline #3a2a20, flat fills, round joins.
   Every function: (t, A, c, o) -> svg string, t = seconds since the element's `at`. */
(function () {
  const X = window.X, { P, R, Cc, T, cl, ez, bo, lerp, seg, mix, COL } = X.util, OL = '#3a2a20';
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

  // ---------------------------------------------------------------- running subtitles
  // p {t0 (scene start, absolute), chunks:[{s,e,text}], y, size}; words written *like this* are highlighted
  X.subs = (t, A, c, o) => {
    const p = o.p || {}, now = (p.t0 || 0) + t, W = c.W, H = c.H, u = c.u || 1;
    const ch = (p.chunks || []).find((k) => now >= k.s && now < k.e);
    if (!ch) return '';
    const k = bo(cl((now - ch.s) / 0.16)), size = (p.size || 58) * u, y = H * (p.y || 0.705);
    const words = ch.text.split(' ');
    const tsp = words.map((w, i) => { const hi = w.startsWith('*'); return `<tspan fill="${hi ? '#ffd23f' : '#ffffff'}">${esc(hi ? w.slice(1) : w)}${i < words.length - 1 ? ' ' : ''}</tspan>`; }).join('');
    const base = `font-family="'Patrick Hand', sans-serif" font-size="${size}" text-anchor="middle"`;
    return `<g transform="translate(${W / 2},${y}) scale(${0.8 + 0.2 * k})">` +
      `<text x="3" y="6" ${base} fill="rgba(0,0,0,.45)" stroke="rgba(0,0,0,.45)" stroke-width="${size * 0.22}" stroke-linejoin="round">${esc(ch.text.replace(/\*/g, ''))}</text>` +
      `<text x="0" y="0" ${base} paint-order="stroke" stroke="#1d1410" stroke-width="${size * 0.2}" stroke-linejoin="round">${tsp}</text></g>`;
  };

  // ---------------------------------------------------------------- "no river" badge: p {x,y,s}
  X.noRiver = (t, A, c, o) => {
    const p = o.p || {}, k = bo(seg(t, 0, 0.35)), x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.42), s = (p.s || 1) * k;
    const sl = ez(seg(t, 0.3, 0.3)), wob = 1 + 0.03 * Math.sin(t * 5);
    const river = 'M-74,-34C-44,-62 -24,4 4,-18S50,-60 78,-24';
    return `<g transform="translate(${x},${y}) scale(${s * wob})">` + Cc(0, 0, 96, '#ffffff', 5) +
      `<path d="${river}" stroke="${OL}" stroke-width="34" fill="none" stroke-linecap="round"/><path d="${river}" stroke="${COL.water}" stroke-width="26" fill="none" stroke-linecap="round"/>` +
      `<path d="M-70,12C-40,-12 -22,40 6,22S48,-10 74,18" stroke="${COL.waterL}" stroke-width="10" fill="none" stroke-linecap="round" opacity=".8"/>` +
      `<circle r="88" fill="none" stroke="#e0483e" stroke-width="18"/>` +
      (sl > 0 ? `<path d="M-62,-62L${lerp(-62, 62, sl)},${lerp(-62, 62, sl)}" stroke="#e0483e" stroke-width="18" stroke-linecap="round"/>` : '') + '</g>';
  };

  // ---------------------------------------------------------------- swimming pool in front of the actor: p {y, ringX, ringY}
  X.pool = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, y = H * (p.y || 0.68);
    let g = `<rect x="0" y="${y - 26}" width="${W}" height="26" fill="#efe6d6" stroke="${OL}" stroke-width="3"/>`;
    for (let x = 0; x < W; x += 48) g += `<path d="M${x},${y - 26}V${y}" stroke="#cdbfa6" stroke-width="2"/>`;
    g += `<rect x="0" y="${y}" width="${W}" height="${H - y}" fill="#3fb6ee" opacity=".93"/><rect x="0" y="${y}" width="${W}" height="14" fill="#9fe2ff" opacity=".8"/>`;
    for (let i = 0; i < 9; i++) { const xx = ((i * 97 + t * 30) % (W + 80)) - 40, yy = y + 40 + (i % 4) * 46; g += `<path d="M${xx},${yy}q16,-8 32,0t32,0" stroke="#d8f5ff" stroke-width="4" fill="none" opacity=".75"/>`; }
    // ladder
    g += `<path d="M${W * 0.86},${y - 70}V${y + 60}M${W * 0.93},${y - 70}V${y + 60}" stroke="${OL}" stroke-width="10" stroke-linecap="round"/><path d="M${W * 0.86},${y - 70}V${y + 60}M${W * 0.93},${y - 70}V${y + 60}" stroke="#d9dee3" stroke-width="5" stroke-linecap="round"/>`;
    g += `<path d="M${W * 0.86},${y - 70}q0,-26 ${-W * 0.04},-26M${W * 0.93},${y - 70}q0,-26 ${-W * 0.04},-26" stroke="${OL}" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M${W * 0.86},${y - 70}q0,-26 ${-W * 0.04},-26M${W * 0.93},${y - 70}q0,-26 ${-W * 0.04},-26" stroke="#d9dee3" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    if (p.ringX != null) { // swim ring around the waist (front half only)
      const rx = W * p.ringX, ry = H * (p.ringY || p.y || 0.68) + Math.sin(t * 2.4) * 4;
      g += `<path d="M${rx - 92},${ry}A92,30 0 0 0 ${rx + 92},${ry}L${rx + 58},${ry}A58,16 0 0 1 ${rx - 58},${ry}Z" fill="#ff5a5f" stroke="${OL}" stroke-width="3.4"/>`;
      g += `<path d="M${rx - 40},${ry + 14}L${rx - 30},${ry + 28}M${rx + 30},${ry + 14}L${rx + 40},${ry + 28}" stroke="#fff" stroke-width="12"/>`;
    }
    return g;
  };

  // ---------------------------------------------------------------- indoor ski hall in the desert: p {x,y,s}
  X.skiHall = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.6), s = p.s || 1;
    let g = `<g transform="translate(${x},${y}) scale(${s})">`;
    // supports
    for (let i = 0; i < 5; i++) { const xx = -230 + i * 110, top = lerp(-90, -300, (xx + 300) / 600); g += R(xx - 9, top + 10, 18, -top - 10, '#9aa3ad', 2.6); }
    // slanted tube
    g += P('M-310,-40L-310,-120L300,-360L300,-250Z', '#dfe5ea', 4);
    g += P('M-310,-40L300,-250L300,-226L-310,-16Z', '#b9c3cc', 3);
    // window strip with the snow slope inside
    const win = 'M-280,-62L-280,-104L270,-322L270,-278Z';
    g += `<clipPath id="skiWin"><path d="${win}"/></clipPath><path d="${win}" fill="#cfe8fb" stroke="${OL}" stroke-width="3"/>`;
    g += `<g clip-path="url(#skiWin)"><path d="M-300,-60L280,-280V-260L-300,-40Z" fill="#ffffff"/>`;
    const r = A.rnd(3);
    for (let i = 0; i < 26; i++) { const fx = -280 + r() * 560, fy = ((-330 + r() * 300 + t * 40) % 300) - 330 + 300 * (fx > 0 ? 0 : 0); g += `<circle cx="${fx}" cy="${Math.min(fy + 330, lerp(-60, -280, (fx + 300) / 580)) - 2 - (r() * 20)}" r="${2.5 + r() * 2}" fill="#fff" stroke="#9fc6e4" stroke-width="1"/>`; }
    for (let i = 0; i < 3; i++) { const k = ((t * 0.22 + i / 3) % 1), sx = lerp(220, -240, k), sy = lerp(-268, -76, k); g += `<g transform="translate(${sx},${sy - 10}) rotate(${-21})"><path d="M-12,4H12" stroke="${OL}" stroke-width="3"/><circle cx="0" cy="-12" r="6" fill="${['#e53935', '#1e88e5', '#fdd835'][i]}" stroke="${OL}" stroke-width="2"/><path d="M0,-6V2" stroke="${OL}" stroke-width="4"/></g>`; }
    g += '</g>';
    // SKI sign with snowflake
    g += `<g transform="translate(-170,-170) rotate(-21)">` + R(-70, -30, 140, 60, '#1e88e5', 3, 'rx="12"') + T(14, 16, 'SKI', 44, '#fff', 'middle', 'none', 0);
    g += `<g transform="translate(-44,0)" stroke="#fff" stroke-width="4" stroke-linecap="round"><path d="M0,-18V18M-16,-9L16,9M-16,9L16,-9"/></g></g>`;
    return g + '</g>';
  };
  // hot sun with heat shimmer: p {x,y,s}
  X.hotSun = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.82), y = c.H * (p.y || 0.12), s = p.s || 1;
    let g = `<g transform="translate(${x},${y}) scale(${s * (1 + 0.04 * Math.sin(t * 4))})">`;
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + t * 0.4; g += `<path d="M${Math.cos(a) * 70},${Math.sin(a) * 70}L${Math.cos(a) * 100},${Math.sin(a) * 100}" stroke="#ffb300" stroke-width="10" stroke-linecap="round"/>`; }
    g += Cc(0, 0, 56, '#ffd23f', 4) + `<circle cx="-18" cy="-18" r="18" fill="#fff3b0" opacity=".7"/></g>`;
    for (let i = 0; i < 4; i++) { const yy = c.H * (p.shimmerY || 0.62) - i * 22; g += `<path d="M${c.W * 0.06 + i * 30},${yy}q20,${-10 * Math.sin(t * 4 + i)} 40,0t40,0t40,0" stroke="#fff6d8" stroke-width="3" fill="none" opacity=".55"/>`; }
    return g;
  };

  // ---------------------------------------------------------------- bobbing question mark: p {x,y,s}
  X.bigQ = (t, A, c, o) => {
    const p = o.p || {}, k = bo(seg(t, 0, 0.4)), x = c.W * (p.x || 0.7), y = c.H * (p.y || 0.25) + Math.sin(t * 3) * 8, s = (p.s || 1) * k;
    return `<g transform="translate(${x},${y}) scale(${s}) rotate(${Math.sin(t * 2) * 8})">` + Cc(0, 0, 70, '#ffffff', 5) + T(0, 36, '?', 110, '#e0483e', 'middle', 'none', 0) + '</g>';
  };

  // ---------------------------------------------------------------- desalination plant, vertical layout: p {saltAt, outAt}
  X.desalV = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * 0.44, shore = W * 0.36;
    let g = '';
    // sea (left) and beach
    g += `<path d="M0,${hz}H${shore}C${shore + 40},${hz + 80} ${shore - 20},${H * 0.6} ${shore + 30},${H * 0.66}H0Z" fill="#2e86d4" stroke="${OL}" stroke-width="3"/>`;
    for (let i = 0; i < 6; i++) { const xx = ((i * 61 + t * 26) % (shore - 30)), yy = hz + 30 + i * 34; g += `<path d="M${xx},${yy}q12,-7 24,0t24,0" stroke="#bfe6ff" stroke-width="4" fill="none"/>`; }
    // intake pipe from the sea into the plant
    const py = H * 0.6, px0 = W * 0.08, px1 = W * 0.46;
    g += `<path d="M${px0},${py}H${px1}" stroke="${OL}" stroke-width="26" stroke-linecap="round"/><path d="M${px0},${py}H${px1}" stroke="#7d8894" stroke-width="18" stroke-linecap="round"/><path d="M${px0},${py}H${px1}" stroke="#6fb3e0" stroke-width="7" stroke-dasharray="18 14" stroke-dashoffset="${-t * 70}"/>`;
    g += `<g transform="translate(${W * 0.1},${py - 46}) scale(.38)">${X.ICON.salt()}</g>`;
    // plant
    const bx = W * 0.46, by = H * 0.64, bw = W * 0.42, bh = H * 0.16;
    g += R(bx, by - bh, bw, bh, '#eef1f4', 4) + `<path d="M${bx - 10},${by - bh}H${bx + bw + 10}L${bx + bw - 16},${by - bh - 30}H${bx + 16}Z" fill="#c9d3dc" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
    for (let i = 0; i < 5; i++) g += R(bx + 18 + i * (bw - 30) / 5, by - bh + 24, (bw - 30) / 5 - 14, 30, '#9fd8ff', 2.4);
    g += `<path d="M${bx},${by - 46}H${bx + bw}" stroke="${COL.water}" stroke-width="10"/>`;
    for (let i = 0; i < 4; i++) g += R(bx + bw - 30 - i * 30, by - bh - 70, 20, 44, '#e9eef3', 3, 'rx="8"');
    // chute on top for salt
    const cx = bx + bw * 0.3, cy = by - bh - 30;
    g += P(`M${cx - 26},${cy}L${cx - 16},${cy - 56}H${cx + 16}L${cx + 26},${cy}Z`, '#b9c3cc', 3);
    // fresh water out (right, down)
    g += `<path d="M${bx + bw - 4},${by - 20}H${W - 10}" stroke="${OL}" stroke-width="22"/><path d="M${bx + bw - 4},${by - 20}H${W - 10}" stroke="#d9dee3" stroke-width="15"/><path d="M${bx + bw},${by - 20}H${W - 10}" stroke="${COL.water}" stroke-width="7" stroke-dasharray="16 10" stroke-dashoffset="${-t * 90}"/>`;
    // salt flying out of the chute onto a pile at the right
    const sa = p.saltAt != null ? p.saltAt : 1;
    if (t > sa) {
      const pk = ez(cl((t - sa) / 1.6)), pxl = W * 0.8, pyl = by - bh - 8;
      g += `<path d="M${pxl - 110 * pk - 20},${pyl}Q${pxl},${pyl - 120 * pk - 10} ${pxl + 110 * pk + 20},${pyl}Z" fill="#f6f7f9" stroke="${OL}" stroke-width="3"/>`;
      const r = A.rnd(12);
      for (let i = 0; i < 18; i++) {
        const ph = (t - sa) * 1.3 + r(); const f = ph % 1; if (t - sa < r() * 0.4) continue;
        const sx = lerp(cx, pxl + (r() - 0.5) * 90, f), sy = lerp(cy - 56, pyl - 30, f) - Math.sin(f * Math.PI) * 150;
        g += `<rect x="${sx}" y="${sy}" width="14" height="14" fill="#fff" stroke="#8d97a1" stroke-width="2" transform="rotate(${30 + f * 200} ${sx + 7} ${sy + 7})"/>`;
      }
      g += T(pxl, pyl - 130 * pk - 30, 'Salz', 50, OL, 'middle', '#fff', 7);
    }
    return g;
  };

  // ---------------------------------------------------------------- sink with a "memory bubble" of the sea: p {x,y,s,fillAt,seaAt}
  X.sinkSea = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), y = c.H * (p.y || 0.6), s = p.s || 1;
    let g = X.sink(t, A, c, o);
    if (p.seaAt != null && t > p.seaAt) {
      const k = bo(seg(t, p.seaAt, 0.45)), bx = x + 60 * s, by = y - 360 * s;
      g += `<circle cx="${x + 40 * s}" cy="${y - 190 * s}" r="${10 * k}" fill="#fff" stroke="${OL}" stroke-width="3"/><circle cx="${x + 52 * s}" cy="${y - 238 * s}" r="${16 * k}" fill="#fff" stroke="${OL}" stroke-width="3"/>`;
      g += `<g transform="translate(${bx},${by}) scale(${k})">${X.cloudSvg(0, 0, 0.9, '#ffffff')}<clipPath id="bubC"><rect x="-150" y="-46" width="300" height="120" rx="44"/></clipPath><g clip-path="url(#bubC)"><rect x="-160" y="-6" width="330" height="100" fill="#2e86d4"/>`;
      for (let i = 0; i < 4; i++) g += `<path d="M${-150 + i * 80 + Math.sin(t * 2) * 6},${6}q14,-9 28,0t28,0" stroke="#bfe6ff" stroke-width="5" fill="none"/>`;
      g += `<g transform="translate(${-10 + Math.sin(t * 1.6) * 40},42) scale(.6)">${X.animal.fish(t, false)}</g></g></g>`;
    }
    return g;
  };

  // ---------------------------------------------------------------- kitchen wall tiles + cabinet: p {y1}
  X.tiles = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, y1 = H * (p.y1 || 0.6); let g = `<rect x="0" y="0" width="${W}" height="${y1}" fill="#eaf4f6"/>`;
    for (let y = 0; y < y1; y += 60) g += `<path d="M0,${y}H${W}" stroke="#c6dbe0" stroke-width="2.4"/>`;
    for (let x = 0, i = 0; x < W; x += 60, i++) g += `<path d="M${x},0V${y1}" stroke="#c6dbe0" stroke-width="2.4"/>`;
    g += `<rect x="0" y="${y1 + 50}" width="${W}" height="${H - y1}" fill="#c99a6b" stroke="${OL}" stroke-width="3"/>`;
    for (let x = 30; x < W; x += 230) g += R(x, y1 + 80, 200, 260, '#d6ac7f', 3, 'rx="8"') + `<path d="M${x + 170},${y1 + 200}V${y1 + 240}" stroke="${OL}" stroke-width="6" stroke-linecap="round"/>`;
    return g;
  };

  // ---------------------------------------------------------------- fishing hook ("Haken") dropping in: p {x}
  X.hook = (t, A, c, o) => {
    const p = o.p || {}, x = c.W * (p.x || 0.5), k = bo(seg(t, 0, 0.55)), y = lerp(-c.H * 0.2, c.H * 0.4, k);
    const rot = Math.sin(t * 3.2) * 10 * Math.exp(-t * 0.8);
    const hookPath = 'M0,0V150C0,214 -84,214 -84,150V120L-104,148';
    return `<path d="M${x},0V${y}" stroke="#d9dee3" stroke-width="4"/><g transform="translate(${x},${y}) rotate(${rot}) scale(1.35)">` +
      `<circle cx="0" cy="-8" r="12" fill="none" stroke="${OL}" stroke-width="12"/><circle cx="0" cy="-8" r="12" fill="none" stroke="#b9c3cc" stroke-width="6"/>` +
      `<path d="${hookPath}" stroke="${OL}" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${hookPath}" stroke="#c9d3dc" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>` +
      `<path d="M4,20V140" stroke="#fff" stroke-width="4" opacity=".7" stroke-linecap="round"/></g>`;
  };

  // ---------------------------------------------------------------- brine outfall, underwater cross-section: p {flowAt, plumeDur}
  X.brineV = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, surf = H * 0.3, bed = H * 0.66;
    let g = '';
    // shore + plant (top right)
    g += P(`M${W * 0.52},${surf}C${W * 0.6},${surf - 30} ${W * 0.7},${surf - 40} ${W},${surf - 44}V${H}H${W * 0.9}C${W * 0.8},${H * 0.5} ${W * 0.66},${surf + 40} ${W * 0.52},${surf}Z`, COL.sand, 3);
    const bx = W * 0.66, by = surf - 40;
    g += R(bx, by - 110, 200, 110, '#eef1f4', 3.4) + `<path d="M${bx - 8},${by - 110}H${bx + 208}L${bx + 186},${by - 134}H${bx + 14}Z" fill="#c9d3dc" stroke="${OL}" stroke-width="3.4" stroke-linejoin="round"/>`;
    for (let i = 0; i < 4; i++) g += R(bx + 14 + i * 46, by - 86, 30, 24, '#9fd8ff', 2.2);
    // sea
    g += `<rect x="0" y="${surf}" width="${W * 0.9}" height="${bed - surf}" fill="#2a78b8" opacity=".95"/>`;
    g += `<path d="M0,${surf}H${W * 0.55}" stroke="#bfe6ff" stroke-width="5"/>`;
    for (let i = 0; i < 6; i++) { const yy = surf + 50 + i * 60, xx = ((i * 83 + t * 20) % (W * 0.5)); g += `<path d="M${xx},${yy}q14,-6 28,0" stroke="#8cc8f0" stroke-width="3" fill="none" opacity=".5"/>`; }
    // seabed
    g += `<path d="M0,${bed}C${W * 0.3},${bed - 14} ${W * 0.6},${bed + 10} ${W},${bed - 6}V${H}H0Z" fill="#c8a25a" stroke="${OL}" stroke-width="3"/>`;
    // pipe: plant -> down the slope -> along the seabed to the outlet
    const ox = W * 0.34, oy = bed - 30;
    const pipe = `M${bx + 40},${by - 2}C${W * 0.62},${surf + 120} ${W * 0.62},${bed - 30} ${W * 0.5},${oy}H${ox}`;
    g += `<path d="${pipe}" stroke="${OL}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="${pipe}" stroke="#aab4be" stroke-width="18" fill="none" stroke-linecap="round"/>`;
    const fa = p.flowAt || 0;
    if (t > fa) g += `<path d="${pipe}" stroke="#f2f4f6" stroke-width="7" fill="none" stroke-dasharray="16 12" stroke-dashoffset="${-t * 80}"/>`;
    // plume: heavy brine sinks and creeps along the seabed
    const k = ez(cl((t - fa - 0.3) / (p.plumeDur || 2.2)));
    if (k > 0) {
      const r = A.rnd(7);
      g += `<g opacity=".88">`;
      for (let i = 0; i < 9; i++) { const f = i / 8, cxp = lerp(ox, ox - W * 0.36 * k, f) + Math.sin(t * 1.5 + i) * 6, ry = 22 + 26 * k * (1 - f * 0.4), rx = 40 + 60 * k; g += `<ellipse cx="${cxp}" cy="${oy + 6 - ry * 0.3}" rx="${rx}" ry="${ry}" fill="#eef0f2" opacity="${0.75 - f * 0.35}"/>`; }
      g += '</g>';
      for (let i = 0; i < 24; i++) { const f = r(), xx = lerp(ox, ox - W * 0.36 * k, f) + (r() - 0.5) * 60, yy = oy - r() * 50 * k; g += `<rect x="${xx}" y="${yy + Math.sin(t * 2 + i) * 4}" width="9" height="9" fill="#fff" stroke="#9aa3ad" stroke-width="1.4" transform="rotate(25 ${xx} ${yy})"/>`; }
    }
    // a fish swimming away from the plume
    const fk = cl((t - fa - 0.8) / 2.5);
    g += `<g transform="translate(${lerp(W * 0.2, W * 0.08, fk) - (fk > 0 ? 0 : 0)},${surf + 110 + Math.sin(t * 2) * 8}) scale(.75)">${X.animal.fish(t, fk > 0.2, '#f39c3d')}</g>`;
    return g;
  };

  // ---------------------------------------------------------------- reef that turns pale + sad fish: p {bleachAt}
  X.reef = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, b = ez(cl((t - (p.bleachAt || 0.3)) / 1.2)), bed = H * 0.66;
    let g = `<rect x="0" y="0" width="${W}" height="${bed + 20}" fill="${mix('#2a78b8', '#7d97ab', b * 0.6)}"/>`;
    for (let i = 0; i < 7; i++) { const yy = 120 + i * 70, xx = ((i * 97 + t * 18) % W); g += `<path d="M${xx},${yy}q14,-6 28,0" stroke="#9fd0f0" stroke-width="3" fill="none" opacity=".45"/>`; }
    g += `<path d="M0,${bed}C${W * 0.3},${bed - 14} ${W * 0.6},${bed + 10} ${W},${bed - 6}V${H}H0Z" fill="#c8a25a" stroke="${OL}" stroke-width="3"/>`;
    const corals = [[0.18, bed + 8, 1.25], [0.52, bed + 2, 1.0], [0.84, bed + 10, 1.3]];
    for (const [fx, yy, s] of corals) {
      g += `<g transform="translate(${W * fx},${yy}) scale(${s})"><g opacity="${1 - b}">${X.animal.coral(false)}</g><g opacity="${b}">${X.animal.coral(true)}</g></g>`;
    }
    // salty haze
    g += `<rect x="0" y="${bed - 180}" width="${W}" height="200" fill="#eef0f2" opacity="${0.35 * b}"/>`;
    const r = A.rnd(4);
    for (let i = 0; i < 26; i++) { const xx = r() * W, yy = bed - r() * 200 + Math.sin(t * 1.4 + i) * 6; g += `<rect x="${xx}" y="${yy}" width="8" height="8" fill="#fff" stroke="#9aa3ad" stroke-width="1.2" opacity="${b}" transform="rotate(25 ${xx} ${yy})"/>`; }
    // fish
    const fish = [[0.3, 0.3, 1.2, '#f39c3d', 0], [0.68, 0.42, 0.9, '#ffcf3f', 1.4], [0.45, 0.52, 0.7, '#ff7f7f', 2.6]];
    for (const [fx, fy, s, col, ph] of fish) g += `<g transform="translate(${W * fx + Math.sin(t * 0.8 + ph) * 26},${H * fy + Math.sin(t * 1.7 + ph) * 10}) scale(${s})">${X.animal.fish(t + ph, b > 0.3, mix(col, '#b9b2a8', b * 0.5))}</g>`;
    return g;
  };

  // ---------------------------------------------------------------- giant straw from the mouth into the sea: p {mx,my, sx,sy, drainAt, sadAt}
  X.drinkSea = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, hz = H * (p.hz || 0.5);
    const drain = ez(cl((t - (p.drainAt || 0)) / 3.5)) * 26;
    let g = '';
    // sea on the right half, its level drops while drinking
    const seaTop = hz + drain;
    g += `<path d="M${W * 0.42},${hz}C${W * 0.5},${hz + 60} ${W * 0.46},${H * 0.66} ${W * 0.5},${H * 0.72}H${W}V${hz}Z" fill="#c8a25a" stroke="${OL}" stroke-width="3"/>`;
    g += `<clipPath id="seaClip"><path d="M${W * 0.42},${hz}C${W * 0.5},${hz + 60} ${W * 0.46},${H * 0.66} ${W * 0.5},${H * 0.72}H${W}V${hz}Z"/></clipPath>`;
    g += `<g clip-path="url(#seaClip)"><rect x="0" y="${seaTop}" width="${W}" height="${H}" fill="#2e86d4"/><path d="M0,${seaTop}H${W}" stroke="#bfe6ff" stroke-width="5"/>`;
    for (let i = 0; i < 5; i++) { const xx = W * 0.5 + ((i * 71 + t * 22) % (W * 0.5)), yy = seaTop + 40 + i * 42; g += `<path d="M${xx},${yy}q12,-7 24,0t24,0" stroke="#bfe6ff" stroke-width="4" fill="none"/>`; }
    if (p.sadAt != null && t > p.sadAt) { // the sea gets a sad face
      const k = bo(seg(t, p.sadAt, 0.4)), fx = W * 0.66, fy = seaTop + 150;
      g += `<g transform="translate(${fx},${fy}) scale(${k})"><circle cx="-34" cy="0" r="10" fill="${OL}"/><circle cx="34" cy="0" r="10" fill="${OL}"/><path d="M-30,50Q0,24 30,50" stroke="${OL}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M-48,-22L-22,-14M48,-22L22,-14" stroke="${OL}" stroke-width="5" stroke-linecap="round"/><path d="M-36,14C-40,30 -30,36 -26,26" fill="#bfe6ff" stroke="${OL}" stroke-width="2"/></g>`;
    }
    g += '</g>';
    // straw
    const mx = W * p.mx, my = H * p.my, ex = W * (p.sx || 0.78), ey = seaTop + 70;
    const path = `M${mx},${my}C${mx + W * 0.14},${my - H * 0.22} ${ex - W * 0.05},${H * 0.3} ${ex},${H * 0.38}L${ex},${ey}`;
    g += `<path d="${path}" stroke="${OL}" stroke-width="30" fill="none" stroke-linecap="round"/><path d="${path}" stroke="#ffffff" stroke-width="22" fill="none" stroke-linecap="round"/><path d="${path}" stroke="#e53935" stroke-width="22" fill="none" stroke-dasharray="18 18"/>`;
    g += `<path d="${path}" stroke="${COL.water}" stroke-width="8" fill="none" stroke-dasharray="10 26" stroke-dashoffset="${t * 120}" opacity=".85"/>`;
    return g;
  };

  // ---------------------------------------------------------------- end card: like + subscribe (vertical): p {likeAt, subAt}
  const thumb = (col, fill) => `<path d="M-30,-4H-10V44H-30Z" fill="${fill}" stroke="${col}" stroke-width="7" stroke-linejoin="round"/>` +
    `<path d="M-10,-4L10,-40C14,-50 30,-48 28,-32L24,-10H44C54,-10 58,0 54,10L46,38C44,44 40,46 34,46H-10Z" fill="${fill}" stroke="${col}" stroke-width="7" stroke-linejoin="round"/>`;
  X.endV = (t, A, c, o) => {
    const p = o.p || {}, W = c.W, H = c.H, la = p.likeAt != null ? p.likeAt : 0.7, sa = p.subAt != null ? p.subAt : 1.5;
    let g = '';
    // like button
    const liked = t > la, lk = bo(seg(t, 0.05, 0.4)) * (1 - 0.1 * Math.max(0, 1 - Math.abs(t - la) * 7));
    const lx = W * 0.5, ly = H * 0.4;
    g += `<g transform="translate(${lx},${ly}) scale(${lk})">` + Cc(0, 0, 96, liked ? '#1e88e5' : '#ffffff', 6) + `<g transform="translate(-10,-8) scale(1.5)">${thumb(liked ? '#ffffff' : OL, liked ? '#ffffff' : 'none')}</g></g>`;
    if (liked) { const e = seg(t, la, 0.6); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; g += `<circle cx="${lx + Math.cos(a) * (110 + 70 * e)}" cy="${ly + Math.sin(a) * (110 + 70 * e)}" r="${9 * (1 - e)}" fill="${['#ffd23f', '#e53935', '#1e88e5'][i % 3]}"/>`; } }
    g += T(lx, ly + 150, liked ? 'Danke!' : 'Like', 50, OL, 'middle', '#fff', 6);
    // subscribe pill + bell
    const subbed = t > sa, sk = bo(seg(t, 0.35, 0.4)) * (1 - 0.08 * Math.max(0, 1 - Math.abs(t - sa) * 7));
    const sx = W * 0.44, sy = H * 0.62;
    g += `<g transform="translate(${sx},${sy}) scale(${sk})">` + R(-210, -62, 420, 124, subbed ? '#9aa3ad' : '#e53935', 5, 'rx="62"') + T(0, 20, subbed ? 'ABONNIERT' : 'ABONNIEREN', 58, '#fff', 'middle', 'none', 0) + '</g>';
    g += `<g transform="translate(${sx + 280},${sy}) scale(${1.15 * bo(seg(t, 0.55, 0.4))}) rotate(${subbed ? Math.sin(t * 18) * 14 * Math.exp(-(t - sa) * 1.6) : 0})">${X.ICON.bell()}</g>`;
    // hand cursor: bottom -> like -> subscribe
    const m1 = ez(seg(t, la - 0.55, 0.5)), m2 = ez(seg(t, la + 0.25, sa - la - 0.3));
    const hx = lerp(lerp(W * 0.8, lx + 30, m1), sx + 60, m2), hy = lerp(lerp(H * 0.86, ly + 40, m1), sy + 30, m2);
    const press = (Math.abs(t - la) < 0.12 || Math.abs(t - sa) < 0.12) ? 0.85 : 1;
    g += `<g transform="translate(${hx},${hy}) scale(${1.6 * press})"><path d="M0,0V34C0,40 4,44 10,44H32C38,44 42,40 42,34V14C42,10 38,8 34,8C32,8 30,10 30,12V8C30,4 26,2 22,2C20,2 18,4 18,6V4C18,0 14,-2 10,-2C8,-2 6,0 6,2V-26C6,-30 2,-32 -2,-30C-4,-29 -6,-27 -6,-24V14L-12,8C-16,4 -22,6 -22,10C-22,12 -21,14 -20,15L0,40" fill="#ffffff" stroke="${OL}" stroke-width="3.4" stroke-linejoin="round"/></g>`;
    return g;
  };
})();
