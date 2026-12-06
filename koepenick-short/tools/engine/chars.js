/* Character builder — the fixed drawing style of the skill.
   Style rules (do not change per video): thick dark-brown outline, big round head (~1/4 of height),
   dot eyes with a white catch-light, flat colours with one soft shade, thin legs, tube arms, round hands.
   Only the COSTUME changes per era: headwear, hair, beard, garment, details, legs, weapon, shield, mount.

   Local coordinates: feet at (0,0), the figure is ~400 units tall and faces +x (right).
   Char.svg(spec, st) returns an SVG string. st = {pose, mouth, blink, walk, talk, look}
*/
(function () {
  const OL = '#3a2a20', SW = 3.4;
  const SK = { light: '#f6d7b8', fair: '#f1c9a5', tan: '#d9a77c', olive: '#c99a6b', brown: '#a8714a', dark: '#7a4b2e' };
  const HAIR = { black: '#2a2220', brown: '#5b3a24', blond: '#e2bf6a', red: '#a8502a', grey: '#9a9a98', white: '#e9e6df' };
  const col = (c, map) => (map && map[c]) || c;
  const shade = (hex, k) => { // k<0 darker, k>0 lighter
    const h = (hex || '#888').replace('#', ''); if (h.length < 6) return hex;
    let r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
    const f = (v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k);
    return '#' + [f(r), f(g), f(b)].map(v => Math.max(0, Math.min(255, v)).toString(16).padStart(2, '0')).join('');
  };
  const P = (d, fill, extra = '') => `<path d="${d}" fill="${fill}" stroke="${OL}" stroke-width="${SW}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
  const C = (x, y, r, fill, extra = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${OL}" stroke-width="${SW}" ${extra}/>`;
  const E = (x, y, rx, ry, fill, extra = '') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${OL}" stroke-width="${SW}" ${extra}/>`;
  const L = (x1, y1, x2, y2, w, c = OL) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`;
  const rad = (a) => a * Math.PI / 180;

  // ---------------------------------------------------------------- emblems (shield, tabard, banner, cap badge)
  // drawn centred at 0,0 in a ~40x40 box
  function emblem(e, s = 1) {
    if (!e) return '';
    const t = typeof e === 'string' ? { type: e } : e;
    const c = t.color || '#c62828', c2 = t.color2 || '#f4c542';
    const g = (inner) => `<g transform="scale(${s})">${inner}</g>`;
    switch (t.type) {
      case 'cross': return g(`<path d="M-5,-20H5V-5H20V5H5V20H-5V5H-20V-5H-5Z" fill="${c}"/>`);
      case 'latin-cross': return g(`<path d="M-4,-22H4V-10H14V-2H4V22H-4V-2H-14V-10H-4Z" fill="${c}"/>`);
      case 'templar-cross': case 'cross-pattee': return g(`<path d="M-4,-6L-9,-20H9L4,-6L20,-10V10L4,6L9,20H-9L-4,6L-20,10V-10Z" fill="${c}"/>`);
      case 'iron-cross': return g(`<path d="M-5,-6L-10,-20H10L5,-6L20,-10V10L5,6L10,20H-10L-5,6L-20,10V-10Z" fill="#111" stroke="#fff" stroke-width="2.5"/>`);
      case 'crescent': return g(`<path d="M6,-17A18,18 0 1 0 6,17A14,14 0 1 1 6,-17Z" fill="${c}"/>`);
      case 'crescent-star': return g(`<path d="M2,-17A18,18 0 1 0 2,17A14,14 0 1 1 2,-17Z" fill="${c}"/><path d="M12,0l3.5,2.5-1.3-4.2 3.5-2.6h-4.4L12,-8.5l-1.3,4.2H6.3l3.5,2.6-1.3,4.2Z" fill="${c}"/>`);
      case 'star': return g(`<path d="M0,-18L5,-6H18L8,2L12,15L0,7L-12,15L-8,2L-18,-6H-5Z" fill="${c}"/>`);
      case 'eagle': return g(`<path d="M0,-14C4,-14 5,-9 3,-6L18,-12L13,-2L19,1L10,4L4,2L5,14L0,10L-5,14L-4,2L-10,4L-19,1L-13,-2L-18,-12L-3,-6C-5,-9 -4,-14 0,-14Z" fill="${c}"/>`);
      case 'lion': return g(`<path d="M-14,10L-12,-2C-14,-8 -10,-14 -4,-14C2,-18 10,-14 10,-8L16,-6L12,-2L14,10L8,4L2,10L-2,4L-8,10Z" fill="${c}"/>`);
      case 'fleur': return g(`<path d="M0,-18C6,-10 6,-4 2,2H6C10,-4 18,-4 16,4C14,10 8,8 6,6L2,8V14H-2V8L-6,6C-8,8 -14,10 -16,4C-18,-4 -10,-4 -6,2H-2C-6,-4 -6,-10 0,-18Z" fill="${c}"/>`);
      case 'stripes': return g(`<path d="M-20,-12H20V-4H-20ZM-20,4H20V12H-20Z" fill="${c}"/>`);
      case 'chevron': return g(`<path d="M-20,8L0,-10L20,8V16L0,-2L-20,16Z" fill="${c}"/>`);
      case 'circle': return g(`<circle r="12" fill="${c}"/>`);
      case 'boss': return g(`<circle r="16" fill="${c2}" stroke="${OL}" stroke-width="2"/><circle r="6" fill="${c}" stroke="${OL}" stroke-width="2"/>${[0,45,90,135,180,225,270,315].map(a=>`<circle cx="${11*Math.cos(rad(a))}" cy="${11*Math.sin(rad(a))}" r="2" fill="${OL}"/>`).join('')}`);
      case 'rising-sun': return g(`<circle r="8" fill="${c}"/>${[...Array(12)].map((_,i)=>`<path d="M0,0L${22*Math.cos(rad(i*30-6))},${22*Math.sin(rad(i*30-6))}L${22*Math.cos(rad(i*30+6))},${22*Math.sin(rad(i*30+6))}Z" fill="${c}"/>`).join('')}`);
      case 'roundel': return g(`<circle r="18" fill="${c}"/><circle r="12" fill="#fff"/><circle r="6" fill="${c2}"/>`);
      case 'letter': return g(`<text y="9" text-anchor="middle" font-family="serif" font-weight="700" font-size="28" fill="${c}">${t.text || 'A'}</text>`);
      case 'svg': return g(t.svg || '');
      default: return '';
    }
  }

  // ---------------------------------------------------------------- poses: [frontUpper, frontFore, backUpper, backFore] (degrees, 0 = down, 90 = outward, 180 = up)
  const POSES = {
    idle: [12, 4, 12, 4], point: [88, 2, 14, 6], raise: [165, 8, 14, 6], cheer: [160, 10, 160, 10],
    talk: [35, 75, 14, 6], explain: [55, 40, 30, 50], worry: [150, 62, 14, 6], think: [30, 125, 14, 6],
    hips: [40, -95, 40, -95], hold: [28, 70, 30, 60], shield: [28, 70, 40, 75], present: [60, 25, 60, 25],
    charge: [110, 10, 40, 70], salute: [135, 120, 10, 4], aim: [80, 0, 60, 30], fold: [35, 120, 35, 120],
    pray: [30, 135, 30, 135], shrug: [55, -60, 55, -60], kneel: [20, 10, 20, 10], wave: [140, 30, 12, 4],
    surrender: [160, -10, 160, -10], sad: [6, 2, 6, 2], fist: [160, 0, 12, 4], read: [40, 110, 40, 110],
  };

  // ---------------------------------------------------------------- head pieces (head centre 0,-318)
  const HY = -318;
  function hairBack(h, c) {
    switch (h) {
      case 'long': return P(`M-44,${HY - 10}C-56,${HY + 40} -52,${HY + 70} -34,${HY + 78}H34C52,${HY + 70} 56,${HY + 40} 44,${HY - 10}Z`, c);
      case 'ponytail': return P(`M-38,${HY - 20}C-70,${HY - 10} -70,${HY + 40} -56,${HY + 60}C-50,${HY + 30} -44,${HY + 10} -30,${HY}Z`, c);
      case 'bun': return C(-10, HY - 52, 16, c);
      case 'shoulder': return P(`M-46,${HY - 10}C-54,${HY + 30} -50,${HY + 46} -40,${HY + 52}H40C50,${HY + 46} 54,${HY + 30} 46,${HY - 10}Z`, c);
      default: return '';
    }
  }
  function hairFront(h, c) {
    switch (h) {
      case 'bald': return '';
      case 'balding': return P(`M-45,${HY - 2}C-46,${HY - 18} -42,${HY - 26} -38,${HY - 22}L-36,${HY + 4}Z`, c) + P(`M45,${HY - 2}C46,${HY - 18} 42,${HY - 26} 38,${HY - 22}L36,${HY + 4}Z`, c);
      case 'curly': return P(`M-46,${HY - 4}C-58,${HY - 20} -48,${HY - 46} -30,${HY - 48}C-24,${HY - 64} 2,${HY - 66} 8,${HY - 54}C24,${HY - 66} 48,${HY - 52} 42,${HY - 34}C56,${HY - 28} 52,${HY - 8} 44,${HY - 4}C36,${HY - 26} -30,${HY - 30} -46,${HY - 4}Z`, c);
      case 'spiky': return P(`M-44,${HY - 4}L-46,${HY - 34}L-32,${HY - 44}L-30,${HY - 62}L-14,${HY - 52}L-4,${HY - 68}L8,${HY - 52}L22,${HY - 64}L28,${HY - 46}L46,${HY - 40}L44,${HY - 4}C30,${HY - 30} -30,${HY - 30} -44,${HY - 4}Z`, c);
      case 'side-part': return P(`M-45,${HY}C-50,${HY - 50} 40,${HY - 66} 46,${HY - 4}C40,${HY - 22} 20,${HY - 34} -6,${HY - 30}C-26,${HY - 30} -38,${HY - 18} -45,${HY}Z`, c);
      case 'none': return '';
      default: return P(`M-45,${HY}C-48,${HY - 54} 48,${HY - 54} 45,${HY}C40,${HY - 26} 22,${HY - 34} 0,${HY - 34}C-22,${HY - 34} -40,${HY - 26} -45,${HY}Z`, c);
    }
  }
  function beard(b, c, lx) {
    const y = HY;
    switch (b) {
      case 'full': return P(`M-43,${y - 4}C-46,${y + 44} -22,${y + 62} ${lx},${y + 64}C22,${y + 62} 46,${y + 44} 43,${y - 4}C34,${y + 22} 22,${y + 26} ${lx},${y + 26}C-22,${y + 26} -34,${y + 22} -43,${y - 4}Z`, c);
      case 'long': return P(`M-43,${y - 4}C-46,${y + 60} -16,${y + 96} ${lx},${y + 104}C16,${y + 96} 46,${y + 60} 43,${y - 4}C34,${y + 22} 22,${y + 26} ${lx},${y + 26}C-22,${y + 26} -34,${y + 22} -43,${y - 4}Z`, c);
      case 'short': return P(`M-42,${y + 4}C-40,${y + 40} -16,${y + 52} ${lx},${y + 52}C16,${y + 52} 40,${y + 40} 42,${y + 4}C34,${y + 26} 20,${y + 30} ${lx},${y + 30}C-20,${y + 30} -34,${y + 26} -42,${y + 4}Z`, c);
      case 'goatee': return P(`M${lx - 12},${y + 32}C${lx - 12},${y + 50} ${lx + 12},${y + 50} ${lx + 12},${y + 32}Z`, c);
      case 'stubble': return `<path d="M-40,${y + 6}C-36,${y + 44} 36,${y + 44} 40,${y + 6}C30,${y + 30} -30,${y + 30} -40,${y + 6}Z" fill="${c}" opacity=".35"/>`;
      default: return '';
    }
  }
  function mustache(m, c, lx) {
    const y = HY + 18;
    switch (m) {
      case 'thin': return P(`M${lx - 16},${y + 4}C${lx - 8},${y - 3} ${lx + 8},${y - 3} ${lx + 16},${y + 4}C${lx + 6},${y + 1} ${lx - 6},${y + 1} ${lx - 16},${y + 4}Z`, c);
      case 'thick': return P(`M${lx - 20},${y + 6}C${lx - 14},${y - 6} ${lx + 14},${y - 6} ${lx + 20},${y + 6}C${lx + 8},${y + 2} ${lx - 8},${y + 2} ${lx - 20},${y + 6}Z`, c);
      case 'handlebar': return P(`M${lx - 28},${y - 6}C${lx - 26},${y + 6} ${lx - 10},${y + 4} ${lx},${y - 2}C${lx + 10},${y + 4} ${lx + 26},${y + 6} ${lx + 28},${y - 6}C${lx + 22},${y + 2} ${lx + 12},${y - 8} ${lx},${y - 6}C${lx - 12},${y - 8} ${lx - 22},${y + 2} ${lx - 28},${y - 6}Z`, c);
      case 'walrus': return P(`M${lx - 22},${y + 12}C${lx - 20},${y - 6} ${lx + 20},${y - 6} ${lx + 22},${y + 12}C${lx + 10},${y + 4} ${lx - 10},${y + 4} ${lx - 22},${y + 12}Z`, c);
      case 'toothbrush': return `<rect x="${lx - 7}" y="${y - 4}" width="14" height="8" fill="${c}" stroke="${OL}" stroke-width="2"/>`;
      default: return '';
    }
  }
  function face(spec, st, lx) {
    const ey = HY - 4, brow = spec.brows || '#2a2220';
    const ex = [lx - 15, lx + 15];
    let eyes;
    if (st.blink) eyes = ex.map(x => L(x - 5, ey, x + 5, ey, 3)).join('');
    else eyes = ex.map(x => `<ellipse cx="${x}" cy="${ey}" rx="4.6" ry="5.8" fill="${OL}"/><circle cx="${x + 1.6}" cy="${ey - 2}" r="1.6" fill="#fff"/>`).join('');
    const ex2 = st.expr || 'neutral';
    const bt = { angry: [6, -2], worried: [-4, 4], surprised: [-6, -6], sad: [-3, 4] }[ex2] || [0, 0];
    const brows = ex.map((x, i) => {
      const inner = i === 0 ? x + 6 : x - 6, outer = i === 0 ? x - 7 : x + 7;
      return L(outer, ey - 13 + (bt[1] || 0) * 0.5 - (ex2 === 'surprised' ? 4 : 0), inner, ey - 13 + bt[0] * 0.6 - (ex2 === 'surprised' ? 4 : 0), 3.6, brow);
    }).join('');
    const nose = `<path d="M${lx + 2},${HY + 4}C${lx + 7},${HY + 8} ${lx + 6},${HY + 13} ${lx},${HY + 13}" fill="none" stroke="${OL}" stroke-width="2.6" stroke-linecap="round"/>`;
    const my = HY + 26;
    let mouth;
    const m = st.mouth || (ex2 === 'happy' ? 'smile' : ex2 === 'sad' || ex2 === 'worried' ? 'frown' : ex2 === 'angry' ? 'shout' : 'neutral');
    if (m === 'open' || m === 'shout') mouth = `<ellipse cx="${lx}" cy="${my + 2}" rx="${m === 'shout' ? 8 : 6}" ry="${m === 'shout' ? 7 : 4.5}" fill="#5a1f1a" stroke="${OL}" stroke-width="2.4"/>`;
    else if (m === 'smile') mouth = `<path d="M${lx - 9},${my - 2}Q${lx},${my + 8} ${lx + 9},${my - 2}" fill="none" stroke="${OL}" stroke-width="2.8" stroke-linecap="round"/>`;
    else if (m === 'frown') mouth = `<path d="M${lx - 8},${my + 4}Q${lx},${my - 4} ${lx + 8},${my + 4}" fill="none" stroke="${OL}" stroke-width="2.8" stroke-linecap="round"/>`;
    else if (m === 'o') mouth = `<ellipse cx="${lx}" cy="${my + 2}" rx="4" ry="5" fill="#5a1f1a" stroke="${OL}" stroke-width="2.2"/>`;
    else mouth = L(lx - 6, my, lx + 6, my, 2.8);
    const cheeks = spec.blush ? `<ellipse cx="${lx - 24}" cy="${HY + 12}" rx="6" ry="3.5" fill="#e88" opacity=".35"/><ellipse cx="${lx + 24}" cy="${HY + 12}" rx="6" ry="3.5" fill="#e88" opacity=".35"/>` : '';
    return { eyes, brows, nose, mouth, cheeks };
  }

  // headwear: returns {back, front, hidesFace, hidesHair}
  function headwear(hw, lx) {
    if (!hw) return { back: '', front: '' };
    const t = typeof hw === 'string' ? { type: hw } : hw;
    const c = t.color, y = HY;
    const metal = c || '#b9bec4', mHi = shade(metal, 0.35);
    const em = t.emblem ? `<g transform="translate(${lx},${y - 48})">${emblem(t.emblem, 0.4)}</g>` : '';
    const plume = t.plume ? P(`M8,${y - 60}C20,${y - 110} 0,${y - 120} -14,${y - 104}C0,${y - 96} 4,${y - 80} 0,${y - 60}Z`, t.plume) : '';
    switch (t.type) {
      case 'turban': { const k = c || '#f3efe6';
        return { front: P(`M-48,${y - 16}C-54,${y - 58} -24,${y - 78} 0,${y - 78}C24,${y - 78} 54,${y - 58} 48,${y - 16}C30,${y - 26} -30,${y - 26} -48,${y - 16}Z`, k) +
          `<path d="M-44,${y - 30}C-20,${y - 48} 20,${y - 52} 46,${y - 38}M-40,${y - 48}C-14,${y - 62} 18,${y - 66} 40,${y - 56}" fill="none" stroke="${shade(k, -0.25)}" stroke-width="3"/>` + em + (t.jewel ? C(lx, y - 40, 6, t.jewel) : '') };}
      case 'helmet-turban': { const k = t.wrap || '#f3efe6';
        return { front: P(`M-40,${y - 30}C-40,${y - 70} -16,${y - 96} 0,${y - 108}C16,${y - 96} 40,${y - 70} 40,${y - 30}Z`, metal) + `<path d="M-24,${y - 40}C-22,${y - 70} -8,${y - 90} 0,${y - 98}" fill="none" stroke="${mHi}" stroke-width="5" stroke-linecap="round"/>` +
          P(`M-48,${y - 14}C-50,${y - 34} -30,${y - 40} 0,${y - 40}C30,${y - 40} 50,${y - 34} 48,${y - 14}C30,${y - 22} -30,${y - 22} -48,${y - 14}Z`, k) + C(0, y - 108, 4, metal) };}
      case 'conical': case 'nasal':
        return { front: P(`M-46,${y - 14}C-46,${y - 60} -18,${y - 92} 0,${y - 104}C18,${y - 92} 46,${y - 60} 46,${y - 14}Z`, metal) + `<path d="M-26,${y - 30}C-24,${y - 64} -10,${y - 86} 0,${y - 94}" fill="none" stroke="${mHi}" stroke-width="5" stroke-linecap="round"/>` +
          `<rect x="-47" y="${y - 22}" width="94" height="10" rx="4" fill="${shade(metal, -0.15)}" stroke="${OL}" stroke-width="${SW}"/>` + (t.type === 'nasal' || t.nasal !== false ? `<rect x="${lx - 4}" y="${y - 14}" width="8" height="30" rx="3" fill="${metal}" stroke="${OL}" stroke-width="2.6"/>` : '') };
      case 'great-helm': {
        return { hidesFace: true, hidesHair: true, front: P(`M-46,${y + 48}V${y - 40}C-46,${y - 70} 46,${y - 70} 46,${y - 40}V${y + 48}Z`, metal) +
          `<rect x="-40" y="${y - 10}" width="80" height="7" rx="3" fill="#222"/><rect x="${lx - 3}" y="${y - 5}" width="6" height="44" fill="#222"/>` +
          [...Array(6)].map((_, i) => `<circle cx="${lx + 12 + (i % 3) * 8}" cy="${y + 18 + Math.floor(i / 3) * 9}" r="2.2" fill="#222"/>`).join('') +
          (t.cross ? `<path d="M${lx - 3},${y - 50}h6v36h-6zM${lx - 14},${y - 36}h28v6h-28z" fill="${t.cross}"/>` : '') + `<path d="M-34,${y + 40}V${y - 30}" stroke="${mHi}" stroke-width="5" stroke-linecap="round"/>` };}
      case 'kettle':
        return { front: P(`M-40,${y - 22}C-40,${y - 76} 40,${y - 76} 40,${y - 22}Z`, metal) + E(0, y - 20, 64, 10, shade(metal, -0.1)) + `<path d="M-24,${y - 30}C-22,${y - 56} -6,${y - 66} 6,${y - 66}" fill="none" stroke="${mHi}" stroke-width="5" stroke-linecap="round"/>` };
      case 'coif': { const k = metal;
        return { hidesHair: true, back: P(`M-56,${y + 70}C-62,${y - 30} -40,${y - 74} 0,${y - 74}C40,${y - 74} 62,${y - 30} 56,${y + 70}Z`, k, 'fill-opacity="1"') +
          `<path d="M-56,${y + 70}C-62,${y - 30} -40,${y - 74} 0,${y - 74}C40,${y - 74} 62,${y - 30} 56,${y + 70}Z" fill="url(#mail)"/>`,
          front: `<path d="M-52,${y - 4}C-52,${y - 70} 52,${y - 70} 52,${y - 4}C40,${y - 44} -40,${y - 44} -52,${y - 4}Z" fill="${k}" stroke="${OL}" stroke-width="${SW}"/><path d="M-52,${y - 4}C-52,${y - 70} 52,${y - 70} 52,${y - 4}C40,${y - 44} -40,${y - 44} -52,${y - 4}Z" fill="url(#mail)"/>` };}
      case 'crown': { const k = c || '#f2c230';
        return { front: P(`M-36,${y - 30}L-40,${y - 74}L-22,${y - 54}L-10,${y - 82}L0,${y - 56}L10,${y - 82}L22,${y - 54}L40,${y - 74}L36,${y - 30}Z`, k) + C(-10, y - 42, 3.5, '#c62828') + C(10, y - 42, 3.5, '#1e5bb8') + C(0, y - 44, 4, '#2e8b57') };}
      case 'circlet': return { front: `<path d="M-44,${y - 26}C-20,${y - 36} 20,${y - 36} 44,${y - 26}" fill="none" stroke="${OL}" stroke-width="9"/><path d="M-44,${y - 26}C-20,${y - 36} 20,${y - 36} 44,${y - 26}" fill="none" stroke="${c || '#f2c230'}" stroke-width="5"/>` };
      case 'laurel': return { front: [...Array(7)].map((_, i) => { const a = -160 + i * 22; const x = 46 * Math.cos(rad(a)), yy = y - 6 + 44 * Math.sin(rad(a)); return E(x, yy, 9, 4.5, c || '#5c8a3a', `transform="rotate(${a + 90} ${x} ${yy})"`); }).join('') };
      case 'kavuk': { const k = c || '#fbf8f0';
        return { hidesHair: true, front: P(`M-34,${y - 30}C-40,${y - 110} -24,${y - 128} 0,${y - 128}C24,${y - 128} 40,${y - 110} 34,${y - 30}Z`, k) + P(`M-46,${y - 14}C-50,${y - 36} -30,${y - 44} 0,${y - 44}C30,${y - 44} 50,${y - 36} 46,${y - 14}C30,${y - 22} -30,${y - 22} -46,${y - 14}Z`, t.wrap || '#d8c9a8') + em };}
      case 'bork': { const k = c || '#fbf8f0';
        return { hidesHair: true, back: P(`M-10,${y - 70}C-60,${y - 100} -80,${y - 40} -70,${y + 60}C-56,${y + 10} -40,${y - 30} -10,${y - 40}Z`, k),
          front: P(`M-34,${y - 20}L-30,${y - 112}C-10,${y - 124} 10,${y - 124} 30,${y - 112}L34,${y - 20}Z`, k) + `<rect x="-40" y="${y - 34}" width="80" height="16" rx="5" fill="${t.band || '#d4a72c'}" stroke="${OL}" stroke-width="${SW}"/>` + P(`M${lx - 6},${y - 34}L${lx - 3},${y - 100}C${lx},${y - 110} ${lx + 4},${y - 104} ${lx + 6},${y - 34}Z`, t.band || '#d4a72c') };}
      case 'fez': return { front: P(`M-30,${y - 32}L-24,${y - 84}H24L30,${y - 32}Z`, c || '#b22222') + `<path d="M0,${y - 84}C6,${y - 70} 10,${y - 50} 16,${y - 40}" fill="none" stroke="#111" stroke-width="4"/>` };
      case 'sipahi': case 'chichak':
        return { front: P(`M-44,${y - 20}C-44,${y - 70} 44,${y - 70} 44,${y - 20}Z`, metal) + P(`M-8,${y - 64}L0,${y - 98}L8,${y - 64}Z`, metal) + `<rect x="-48" y="${y - 26}" width="18" height="44" rx="6" fill="${metal}" stroke="${OL}" stroke-width="${SW}"/><rect x="${lx - 4}" y="${y - 20}" width="8" height="34" rx="3" fill="${metal}" stroke="${OL}" stroke-width="2.6"/>` };
      case 'mongol': return { front: P(`M-30,${y - 40}C-20,${y - 90} 20,${y - 90} 30,${y - 40}Z`, c || '#8b2f2f') + P(`M-52,${y - 20}C-54,${y - 50} 54,${y - 50} 52,${y - 20}C30,${y - 34} -30,${y - 34} -52,${y - 20}Z`, t.fur || '#7a5a3a') + C(0, y - 86, 5, '#d4a72c') };
      case 'galea': { const k = c || '#c9a24a';
        return { front: P(`M-44,${y - 12}C-46,${y - 70} 46,${y - 70} 44,${y - 12}Z`, k) + `<rect x="-48" y="${y - 20}" width="16" height="50" rx="6" fill="${k}" stroke="${OL}" stroke-width="${SW}"/>` + P(`M-40,${y - 66}C-30,${y - 100} 30,${y - 100} 40,${y - 66}C20,${y - 76} -20,${y - 76} -40,${y - 66}Z`, t.crest || '#b71c1c') };}
      case 'corinthian': { const k = c || '#c9963a';
        return { hidesHair: true, front: P(`M-46,${y + 44}V${y - 30}C-46,${y - 76} 46,${y - 76} 46,${y - 30}V${y + 44}H${lx + 10}V${y + 4}H${lx - 10}V${y + 44}Z`, k) + `<path d="M${lx - 34},${y - 10}H${lx + 34}" stroke="#222" stroke-width="8" stroke-linecap="round"/>` + P(`M-56,${y - 66}C-40,${y - 120} 40,${y - 120} 56,${y - 66}C30,${y - 80} -30,${y - 80} -56,${y - 66}Z`, t.crest || '#b71c1c') };}
      case 'viking': return { front: P(`M-44,${y - 16}C-44,${y - 76} 44,${y - 76} 44,${y - 16}Z`, metal) + `<rect x="-46" y="${y - 22}" width="92" height="10" rx="4" fill="${shade(metal, -0.2)}" stroke="${OL}" stroke-width="${SW}"/><path d="M${lx - 4},${y - 12}h8v26h-8zM${lx - 26},${y - 14}C${lx - 22},${y - 2} ${lx - 8},${y - 2} ${lx - 4},${y - 12}M${lx + 4},${y - 12}C${lx + 8},${y - 2} ${lx + 22},${y - 2} ${lx + 26},${y - 14}" fill="${metal}" stroke="${OL}" stroke-width="2.6"/>` };
      case 'kabuto': { const k = c || '#2b2b2b';
        return { front: P(`M-70,${y + 10}C-60,${y - 20} -50,${y - 24} -44,${y - 24}H44C50,${y - 24} 60,${y - 20} 70,${y + 10}C50,${y - 6} -50,${y - 6} -70,${y + 10}Z`, k) + P(`M-44,${y - 20}C-44,${y - 76} 44,${y - 76} 44,${y - 20}Z`, k) + P(`M-30,${y - 50}C-40,${y - 100} -20,${y - 110} -8,${y - 60}H8C20,${y - 110} 40,${y - 100} 30,${y - 50}Z`, t.crest || '#d4a72c') };}
      case 'tricorne': return { front: P(`M-60,${y - 26}C-40,${y - 30} -30,${y - 80} 0,${y - 82}C30,${y - 80} 40,${y - 30} 60,${y - 26}C30,${y - 40} -30,${y - 40} -60,${y - 26}Z`, c || '#1b1b1b') + `<path d="M-56,${y - 28}C-30,${y - 38} 30,${y - 38} 56,${y - 28}" stroke="${t.trim || '#e9e3d3'}" stroke-width="3" fill="none"/>` };
      case 'bicorne': return { front: P(`M-80,${y - 30}C-60,${y - 40} -40,${y - 96} 0,${y - 98}C40,${y - 96} 60,${y - 40} 80,${y - 30}C40,${y - 46} -40,${y - 46} -80,${y - 30}Z`, c || '#1b1b1b') + `<circle cx="${lx + 24}" cy="${y - 62}" r="9" fill="#1e3d8f" stroke="#fff" stroke-width="3"/><circle cx="${lx + 24}" cy="${y - 62}" r="3" fill="#c62828"/>` };
      case 'shako': { const k = c || '#1b1b1b';
        return { front: P(`M-40,${y - 22}L-36,${y - 110}H36L40,${y - 22}Z`, k) + P(`M-42,${y - 22}H${lx + 60}C${lx + 50},${y - 10} ${lx + 10},${y - 10} -42,${y - 14}Z`, '#111') + `<path d="M-38,${y - 104}H38" stroke="${t.trim || '#d4a72c'}" stroke-width="5"/>` + `<g transform="translate(${lx},${y - 62})">${emblem(t.emblem || { type: 'circle', color: t.trim || '#d4a72c' }, 0.6)}</g>` + P(`M-6,${y - 110}C-10,${y - 150} 10,${y - 160} 6,${y - 110}Z`, t.plume || '#c62828') };}
      case 'pickelhaube': { const k = c || '#1d1d1d';
        return { front: P(`M-44,${y - 18}C-46,${y - 78} 46,${y - 78} 44,${y - 18}Z`, k) + P(`M-46,${y - 20}H${lx + 56}C${lx + 50},${y - 8} ${lx + 10},${y - 6} -46,${y - 12}Z`, k) + P(`M-6,${y - 74}L0,${y - 112}L6,${y - 74}Z`, '#c9a24a') + `<g transform="translate(${lx},${y - 46})">${emblem(t.emblem || { type: 'eagle', color: '#c9a24a' }, 0.6)}</g>` };}
      case 'stahlhelm': case 'm35': { const k = c || '#5f6655';
        return { front: P(`M-56,${y + 8}C-56,${y - 10} -50,${y - 14} -48,${y - 22}C-48,${y - 80} 48,${y - 80} 48,${y - 22}C50,${y - 14} 56,${y - 10} 56,${y + 8}C40,${y - 4} 28,${y - 14} 0,${y - 16}C-28,${y - 14} -40,${y - 4} -56,${y + 8}Z`, k) + `<path d="M-30,${y - 34}C-28,${y - 60} -8,${y - 70} 8,${y - 70}" fill="none" stroke="${shade(k, 0.25)}" stroke-width="5" stroke-linecap="round"/>` + (t.decal ? `<g transform="translate(-34,${y - 30})">${emblem(t.decal, 0.35)}</g>` : '') };}
      case 'brodie': { const k = c || '#6b6a3a';
        return { front: E(0, y - 26, 72, 13, k) + P(`M-40,${y - 28}C-40,${y - 72} 40,${y - 72} 40,${y - 28}Z`, k) };}
      case 'adrian': { const k = c || '#6f7f99';
        return { front: P(`M-58,${y - 18}C-40,${y - 30} 40,${y - 30} 58,${y - 18}C44,${y - 8} -44,${y - 8} -58,${y - 18}Z`, k) + P(`M-42,${y - 24}C-42,${y - 76} 42,${y - 76} 42,${y - 24}Z`, k) + P(`M-6,${y - 72}C-6,${y - 86} 6,${y - 86} 6,${y - 72}Z`, k) };}
      case 'm1': { const k = c || '#5b5f3a';
        return { front: P(`M-52,${y - 12}C-54,${y - 84} 54,${y - 84} 52,${y - 12}C40,${y - 20} -40,${y - 20} -52,${y - 12}Z`, k) + `<path d="M-30,${y - 34}C-28,${y - 60} -8,${y - 70} 8,${y - 70}" fill="none" stroke="${shade(k, 0.25)}" stroke-width="5" stroke-linecap="round"/>` + (t.net ? `<path d="M-50,${y - 20}C-50,${y - 80} 50,${y - 80} 50,${y - 20}" fill="url(#net)"/>` : '') + (t.decal ? `<g transform="translate(${lx},${y - 46})">${emblem(t.decal, 0.4)}</g>` : '') };}
      case 'ssh40': { const k = c || '#4e5a35';
        return { front: P(`M-50,${y - 8}C-52,${y - 82} 52,${y - 82} 50,${y - 8}C46,${y - 18} -46,${y - 18} -50,${y - 8}Z`, k) + `<g transform="translate(${lx},${y - 46})">${emblem(t.decal || { type: 'star', color: '#c62828' }, 0.35)}</g>` };}
      case 'pilotka': case 'side-cap': { const k = c || '#6b6a46';
        return { front: P(`M-46,${y - 26}C-40,${y - 54} 30,${y - 60} 48,${y - 36}L46,${y - 24}C20,${y - 36} -20,${y - 36} -46,${y - 26}Z`, k) + `<g transform="translate(${lx + 6},${y - 40})">${emblem(t.emblem || '', 0.3)}</g>` };}
      case 'peaked-cap': { const k = c || '#5f6655';
        return { front: P(`M-50,${y - 52}C-54,${y - 80} 54,${y - 80} 50,${y - 52}L44,${y - 26}H-44Z`, k) + `<rect x="-45" y="${y - 38}" width="90" height="14" fill="${t.band || '#222'}" stroke="${OL}" stroke-width="${SW}"/>` + P(`M-30,${y - 24}H${lx + 52}C${lx + 46},${y - 12} ${lx + 6},${y - 10} -30,${y - 16}Z`, '#111') + `<g transform="translate(${lx},${y - 56})">${emblem(t.emblem || { type: 'eagle', color: '#c9c9c9' }, 0.4)}</g>` };}
      case 'kepi': { const k = c || '#b22222';
        return { front: P(`M-40,${y - 24}L-36,${y - 80}H36L40,${y - 24}Z`, k) + `<rect x="-41" y="${y - 38}" width="82" height="14" fill="${t.band || '#1e3d8f'}" stroke="${OL}" stroke-width="${SW}"/>` + P(`M-30,${y - 24}H${lx + 50}C${lx + 44},${y - 12} ${lx + 6},${y - 10} -30,${y - 16}Z`, '#111') };}
      case 'beret': return { front: P(`M-50,${y - 28}C-62,${y - 60} 30,${y - 76} 54,${y - 46}C50,${y - 34} 30,${y - 34} 40,${y - 28}C10,${y - 40} -30,${y - 38} -50,${y - 28}Z`, c || '#2a2a2a') + `<g transform="translate(${lx + 22},${y - 44})">${emblem(t.emblem || '', 0.3)}</g>` };
      case 'top-hat': return { front: P(`M-30,${y - 34}L-28,${y - 124}H28L30,${y - 34}Z`, c || '#1b1b1b') + E(0, y - 32, 52, 9, c || '#1b1b1b') + `<rect x="-29" y="${y - 50}" width="58" height="10" fill="${t.band || '#5a1f1a'}"/>` };
      case 'bowler': return { front: E(0, y - 30, 56, 9, c || '#1b1b1b') + P(`M-36,${y - 32}C-36,${y - 84} 36,${y - 84} 36,${y - 32}Z`, c || '#1b1b1b') };
      case 'fedora': return { front: P(`M-64,${y - 24}C-40,${y - 34} 40,${y - 34} 64,${y - 24}C40,${y - 14} -40,${y - 14} -64,${y - 24}Z`, c || '#4a3b2c') + P(`M-38,${y - 26}C-40,${y - 86} 40,${y - 86} 38,${y - 26}Z`, c || '#4a3b2c') + `<path d="M-6,${y - 80}L0,${y - 66}L6,${y - 80}" stroke="${OL}" stroke-width="3" fill="none"/><rect x="-38" y="${y - 40}" width="76" height="10" fill="${t.band || '#222'}"/>` };
      case 'flat-cap': return { front: P(`M-48,${y - 26}C-50,${y - 70} 44,${y - 74} 50,${y - 36}L${lx + 62},${y - 26}C${lx + 40},${y - 18} -20,${y - 20} -48,${y - 26}Z`, c || '#6d6252') };
      case 'straw': return { front: P(`M-84,${y - 18}L0,${y - 86}L84,${y - 18}C40,${y - 26} -40,${y - 26} -84,${y - 18}Z`, c || '#e0c070') + `<path d="M-40,${y - 50}L0,${y - 80}L40,${y - 50}" stroke="${shade(c || '#e0c070', -0.2)}" stroke-width="3" fill="none"/>` };
      case 'hood': { const k = c || '#6b5a48';
        return { hidesHair: true, back: P(`M-58,${y + 70}C-64,${y - 30} -40,${y - 80} 0,${y - 80}C40,${y - 80} 64,${y - 30} 58,${y + 70}Z`, k),
          front: P(`M-54,${y + 10}C-56,${y - 74} 56,${y - 74} 54,${y + 10}C46,${y - 50} -46,${y - 50} -54,${y + 10}Z`, k) };}
      case 'headscarf': case 'veil': { const k = c || '#f0e6d2';
        return { hidesHair: true, back: P(`M-60,${y + 90}C-66,${y - 30} -40,${y - 82} 0,${y - 82}C40,${y - 82} 66,${y - 30} 60,${y + 90}Z`, k),
          front: P(`M-52,${y + 20}C-54,${y - 78} 54,${y - 78} 52,${y + 20}C44,${y - 46} -44,${y - 46} -52,${y + 20}Z`, k) };}
      case 'keffiyeh': { const k = c || '#f3efe6';
        return { hidesHair: true, back: P(`M-60,${y + 80}C-66,${y - 30} -40,${y - 80} 0,${y - 80}C40,${y - 80} 66,${y - 30} 60,${y + 80}Z`, k),
          front: P(`M-52,${y + 10}C-54,${y - 78} 54,${y - 78} 52,${y + 10}C44,${y - 46} -44,${y - 46} -52,${y + 10}Z`, k) + `<path d="M-48,${y - 34}C-20,${y - 52} 20,${y - 52} 48,${y - 34}" stroke="#1b1b1b" stroke-width="7" fill="none"/>` };}
      case 'cap': return { front: P(`M-46,${y - 22}C-48,${y - 72} 46,${y - 72} 46,${y - 22}Z`, c || '#7a3b2e') };
      case 'svg': return { front: t.svg || '', back: t.back || '' };
      default: return { back: '', front: '' };
    }
  }

  // ---------------------------------------------------------------- body
  const GARMENT = { tunic: { hem: -112, hw: 41 }, robe: { hem: -14, hw: 48 }, coat: { hem: -100, hw: 44 }, jacket: { hem: -160, hw: 36 }, dress: { hem: -10, hw: 58 }, shirt: { hem: -170, hw: 34 }, toga: { hem: -40, hw: 46 } };

  function torsoPath(g) {
    const { hem, hw } = GARMENT[g] || GARMENT.tunic;
    return `M-30,-262C-31,-272 -22,-276 -12,-276H12C22,-276 31,-272 30,-262L${hw},${hem}Q0,${hem + 7} -${hw},${hem}Z`;
  }
  function xAt(g, y) { // half-width of the garment at height y
    const { hem, hw } = GARMENT[g] || GARMENT.tunic;
    const k = (y - -262) / (hem - -262);
    return 30 + (hw - 30) * Math.max(0, Math.min(1, k));
  }

  function arm(side, a1, a2, sleeve, skin, opts) {
    const sx = side * 26, sy = -258;
    const u = 58, f = 54;
    const ex = sx + side * Math.sin(rad(a1)) * u, ey = sy + Math.cos(rad(a1)) * u;
    const a = a1 + a2;
    const hx = ex + side * Math.sin(rad(a)) * f, hy = ey + Math.cos(rad(a)) * f;
    const sw = opts.armW || 13;
    let s = `<path d="M${sx},${sy}L${ex},${ey}L${hx},${hy}" fill="none" stroke="${OL}" stroke-width="${sw + 6.5}" stroke-linejoin="round" stroke-linecap="round"/>` +
      `<path d="M${sx},${sy}L${ex},${ey}L${hx},${hy}" fill="none" stroke="${sleeve}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round"/>`;
    if (opts.mailArms) s += `<path d="M${sx},${sy}L${ex},${ey}L${hx},${hy}" fill="none" stroke="url(#mail)" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round"/>`;
    if (opts.cuff) { const cx = hx - side * Math.sin(rad(a)) * 9, cy = hy - Math.cos(rad(a)) * 9; s += `<circle cx="${cx}" cy="${cy}" r="${sw / 2 + 1}" fill="${opts.cuff}" stroke="${OL}" stroke-width="2.4"/>`; }
    const hand = opts.gloves || skin;
    s += `<circle cx="${hx}" cy="${hy}" r="9" fill="${hand}" stroke="${OL}" stroke-width="2.8"/>`;
    return { svg: s, hand: [hx, hy], foreAngle: a };
  }

  // weapons — held in the front hand. grip: along (continues the forearm), upright (vertical pole), forward
  function weapon(w, hand, foreAngle, side = 1) {
    if (!w) return '';
    const t = typeof w === 'string' ? { type: w } : w;
    const [x, y] = hand;
    const along = (len, draw) => { const ang = foreAngle - 180; return `<g transform="translate(${x},${y}) rotate(${-side * ang})">${draw}</g>`; };
    // in along-frame: blade points to -y (away from arm)
    switch (t.type) {
      case 'sword': return along(0, `<rect x="-3.5" y="-118" width="7" height="104" rx="2" fill="#dfe4ea" stroke="${OL}" stroke-width="2.6"/><path d="M-3.5,-118L0,-128L3.5,-118Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2.4"/><rect x="-16" y="-16" width="32" height="7" rx="3" fill="${t.hilt || '#c9a24a'}" stroke="${OL}" stroke-width="2.4"/><rect x="-3" y="-9" width="6" height="20" fill="#5b3a24" stroke="${OL}" stroke-width="2"/><circle cy="13" r="5" fill="${t.hilt || '#c9a24a'}" stroke="${OL}" stroke-width="2"/>`);
      case 'scimitar': case 'kilij': return along(0, `<path d="M-4,-12C-6,-60 -2,-100 22,-128C10,-96 8,-60 5,-12Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2.6"/><rect x="-14" y="-16" width="28" height="7" rx="3" fill="${t.hilt || '#c9a24a'}" stroke="${OL}" stroke-width="2.4"/><rect x="-3" y="-9" width="6" height="20" fill="#5b3a24" stroke="${OL}" stroke-width="2"/>`);
      case 'katana': return along(0, `<path d="M-3,-14C-3,-70 0,-110 10,-140C6,-110 4,-70 4,-14Z" fill="#e8ecf0" stroke="${OL}" stroke-width="2.4"/><ellipse cy="-14" rx="10" ry="4" fill="#c9a24a" stroke="${OL}" stroke-width="2"/><rect x="-3" y="-10" width="6" height="30" fill="#222" stroke="${OL}" stroke-width="2"/>`);
      case 'axe': return along(0, `<rect x="-3" y="-110" width="6" height="124" fill="#8a5a32" stroke="${OL}" stroke-width="2.4"/><path d="M3,-104C24,-112 34,-96 32,-78C24,-84 12,-84 3,-80Z" fill="#cfd5db" stroke="${OL}" stroke-width="2.4"/>`);
      case 'mace': return along(0, `<rect x="-3" y="-80" width="6" height="94" fill="#8a5a32" stroke="${OL}" stroke-width="2.4"/><circle cy="-88" r="14" fill="#b9bec4" stroke="${OL}" stroke-width="2.6"/>`);
      case 'dagger': return along(0, `<path d="M-3,-10L0,-50L3,-10Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2.2"/><rect x="-9" y="-12" width="18" height="5" fill="#c9a24a" stroke="${OL}" stroke-width="2"/>`);
      case 'pistol': return along(0, `<rect x="-5" y="-46" width="10" height="40" rx="2" fill="#333" stroke="${OL}" stroke-width="2.4"/><rect x="-6" y="-10" width="12" height="22" rx="3" fill="#6b4a2a" stroke="${OL}" stroke-width="2.4"/>`);
      case 'torch': return `<g transform="translate(${x},${y})"><rect x="-4" y="-70" width="8" height="90" fill="#7a4b2a" stroke="${OL}" stroke-width="2.4"/><path d="M0,-118C-16,-96 -14,-78 0,-72C14,-78 16,-96 0,-118Z" fill="#f59e0b" stroke="${OL}" stroke-width="2.4"/><path d="M0,-102C-7,-90 -6,-82 0,-78C6,-82 7,-90 0,-102Z" fill="#fde68a"/></g>`;
      case 'scroll': case 'letter': return `<g transform="translate(${x + 6 * side},${y - 6})"><rect x="-16" y="-22" width="32" height="42" rx="3" fill="#f3e7c9" stroke="${OL}" stroke-width="2.6"/><path d="M-9,-10H9M-9,-2H9M-9,6H5" stroke="#9a8a6a" stroke-width="2"/>${t.seal ? `<circle cx="6" cy="14" r="5" fill="${t.seal}" stroke="${OL}" stroke-width="1.6"/>` : ''}</g>`;
      case 'book': return `<g transform="translate(${x + 6 * side},${y - 8})"><rect x="-20" y="-16" width="40" height="30" rx="3" fill="${t.color || '#7a2e22'}" stroke="${OL}" stroke-width="2.6"/><path d="M0,-16V14" stroke="${OL}" stroke-width="2"/></g>`;
      case 'cup': return `<g transform="translate(${x + 4 * side},${y - 10})"><path d="M-10,-14H10L7,6H-7Z" fill="${t.color || '#c9a24a'}" stroke="${OL}" stroke-width="2.4"/><rect x="-2" y="6" width="4" height="8" fill="${t.color || '#c9a24a'}"/><rect x="-8" y="12" width="16" height="4" fill="${t.color || '#c9a24a'}" stroke="${OL}" stroke-width="1.6"/></g>`;
      case 'spear': case 'lance': case 'pike': case 'halberd': case 'staff': case 'banner': case 'standard': case 'flag': case 'musket-upright': case 'rifle-upright': {
        const len = t.type === 'pike' ? 360 : t.type === 'staff' ? 250 : t.type === 'lance' ? 330 : 300;
        const top = y - len * 0.72, bot = y + len * 0.28;
        let s = `<rect x="${x - 3.5}" y="${top}" width="7" height="${bot - top}" fill="${t.pole || '#8a5a32'}" stroke="${OL}" stroke-width="2.4"/>`;
        if (t.type === 'spear' || t.type === 'pike' || t.type === 'lance') s += `<path d="M${x - 8},${top + 4}L${x},${top - 30}L${x + 8},${top + 4}Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2.4"/>`;
        if (t.type === 'lance' && t.pennant) s += `<path d="M${x + 3},${top + 8}L${x + 50},${top + 18}L${x + 3},${top + 30}Z" fill="${t.pennant}" stroke="${OL}" stroke-width="2"/>`;
        if (t.type === 'halberd') s += `<path d="M${x + 3},${top + 6}C${x + 30},${top} ${x + 34},${top + 24} ${x + 26},${top + 40}L${x + 3},${top + 30}ZM${x - 3},${top + 14}L${x - 18},${top + 22}L${x - 3},${top + 26}Z" fill="#cfd5db" stroke="${OL}" stroke-width="2.4"/><path d="M${x - 6},${top + 4}L${x},${top - 26}L${x + 6},${top + 4}Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2.2"/>`;
        if (t.type === 'staff') s += `<circle cx="${x}" cy="${top}" r="7" fill="${t.pole || '#8a5a32'}" stroke="${OL}" stroke-width="2.4"/>`;
        if (t.type === 'banner' || t.type === 'standard' || t.type === 'flag') {
          const fc = t.color || '#c62828', fw = t.w || 90, fh = t.h || 60;
          s += t.type === 'banner'
            ? `<path d="M${x + 3},${top + 6}H${x + 3 + fw}V${top + 6 + fh}L${x + 3 + fw / 2},${top + fh - 6}L${x + 3},${top + 6 + fh}Z" fill="${fc}" stroke="${OL}" stroke-width="2.6"/><g transform="translate(${x + 3 + fw / 2},${top + 6 + fh / 2 - 6})">${emblem(t.emblem, 0.7)}</g>`
            : `<path d="M${x + 3},${top + 4}C${x + 30},${top - 6} ${x + 60},${top + 12} ${x + 3 + fw},${top + 2}V${top + 2 + fh}C${x + 60},${top + 12 + fh} ${x + 30},${top - 6 + fh} ${x + 3},${top + 4 + fh}Z" fill="${fc}" stroke="${OL}" stroke-width="2.6"/><g transform="translate(${x + 3 + fw / 2},${top + 4 + fh / 2})">${emblem(t.emblem, 0.7)}</g>`;
          s += `<circle cx="${x}" cy="${top - 4}" r="6" fill="#c9a24a" stroke="${OL}" stroke-width="2"/>`;
        }
        if (t.type === 'musket-upright' || t.type === 'rifle-upright') {
          s = `<rect x="${x - 4}" y="${y - 150}" width="8" height="150" fill="#555" stroke="${OL}" stroke-width="2.4"/><path d="M${x - 7},${y - 30}H${x + 7}L${x + 12},${y + 40}H${x - 6}Z" fill="#7a4b2a" stroke="${OL}" stroke-width="2.4"/>` + (t.bayonet ? `<path d="M${x - 2},${y - 150}L${x},${y - 196}L${x + 3},${y - 150}Z" fill="#dfe4ea" stroke="${OL}" stroke-width="2"/>` : '');
        }
        return s;
      }
      case 'rifle': case 'musket': case 'smg': case 'bow': case 'crossbow': {
        // held forward (horizontal) — good with pose "aim"
        if (t.type === 'bow') return `<g transform="translate(${x},${y})"><path d="M0,-70C34,-40 34,40 0,70" fill="none" stroke="#7a4b2a" stroke-width="7"/><path d="M0,-70C34,-40 34,40 0,70" fill="none" stroke="${OL}" stroke-width="1.5"/><line x1="0" y1="-70" x2="0" y2="70" stroke="#ddd" stroke-width="1.6"/></g>`;
        if (t.type === 'crossbow') return `<g transform="translate(${x},${y})"><rect x="-30" y="-5" width="70" height="10" fill="#7a4b2a" stroke="${OL}" stroke-width="2.4"/><path d="M34,-34C44,-10 44,10 34,34" fill="none" stroke="#555" stroke-width="6"/></g>`;
        const len = t.type === 'smg' ? 80 : t.type === 'musket' ? 170 : 140;
        return `<g transform="translate(${x - 40},${y - 4})"><path d="M0,-6H${len}V2H22L10,16H-8L-4,0Z" fill="#7a4b2a" stroke="${OL}" stroke-width="2.4"/><rect x="20" y="-10" width="${len - 20}" height="6" fill="#444" stroke="${OL}" stroke-width="2"/>${t.type === 'smg' ? `<rect x="38" y="0" width="8" height="26" fill="#333" stroke="${OL}" stroke-width="2"/>` : ''}${t.bayonet ? `<path d="M${len},-9L${len + 40},-7L${len},-4Z" fill="#dfe4ea" stroke="${OL}" stroke-width="1.8"/>` : ''}</g>`;
      }
      case 'svg': return `<g transform="translate(${x},${y})">${(t.hold && window.X && window.X.HOLD[t.hold]) || t.svg || ''}</g>`;
      default: return '';
    }
  }

  function shield(s, hand) {
    if (!s) return '';
    const t = typeof s === 'string' ? { type: s } : s;
    const [x, y] = hand, c = t.color || '#f3efe6', em = emblem(t.emblem, t.type === 'round' ? 0.9 : 1);
    switch (t.type) {
      case 'kite': return `<g transform="translate(${x + 4},${y - 10})">${P('M-34,-50H34C36,-10 20,40 0,70C-20,40 -36,-10 -34,-50Z', c)}<g transform="translate(0,-6)">${em}</g></g>`;
      case 'heater': return `<g transform="translate(${x + 4},${y - 6})">${P('M-32,-40H32V0C32,26 14,42 0,52C-14,42 -32,26 -32,0Z', c)}<g transform="translate(0,0)">${em}</g></g>`;
      case 'round': return `<g transform="translate(${x + 4},${y - 4})">${C(0, 0, 38, c)}<circle r="30" fill="none" stroke="${shade(c, -0.25)}" stroke-width="3"/>${em}</g>`;
      case 'scutum': return `<g transform="translate(${x + 4},${y - 10})">${P('M-32,-64C-14,-70 14,-70 32,-64V64C14,70 -14,70 -32,64Z', c || '#b71c1c')}${C(0, 0, 9, '#c9a24a')}</g>`;
      case 'hoplon': return `<g transform="translate(${x + 4},${y - 4})">${C(0, 0, 46, c || '#c9963a')}${C(0, 0, 36, shade(c || '#c9963a', -0.1))}${em}</g>`;
      case 'buckler': return `<g transform="translate(${x + 4},${y})">${C(0, 0, 18, c || '#b9bec4')}${C(0, 0, 6, '#888')}</g>`;
      default: return '';
    }
  }

  // ---------------------------------------------------------------- full character
  function svg(spec, st = {}) {
    spec = spec || {};
    const skin = col(spec.skin || 'fair', SK), hairC = col(spec.hairColor || 'brown', HAIR);
    const g = spec.garment || 'tunic', gc = spec.color || '#3f7d4e', G = GARMENT[g] || GARMENT.tunic;
    const pose = POSES[st.pose || spec.pose || 'idle'] || POSES.idle;
    let [fu, ff, bu, bf] = st.arms || pose;
    if (st.talk) { fu += 10 * Math.sin(st.talk * 7); ff += 14 * Math.sin(st.talk * 9 + 1); }
    const lx = (st.look != null ? st.look : 4);
    const sleeve = spec.sleeve || (spec.mail ? '#9aa0a6' : gc);
    const armOpts = { cuff: spec.cuff, gloves: spec.gloves, mailArms: !!spec.mail && !spec.sleeve };
    const back = arm(-1, bu, bf, sleeve, skin, armOpts);
    const front = arm(1, fu, ff, sleeve, skin, armOpts);
    const walk = st.walk || 0;
    const legC = spec.legs || (G.hem > -150 ? OL : '#4a4a4a');
    const hidden = G.hem > -40;
    let out = '';
    // cape behind everything
    if (spec.cape) out += P(`M-30,-268C-60,-200 -70,-60 -62,${hidden ? -16 : -70}H62C70,-60 60,-200 30,-268Z`, spec.cape);
    const hw = headwear(spec.headwear, lx);
    out += hw.back || '';
    if (!hw.hidesHair) out += hairBack(spec.hair, hairC);
    out += back.svg;
    // legs
    if (!hidden) {
      const lw = spec.trousers ? 15 : 6;
      const legs = [-1, 1].map((s) => {
        const sw = Math.sin(walk * Math.PI * 2 + (s > 0 ? 0 : Math.PI)) * 14;
        const top = G.hem + 2, x0 = s * 13, x1 = s * 15 + sw;
        let l = spec.trousers
          ? `<path d="M${x0},${top}L${x1},-10" stroke="${OL}" stroke-width="${lw + 6}" stroke-linecap="round"/><path d="M${x0},${top}L${x1},-10" stroke="${spec.trousers}" stroke-width="${lw}" stroke-linecap="round"/>`
          : L(x0, top, x1, -8, lw, legC);
        if (spec.mailLegs) l = `<path d="M${x0},${top}L${x1},-10" stroke="${OL}" stroke-width="20" stroke-linecap="round"/><path d="M${x0},${top}L${x1},-10" stroke="#9aa0a6" stroke-width="14" stroke-linecap="round"/><path d="M${x0},${top}L${x1},-10" stroke="url(#mail)" stroke-width="14" stroke-linecap="round"/>`;
        if (spec.boots) { const by = spec.bootsHigh ? -62 : -34; const bx = x0 + (x1 - x0) * ((by - top) / (-10 - top)); l += `<path d="M${bx},${by}L${x1},-10" stroke="${OL}" stroke-width="${Math.max(lw, 12) + 7}" stroke-linecap="round"/><path d="M${bx},${by}L${x1},-10" stroke="${spec.boots}" stroke-width="${Math.max(lw, 12)}" stroke-linecap="round"/>`; }
        if (spec.puttees) { const py = -64; const px = x0 + (x1 - x0) * ((py - top) / (-10 - top)); l += `<path d="M${px},${py}L${x1},-14" stroke="${OL}" stroke-width="${lw + 7}" stroke-linecap="round"/><path d="M${px},${py}L${x1},-14" stroke="${spec.puttees}" stroke-width="${lw + 1}" stroke-linecap="round"/>` + [0, 1, 2, 3].map(i => { const yy = py + 10 + i * 11; const xx = px + (x1 - px) * ((yy - py) / (-14 - py)); return L(xx - 8, yy + 3, xx + 8, yy - 3, 1.6); }).join(''); }
        l += E(x1 + 5, -6, 13, 7, spec.shoes || '#3a2a20');
        return l;
      }).join('');
      out += legs;
    } else {
      out += E(-14, -6, 13, 7, spec.shoes || '#3a2a20') + E(18, -6, 13, 7, spec.shoes || '#3a2a20');
    }
    // torso
    out += P(torsoPath(g), gc);
    out += `<path d="M${xAt(g, -200) - 14},-250L${G.hw - 8},${G.hem - 2}L${G.hw},${G.hem}L${xAt(g, -262)},-262Z" fill="${shade(gc, -0.16)}" opacity=".55"/>`; // side shade
    if (spec.mail) out += `<path d="${torsoPath(g)}" fill="url(#mail)"/>`;
    if (spec.armor === 'cuirass' || spec.armor === 'plate') out += P(`M-28,-262C-28,-272 28,-272 28,-262L32,-186C20,-176 -20,-176 -32,-186Z`, spec.armorColor || '#c3c8ce') + `<path d="M-14,-250C-16,-226 -14,-206 -10,-196" stroke="#fff" stroke-opacity=".6" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    if (spec.armor === 'lamellar') out += P(`M-30,-262H30L36,-170H-36Z`, spec.armorColor || '#8a6a3a') + [...Array(5)].map((_, i) => `<path d="M-33,${-246 + i * 16}H33" stroke="${OL}" stroke-width="1.6"/>`).join('') + [...Array(8)].map((_, i) => `<path d="M${-28 + i * 8},-262V-170" stroke="${OL}" stroke-width="1" opacity=".5"/>`).join('');
    if (spec.armor === 'lorica') out += P(`M-30,-262H30L33,-176H-33Z`, spec.armorColor || '#b9bec4') + [...Array(5)].map((_, i) => `<path d="M-32,${-246 + i * 15}C-10,${-240 + i * 15} 10,${-240 + i * 15} 32,${-246 + i * 15}" stroke="${OL}" stroke-width="2" fill="none"/>`).join('');
    if (spec.tabard) { const tc = typeof spec.tabard === 'string' ? spec.tabard : spec.tabard.color; const te = spec.tabard.emblem;
      out += P(`M-24,-268H24L${Math.min(G.hw, 40) - 4},${Math.max(G.hem, -120) + 8}H-${Math.min(G.hw, 40) - 4}Z`, tc) + (te ? `<g transform="translate(0,-210)">${emblem(te, 1.1)}</g>` : ''); }
    if (spec.chest) out += `<g transform="translate(0,-212)">${emblem(spec.chest, 0.9)}</g>`;
    if (spec.collar) out += `<path d="M-14,-274L0,-246L14,-274" fill="none" stroke="${spec.collar}" stroke-width="5" stroke-linejoin="round"/><path d="M0,-246V-206" stroke="${spec.collar}" stroke-width="4"/>`;
    if (spec.lapels) out += P(`M-20,-274L0,-226L-10,-274Z`, spec.lapels) + P(`M20,-274L0,-226L10,-274Z`, spec.lapels) + (spec.tie ? P(`M-4,-262H4L7,-214L0,-206L-7,-214Z`, spec.tie) : '');
    if (spec.plastron) out += `<rect x="-16" y="-266" width="32" height="70" rx="3" fill="${spec.plastron}" stroke="${OL}" stroke-width="2.4"/>`;
    if (spec.buttons) out += [...Array(5)].map((_, i) => `<circle cx="${spec.plastron ? -8 : 0}" cy="${-256 + i * 16}" r="2.8" fill="${spec.buttons}" stroke="${OL}" stroke-width="1.2"/>` + (spec.plastron ? `<circle cx="8" cy="${-256 + i * 16}" r="2.8" fill="${spec.buttons}" stroke="${OL}" stroke-width="1.2"/>` : '')).join('');
    if (spec.pockets) out += `<rect x="-26" y="-250" width="16" height="16" rx="2" fill="none" stroke="${OL}" stroke-width="2"/><rect x="10" y="-250" width="16" height="16" rx="2" fill="none" stroke="${OL}" stroke-width="2"/>`;
    if (spec.crossbelts) out += `<path d="M-26,-266L28,-170M26,-266L-28,-170" stroke="${OL}" stroke-width="11"/><path d="M-26,-266L28,-170M26,-266L-28,-170" stroke="${spec.crossbelts}" stroke-width="7"/>`;
    if (spec.sash) out += `<path d="M-26,-268L32,-176" stroke="${OL}" stroke-width="15"/><path d="M-26,-268L32,-176" stroke="${spec.sash}" stroke-width="11"/>`;
    if (spec.belt) { const by = g === 'jacket' || g === 'shirt' ? -172 : -188; const bw = xAt(g, by) + 2; out += `<rect x="${-bw}" y="${by - 5}" width="${bw * 2}" height="10" rx="3" fill="${spec.belt}" stroke="${OL}" stroke-width="2.6"/>` + (spec.buckle ? `<rect x="-6" y="${by - 6}" width="12" height="12" rx="2" fill="${spec.buckle}" stroke="${OL}" stroke-width="2"/>` : ''); }
    if (spec.epaulettes) out += E(-30, -266, 13, 6, spec.epaulettes) + E(30, -266, 13, 6, spec.epaulettes);
    if (spec.medals) out += spec.medals.map((m, i) => `<rect x="${-26 + i * 9}" y="-244" width="7" height="10" fill="${m}" stroke="${OL}" stroke-width="1.4"/>`).join('');
    if (spec.hem) out += `<path d="M-${G.hw},${G.hem}Q0,${G.hem + 7} ${G.hw},${G.hem}" stroke="${spec.hem}" stroke-width="6" fill="none"/>`;
    if (spec.extra) out += spec.extra; // raw svg on the torso
    // head
    const f = face(spec, st, lx);
    out += C(-44, HY + 2, 9, skin) + C(44, HY + 2, 9, skin);
    out += E(0, HY, 45, 49, skin);
    if (!hw.hidesHair) out += hairFront(spec.hair, hairC);
    if (!hw.hidesFace) out += f.cheeks + beard(spec.beard, col(spec.beardColor || spec.hairColor || 'brown', HAIR), lx) + f.eyes + f.brows + f.nose + mustache(spec.mustache, col(spec.beardColor || spec.hairColor || 'brown', HAIR), lx) + f.mouth;
    if (spec.glasses) out += `<circle cx="${lx - 15}" cy="${HY - 4}" r="10" fill="none" stroke="${OL}" stroke-width="2.6"/><circle cx="${lx + 15}" cy="${HY - 4}" r="10" fill="none" stroke="${OL}" stroke-width="2.6"/><path d="M${lx - 5},${HY - 4}H${lx + 5}" stroke="${OL}" stroke-width="2.6"/>`;
    if (spec.eyepatch) out += `<ellipse cx="${lx + 15}" cy="${HY - 4}" rx="10" ry="9" fill="#111"/><path d="M-44,${HY - 24}L${lx + 30},${HY}" stroke="#111" stroke-width="3"/>`;
    out += hw.front || '';
    // shield in back hand, over body
    out += shield(spec.shield, back.hand);
    if (spec.backItem) out += weapon(spec.backItem, back.hand, back.foreAngle, -1);
    out += front.svg;
    out += weapon(st.weapon !== undefined ? st.weapon : spec.weapon, front.hand, front.foreAngle, 1);
    return out;
  }

  // ---------------------------------------------------------------- horse (side view, faces +x, ground 0)
  const HS = 1.45; // horse scale relative to a standing person
  function horse(h = {}, phase = 0, rider = '') {
    const c = h.color || '#e9e4da', mane = h.mane || '#3a2a20';
    const legs = [[-70, 0], [-50, 1.3], [62, 0.6], [80, 2]].map(([x, ph]) => {
      const a = Math.sin(phase * Math.PI * 2 + ph) * (h.gallop ? 26 : 0);
      const x2 = x + Math.sin(rad(a)) * 95, y2 = -150 + Math.cos(rad(a)) * 145;
      return `<path d="M${x},-150L${x2},${y2}" stroke="${OL}" stroke-width="17" stroke-linecap="round"/><path d="M${x},-150L${x2},${y2}" stroke="${c}" stroke-width="11" stroke-linecap="round"/><rect x="${x2 - 9}" y="${y2 - 6}" width="18" height="10" rx="2" fill="#3a2a20"/>`;
    }).join('');
    const body = E(0, -190, 110, 50, c);
    const neck = P(`M70,-215C90,-250 104,-290 120,-310L150,-300C160,-270 140,-230 112,-190Z`, c);
    const head = P(`M118,-318C130,-336 150,-332 160,-322L196,-270C202,-258 190,-250 178,-254L146,-272Z`, c) + `<circle cx="150" cy="-306" r="3.6" fill="${OL}"/><path d="M128,-320L124,-344L140,-328Z" fill="${c}" stroke="${OL}" stroke-width="${SW}"/>`;
    const maneP = P(`M118,-322C100,-300 86,-262 72,-226L84,-224C98,-258 112,-290 128,-312Z`, mane);
    const tail = P(`M-104,-206C-140,-200 -150,-150 -140,-110C-126,-140 -116,-170 -100,-186Z`, mane);
    let cap = '';
    if (h.caparison) {
      const cc = h.caparison;
      cap = P(`M-112,-206C-112,-238 -40,-244 40,-240C90,-236 108,-226 110,-200L104,-120L-106,-120Z`, cc) + `<path d="M-106,-130H104" stroke="${h.trim || '#d4a72c'}" stroke-width="7"/>` + (h.emblem ? `<g transform="translate(0,-176)">${emblem(h.emblem, 1.2)}</g>` : '') +
        P(`M70,-226C92,-258 108,-294 122,-312L148,-300C150,-276 134,-240 108,-204Z`, cc);
    }
    const saddle = `<path d="M-30,-238C-20,-252 30,-252 40,-238" stroke="${OL}" stroke-width="10" fill="none"/>`;
    return `<g transform="scale(${HS})">` + tail + legs + body + neck + maneP + head + cap + saddle + `</g>` + rider;
  }

  function mounted(spec, st, h) {
    // rider sits with hips on the saddle: shift rider up and hide lower legs behind a thigh
    const riderSt = Object.assign({}, st, { walk: 0 });
    const r = svg(Object.assign({}, spec, { garment: spec.garment === 'robe' || spec.garment === 'dress' ? 'tunic' : spec.garment }), riderSt);
    const thigh = `<path d="M6,-150L44,-142L40,-70" stroke="${OL}" stroke-width="${(spec.trousers ? 15 : 13) + 6}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M6,-150L44,-142L40,-70" stroke="${spec.trousers || spec.legs || spec.color || '#555'}" stroke-width="${spec.trousers ? 15 : 13}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>` + E(50, -64, 13, 7, spec.boots || spec.shoes || '#3a2a20');
    const riderG = `<g transform="translate(-6,${-240 * HS + 125})"><g clip-path="url(#riderClip)">${r}</g>${thigh}</g>`;
    return horse(h, st.gallop || 0, riderG);
  }

  // cheap tiny soldier for crowds (same style, fewer details) — rendered once as <symbol>
  function unit(spec) {
    const s = Object.assign({}, spec);
    return svg(s, { pose: spec.pose || 'hold', look: 4 });
  }

  window.Char = { svg, horse, mounted, unit, emblem, shade, POSES, OL, SK, HAIR };
})();
