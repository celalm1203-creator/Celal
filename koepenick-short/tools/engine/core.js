/* Engine core: scenes, camera, map, text overlays, timing and the automatic sound-effect plan.
   Engine.init(script, W, H) then Engine.render(t) for each frame. Engine.sfxPlan() -> {events, beds, music}.
*/
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const FONT = "'Patrick Hand', 'Comic Sans MS', sans-serif";
  const COLORS = { yellow: '#f2c230', gold: '#e8b923', red: '#e0483e', blue: '#2f6fd0', green: '#3f9a4a', purple: '#7b4bb0', orange: '#ec8a2c', white: '#ffffff', black: '#222222', grey: '#8d8d8d', brown: '#8a5a32', teal: '#1f9a96', pink: '#e06a9a' };
  const colr = (c, d) => COLORS[c] || c || d;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
  const backOut = (x) => 1 + 2.4 * Math.pow(x - 1, 3) + 1.4 * Math.pow(x - 1, 2);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const lerp = (a, b, k) => a + (b - a) * k;

  let S, W, H, scenes = [], cur = -1, el = {}, world = null, cast = {};

  // ------------------------------------------------------------------ setup
  function init(script, w, h) {
    S = script; W = w; H = h; cast = script.cast || {};
    const total = script.duration;
    scenes = script.scenes.map((sc, i) => Object.assign({}, sc, { _i: i, start: +sc.start, end: i + 1 < script.scenes.length ? +script.scenes[i + 1].start : total }));
    document.body.innerHTML = `<svg id="v" xmlns="${NS}" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="display:block;background:#000">
      <defs id="gdefs">
        <pattern id="mail" width="7" height="6" patternUnits="userSpaceOnUse"><path d="M0,3a3.5,3 0 0 1 7,0" fill="none" stroke="#5b6168" stroke-width="1.3"/></pattern>
        <pattern id="net" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0,0L8,8M8,0L0,8" stroke="#2f3320" stroke-width="1.2"/></pattern>
        <clipPath id="riderClip" clipPathUnits="userSpaceOnUse"><rect x="-300" y="-700" width="600" height="572"/></clipPath>
        <marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0L10,5L0,10z" fill="#c62828"/></marker>
        <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
        <filter id="gradeF" x="0" y="0" width="1" height="1" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB"><feColorMatrix id="gradeM" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 1 0"/></filter>
        <radialGradient id="vign" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>
      </defs>
      <g id="world"><g id="stat"></g><g id="dyn"></g></g><g id="mid"></g>
      <g id="scr"></g>
      <rect id="vig" width="${W}" height="${H}" fill="url(#vign)"/>
      <rect id="fader" width="${W}" height="${H}" fill="#000" opacity="0"/>
    </svg>`;
    el = { gradeM: document.getElementById('gradeM'), world: document.getElementById('world'), stat: document.getElementById('stat'), dyn: document.getElementById('dyn'), scr: document.getElementById('scr'), mid: document.getElementById('mid'), fader: document.getElementById('fader'), defs: document.getElementById('gdefs') };
    document.getElementById('gradeF').setAttribute('width', W); document.getElementById('gradeF').setAttribute('height', H);
    cur = -1;
  }

  // ------------------------------------------------------------------ animated drawings (extension)
  // {fn: "(t,A,c)=>svg"} or {draw: "name"} -> window.X[name](t, A, c, element). t = seconds since element.at
  const fnCache = new Map();
  function callAnim(o, t, c) {
    let f;
    if (o.draw) { f = (window.X || {})[o.draw]; if (!f) throw new Error('unknown draw ' + o.draw); return f(t, AH, c, o) || ''; }
    if (!o.fn) return '';
    f = fnCache.get(o.fn); if (!f) { f = new Function('return (' + o.fn + ')')(); fnCache.set(o.fn, f); }
    return f(t, AH, c, o) || '';
  }
  function animWin(o, lt, sceneDur) { // returns [t, alpha] or null
    const at = o.at || 0, until = o.until != null ? o.until : 1e9;
    if (lt < at) return null;
    const fi = o.fadeIn != null ? o.fadeIn : 0.25, fo = o.fadeOut != null ? o.fadeOut : 0.3;
    const a = (fi > 0 ? clamp((lt - at) / fi) : 1) * (lt > until ? (fo > 0 ? clamp(1 - (lt - until) / fo) : 0) : 1);
    if (a <= 0) return null;
    return [lt - at, a];
  }
  function drawLayers(list, lt, dur, extra) {
    return (list || []).map((o) => { const w = animWin(o, lt, dur); if (!w) return ''; return `<g opacity="${w[1].toFixed(3)}">${callAnim(o, w[0], Object.assign({ W, H, u: U(), lt, dur }, extra || {}))}</g>`; }).join('');
  }
  // colour grade: keyframes [{at, sat, sepia, bright, dur}]
  function gradeAt(keys, lt) {
    let cur = { sat: 1, sepia: 0, bright: 1 };
    for (const k of keys) {
      const d = k.dur != null ? k.dur : 0.6;
      if (lt < k.at) break;
      const f = d > 0 ? ease(clamp((lt - k.at) / d)) : 1;
      cur = { sat: lerp(cur.sat, k.sat != null ? k.sat : cur.sat, f), sepia: lerp(cur.sepia, k.sepia != null ? k.sepia : cur.sepia, f), bright: lerp(cur.bright, k.bright != null ? k.bright : cur.bright, f) };
    }
    return cur;
  }
  function gradeMatrix(g) {
    const s = g.sat, p = g.sepia, b = g.bright;
    const Sat = [[.2126 + .7874 * s, .7152 - .7152 * s, .0722 - .0722 * s], [.2126 - .2126 * s, .7152 + .2848 * s, .0722 - .0722 * s], [.2126 - .2126 * s, .7152 - .7152 * s, .0722 + .9278 * s]];
    const Sep = [[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]];
    const Sp = [0, 1, 2].map((i) => [0, 1, 2].map((j) => (i === j ? 1 - p : 0) + p * Sep[i][j]));
    const M = [0, 1, 2].map((i) => [0, 1, 2].map((j) => b * (Sp[i][0] * Sat[0][j] + Sp[i][1] * Sat[1][j] + Sp[i][2] * Sat[2][j])));
    return M.map((r) => r.map((v) => v.toFixed(4)).join(' ') + ' 0 0').join(' ') + ' 0 0 0 1 0';
  }

  function sceneAt(t) {
    for (let i = scenes.length - 1; i >= 0; i--) if (t >= scenes[i].start) return i;
    return 0;
  }

  // ------------------------------------------------------------------ actors
  const actorScale = () => (H > W ? H * 0.3 : H * 0.52) / 400;
  function specOf(a) {
    const base = typeof a.id === 'string' && cast[a.id] ? cast[a.id] : {};
    return Object.assign({}, base, a.spec || {}, a.costume || {});
  }
  function actorState(a, lt, dur) {
    const st = { pose: a.pose, expr: a.expr, look: a.look };
    for (const p of a.poses || []) if (lt >= p.at) { if (p.pose) st.pose = p.pose; if (p.expr) st.expr = p.expr; if (p.mouth) st.mouth = p.mouth; if (p.look != null) st.look = p.look; if (p.weapon !== undefined) st.weapon = p.weapon; }
    const ph = (a._seed || 0) * 1.7;
    st.blink = ((lt + ph) % 3.3) < 0.12;
    for (const [t0, t1] of a.talk || []) if (lt >= t0 && lt <= t1) { st.talk = lt; st.mouth = Math.floor(lt * 8) % 2 ? 'open' : 'neutral'; }
    return st;
  }
  function actorX(a, lt) {
    let x = a.x != null ? a.x : 0.5, moving = false;
    if (a.enter && (a.enter.from === 'left' || a.enter.from === 'right')) {
      const at = a.enter.at || 0, d = a.enter.dur || 1.2, k = clamp((lt - at) / d);
      const x0 = a.enter.from === 'left' ? -0.25 : 1.25;
      if (lt < at + d) { moving = lt >= at; x = lerp(x0, x, ease(k)); }
    }
    for (const m of a.moves || []) {
      const d = m.dur || 1.5;
      if (lt >= m.at + d) x = m.to; else if (lt >= m.at) { x = lerp(x, m.to, ease((lt - m.at) / d)); moving = true; }
    }
    if (a.exit && lt >= a.exit.at && (a.exit.to === 'left' || a.exit.to === 'right')) { const k = clamp((lt - a.exit.at) / (a.exit.dur || 1.2)); x = lerp(x, a.exit.to === 'left' ? -0.3 : 1.3, ease(k)); moving = k < 1; }
    return { x, moving };
  }
  function actorAlpha(a, lt) {
    let o = 1, s = 1;
    if (a.enter) { const at = a.enter.at || 0, d = a.enter.dur || 0.35; if (a.enter.from === 'fade') o = clamp((lt - at) / d); if (a.enter.from === 'pop') { const k = clamp((lt - at) / 0.35); s = k <= 0 ? 0 : backOut(k); o = k > 0 ? 1 : 0; } if ((a.enter.from === 'left' || a.enter.from === 'right') && lt < at) o = 0; }
    if (a.exit && (a.exit.to === 'fade' || !a.exit.to) && lt >= a.exit.at) o *= 1 - clamp((lt - a.exit.at) / (a.exit.dur || 0.35));
    return { o, s };
  }
  function drawActor(a, lt, dur, i) {
    a._seed = a._seed || i + 1;
    const spec = specOf(a), st = actorState(a, lt, dur);
    const { x, moving } = actorX(a, lt), { o, s } = actorAlpha(a, lt);
    if (o <= 0.001) return '';
    const sc = actorScale() * (a.scale || 1) * s;
    const y = H * (a.y != null ? a.y : 0.9);
    const facing = (a.facing || 'right') === 'left' ? -1 : 1;
    const bob = Math.sin(lt * 2.2 + i) * 1.4;
    if (moving) st.walk = lt * 1.6;
    let body;
    if (a.mounted) { st.gallop = (moving || a.gallop) ? lt * 2.2 : 0; const hs = Object.assign({}, a.mounted === true ? {} : a.mounted, { gallop: moving || a.gallop }); body = Char.mounted(spec, st, hs); }
    else body = Char.svg(spec, st);
    const shadow = `<ellipse cx="0" cy="0" rx="${a.mounted ? 150 : 60}" ry="10" fill="#000" opacity=".15"/>`;
    return `<g transform="translate(${x * W},${y + (moving ? Math.abs(Math.sin(lt * 10)) * -3 : bob * 0)}) scale(${sc * facing},${sc})" opacity="${o}">${shadow}<g transform="translate(0,${moving ? 0 : bob})">${body}</g></g>`;
  }

  // armies: rows of identical small soldiers (stamped with <use>)
  function buildArmyDefs(sc) {
    let d = '';
    (sc.armies || []).forEach((ar, k) => {
      const spec = Object.assign({}, typeof ar.unit === 'string' ? cast[ar.unit] || {} : ar.unit || {});
      d += `<g id="unit_${sc._i}_${k}">${Char.unit(Object.assign({ pose: ar.pose || 'hold' }, spec))}</g>`;
      if (ar.mounted) d += `<g id="unitm_${sc._i}_${k}">${Char.mounted(spec, { pose: ar.pose || 'hold' }, ar.mounted === true ? {} : ar.mounted)}</g>`;
    });
    return d;
  }
  function drawArmy(sc, lt) {
    let out = '';
    (sc.armies || []).forEach((ar, k) => {
      const rows = ar.rows || 3, cols = ar.cols || 12, x0 = ar.x0 != null ? ar.x0 : 0.02, x1 = ar.x1 != null ? ar.x1 : 0.98;
      const yb = ar.yBack != null ? ar.yBack : 0.66, yf = ar.yFront != null ? ar.yFront : 0.86;
      const s0 = actorScale() * (ar.scale || 0.42);
      const app = ar.at != null ? clamp((lt - ar.at) / 0.5) : 1;
      if (app <= 0) return;
      const id = ar.mounted ? `unitm_${sc._i}_${k}` : `unit_${sc._i}_${k}`;
      const rnd = Bg.rnd(17 + k);
      const facing = (ar.facing || 'right') === 'left' ? -1 : 1;
      const march = ar.march || 0; // screen widths per second
      const flags = ar.flags; // {every, color, emblem}
      for (let r = 0; r < rows; r++) {
        const fr = rows === 1 ? 1 : r / (rows - 1);
        const y = H * lerp(yb, yf, fr), s = s0 * lerp(0.62, 1, fr);
        const n = Math.round(cols * lerp(1.2, 1, fr));
        for (let c = 0; c < n; c++) {
          let x = lerp(x0, x1, (c + 0.5 + (r % 2) * 0.5) / n) + (rnd() - 0.5) * 0.015;
          if (march) { x = x + march * facing * lt; const span = x1 - x0 + 0.1; x = x0 - 0.05 + ((((x - x0 + 0.05) % span) + span) % span); }
          const bob = Math.abs(Math.sin(lt * (march ? 9 : 1.5) + c * 1.3 + r)) * (march ? 4 : 1.2);
          out += `<use href="#${id}" transform="translate(${x * W},${y - bob}) scale(${s * facing},${s})" opacity="${app}"/>`;
          if (flags && (c + r * 3) % (flags.every || 5) === 2) {
            const fh = 300 * s;
            out += `<g transform="translate(${x * W + 26 * s * facing},${y - bob})"><path d="M0,0V${-fh * 1.35}" stroke="#3a2a20" stroke-width="${Math.max(1.5, 5 * s)}"/><g transform="translate(0,${-fh * 1.35}) scale(${s * facing * 1.1},${s * 1.1})"><path d="M0,0C26,-8 56,10 84,0V54C56,64 26,46 0,54Z" fill="${colr(flags.color, '#fff')}" stroke="#3a2a20" stroke-width="3"/><g transform="translate(42,27)">${Char.emblem(flags.emblem, 0.7)}</g></g></g>`;
          }
        }
      }
    });
    return out;
  }

  function drawProps(list, lt) {
    return (list || []).map((p) => {
      const o = (p.at != null ? clamp((lt - p.at) / 0.4) : 1) * (p.until != null && lt > p.until ? clamp(1 - (lt - p.until) / 0.4) : 1);
      p._t = lt - (p.at || 0);
      if (o <= 0) return '';
      const s = actorScale() * (p.scale || 1);
      const x = (p.x != null ? p.x : 0.5) * W + (p.moveX ? p.moveX * W * lt : 0), y = H * (p.y != null ? p.y : 0.9) + (p.moveY ? p.moveY * H * lt : 0);
      const f = p.facing === 'left' ? -1 : 1;
      return `<g transform="translate(${x},${y}) scale(${s * f},${s}) rotate(${p.rotate || 0})" opacity="${o}">${Prop.svg(p)}</g>`;
    }).join('');
  }

  // ------------------------------------------------------------------ text overlays (screen space)
  function txt(x, y, s, size, fill, anchor = 'middle', stroke = 'rgba(40,28,18,.75)', sw = 5, weight = 400) {
    return `<text x="${x}" y="${y}" font-family="${FONT}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}" paint-order="stroke" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round">${esc(s)}</text>`;
  }
  function measure(s, size) { return String(s).length * size * 0.47; }
  function posXY(pos, defX, defY) {
    if (Array.isArray(pos)) return [pos[0] * W, pos[1] * H];
    const m = { top: [0.5, 0.14], center: [0.5, 0.48], bottom: [0.5, 0.86], 'top-left': [0.22, 0.14], 'top-right': [0.78, 0.14], left: [0.25, 0.45], right: [0.75, 0.45], 'bottom-left': [0.25, 0.84], 'bottom-right': [0.75, 0.84] };
    const p = m[pos] || [defX, defY];
    return [p[0] * W, p[1] * H];
  }
  const U = () => Math.min(W, H) / 720; // text unit
  function overlay(o, lt, sceneDur) {
    const at = o.at || 0, until = o.until != null ? o.until : sceneDur + 1;
    if (lt < at) return '';
    const k = clamp((lt - at) / 0.28), out = lt > until ? clamp(1 - (lt - until) / 0.25) : 1;
    if (out <= 0) return '';
    const sc = backOut(k), u = U();
    switch (o.type) {
      case 'keyword': {
        const size = (o.size || 46) * u, [x, y] = posXY(o.pos, 0.5, 0.16);
        const n = Math.max(1, Math.ceil(clamp((lt - at) / Math.max(0.25, String(o.text).length * (o.cps || 0.045))) * String(o.text).length));
        const dark = o.dark;
        return `<g opacity="${out}">${txt(x, y, String(o.text).slice(0, n), size, o.color ? colr(o.color) : dark ? '#3a2a20' : '#ffffff', 'middle', dark ? 'rgba(255,255,255,.6)' : 'rgba(40,28,18,.8)', dark ? 3 : 6 * u)}</g>`;
      }
      case 'emphasis': {
        const size = (o.size || 26) * u, [x, y] = posXY(o.pos, 0.6, 0.12), w = measure(o.text, size) + 34 * u, h = size * 1.45;
        return `<g transform="translate(${x},${y}) scale(${sc})" opacity="${out}"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${h / 2.6}" fill="${colr(o.color, '#c0392b')}" stroke="rgba(0,0,0,.25)" stroke-width="2"/>${txt(0, size * 0.34, o.text, size, '#fff', 'middle', 'none', 0)}</g>`;
      }
      case 'name': {
        const size = (o.size || 28) * u, sub = o.sub ? size * 0.55 : 0, [x, y] = posXY(o.pos, 0.2, 0.1);
        const w = Math.max(measure(o.title, size), measure(o.sub || '', sub)) + 34 * u, h = size * 1.25 + (sub ? sub * 1.3 : 0) + 6 * u;
        return `<g transform="translate(${x},${y}) scale(${sc})" opacity="${out}"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${6 * u}" fill="#2b2420" fill-opacity=".9" stroke="#c9b48a" stroke-width="${2 * u}"/>${txt(0, -h / 2 + size * 1.0 + 2 * u, o.title, size, '#fff', 'middle', 'none', 0)}${sub ? txt(0, -h / 2 + size * 1.1 + sub * 1.2 + 2 * u, o.sub, sub, '#e8dcc4', 'middle', 'none', 0) : ''}</g>`;
      }
      case 'caption': {
        const size = (o.size || 24) * u, sub = o.sub ? size * 0.62 : 0, [x, y] = posXY(o.pos, 0.6, 0.86);
        const w = Math.max(measure(o.text, size), measure(o.sub || '', sub)) + 40 * u, h = size * 1.4 + (sub ? sub * 1.3 : 0);
        return `<g transform="translate(${x},${y}) scale(${lerp(0.96, 1, k)})" opacity="${out * k}"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${4 * u}" fill="#2b2420" fill-opacity=".92" stroke="#e8dcc4" stroke-opacity=".7" stroke-width="${1.6 * u}"/>${txt(0, -h / 2 + size * 1.05, o.text, size, '#fff', 'middle', 'none', 0)}${sub ? txt(0, -h / 2 + size * 1.15 + sub * 1.15, o.sub, sub, '#e8dcc4', 'middle', 'none', 0) : ''}</g>`;
      }
      case 'date': {
        const size = (o.size || 22) * u, w = measure(o.text, size) + 28 * u, h = size * 1.5;
        const x = 18 * u, y = 16 * u;
        return `<g opacity="${out * k}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${3 * u}" fill="#5e5446" fill-opacity=".85"/>${txt(x + w / 2, y + h * 0.7, o.text, size, '#fff', 'middle', 'none', 0)}</g>`;
      }
      case 'counter': {
        const size = (o.size || 72) * u, [x, y] = posXY(o.pos, 0.5, 0.2);
        const kk = ease(clamp((lt - at) / (o.dur || 1.6)));
        const dec = o.decimals || 0, v0 = lerp(o.from || 0, o.to, kk), v = Math.round(v0 * Math.pow(10, dec)) / Math.pow(10, dec);
        const s = (o.prefix || '') + v.toLocaleString(o.locale || 'de-DE', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (o.suffix || '');
        const fillC = colr(o.color, '#fff');
        const icon = o.icon === 'none' ? '' : o.icon === 'drop' ? `<g transform="translate(${-measure(s, size) / 2 - size * 0.5},${-size * 0.34}) scale(${size / 80})"><path d="M0,-30C10,-14 22,0 22,14A22,22 0 0 1 -22,14C-22,0 -10,-14 0,-30Z" fill="#3fa9f5" stroke="#fff" stroke-width="5"/></g>` : `<g transform="translate(${-measure(s, size) / 2 - size * 0.55},${-size * 0.32}) scale(${size / 80})"><circle cx="0" cy="-16" r="13" fill="none" stroke="#fff" stroke-width="6"/><path d="M-24,24C-24,2 24,2 24,24" fill="none" stroke="#fff" stroke-width="6"/></g>`;
        return `<g transform="translate(${x},${y})" opacity="${out * k}">${icon}${txt(0, 0, s, size, fillC, 'middle', 'rgba(40,28,18,.85)', 7 * u)}${o.label ? txt(0, size * 0.55, o.label, size * 0.32, '#fff', 'middle', 'rgba(40,28,18,.6)', 3 * u) : ''}</g>`;
      }
      case 'title': {
        const size = (o.size || 64) * u, [x, y] = posXY(o.pos, 0.5, 0.45);
        return `<g transform="translate(${x},${y}) scale(${lerp(0.9, 1, ease(k))})" opacity="${out * k}">${txt(0, 0, o.text, size, '#fff', 'middle', 'rgba(40,28,18,.85)', 9 * u)}${o.sub ? txt(0, size * 0.75, o.sub, size * 0.42, '#f2e6c8', 'middle', 'rgba(40,28,18,.7)', 5 * u) : ''}</g>`;
      }
      case 'credit': {
        const size = (o.size || 15) * u;
        return `<g opacity="${out * k}">${txt(14 * u, H - 14 * u, o.text, size, '#fff', 'start', 'rgba(0,0,0,.7)', 3 * u)}</g>`;
      }
      case 'bubble': { // speech bubble near a point
        const size = (o.size || 24) * u, [x, y] = posXY(o.pos, 0.5, 0.3), w = measure(o.text, size) + 36 * u, h = size * 1.6;
        return `<g transform="translate(${x},${y}) scale(${sc})" opacity="${out}"><path d="M${-w / 2},${-h / 2}H${w / 2}V${h / 2}H${-w / 2 + 50 * u}L${-w / 2 + 20 * u},${h / 2 + 22 * u}L${-w / 2 + 28 * u},${h / 2}H${-w / 2}Z" fill="#fff" stroke="#3a2a20" stroke-width="${3 * u}" stroke-linejoin="round"/>${txt(0, size * 0.33, o.text, size, '#3a2a20', 'middle', 'none', 0)}</g>`;
      }
      case 'svg': return `<g opacity="${out * k}">${o.svg}</g>`;
      case 'anim': { const fi = o.fadeIn != null ? o.fadeIn : 0.25; const a = (fi > 0 ? clamp((lt - at) / fi) : 1) * out; return `<g opacity="${a}">${callAnim(o, lt - at, { W, H, u, lt, dur: sceneDur })}</g>`; }
      default: return '';
    }
  }
  function overlays(sc, lt, dur) { return (sc.overlays || sc.texts || []).map((o) => overlay(o, lt, dur)).join(''); }

  // ------------------------------------------------------------------ MAP
  const MAPC = { sea: '#123f8c', sea2: '#1d5cb0', shallow: '#4aa3d6' };
  function landFor(span) {
    const pick = span < 14 && window.WORLD_LAND10 ? window.WORLD_LAND10 : window.WORLD_LAND50;
    if (!pick.__f) {
      // drop Antarctica-like polygons: under Mercator they blow up and flood the whole frame
      const f = topojson.feature(pick, pick.objects.land);
      const polys = [];
      (f.features || [f]).forEach((ft) => { const g = ft.geometry || ft; (g.type === 'Polygon' ? [g.coordinates] : g.coordinates).forEach((pl) => { if (!pl[0].some((c) => c[1] < -58) && d3.geoArea({ type: 'Polygon', coordinates: pl }) < 2 * Math.PI) polys.push(pl); }); });
      pick.__f = { type: 'Feature', properties: {}, geometry: { type: 'MultiPolygon', coordinates: polys } };
    }
    return pick.__f;
  }
  function countriesFC() {
    const t = window.WORLD_C50; if (!t.__f) t.__f = topojson.feature(t, t.objects.countries); return t.__f;
  }
  function camKeys(sc) {
    let c = sc.camera || {};
    if (!Array.isArray(c)) {
      const span = c.span || 20, center = c.center || [35, 33];
      c = [{ at: 0, center, span }, { at: 'end', center: c.to || center, span: c.toSpan || span * (c.push === false ? 1 : 0.94) }];
    }
    return c.map((k) => Object.assign({}, k, { at: k.at === 'end' ? sc.end - sc.start : +k.at || 0 }));
  }
  function camAt(keys, lt) {
    if (lt <= keys[0].at) return keys[0];
    for (let i = 1; i < keys.length; i++) {
      if (lt <= keys[i].at) {
        const a = keys[i - 1], b = keys[i];
        const d = keys[i].dur != null ? keys[i].dur : b.at - a.at;
        const st = b.at - d;
        const k = lt < st ? 0 : (b.dur != null ? ease(clamp((lt - st) / d)) : (b.at - a.at > 3 ? clamp((lt - a.at) / (b.at - a.at)) : ease(clamp((lt - a.at) / (b.at - a.at)))));
        return { center: [lerp(a.center[0], b.center[0], k), lerp(a.center[1], b.center[1], k)], span: Math.exp(lerp(Math.log(a.span), Math.log(b.span), k)) };
      }
    }
    return keys[keys.length - 1];
  }
  function fixRing(geo) { // d3 wants clockwise outer rings; fix counter-clockwise input
    if (d3.geoArea(geo) > 2 * Math.PI) { if (geo.type === 'Polygon') geo.coordinates = geo.coordinates.map((r) => r.slice().reverse()); }
    return geo;
  }
  function regionGeo(r) {
    if (r.polygon) return fixRing({ type: 'Polygon', coordinates: [r.polygon.concat([r.polygon[0]])] });
    if (r.countries) { const fc = countriesFC(); const set = new Set(r.countries); return { type: 'FeatureCollection', features: fc.features.filter((f) => set.has(f.properties.name)) }; }
    return null;
  }

  function buildMap(sc) {
    const keys = camKeys(sc); sc._keys = keys;
    const maxSpan = Math.max(...keys.map((k) => k.span)), minSpan = Math.min(...keys.map((k) => k.span));
    const k0 = keys.find((k) => k.span === maxSpan);
    const proj = d3.geoMercator().scale(W / (maxSpan * Math.PI / 180)).center(k0.center).translate([W / 2, H / 2]);
    // pixel bounds of all camera views, padded
    let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9;
    for (const k of keys) { const p = proj(k.center), z = maxSpan / k.span; bx0 = Math.min(bx0, p[0] - W / 2 / z); bx1 = Math.max(bx1, p[0] + W / 2 / z); by0 = Math.min(by0, p[1] - H / 2 / z); by1 = Math.max(by1, p[1] + H / 2 / z); }
    const padX = (bx1 - bx0) * 0.25, padY = (by1 - by0) * 0.25;
    proj.clipExtent([[bx0 - padX, by0 - padY], [bx1 + padX, by1 + padY]]);
    sc._proj = proj; sc._maxSpan = maxSpan;
    const path = d3.geoPath(proj);
    const land = path(landFor(minSpan)) || '';
    const yLat = (lat) => proj([k0.center[0], lat])[1];
    const lw = Math.max(1, W / 1280);
    const seed = (sc._i * 13) % 97;
    const freq = 0.012 * 1280 / W; // relief features ~80px at base zoom
    let s = `<defs>
      <linearGradient id="landg${sc._i}" gradientUnits="userSpaceOnUse" x1="0" y1="${yLat(62)}" x2="0" y2="${yLat(-5)}">
        <stop offset="0" stop-color="#7c8c55"/><stop offset=".22" stop-color="#a59c66"/><stop offset=".4" stop-color="#d2b47a"/><stop offset=".55" stop-color="#e8c486"/><stop offset=".72" stop-color="#e2b877"/><stop offset=".9" stop-color="#8f9a56"/><stop offset="1" stop-color="#5f8a45"/></linearGradient>
      <filter id="relief${sc._i}" x="0" y="0" width="1" height="1" filterUnits="objectBoundingBox" color-interpolation-filters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="${freq}" numOctaves="6" seed="${seed}" result="n"/>
        <feDiffuseLighting in="n" surfaceScale="5" lighting-color="#ffffff" result="l0"><feDistantLight azimuth="235" elevation="55"/></feDiffuseLighting>
        <feComponentTransfer in="l0" result="l"><feFuncR type="linear" slope=".34" intercept=".7"/><feFuncG type="linear" slope=".34" intercept=".7"/><feFuncB type="linear" slope=".34" intercept=".7"/></feComponentTransfer>
        <feBlend in="SourceGraphic" in2="l" mode="multiply" result="m"/>
        <feComposite in="m" in2="SourceAlpha" operator="in"/>
      </filter>
      <filter id="seaN${sc._i}" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="${freq * 0.7}" numOctaves="4" seed="${seed + 3}"/><feColorMatrix values="0 0 0 0 0.03  0 0 0 0 0.15  0 0 0 0 0.4  0 0 0 .55 -.1"/></filter>
      <filter id="blurC${sc._i}"><feGaussianBlur stdDeviation="${6 * lw}"/></filter>
      <radialGradient id="seag${sc._i}" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="${MAPC.sea2}"/><stop offset="1" stop-color="${MAPC.sea}"/></radialGradient>
    </defs>`;
    const [ex0, ey0] = [bx0 - padX, by0 - padY], ew = bx1 - bx0 + 2 * padX, eh = by1 - by0 + 2 * padY;
    s += `<rect x="${ex0}" y="${ey0}" width="${ew}" height="${eh}" fill="url(#seag${sc._i})"/><rect x="${ex0}" y="${ey0}" width="${ew}" height="${eh}" filter="url(#seaN${sc._i})" opacity=".8"/>`;
    s += `<path d="${land}" fill="none" stroke="${MAPC.shallow}" stroke-width="${14 * lw}" stroke-linejoin="round" opacity=".55" filter="url(#blurC${sc._i})"/>`;
    s += `<path d="${land}" fill="url(#landg${sc._i})" filter="url(#relief${sc._i})"/>`;
    s += `<path d="${land}" fill="none" stroke="#2a5a3a" stroke-opacity=".25" stroke-width="${1.2 * lw}"/>`;
    // lakes / inland water given by the script (world-atlas has no lakes)
    for (const lk of sc.lakes || []) { const g = fixRing({ type: 'Polygon', coordinates: [lk.polygon.concat([lk.polygon[0]])] }); s += `<path d="${path(g)}" fill="${MAPC.sea2}" stroke="${MAPC.shallow}" stroke-width="${2 * lw}"/>`; }
    s += `<clipPath id="landclip${sc._i}"><path d="${land}"/></clipPath>`;
    for (const rv of sc.rivers || []) s += `<path d="${d3.line()(rv.path.map((p) => proj(p)))}" fill="none" stroke="#3f8fd0" stroke-width="${(rv.width || 2) * lw}" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`;
    if (sc.borders) s += `<path d="${path(countriesFC())}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1" vector-effect="non-scaling-stroke"/>`;
    // region shapes (pre-built, animated by opacity)
    sc._regions = (sc.regions || []).map((r, i) => {
      const geo = regionGeo(r); if (!geo) return null;
      const d = path(geo) || '', cen = r.labelAt ? proj(r.labelAt) : path.centroid(geo);
      return { r, d, cen, id: `reg${sc._i}_${i}` };
    }).filter(Boolean);
    return s;
  }
  function mapTransform(sc, lt) {
    const c = camAt(sc._keys, lt), z = sc._maxSpan / c.span, p = sc._proj(c.center);
    return { z, tx: W / 2 - p[0] * z, ty: H / 2 - p[1] * z, toScreen: (ll) => { const q = sc._proj(ll); return [q[0] * z + W / 2 - p[0] * z, q[1] * z + H / 2 - p[1] * z]; } };
  }
  function smoothPts(pts, n = 80) { // catmull-rom sample in screen space
    if (pts.length < 2) return pts;
    const out = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
      const m = Math.ceil(n / (pts.length - 1));
      for (let j = 0; j < m; j++) {
        const t = j / m, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map((q) => 0.5 * ((2 * p1[q]) + (-p0[q] + p2[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t2 + (-p0[q] + 3 * p1[q] - 3 * p2[q] + p3[q]) * t3)));
      }
    }
    out.push(pts[pts.length - 1]);
    return out;
  }
  function partial(pts, f) {
    if (f >= 1) return pts;
    const L = []; let tot = 0;
    for (let i = 1; i < pts.length; i++) { tot += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(tot); }
    const want = tot * f, out = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      if (L[i - 1] <= want) out.push(pts[i]);
      else { const prev = i > 1 ? L[i - 2] : 0, k = (want - prev) / (L[i - 1] - prev || 1); out.push([lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)]); break; }
    }
    return out;
  }
  function mapDyn(sc, lt, dur) {
    const T = mapTransform(sc, lt), u = U();
    el.world.setAttribute('transform', `translate(${T.tx},${T.ty}) scale(${T.z})`);
    // regions (in world space)
    let w = '';
    for (const R of sc._regions) {
      const at = R.r.at || 0; if (lt < at) continue;
      const k = clamp((lt - at) / (R.r.dur || 0.7)), until = R.r.until != null ? R.r.until : 1e9, out = lt > until ? clamp(1 - (lt - until) / 0.4) : 1;
      const c = colr(R.r.color, '#f2c230'), op = (R.r.opacity || 0.68) * ease(k) * out;
      const s = lerp(0.92, 1, ease(k));
      const clip = R.r.overSea ? '' : ` clip-path="url(#landclip${sc._i})"`;
      w += `<g${clip}><g transform="translate(${R.cen[0]},${R.cen[1]}) scale(${s}) translate(${-R.cen[0]},${-R.cen[1]})" opacity="${op}"><path d="${R.d}" fill="${c}" stroke="${Char.shade(c, 0.35)}" stroke-width="${2.5}" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></g></g>`;
      if (R.r.pulse) w += `<path d="${R.d}" fill="none" stroke="${c}" stroke-width="${3 + 3 * Math.abs(Math.sin(lt * 3))}" vector-effect="non-scaling-stroke" opacity="${0.6 * out}"/>`;
    }
    el.dyn.innerHTML = w;
    // screen-space: region labels, arrows, marches, pins, labels, battles
    let s = '';
    const animUnder = drawLayers((sc.anims || []).filter((o) => o.under), lt, dur, { toScreen: T.toScreen, z: T.z, map: true });
    const animTop = drawLayers((sc.anims || []).filter((o) => !o.under), lt, dur, { toScreen: T.toScreen, z: T.z, map: true });
    for (const R of sc._regions) {
      if (!R.r.label) continue;
      const at = (R.r.labelAt_t != null ? R.r.labelAt_t : (R.r.at || 0) + 0.3); if (lt < at) continue;
      const until = R.r.until != null ? R.r.until : 1e9; const out = lt > until ? clamp(1 - (lt - until) / 0.4) : 1;
      const p = [R.cen[0] * T.z + T.tx, R.cen[1] * T.z + T.ty];
      s += `<g opacity="${clamp((lt - at) / 0.4) * out}">${txt(p[0], p[1], R.r.label, (R.r.size || 26) * u, '#fff', 'middle', 'rgba(40,28,18,.7)', 5 * u)}</g>`;
    }
    for (const a of sc.arrows || []) {
      const at = a.at || 0; if (lt < at) continue;
      const f = ease(clamp((lt - at) / (a.dur || 1.2)));
      const until = a.until != null ? a.until : 1e9, out = lt > until ? clamp(1 - (lt - until) / 0.4) : 1;
      const pts = partial(smoothPts(a.path.map(T.toScreen)), f);
      if (pts.length < 2) continue;
      const c = colr(a.color, '#f2c230'), wd = (a.width || 12) * u;
      const [p1, p2] = [pts[pts.length - 2], pts[pts.length - 1]];
      const ang = Math.atan2(p2[1] - p1[1], p2[0] - p1[0]);
      const hl = wd * 2.1, hw = wd * 1.5;
      const bx = p2[0] - Math.cos(ang) * hl * 0.6, by = p2[1] - Math.sin(ang) * hl * 0.6;
      const body = pts.slice(0, -1).concat([[bx, by]]);
      const d = 'M' + body.map((p) => p.map((v) => v.toFixed(1)).join(',')).join('L');
      const head = `M${p2[0] + Math.cos(ang) * hl * 0.4},${p2[1] + Math.sin(ang) * hl * 0.4}L${bx - Math.sin(ang) * hw},${by + Math.cos(ang) * hw}L${bx + Math.sin(ang) * hw},${by - Math.cos(ang) * hw}Z`;
      s += `<g opacity="${(a.opacity || 0.92) * out}"><path d="${d}" fill="none" stroke="${Char.shade(c, 0.45)}" stroke-width="${wd + 5 * u}" stroke-linecap="round" stroke-linejoin="round"/><path d="${head}" fill="${Char.shade(c, 0.45)}" stroke="${Char.shade(c, 0.45)}" stroke-width="${5 * u}" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="${wd}" stroke-linecap="round" stroke-linejoin="round"/><path d="${head}" fill="${c}"/></g>`;
    }
    for (const m of sc.marches || []) {
      const at = m.at || 0; if (lt < at) continue;
      const f = ease(clamp((lt - at) / (m.dur || 3)));
      const pts = partial(smoothPts(m.path.map(T.toScreen)), f);
      const c = colr(m.color, '#f2c230');
      const d = 'M' + pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join('L');
      s += `<path d="${d}" fill="none" stroke="${Char.shade(c, 0.5)}" stroke-width="${7 * u}" stroke-linecap="round" opacity=".85"/><path d="${d}" fill="none" stroke="${c}" stroke-width="${4 * u}" stroke-linecap="round" stroke-dasharray="${10 * u} ${7 * u}"/>`;
      const hd = pts[pts.length - 1]; const r = Bg.rnd(5);
      let blob = '';
      for (let i = 0; i < (m.size || 9); i++) { const ox = (r() - 0.5) * 26 * u, oy = (r() - 0.5) * 16 * u, bob = Math.sin(lt * 10 + i) * 1.5 * u; blob += `<circle cx="${hd[0] + ox}" cy="${hd[1] + oy + bob}" r="${4.2 * u}" fill="${c}" stroke="#3a2a20" stroke-width="${1.4 * u}"/>`; }
      if (m.flag !== false) blob += `<path d="M${hd[0]},${hd[1]}v${-26 * u}" stroke="#3a2a20" stroke-width="${2 * u}"/><path d="M${hd[0]},${hd[1] - 26 * u}h${16 * u}v${10 * u}h${-16 * u}Z" fill="${colr(m.flagColor, c)}" stroke="#3a2a20" stroke-width="${1.4 * u}"/>`;
      s += blob;
      if (m.label) s += txt(hd[0] + 18 * u, hd[1] - 14 * u, m.label, (m.labelSize || 20) * u, '#fff', 'start', 'rgba(40,28,18,.7)', 4 * u);
    }
    for (const b of sc.battles || []) {
      const at = b.at || 0; if (lt < at) continue;
      const k = clamp((lt - at) / 0.35), p = T.toScreen(b.pos), sz = (b.size || 1) * 26 * u, pl = 1 + 0.12 * Math.sin(lt * 8);
      s += `<g transform="translate(${p[0]},${p[1]}) scale(${backOut(k) * pl})"><circle r="${sz * 1.25}" fill="#c0392b" opacity=".35"/><circle r="${sz * 0.95}" fill="#fff4dc" stroke="#3a2a20" stroke-width="${2.4 * u}"/><path d="M${-sz * 0.6},${sz * 0.6}L${sz * 0.6},${-sz * 0.6}M${sz * 0.6},${sz * 0.6}L${-sz * 0.6},${-sz * 0.6}" stroke="#3a2a20" stroke-width="${4 * u}" stroke-linecap="round"/><path d="M${-sz * 0.62},${sz * 0.3}L${-sz * 0.3},${sz * 0.62}M${sz * 0.62},${sz * 0.3}L${sz * 0.3},${sz * 0.62}" stroke="#c9a24a" stroke-width="${4 * u}" stroke-linecap="round"/></g>`;
      if (b.label) s += `<g opacity="${k}">${txt(p[0], p[1] + sz * 2.1, b.label, 22 * u, '#fff', 'middle', 'rgba(40,28,18,.7)', 4 * u)}</g>`;
    }
    for (const pn of sc.pins || []) {
      const at = pn.at || 0; if (lt < at) continue;
      const k = clamp((lt - at) / 0.35), p = T.toScreen(pn.pos), c = colr(pn.color, '#f2c230'), sz = 13 * u * (pn.size || 1);
      s += `<g transform="translate(${p[0]},${p[1]}) scale(${backOut(k)})"><path d="M0,0C${-sz * 0.4},${-sz} ${-sz},${-sz * 1.3} ${-sz},${-sz * 1.9}A${sz},${sz} 0 1 1 ${sz},${-sz * 1.9}C${sz},${-sz * 1.3} ${sz * 0.4},${-sz} 0,0Z" fill="${c}" stroke="#3a2a20" stroke-width="${2 * u}"/><circle cy="${-sz * 1.9}" r="${sz * 0.4}" fill="#fff"/></g>`;
      if (pn.label) s += `<g opacity="${k}">${txt(p[0] + (pn.side === 'left' ? -16 : 16) * u, p[1] - 8 * u, pn.label, (pn.labelSize || 20) * u, '#fff', pn.side === 'left' ? 'end' : 'start', 'rgba(40,28,18,.75)', 4 * u)}</g>`;
    }
    for (const lb of sc.labels || []) {
      const at = lb.at || 0; if (lt < at) continue;
      const until = lb.until != null ? lb.until : 1e9, out = lt > until ? clamp(1 - (lt - until) / 0.4) : 1;
      const p = T.toScreen(lb.pos);
      s += `<g opacity="${clamp((lt - at) / 0.4) * out}">${txt(p[0], p[1], lb.text, (lb.size || 24) * u, colr(lb.color, '#fff'), 'middle', 'rgba(40,28,18,.7)', 5 * u)}</g>`;
    }
    return animUnder + s + animTop;
  }

  // ------------------------------------------------------------------ CARDS
  function cardsDyn(sc, lt) {
    const cards = sc.cards || [], n = cards.length, u = U();
    const cw = sc.cardW ? sc.cardW * W : Math.min(W * 0.84 / n - 24 * u, H * (sc.cardH || 0.42)), ch = cw * 1.32, gap = 26 * u;
    const total = n * cw + (n - 1) * gap, x0 = (W - total) / 2, y0 = H * (sc.cardY || 0.42) - ch / 2;
    let s = '';
    cards.forEach((c, i) => {
      const at = c.at != null ? c.at : i * 0.8; if (lt < at) return;
      const k = clamp((lt - at) / 0.35), x = x0 + i * (cw + gap);
      const bgSvg = Bg.svg(Object.assign({ horizon: 0.6, seed: 3 + i }, c.bg || { sky: 'desert', ground: 'desert' }), 300, 400);
      const ch2 = c.actor ? Char.svg(specOf(c.actor), actorState(c.actor, lt - at, 5)) : '';
      const props = (c.props || []).map((p) => { p._t = lt - at - (p.at || 0); return `<g transform="translate(${(p.x != null ? p.x : 0.7) * 300},${(p.y || 0.9) * 400}) scale(${(p.scale || 1) * 0.6})">${Prop.svg(p)}</g>`; }).join('') + ((c.fn || c.draw) && !c.front ? callAnim(c, lt - at, { W: 300, H: 400, u: 300 / 720 * 1.6, lt, card: true }) : '');
      const frontAnim = (c.fn || c.draw) && c.front ? callAnim(c, lt - at - (c.frontAt || 0), { W: 300, H: 400, u: 300 / 720 * 1.6, lt, card: true }) : '';
      s += `<g transform="translate(${x + cw / 2},${y0 + ch / 2}) scale(${backOut(k)}) translate(${-cw / 2},${-ch / 2})">
        <clipPath id="cc${sc._i}_${i}"><rect width="${cw}" height="${ch}" rx="${10 * u}"/></clipPath>
        <g clip-path="url(#cc${sc._i}_${i})"><g transform="scale(${cw / 300},${ch / 400})">${bgSvg}${props}${ch2 ? `<g transform="translate(${(c.actor && c.actor.x != null ? c.actor.x : 0.5) * 300},372) scale(${(c.actor && c.actor.scale) || 0.66})">${ch2}</g>` : ''}${lt - at >= (c.frontAt || 0) ? frontAnim : ''}</g></g>
        <rect width="${cw}" height="${ch}" rx="${10 * u}" fill="none" stroke="#3a2a20" stroke-width="${3.5 * u}"/></g>`;
      if (c.caption) s += `<g opacity="${clamp((lt - at - 0.2) / 0.3)}">${txt(x + cw / 2, y0 + ch + 40 * u, c.caption, (c.captionSize || 26) * u, colr(c.captionColor, '#3a2a20'), 'middle', 'none', 0)}</g>`;
      if (c.number != null) s += `<g transform="translate(${x + 4 * u},${y0 + 4 * u}) scale(${backOut(k)})"><circle r="${22 * u}" fill="${colr(c.numberColor, '#c0392b')}" stroke="#3a2a20" stroke-width="${3 * u}"/>${txt(0, 9 * u, String(c.number), 28 * u, '#fff', 'middle', 'none', 0)}</g>`;
      if (c.dim && lt >= c.dim) s += `<rect x="${x}" y="${y0}" width="${cw}" height="${ch}" rx="${10 * u}" fill="#efe5d0" opacity="${0.55 * clamp((lt - c.dim) / 0.4)}"/>`;
    });
    return s;
  }

  // ------------------------------------------------------------------ build + render
  function buildScene(sc) {
    el.world.removeAttribute('transform');
    el.dyn.innerHTML = ''; el.scr.innerHTML = '';
    const t = sc.type || 'stage';
    let st = '';
    if (t === 'map') st = buildMap(sc);
    else if (t === 'stage') st = Bg.svg(sc.bg, W, H) + `<defs>${buildArmyDefs(sc)}</defs>` + drawProps((sc.props || []).filter((p) => p.at == null && !p.moveX && !p.front && p.type !== 'anim'), 0) + (sc.bgLayers || []).map((o) => callAnim(o, 0, { W, H, u: U(), lt: 0, dur: 0, static: true })).join('');
    else if (t === 'cards') st = `<rect width="${W}" height="${H}" fill="${sc.color || '#efe5d0'}"/>`;
    else if (t === 'image') st = `<rect width="${W}" height="${H}" fill="#111"/>`;
    else if (t === 'title') st = sc.bg ? Bg.svg(sc.bg, W, H) : `<rect width="${W}" height="${H}" fill="${sc.color || '#2b2420'}"/>`;
    el.stat.innerHTML = st;
  }

  function render(t) {
    const i = sceneAt(t), sc = scenes[i];
    if (i !== cur) { buildScene(sc); cur = i; }
    const lt = t - sc.start, dur = sc.end - sc.start, type = sc.type || 'stage';
    let scr = '';
    if (type === 'map') scr = mapDyn(sc, lt, dur);
    else if (type === 'stage') {
      const cam = sc.camera || {};
      let z = Array.isArray(cam.zoom) ? lerp(cam.zoom[0], cam.zoom[1], ease(clamp(lt / dur))) : (cam.zoom || lerp(1, 1.045, clamp(lt / dur)));
      let f = cam.focus || [0.5, 0.6];
      if (cam.keys) { // [{at, zoom, focus, dur}] eased moves; slow drift between keys
        let cz = cam.keys[0].zoom || 1, cf = cam.keys[0].focus || [0.5, 0.6];
        for (let i = 1; i < cam.keys.length; i++) { const k = cam.keys[i], d = k.dur != null ? k.dur : 1.0; if (lt < k.at) break; const e = ease(clamp((lt - k.at) / d)); const nz = k.zoom || cz, nf = k.focus || cf; cz = lerp(cz, nz, e); cf = [lerp(cf[0], nf[0], e), lerp(cf[1], nf[1], e)]; }
        z = cz * (1 + 0.006 * lt); f = cf;
      }
      if (cam.keys) { // centre the focus point, clamped to the frame
        const cx = clamp(f[0] * W, W / (2 * z), W - W / (2 * z)), cy = clamp(f[1] * H, H / (2 * z), H - H / (2 * z));
        el.world.setAttribute('transform', `translate(${W / 2},${H / 2}) scale(${z}) translate(${-cx},${-cy})`);
      } else el.world.setAttribute('transform', `translate(${f[0] * W},${f[1] * H}) scale(${z}) translate(${-f[0] * W},${-f[1] * H})`);
      const actors = (sc.actors || []).slice().sort((a, b) => (a.y || 0.9) - (b.y || 0.9));
      const isDyn = (p) => p.at != null || p.moveX || p.type === 'anim';
      el.dyn.innerHTML = drawLayers((sc.layers || []).filter((o) => !o.front), lt, dur) + drawArmy(sc, lt) + drawProps((sc.props || []).filter((p) => isDyn(p) && !p.front), lt) + actors.map((a, k) => drawActor(a, lt, dur, k)).join('') + drawProps((sc.props || []).filter((p) => p.front), lt) + drawLayers((sc.layers || []).filter((o) => o.front), lt, dur);
    } else if (type === 'cards') { el.world.removeAttribute('transform'); el.dyn.innerHTML = cardsDyn(sc, lt); }
    else if (type === 'image') {
      const kb = sc.kenburns || {}, z = lerp(kb.from || 1, kb.to || 1.12, ease(clamp(lt / dur))), f = kb.focus || [0.5, 0.5];
      el.world.setAttribute('transform', `translate(${f[0] * W},${f[1] * H}) scale(${z}) translate(${-f[0] * W},${-f[1] * H})`);
      el.dyn.innerHTML = `<image href="${esc(sc.src)}" x="0" y="0" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice"/>`;
    } else if (type === 'title') { el.world.removeAttribute('transform'); el.dyn.innerHTML = drawLayers(sc.layers, lt, dur); }
    el.scr.innerHTML = scr + overlays(sc, lt, dur);
    if (sc.grade) { const g = gradeAt(sc.grade, lt); if (Math.abs(g.sat - 1) + g.sepia + Math.abs(g.bright - 1) > 0.002) { el.gradeM.setAttribute('values', gradeMatrix(g)); el.world.setAttribute('filter', 'url(#gradeF)'); if (sc.gradeAll) el.scr.setAttribute('filter', 'url(#gradeF)'); } else { el.world.removeAttribute('filter'); el.scr.removeAttribute('filter'); } } else { el.world.removeAttribute('filter'); el.scr.removeAttribute('filter'); }
    // transitions
    let fo = 0;
    const tr = sc.transition || 'cut';
    if (tr === 'fade' && lt < 0.4) fo = 1 - lt / 0.4;
    if (tr === 'flash' && lt < 0.25) { el.fader.setAttribute('fill', '#fff'); fo = 1 - lt / 0.25; } else el.fader.setAttribute('fill', '#000');
    if (i === scenes.length - 1 && S.fadeOut !== false && dur - lt < 0.8) fo = Math.max(fo, 1 - (dur - lt) / 0.8);
    if (sc.dark) fo = Math.max(fo, typeof sc.dark === 'number' ? sc.dark : 0.35);
    el.fader.setAttribute('opacity', fo.toFixed(3));
  }

  // ------------------------------------------------------------------ automatic sound design
  const WEAPON_SFX = { sword: 'sword_draw', scimitar: 'sword_draw', kilij: 'sword_draw', katana: 'sword_draw', rifle: 'gunshot', musket: 'gunshot', pistol: 'gunshot', smg: 'machine_gun' };
  function sfxPlan() {
    const ev = [], beds = [], music = [];
    const add = (t, name, gain) => ev.push({ t: +t.toFixed(3), name, gain });
    scenes.forEach((sc, i) => {
      const t0 = sc.start, dur = sc.end - sc.start, type = sc.type || 'stage';
      const prevType = i > 0 ? scenes[i - 1].type || 'stage' : null;
      if (sc.whoosh !== false && i > 0 && (type !== prevType || sc.transition === 'whoosh')) add(t0, 'whoosh', -30);
      if (type === 'map') {
        (sc.regions || []).forEach((r) => add(t0 + (r.at || 0), 'whoosh', -36));
        (sc.arrows || []).forEach((a) => add(t0 + (a.at || 0), a.sfx || 'whoosh', -30));
        (sc.pins || []).forEach((p) => add(t0 + (p.at || 0), 'pop', -34));
        (sc.battles || []).forEach((b) => { add(t0 + (b.at || 0), 'sword_clash', -28); add(t0 + (b.at || 0) + 0.25, 'impact', -32); });
        (sc.marches || []).forEach((m) => beds.push({ from: t0 + (m.at || 0), to: t0 + (m.at || 0) + (m.dur || 3), name: m.sound || 'march', gain: -36 }));
      }
      if (type === 'stage') {
        (sc.actors || []).forEach((a) => {
          const spec = specOf(a), w = spec.weapon && (spec.weapon.type || spec.weapon);
          (a.poses || []).forEach((p) => { if ((p.pose === 'raise' || p.pose === 'charge' || p.pose === 'aim') && WEAPON_SFX[w]) add(t0 + p.at, WEAPON_SFX[w], -28); });
          if (a.enter && (a.enter.from === 'pop')) add(t0 + (a.enter.at || 0), 'pop', -36);
          if (a.mounted && (a.gallop || (a.moves || []).length || (a.enter && /left|right/.test(a.enter.from || '')))) beds.push({ from: t0, to: t0 + dur, name: 'gallop', gain: -34 });
        });
        if ((sc.armies || []).some((a) => a.march)) beds.push({ from: t0, to: t0 + dur, name: 'march', gain: -36 });
        let amb = sc.ambience;
        if (amb === undefined) {
          const b = sc.bg || {};
          amb = b.interior === 'tent' || b.interior === 'hall' ? 'fire' : b.backdrop === 'sea' ? 'sea' : /camp/.test(b.backdrop || '') ? 'camp' : /city/.test(b.backdrop || '') ? 'city' : (sc.armies || []).length ? 'crowd' : 'wind';
        }
        [].concat(amb || []).forEach((a) => a && a !== 'none' && beds.push({ from: t0, to: t0 + dur, name: a, gain: a === 'battle' || a === 'artillery' ? -30 : -36 }));
      }
      if (type === 'cards') (sc.cards || []).forEach((c, k) => add(t0 + (c.at != null ? c.at : k * 0.8), 'paper', -32));
      (sc.overlays || sc.texts || []).forEach((o) => {
        if (o.type === 'counter') { const d = o.dur || 1.6; for (let x = 0; x < d; x += 0.07) add(t0 + (o.at || 0) + x, 'tick', -40); }
        else if (o.type === 'emphasis') add(t0 + (o.at || 0), 'impact', -34);
        else if (o.type !== 'credit' && o.type !== 'svg') add(t0 + (o.at || 0), 'pop', -38);
      });
      (sc.sfx || []).forEach((x) => add(t0 + (x.at || 0), x.name, x.gain != null ? x.gain : -26));
      (sc.beds || []).forEach((b) => beds.push({ from: t0 + (b.from || 0), to: t0 + (b.to != null ? b.to : dur), name: b.name, gain: b.gain != null ? b.gain : -34 }));
    });
    (S.sfx || []).forEach((x) => add(x.at, x.name, x.gain != null ? x.gain : -26));
    (S.beds || []).forEach((b) => beds.push({ from: b.from, to: b.to, name: b.name, gain: b.gain != null ? b.gain : -34 }));
    (S.music || []).forEach((m) => music.push({ from: m.from, to: m.to, mood: m.mood, file: m.file, gain: m.gain != null ? m.gain : -38 }));
    // merge overlapping beds of the same name so they don't double up
    beds.sort((a, b) => a.name.localeCompare(b.name) || a.from - b.from);
    const merged = [];
    for (const b of beds) { const last = merged[merged.length - 1]; if (last && last.name === b.name && b.from <= last.to + 0.3) { last.to = Math.max(last.to, b.to); last.gain = Math.max(last.gain, b.gain); } else merged.push(Object.assign({}, b)); }
    return { events: ev.sort((a, b) => a.t - b.t), beds: merged, music };
  }

  const AH = { lerp, clamp, ease, backOut, esc, colr, txt, measure, smoothPts, partial,
    shade: (c, k) => Char.shade(c, k), rnd: (s) => Bg.rnd(s), cloud: (x, y, k, c) => Bg.cloud(x, y, k, c), prop: (p) => Prop.svg(p), char: (spec, st) => Char.svg(spec, st), emblem: (e, s) => Char.emblem(e, s),
    cast: (id) => cast[id] || {}, OL: '#3a2a20', FONT,
    line: (pts) => 'M' + pts.map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L'),
    win: (t, a, b, fi = 0.3, fo = 0.3) => (t < a || t > b + fo ? 0 : Math.min(fi > 0 ? clamp((t - a) / fi) : 1, t > b ? clamp(1 - (t - b) / fo) : 1)),
    seg: (t, a, d) => clamp((t - a) / d) };
  window.Engine = { init, render, sfxPlan, scenes: () => scenes, AH };
})();
