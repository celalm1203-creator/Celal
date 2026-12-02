#!/usr/bin/env node
/* Builds script.json for "Warum haben die Emirate kein Wasser?".
   Timing: align.py sentence table (align.json) as backbone, Whisper word timestamps (whisper.json) for exact keyword sync.
   node build.js [--upto seconds]  */
const fs = require('fs'), path = require('path');
const DIR = __dirname;
const norm = (x) => x.toLowerCase().replace(/[^a-z0-9äöüß]/g, '');
const WORDS = JSON.parse(fs.readFileSync(path.join(DIR, 'whisper.json'), 'utf8')).flatMap((s) => s.words.map((w) => ({ s: w[0], e: w[1], w: norm(w[2]) }))).filter((w) => w.w);
const ALIGN = JSON.parse(fs.readFileSync(path.join(DIR, 'align.json'), 'utf8'));

// find a phrase in the narration at/after time `from`; returns {s, e}
function find(phrase, from = 0) {
  const toks = phrase.split(/\s+/).map(norm).filter(Boolean);
  for (let i = 0; i < WORDS.length; i++) {
    if (WORDS[i].s < from - 0.05) continue;
    let ok = true;
    for (let k = 0; k < toks.length; k++) { const w = WORDS[i + k]; if (!w || !(w.w === toks[k] || w.w.startsWith(toks[k]))) { ok = false; break; } }
    if (ok) return { s: WORDS[i].s, e: WORDS[i + toks.length - 1].e };
  }
  throw new Error(`phrase not found after ${from}: "${phrase}"`);
}
let CUR = 0;
const W = (phrase, from) => { const r = find(phrase, from != null ? from : CUR); CUR = r.s; return r.s; }; // start of phrase (moves cursor)
const WE = (phrase, from) => find(phrase, from != null ? from : CUR).e; // end of phrase

const S = { title: 'Warum haben die Emirate kein Wasser?', audio: 'voice.mp3', format: 'landscape', fps: 30, duck: 0.62, sfxLevel: 0, musicLevel: 0, music: [], sfx: [], beds: [], cast: {}, scenes: [] };
function sc(type, t0, f) { const r = (x) => +(x - t0).toFixed(2); const o = f(r); S.scenes.push(Object.assign({ type, start: +t0.toFixed(2) }, o)); return o; }
const bed = (from, to, name, gain = -36) => S.beds.push({ from: +from.toFixed(2), to: +to.toFixed(2), name, gain });
const music = (from, to, mood, gain = -38) => S.music.push({ from: +from.toFixed(2), to: +to.toFixed(2), mood, gain });
const sfx = (at, name, gain = -28) => S.sfx.push({ at: +at.toFixed(2), name, gain });

// ---------------------------------------------------------------- colours (fixed for the whole video)
const C = { water: '#2e9bf0', waterL: '#8fd6ff', sand: '#e6b450', salt: '#eef1f4', danger: '#e0483e', uaeGreen: '#00843d', uaeRed: '#ce1126', green: '#4caf50' };

// ---------------------------------------------------------------- cast
const OL = '#3a2a20';
const glass = `<g transform="translate(4,-24)"><path d="M-15,-28H15L11,22H-11Z" fill="#e6f6ff" fill-opacity=".55" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><path d="M-10,-22L-7,14" stroke="#fff" stroke-width="3" opacity=".8" stroke-linecap="round"/></g>`;
const kandura = '#f7f6f1';
S.cast = {
  emirati: { skin: 'tan', hairColor: 'black', beard: 'short', mustache: 'thick', headwear: { type: 'keffiyeh', color: '#fbfbf8' }, garment: 'robe', color: kandura, collar: '#e9e6dc', shoes: '#8a5a32' },
};
S.cast.emirati_glass = Object.assign({}, S.cast.emirati, { backItem: { type: 'svg', svg: glass } });

// ================================================================= INTRO
const tEnd = WE('Bis zum nächsten Mal', 800);
const DUBAI = (extra) => Object.assign({ hz: 0.64, seed: 11 }, extra || {});
{
  const t0 = 0;
  const tW = W('Wolkenkratzer'), tS = W('Springbrunnen'), tG = W('grüne Golfplätze'), tSki = W('Skihalle'), tAll = W('Alles glänzt'), tNass = W('nass'), tGr = W('grün', tNass);
  const tHak = W('Haken'), tKein = W('kein Wasser'), tFluss = W('Keinen einzigen Fluss');
  sc('stage', t0, (r) => ({
    bg: { sky: 'night', horizon: 0.64, ground: 'stone' }, ambience: 'none',
    bgLayers: [{ draw: 'dubai', p: DUBAI() }],
    layers: [
      { draw: 'fountains', p: { hz: 0.64, burstAt: r(tS), stopAt: r(tHak) + 0.45 }, fadeIn: 0 },
      { draw: 'sparkles', at: r(tAll), until: r(tHak), p: { n: 26, seed: 4 }, fadeIn: 0.2 },
      { draw: 'sparkles', at: r(tNass), until: r(tHak), p: { n: 14, seed: 9, y0: 0.66, y1: 0.75, color: '#bfeaff' } },
    ],
    camera: { keys: [
      { at: 0, zoom: 1.0, focus: [0.5, 0.6] },
      { at: -0.35 + r(tW), zoom: 1.32, focus: [0.5, 0.36], dur: 1.2 },
      { at: -0.35 + r(tS), zoom: 1.5, focus: [0.52, 0.7], dur: 0.8 },
      { at: -0.35 + r(tG), zoom: 1.7, focus: [0.14, 0.86], dur: 0.9 },
      { at: -0.35 + r(tSki), zoom: 1.55, focus: [0.86, 0.8], dur: 0.9 },
      { at: -0.35 + r(tAll), zoom: 1.04, focus: [0.5, 0.6], dur: 1.0 },
      { at: r(tHak), zoom: 1.0, focus: [0.5, 0.6], dur: 0.35 },
    ] },
    grade: [{ at: r(tHak) + 0.4, sat: 0.18, bright: 0.72, dur: 1.4 }],
    overlays: [
      { type: 'name', at: r(find('Dubai', 0).s) - 0.1, until: r(tW) - 0.2, title: 'Dubai', sub: 'Vereinigte Arabische Emirate', pos: [0.47, 0.875], size: 46 },
      { type: 'keyword', at: r(tW) + 0.2, until: r(tS) - 0.1, text: 'Wolkenkratzer', pos: [0.24, 0.2], size: 44 },
      { type: 'keyword', at: r(tS) + 0.1, until: r(tG) - 0.1, text: 'Springbrunnen', pos: [0.5, 0.16], size: 44, color: C.waterL },
      { type: 'keyword', at: r(tG) + 0.1, until: r(tSki) - 0.1, text: 'grüne Golfplätze', pos: [0.62, 0.3], size: 44, color: '#9be07a' },
      { type: 'keyword', at: r(tSki) + 0.1, until: r(tAll) - 0.1, text: 'Skihalle – mitten in der Wüste!', pos: [0.4, 0.2], size: 42 },
      { type: 'keyword', at: r(tAll) + 0.1, until: r(tHak) - 0.2, text: 'glänzt · nass · grün', pos: [0.5, 0.13], size: 42 },
      { type: 'emphasis', at: r(tKein) - 0.05, text: 'KEIN WASSER?', pos: [0.5, 0.42], size: 44, color: '#c0392b' },
    ],
    sfx: [{ at: r(tHak) - 0.05, name: 'whoosh', gain: -24 }],
  }));
  bed(0, tHak + 0.6, 'city', -35); bed(2.5, tHak + 0.5, 'sea', -41);
  music(0, tHak + 0.8, 'oriental', -38);

  // map: 0 rivers, 0 lakes
  const tSee = W('natürlichen See'), tReg = W('Und Regen');
  sc('map', tFluss, (r) => ({
    camera: { center: [54.6, 24.3], span: 7.2 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, at: 0.1, label: 'VAE', labelAt: [54.1, 23.6], size: 30, opacity: 0.62 }],
    labels: [{ text: 'Persischer Golf', pos: [52.4, 24.95], at: 0.3, size: 20 }, { text: 'Oman', pos: [56.9, 23.3], at: 0.3, size: 20 }, { text: 'Saudi-Arabien', pos: [51.6, 22.9], at: 0.3, size: 20 }],
    anims: [{ draw: 'flag', at: 0.2, p: { kind: 'uae', pos: [55.2, 23.35], w: 70 } }],
    overlays: [
      { type: 'counter', at: r(find('Fluss', tFluss).s), from: 0, to: 0, dur: 0.5, suffix: ' Flüsse', icon: 'none', pos: [0.3, 0.15], size: 64, color: '#ff8a80' },
      { type: 'counter', at: r(tSee), from: 0, to: 0, dur: 0.5, suffix: ' Seen', icon: 'none', pos: [0.62, 0.15], size: 64, color: '#ff8a80' },
    ],
  }));

  // one cloud, one drop
  const tKaum = W('kaum', tReg), tWie = W('Wie kann das sein');
  sc('stage', tReg, (r) => ({
    bg: { sky: 'desert', ground: 'desert', backdrop: 'dunes', horizon: 0.7, seed: 3 }, ambience: 'none',
    layers: [{ draw: 'oneDrop', fadeIn: 0, p: { cx: 0.5, cy: 0.24, dropAt: r(tKaum) - 0.7, groundY: 0.82, s: 1.5 } }],
    overlays: [{ type: 'keyword', at: 0.15, text: 'Und Regen?', pos: [0.22, 0.17], size: 50, dark: true }, { type: 'keyword', at: r(tKaum), text: 'kaum.', pos: [0.78, 0.17], size: 50, color: C.danger }],
  }));

  // worried Emirati with empty glass
  const tWoher = W('Woher kommt'), tTro = W('warum ist es hier'), tGenau = W('Genau das schauen');
  sc('stage', tWie, (r) => ({
    bg: { sky: 'desert', ground: 'sand', backdrop: 'city-modern', horizon: 0.66, seed: 5 }, ambience: 'none',
    camera: { zoom: [1.0, 1.08], focus: [0.5, 0.55] },
    actors: [{ id: 'emirati_glass', x: 0.5, y: 0.92, scale: 1.12, pose: 'present', expr: 'surprised', mouth: 'o', look: 0,
      poses: [{ at: r(tWoher) - 0.1, pose: 'worry', expr: 'worried', mouth: 'frown' }, { at: r(tTro) - 0.1, pose: 'shrug', expr: 'worried', mouth: 'o' }] }],
    overlays: [
      { type: 'bubble', at: 0.1, until: r(tWoher) - 0.15, text: 'Wie kann das sein?', pos: [0.72, 0.3] },
      { type: 'keyword', at: r(tWoher), until: r(tTro) - 0.1, text: 'Woher kommt das Wasser?', pos: [0.5, 0.15], size: 46, dark: true },
      { type: 'keyword', at: r(tTro), text: 'Warum so trocken?', pos: [0.5, 0.15], size: 50, color: C.danger },
    ],
  }));
  bed(tReg, tGenau, 'wind', -37);

  // title card
  const tReisen = W('Und dafür reisen');
  sc('title', tGenau, () => ({ color: '#13284a', layers: [{ draw: 'titleDrop', fadeIn: 0 }], overlays: [{ type: 'title', at: 0.15, text: 'Warum haben die Emirate kein Wasser?', size: 52, pos: [0.5, 0.66] }] }));

  // rewind: skyline sinks into the sand, sepia
  const tZur = W('zurück', tReisen), t9k = W('9 .000 Jahre'), tVor = W('Vor rund 9');
  sc('stage', tReisen, (r) => ({
    bg: { sky: 'night', horizon: 0.64, ground: 'stone' }, ambience: 'none', transition: 'flash',
    layers: [{ draw: 'dubai', fadeIn: 0, p: DUBAI({ sinkAt: r(tZur) - 0.6, sinkDur: 2.8, dryAt: r(tZur) }) }],
    grade: [{ at: 0.3, sepia: 0.85, sat: 0.7, bright: 1.02, dur: 2.4 }],
    camera: { zoom: [1.06, 1.0], focus: [0.5, 0.6] },
    overlays: [
      { type: 'anim', draw: 'rewind', at: 0.25, fadeIn: 0, p: { dur: r(t9k) + 0.8 } },
      { type: 'anim', draw: 'bigDate', at: r(t9k) - 0.1, fadeIn: 0, p: { text: 'vor 9.000 Jahren', y: 0.48, size: 66 } },
    ],
    sfx: [{ at: 0.3, name: 'whoosh', gain: -26 }, { at: r(t9k) - 0.1, name: 'impact', gain: -30 }],
  }));
  bed(tReisen, tVor, 'wind', -38);
  music(tReisen - 0.3, tVor + 0.6, 'mystery', -38);
  S._introEnd = tVor;
}

// ================================================================= KAPITEL 1 – GRÜNES ARABIEN
S.cast.hunter = { skin: 'brown', hair: 'long', hairColor: 'black', beard: 'short', garment: 'tunic', color: '#a87a4a', hem: '#7a5232', belt: '#6b4a2a', trousers: '#a8714a', shoes: '#7a5232', weapon: { type: 'spear' } };
S.cast.hunter2 = Object.assign({}, S.cast.hunter, { hair: 'curly', beard: 'none', color: '#9a6a3e', weapon: { type: 'spear' } });
const RUB = [[45, 20.2], [46.5, 22.0], [48.5, 23.3], [51, 23.6], [53.5, 23.0], [55.2, 22.6], [56, 21.5], [55.6, 20], [53.5, 18.8], [51.5, 18.3], [49, 18.0], [47, 17.8], [45.5, 18.5]];
const GREEN_AR = [[38.5, 28], [44, 30], [48, 29.5], [51, 26.5], [56.5, 25.5], [59.5, 22.5], [55, 16.5], [49, 14], [43, 12.6], [41.5, 17], [38.5, 22]];
const RIVERS = [[[42.6, 21.2], [44.5, 21.4], [46.3, 21.6], [47.2, 20.9]], [[43.6, 18.6], [45.6, 19.4], [47.4, 20.4]], [[56.6, 23.0], [55.4, 22.3], [54.1, 21.5], [53.6, 21.2]], [[41.8, 25.4], [44.2, 26.6], [46.6, 28.3], [47.8, 29.4]], [[41.4, 24.2], [43.6, 25.4], [45.6, 25.9]], [[52.5, 17.6], [51.6, 18.8], [50.6, 19.7]]];
const LAKES = [{ c: [47.3, 20.6], rx: 0.55, ry: 0.32, seed: 3 }, { c: [50.5, 19.8], rx: 0.4, ry: 0.24, seed: 7 }, { c: [53.6, 21.2], rx: 0.32, ry: 0.2, seed: 9 }, { c: [45.7, 25.9], rx: 0.3, ry: 0.2, seed: 5 }, { c: [48.9, 21.8], rx: 0.28, ry: 0.18, seed: 11 }];
const ANIMALS = [{ pos: [46.2, 22.6], icon: 'gazelle' }, { pos: [49.6, 20.6], icon: 'tree' }, { pos: [52.2, 21.8], icon: 'gazelle' }, { pos: [44.8, 19.6], icon: 'tree' }, { pos: [50.8, 22.6], icon: 'ostrich' }, { pos: [47.9, 19.1], icon: 'tree' }];
const chapterTag = (txt) => ({ type: 'caption', at: 0.15, until: 3.2, text: txt, pos: [0.5, 0.9], size: 26 });
{
  const t0 = W('Vor rund 9');
  const tHalb = W('Halbinsel'), tRub = W('Rub'), tWueste = W('eine der größten'), tFl = W('da gab es Flüsse'), tSeen = W('Seen'), tGras = W('Gras');
  sc('map', t0, (r) => ({
    camera: [{ at: 0, center: [49.5, 23], span: 34 }, { at: r(tRub) + 1.2, center: [50, 21.5], span: 24, dur: 1.8 }],
    regions: [
      { polygon: RUB, color: 'gold', at: r(tRub), until: r(tFl) + 0.2, label: 'Rub al-Chali – das Leere Viertel', labelAt: [50.5, 20.4], size: 34 },
      { polygon: GREEN_AR, color: '#5fb55a', at: r(tFl), opacity: 0.5 },
      { polygon: RUB, color: '#3f9a4a', at: r(tFl), opacity: 0.6, label: 'Rub al-Chali', labelAt: [50.5, 20.4], size: 24 },
    ],
    labels: [{ text: 'Arabische Halbinsel', pos: [44.5, 26.5], at: r(tHalb), until: r(tRub), size: 30 }],
    anims: [
      { draw: 'mapLines', at: r(tFl) + 0.1, p: { lines: RIVERS, dur: 1.3, stagger: 0.12, width: 4.5, flow: true } },
      { draw: 'mapBlobs', at: r(tSeen), p: { blobs: LAKES } },
      { draw: 'mapIcons', at: r(tGras) - 0.6, p: { items: ANIMALS, stagger: 0.1 } },
    ],
    overlays: [
      { type: 'date', at: 0.1, text: 'vor 9.000 Jahren', size: 26 }, chapterTag('Kapitel 1 · Grünes Arabien'),
      { type: 'keyword', at: r(tWueste), until: r(tFl) - 0.1, text: 'eine der größten Sandwüsten der Welt', pos: [0.5, 0.14], size: 40 },
      { type: 'keyword', at: r(tFl) + 0.1, text: 'Flüsse · Seen · Gras · Tiere', pos: [0.5, 0.14], size: 44, color: '#b9f6a8' },
    ],
  }));

  // savanna with hunters
  const tFor = W('Forscher haben');
  sc('stage', tGras, (r) => ({
    bg: { sky: 'day', ground: 'grass', backdrop: 'hills', horizon: 0.62, seed: 8 }, ambience: 'none',
    camera: { zoom: [1.0, 1.06], focus: [0.5, 0.7] },
    props: [{ type: 'anim', draw: 'beast', kind: 'acacia', x: 0.14, y: 0.66, scale: 0.8 }, { type: 'anim', draw: 'beast', kind: 'acacia', x: 0.86, y: 0.64, scale: 0.65 },
      { type: 'anim', draw: 'beast', kind: 'gazelle', run: true, x: 0.5, y: 0.7, scale: 0.55, moveX: 0.09, at: 0 }, { type: 'anim', draw: 'beast', kind: 'gazelle', run: true, x: 0.62, y: 0.72, scale: 0.5, moveX: 0.1, at: 0 },
      { type: 'anim', draw: 'beast', kind: 'ostrich', run: true, x: 0.36, y: 0.68, scale: 0.6, moveX: 0.07, at: 0.3 }],
    actors: [{ id: 'hunter', x: 0.16, y: 0.93, pose: 'point', expr: 'happy', look: 6 }, { id: 'hunter2', x: 0.3, y: 0.95, scale: 0.95, pose: 'hold', look: 6, enter: { from: 'left', at: 0, dur: 1.0 } }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'Gras, Bäume, Tiere', pos: [0.62, 0.15], size: 44, dark: true }],
  }));
  bed(tGras, tFor, 'wind', -40);

  // zoom into the big lake
  const tSee2 = W('riesigen See'), tKm = W('Über 1 .000'), t42 = W('42'), tDuen = W('Mitten in einem Gebiet');
  sc('map', tFor, (r) => ({
    camera: [{ at: 0, center: [50, 21.5], span: 24 }, { at: r(tSee2) + 0.6, center: [47.3, 20.6], span: 3.6, dur: 2.4 }],
    regions: [{ polygon: GREEN_AR, color: '#5fb55a', opacity: 0.5 }, { polygon: RUB, color: '#3f9a4a', opacity: 0.55 }],
    anims: [{ draw: 'mapLines', p: { lines: RIVERS, dur: 0.01, width: 4.5, flow: true }, fadeIn: 0 }, { draw: 'mapBlobs', fadeIn: 0, p: { blobs: LAKES, grow: false, glow: true } }],
    overlays: [
      { type: 'keyword', at: r(tSee2) - 0.1, until: r(tKm) - 0.2, text: 'ein riesiger See', pos: [0.5, 0.15], size: 46, color: C.waterL },
      { type: 'counter', at: r(tKm), from: 0, to: 1100, dur: 1.6, suffix: ' km²', icon: 'drop', pos: [0.3, 0.2], size: 64, color: '#d4f0ff' },
      { type: 'counter', at: r(t42), from: 0, to: 42, dur: 1.2, suffix: ' m tief', icon: 'none', pos: [0.72, 0.2], size: 64, color: '#d4f0ff' },
    ],
  }));

  // today: dunes over 200 m
  const t200 = W('200'), tWiss = W('Die Wissenschaftler nennen');
  sc('stage', tDuen, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.9, seed: 2 }, ambience: 'none', transition: 'fade',
    camera: { zoom: [1.06, 1.0], focus: [0.5, 0.6] },
    layers: [{ draw: 'bigDunes', fadeIn: 0, p: { barAt: r(t200) - 0.6 } }, { draw: 'sandBlow', fadeIn: 0 }],
    overlays: [
      { type: 'date', at: 0.1, text: 'heute', size: 26 },
      { type: 'keyword', at: 0.3, until: r(t200) - 0.8, text: 'heute: nur noch Dünen', pos: [0.72, 0.16], size: 46, dark: true },
      { type: 'counter', at: r(t200) - 0.3, from: 0, to: 200, dur: 1.4, prefix: 'über ', suffix: ' m', icon: 'none', pos: [0.2, 0.2], size: 60 },
    ],
  }));
  bed(tDuen, tWiss, 'wind', -34);

  // cards: green Arabia + timeline
  const t11 = W('11 .000'), tGrund = W('Der Grund dafür');
  sc('cards', tWiss, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [
      { at: 0.2, bg: { sky: 'day', ground: 'grass', backdrop: 'hills', horizon: 0.6 }, props: [{ type: 'anim', draw: 'beast', kind: 'acacia', x: 0.3, y: 0.62, scale: 0.9 }, { type: 'anim', draw: 'beast', kind: 'gazelle', x: 0.66, y: 0.86, scale: 0.9 }], caption: 'Grünes Arabien', captionColor: '#2e7d32', captionSize: 30 },
      { at: r(t11) - 0.2, bg: { flat: '#f7f0df' }, draw: 'timelineCard', p: { at: 0.3 }, caption: 'vor 11.000 – 5.500 Jahren', captionSize: 28 },
    ],
  }));

  // orbit concept
  const tMon = W('Dadurch sind die Monsunregen'), tNord = W('Norden'), tHalt = W('Aber das hat nicht gehalten');
  const tBahn = find('Bahn', tGrund).s;
  sc('stage', tGrund, (r) => ({
    bg: { flat: '#0e1a33' }, ambience: 'none',
    layers: [{ draw: 'orbit', fadeIn: 0, p: { shiftAt: r(tBahn) } }],
    overlays: [{ type: 'keyword', at: 0.1, until: r(tBahn) - 0.3, text: 'Der Grund dafür?', pos: [0.5, 0.12], size: 48 },
      { type: 'keyword', at: r(tBahn), text: 'Die Erdbahn verändert sich leicht', pos: [0.5, 0.12], size: 44, color: '#ffd54f' }],
  }));

  // monsoon moves north
  const tSechs = W('Vor etwa 6 .000');
  sc('map', tMon, (r) => ({
    camera: { center: [52, 16], span: 40 },
    regions: [
      { polygon: [[42, 10], [52, 11], [60, 14], [60, 17], [52, 15], [43, 14]], color: '#5fb55a', opacity: 0.45, at: 0.5, until: r(tHalt) + 0.6 },
      { polygon: [[42, 14], [52, 15], [60, 17], [59, 21], [52, 19], [42, 18.5]], color: '#5fb55a', opacity: 0.45, at: 1.3, until: r(tHalt) + 0.9 },
      { polygon: [[40, 18.5], [52, 19], [59, 21], [57, 24.5], [50, 24], [40, 23]], color: '#5fb55a', opacity: 0.45, at: r(tNord), until: r(tHalt) + 1.2 },
    ],
    arrows: [
      { path: [[60, 2], [57, 9], [53, 15], [50, 20]], color: 'blue', at: 0.3, dur: 2.4, width: 13, until: r(tHalt) + 0.2 },
      { path: [[50, -1], [47, 7], [45, 13], [44.5, 18.5]], color: 'blue', at: 0.6, dur: 2.4, width: 11, until: r(tHalt) + 0.2 },
      { path: [[68, 6], [63, 12], [58.5, 17], [55.5, 21]], color: 'blue', at: 0.9, dur: 2.4, width: 11, until: r(tHalt) + 0.2 },
    ],
    labels: [{ text: 'Indischer Ozean', pos: [62, 8], at: 0.2, size: 24 }, { text: 'Arabien', pos: [46.5, 20.5], at: 0.2, size: 26 }],
    overlays: [{ type: 'keyword', at: r(tNord) - 0.3, text: 'Monsun wandert nach Norden', pos: [0.5, 0.12], size: 46, color: C.waterL },
      { type: 'keyword', at: r(tHalt) + 0.1, text: '… aber nicht für immer', pos: [0.5, 0.88], size: 40, color: '#ffb3a8' }],
  }));

  // 6,000 years ago: drying
  const tAus = W('ausgetrocknet'), tTiere = W('die Tiere sind'), tMen = W('die Menschen mussten'), tUeb = W('Übrig geblieben');
  sc('map', tSechs, (r) => ({
    camera: { center: [49.5, 22.5], span: 30 },
    regions: [{ polygon: GREEN_AR, color: '#5fb55a', opacity: 0.5, until: r(tAus) - 0.8 }, { polygon: RUB, color: '#3f9a4a', opacity: 0.55, until: r(tAus) - 0.8 },
      { polygon: RUB, color: 'gold', at: r(tAus) - 0.6, opacity: 0.7, dur: 1.2 }],
    anims: [
      { draw: 'mapLines', fadeIn: 0, p: { lines: RIVERS, dur: 0.01, width: 4.5, flow: true, fadeAt: r(tAus) - 0.8 } },
      { draw: 'mapBlobs', fadeIn: 0, p: { blobs: LAKES, grow: false, dryAt: r(tAus) - 0.3, dryDur: 1.6 } },
      { draw: 'mapIcons', fadeIn: 0, p: { items: ANIMALS, stagger: 0, fadeAt: r(tTiere) + 0.4 } },
    ],
    arrows: [
      { path: [[49, 21], [53, 22.5], [56.2, 23.6]], color: 'orange', at: r(tMen), dur: 1.0, width: 10 },
      { path: [[48, 20], [46, 17.5], [44.5, 15.2]], color: 'orange', at: r(tMen) + 0.25, dur: 1.0, width: 10 },
      { path: [[48.5, 22.5], [48.2, 26], [47.5, 29]], color: 'orange', at: r(tMen) + 0.5, dur: 1.0, width: 10 },
    ],
    overlays: [{ type: 'date', at: 0.1, text: 'vor 6.000 Jahren', size: 26 },
      { type: 'keyword', at: 0.4, until: r(tAus) - 0.2, text: 'Der Regen lässt nach', pos: [0.5, 0.12], size: 44, color: '#ffb3a8' },
      { type: 'keyword', at: r(tAus), text: 'Seen trocknen aus', pos: [0.5, 0.12], size: 44, color: '#ffb3a8' }],
  }));

  // sand
  const tGanz = W('Ganz, ganz viel'), tWas = W('Und was ist mit dem ganzen Wasser');
  sc('stage', tUeb, (r) => ({
    bg: { sky: 'desert', ground: 'desert', backdrop: 'dunes', horizon: 0.58, seed: 12 }, ambience: 'none',
    camera: { zoom: [1.12, 1.0], focus: [0.5, 0.7] },
    layers: [{ draw: 'sandBlow', fadeIn: 0 }],
    overlays: [{ type: 'keyword', at: 0.1, text: 'Sand.', pos: [0.5, 0.3], size: 70, dark: true }, { type: 'keyword', at: r(tGanz), text: 'Ganz, ganz viel Sand.', pos: [0.5, 0.45], size: 52, dark: true }],
  }));
  bed(tUeb, tWas + 0.5, 'wind', -32);

  // groundwater section
  const tVers = W('versickert'), tGW = W('Grundwasser'), tTief = W('tief unter der Wüste'), tMerk = W('Merkt ihr'), tOk = W('Okay, aber warum');
  sc('stage', tWas, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.66, aqBot: 0.86, seep: { at: r(tVers) - 1.5, dur: 2.5, n: 16 }, fillAt: r(tVers) - 0.2, glow: { at: r(tGW), until: r(tGW) + 2.5 }, depthAt: r(tTief), depthX: 0.88 } }],
    overlays: [
      { type: 'keyword', at: 0.1, until: r(tVers) - 1.6, text: 'Und das Wasser von damals?', pos: [0.5, 0.14], size: 46, dark: true },
      { type: 'keyword', at: r(tVers) - 1.5, until: r(tGW) - 0.1, text: 'versickert im Boden', pos: [0.5, 0.14], size: 46, dark: true },
      { type: 'keyword', at: r(tGW), text: 'Grundwasser', pos: [0.4, 0.78], size: 56, color: '#ffffff' },
      { type: 'keyword', at: r(tTief) + 0.3, text: 'tief unter der Wüste', pos: [0.72, 0.56], size: 34 },
      { type: 'emphasis', at: r(tMerk), text: 'Merk dir das!', pos: [0.5, 0.17], size: 40, color: '#c0392b' },
    ],
  }));
  bed(tWas, tOk, 'wind', -40);
  S._ch1End = tOk;
}

// ================================================================= KAPITEL 2 – WARUM SO TROCKEN?
const BAND = [[-25, 15], [100, 15], [100, 33], [-25, 33]];
const DESERT_LABELS = [['Sahara', [8, 24]], ['Arabien', [47, 22]], ['Thar', [71, 27]]];
{
  const t0 = W('Okay, aber warum regnet'), tLage = W('Das hat mit der Lage'), tGurt = W('Gürtel'), tSinkt = W('In diesem Gürtel sinkt');
  sc('map', t0, (r) => ({
    camera: [{ at: 0, center: [54, 24], span: 18 }, { at: r(tGurt) + 0.2, center: [40, 20], span: 150, dur: 2.0 }],
    pins: [{ label: 'VAE', pos: [54.3, 24.0], at: r(tLage) + 0.3, color: C.uaeGreen }],
    regions: [{ polygon: BAND, color: 'red', opacity: 0.38, overSea: true, at: r(tGurt) + 1.2, label: 'Wüstengürtel', labelAt: [-5, 30], size: 30 }],
    overlays: [chapterTag('Kapitel 2 · Warum so trocken?'), { type: 'keyword', at: 0.2, until: r(tGurt) - 0.1, text: 'Warum regnet es so wenig?', pos: [0.5, 0.14], size: 46 },
      { type: 'keyword', at: r(tGurt) + 1.4, text: 'ein Gürtel um die ganze Erde', pos: [0.5, 0.12], size: 44 }],
  }));
  const tSink2 = W('Und sinkende Luft'), tWolk = W('Da bilden sich kaum'), tSah = W('Genau in diesem Gürtel liegen');
  sc('stage', tSinkt, (r) => ({
    bg: { sky: 'day', horizon: 0.95, ground: 'desert' }, ambience: 'none',
    layers: [{ draw: 'airSink', fadeIn: 0, p: { cloudsGoneAt: r(tWolk), hotAt: r(tSink2) } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tSink2) - 0.1, text: 'Die Luft sinkt nach unten', pos: [0.5, 0.12], size: 46, dark: true },
      { type: 'keyword', at: r(tSink2), text: 'Sinkende Luft = trocken', pos: [0.5, 0.12], size: 52, color: C.danger },
      { type: 'keyword', at: r(tWolk) + 0.2, text: 'kaum Wolken', pos: [0.5, 0.56], size: 44, dark: true }],
  }));
  const tSahW = find('Sahara', tSah).s, tViele = W('und viele andere'), tZuf = W('kein Zufall'), tErg = W('Das Ergebnis');
  sc('map', tSah, (r) => ({
    camera: { center: [40, 20], span: 150 },
    regions: [{ polygon: BAND, color: 'red', opacity: 0.38, overSea: true }],
    anims: [{ draw: 'mapDown', at: 0.2, p: { lons: [-10, 10, 30, 50, 70, 90], lat: 20, len: 22 } }],
    labels: DESERT_LABELS.map(([txt, pos], i) => ({ text: txt, pos, at: r(tSahW) + i * 0.8, size: 30, color: '#fff' })),
    pins: [{ pos: [54.3, 24.0], at: 0, color: C.uaeGreen }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tZuf) - 0.1, text: 'Sinkende Luft = trocken', pos: [0.5, 0.88], size: 42 },
      { type: 'emphasis', at: r(tZuf), text: 'kein Zufall', pos: [0.5, 0.88], size: 34, color: '#c0392b' }],
  }));
  const tVAE = W('Im Schnitt fallen'), t100 = find('100', tVAE).s, tLit = W('Also 100 Liter'), tDE = W('In Deutschland sind es'), tLiwa = W('Und in der');
  sc('cards', tErg, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [
      { at: r(t100) - 0.4, bg: { flat: '#fbf6ea' }, draw: 'gaugeCard', p: { mm: 100, max: 800, at: 0.2 }, caption: 'VAE: ~100 mm', captionSize: 32, captionColor: '#8a4b00' },
      { at: r(tDE), bg: { flat: '#fbf6ea' }, draw: 'gaugeCard', p: { mm: 800, max: 800, at: 0.2 }, caption: 'Deutschland: ~800 mm', captionSize: 32 },
    ],
    overlays: [{ type: 'keyword', at: 0.1, until: r(t100) - 0.5, text: 'Das Ergebnis?', pos: [0.5, 0.45], size: 54, dark: true },
      { type: 'keyword', at: r(tLit), until: r(tDE) - 0.1, text: '= 100 Liter pro m² im Jahr', pos: [0.5, 0.08], size: 40, dark: true },
      { type: 'keyword', at: r(tDE), text: 'Regen pro Jahr', pos: [0.5, 0.05], size: 40, dark: true }],
  }));
  const t40 = find('40', tLiwa).s, tWint = W('Und dieses bisschen Regen');
  sc('map', tLiwa, (r) => ({
    camera: { center: [54.2, 23.7], span: 6.5 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.35 }, { polygon: [[52.9, 23.3], [53.6, 23.35], [54.4, 23.3], [54.6, 23.0], [54.0, 22.85], [53.2, 22.9]], color: 'gold', at: 0.4, opacity: 0.8, pulse: true }],
    pins: [{ label: 'Liwa', pos: [53.75, 23.12], at: 0.3, color: 'gold', labelSize: 40 }],
    overlays: [{ type: 'emphasis', at: r(t40), text: 'Liwa: < 40 mm', pos: [0.5, 0.16], size: 40, color: '#c0392b' }],
  }));
  const tWinW = find('Winter', tWint).s, tSch = W('Ein paar Schauer'), tHitze = W('Dazu kommt die Hitze');
  sc('stage', tWint, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    layers: [{ draw: 'calendar', fadeIn: 0.2, p: { rainAt: r(tWinW) - 0.3, months: [11, 0, 1, 2] } }],
    overlays: [{ type: 'keyword', at: r(tWinW), text: 'fast nur im Winter', pos: [0.5, 0.1], size: 44, color: '#1565c0' },
      { type: 'keyword', at: r(tSch) + 0.2, text: 'ein paar Schauer – das war’s', pos: [0.5, 0.94], size: 40, dark: true }],
  }));
  const t40g = W('40 Grad'), t50 = W('sogar über 50'), tVerd = W('Bei der Hitze verdunstet'), tFach = W('Fachleute rechnen');
  sc('stage', tHitze, (r) => ({
    bg: { sky: 'desert', ground: 'desert', backdrop: 'dunes', horizon: 0.74, seed: 6 }, ambience: 'none',
    layers: [{ draw: 'thermo', fadeIn: 0, p: { stops: [[r(t40g) - 0.3, 40], [r(t50) + 0.2, 51]], evapAt: r(tVerd) } }],
    overlays: [{ type: 'keyword', at: 0.1, until: r(t40g) - 0.2, text: 'Dazu: Hitze!', pos: [0.68, 0.18], size: 50, color: C.danger },
      { type: 'keyword', at: r(t40g), until: r(tVerd) - 0.1, text: 'im Sommer über 40 °C', pos: [0.68, 0.18], size: 44, dark: true },
      { type: 'keyword', at: r(tVerd), text: 'verdunstet sofort', pos: [0.68, 0.18], size: 46, color: C.danger }],
  }));
  bed(tHitze, tFach, 'wind', -38);
  const t23 = W('2 bis 3'), t2030 = W('Das ist 20 bis 30'), tKlar = W('Klar, im Osten');
  sc('cards', tFach, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: 0.2, bg: { flat: '#fbf6ea' }, draw: 'columnCard', p: { kind: 'rain' }, caption: 'Regen', captionSize: 30, captionColor: '#1565c0' },
      { at: r(t23) - 0.2, bg: { flat: '#fbf6ea' }, draw: 'columnCard', p: { kind: 'evap', at: 0.2 }, caption: 'mögliche Verdunstung', captionSize: 30, captionColor: '#c0392b' }],
    overlays: [{ type: 'emphasis', at: r(t2030), text: '20–30× mehr Verdunstung als Regen', pos: [0.5, 0.92], size: 34, color: '#c0392b' }],
  }));
  const tRegn = W('Da regnet es ein bisschen'), tSchu = W('Und wenn es da mal'), tWadi = W('Die heißen hier'), tStd = W('Aber ein paar Stunden');
  const HAJAR = [[55.85, 26.1], [56.3, 26.35], [56.45, 25.6], [56.35, 24.9], [56.6, 24.3], [57.4, 23.7], [58.5, 23.3], [58.3, 22.8], [57.2, 23.1], [56.2, 23.7], [55.95, 24.3], [56.05, 25.0], [55.95, 25.6]];
  const WADIS = [[[56.15, 25.3], [55.85, 25.15], [55.55, 25.0]], [[56.05, 24.7], [55.75, 24.6], [55.45, 24.5]], [[56.25, 25.75], [55.95, 25.65], [55.75, 25.55]], [[56.35, 25.1], [56.55, 25.15]], [[56.2, 24.35], [55.9, 24.15], [55.6, 24.05]]];
  sc('map', tKlar, (r) => ({
    camera: [{ at: 0, center: [55.0, 24.4], span: 7 }, { at: r(tSchu), center: [56.0, 24.9], span: 3.6, dur: 1.6 }],
    regions: [{ polygon: HAJAR, color: '#8d6e63', opacity: 0.75, at: 0.4, label: 'Hadschar-Gebirge', labelAt: [56.9, 23.5], size: 28 }],
    anims: [{ draw: 'mapIcons', at: r(tRegn), until: r(tWadi) + 1, p: { items: [{ pos: [56.15, 25.4], icon: 'raincloud', s: 0.55 }, { pos: [56.3, 24.7], icon: 'raincloud', s: 0.55 }, { pos: [56.0, 24.2], icon: 'raincloud', s: 0.5 }] } },
      { draw: 'mapLines', at: r(tSchu) + 0.8, p: { lines: WADIS, dur: 1.2, stagger: 0.2, width: 6, flow: true, color: '#7fb8e6' } }],
    labels: [{ text: 'Wadis', pos: [55.6, 24.75], at: r(tWadi), size: 34, color: '#d4f0ff' }],
    overlays: [{ type: 'keyword', at: r(tSchu) + 1.8, text: 'Sturzbäche!', pos: [0.3, 0.14], size: 48, color: C.waterL }],
  }));
  const tTrock = W('Wieder trocken'), tEcht = W('Ein echter Fluss'), tFrag = W('Jetzt fragst du dich');
  sc('stage', tStd, (r) => ({
    bg: { sky: 'day', horizon: 0.5, ground: 'stone' }, ambience: 'none',
    layers: [{ draw: 'wadi', fadeIn: 0, p: { floodAt: -0.5, dryAt: r(tTrock) - 0.6 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tTrock) - 0.2, text: 'ein paar Stunden später …', pos: [0.5, 0.12], size: 44, dark: true },
      { type: 'keyword', at: r(tTrock), text: 'wieder trocken', pos: [0.5, 0.12], size: 50, color: C.danger },
      { type: 'emphasis', at: r(tEcht) + 0.2, text: 'kein echter Fluss', pos: [0.5, 0.3], size: 36, color: '#c0392b' }],
  }));
  bed(tStd, tFrag, 'wind', -38);
}

// ================================================================= KAPITEL 3 – AFLAJ & DAS ALTE LEBEN
const nose = `<path d="M3,-317H13L11,-305H5Z" fill="#2b2b2b" stroke="#3a2a20" stroke-width="1.5"/>`;
Object.assign(S.cast, {
  oldman: { skin: 'tan', beard: 'long', beardColor: 'grey', mustache: 'thick', hairColor: 'grey', headwear: { type: 'keffiyeh', color: '#f3efe6' }, garment: 'robe', color: '#e9dfc9', shoes: '#8a5a32' },
  worker: { skin: 'tan', hair: 'short', hairColor: 'black', beard: 'short', garment: 'tunic', color: '#e8dcc0', belt: '#8a5a32', shoes: '#8a5a32', weapon: { type: 'svg', hold: 'pick' } },
  worker2: { skin: 'olive', hair: 'curly', hairColor: 'black', beard: 'none', garment: 'tunic', color: '#ded0b0', belt: '#6b4a2a', shoes: '#8a5a32', weapon: { type: 'svg', hold: 'basket' } },
  beniyas: { skin: 'tan', beard: 'full', hairColor: 'black', mustache: 'thick', headwear: { type: 'keffiyeh', color: '#f3efe6' }, garment: 'robe', color: '#efe6d2', belt: '#8a5a32', shoes: '#8a5a32', extra: `<path d="M8,-192C2,-170 8,-150 24,-140C18,-158 20,-174 18,-192Z" fill="#c9a24a" stroke="#3a2a20" stroke-width="2.4"/>`, weapon: { type: 'staff' } },
  man1950: { skin: 'tan', beard: 'short', hairColor: 'black', mustache: 'thick', headwear: { type: 'keffiyeh', color: '#f3efe6' }, garment: 'robe', color: '#e6dcc4', shoes: '#8a5a32', weapon: { type: 'svg', hold: 'spade' } },
  fisher: { skin: 'brown', beard: 'short', hairColor: 'black', headwear: { type: 'turban', color: '#efe6d2' }, garment: 'tunic', color: '#e9dfc9', trousers: '#e9dfc9', weapon: { type: 'svg', hold: 'fish' } },
  diver: { skin: 'brown', hair: 'short', hairColor: 'black', garment: 'shirt', color: '#a8714a', sleeve: '#a8714a', trousers: '#a8714a', shoes: '#a8714a', headwear: { type: 'svg', svg: nose }, extra: `<path d="M-37,-178H37L40,-130C20,-122 -20,-122 -40,-130Z" fill="#f4efe4" stroke="#3a2a20" stroke-width="3"/>`, weapon: { type: 'svg', hold: 'rope' } },
});
{
  const t0 = W('Jetzt fragst du dich'), tOhne = W('Ganz ohne moderne'), tAntw = W('Die Antwort heißt');
  sc('cards', t0, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: 0.2, bg: { sky: 'desert', ground: 'sand', backdrop: 'dunes', horizon: 0.62 }, actor: { id: 'oldman', pose: 'think', expr: 'neutral' }, props: [{ type: 'anim', draw: 'beast', kind: 'palm', x: 0.18, y: 0.66, scale: 0.9 }], caption: 'früher', captionSize: 30 },
      { at: r(tOhne), bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,170) scale(1.6)">'+X.ICON.faucet()+'</g><g transform="translate(150,170) scale(1.5)">'+X.ICON.x()+'</g>'}`, caption: 'ohne moderne Technik', captionSize: 28 }],
    overlays: [chapterTag('Kapitel 3 · Aflaj & das alte Leben'), { type: 'keyword', at: 0.3, text: 'Wie lebten die Menschen hier früher?', pos: [0.5, 0.08], size: 42, dark: true }],
  }));
  const tMehr = W('In der Mehrzahl'), tKan = W('Das sind Wasserkanäle'), tFuss = W('am Fuß der Berge'), tGW = W('wo das Grundwasser'), tLief = W('Und dann lief'), tSchw = W('Schwerkraft'), tOas = find('Oasen', tSchw).s, tUnter = W('Unter der Erde verdunstet');
  sc('stage', tAntw, (r) => ({
    bg: { sky: 'day', horizon: 0.5, ground: 'desert' }, ambience: 'none',
    layers: [{ draw: 'falaj', fadeIn: 0, p: { tunnelAt: r(tKan) - 0.2, gwAt: r(tGW), flowAt: r(tLief) } }],
    overlays: [
      { type: 'keyword', at: 0.3, text: 'Falaj', pos: [0.62, 0.16], size: 72, color: '#1565c0' },
      { type: 'keyword', at: r(tMehr), until: r(tKan) + 1.5, text: 'Mehrzahl: Aflaj', pos: [0.62, 0.3], size: 40, dark: true },
      { type: 'keyword', at: r(tKan) + 1.6, until: r(tFuss), text: 'Kanäle unter der Erde', pos: [0.62, 0.3], size: 40, dark: true },
      { type: 'keyword', at: r(tFuss), text: 'Berge', pos: [0.14, 0.04 + 0.1], size: 40 },
      { type: 'keyword', at: r(tGW), text: 'Grundwasser', pos: [0.16, 0.8], size: 40 },
      { type: 'keyword', at: r(tSchw), text: 'nur mit Schwerkraft →', pos: [0.58, 0.9], size: 38 },
      { type: 'keyword', at: r(tOas), text: 'Oase', pos: [0.9, 0.4], size: 40, dark: true },
    ],
  }));
  const tSchlau = W('Ziemlich schlau'), tKrass = W('Und das Krasse');
  sc('cards', tUnter, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: 0.2, bg: { sky: 'day', horizon: 0.56 }, draw: 'channelCard', p: { kind: 'open' }, caption: 'offen: verdunstet', captionSize: 28, captionColor: '#c0392b' },
      { at: 1.2, bg: { sky: 'day', horizon: 0.56 }, draw: 'channelCard', p: { kind: 'tunnel' }, caption: 'unter der Erde: bleibt', captionSize: 28, captionColor: '#1565c0' }],
    overlays: [{ type: 'keyword', at: r(tSchlau), text: 'Ziemlich schlau!', pos: [0.5, 0.08], size: 48, dark: true }],
  }));
  const tHili = W('In Hili'), tAin = W('Al Ain', tHili), tArch = W('haben Archäologen');
  sc('map', tKrass, (r) => ({
    camera: [{ at: 0, center: [54.6, 24.3], span: 7 }, { at: r(tHili) + 0.2, center: [55.77, 24.24], span: 3.2, dur: 1.8 }],
    regions: [{ countries: ['United Arab Emirates'], color: '#efe6d2', opacity: 0.35 }],
    pins: [{ label: 'Hili', pos: [55.79, 24.29], at: r(tHili) + 1.4, color: 'gold', labelSize: 44 }, { label: 'Al Ain', pos: [55.74, 24.2], at: r(tAin) + 0.4, side: 'left', color: 'yellow', labelSize: 40 }],
    anims: [{ draw: 'flag', at: 0.2, until: r(tHili) + 0.5, p: { kind: 'trucial', pos: [55.3, 23.6], w: 60 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tHili) - 0.1, text: 'Diese Technik ist uralt', pos: [0.5, 0.14], size: 50, dark: true }],
  }));
  const t1200 = W('1200'), t3000 = W('Also vor über'), tAelt = W('Damit gehört er');
  sc('stage', tArch, (r) => ({
    bg: { sky: 'desert', ground: 'dirt', backdrop: 'mountains', horizon: 0.6, seed: 4 }, ambience: 'none',
    layers: [{ draw: 'trench', fadeIn: 0 }],
    actors: [{ id: 'worker', x: 0.3, y: 0.86, pose: 'raise', look: 6, poses: [{ at: 0.6, pose: 'charge' }, { at: 1.2, pose: 'raise' }, { at: 1.8, pose: 'charge' }, { at: 2.4, pose: 'raise' }, { at: 3.0, pose: 'charge' }, { at: 3.6, pose: 'raise' }, { at: 4.2, pose: 'charge' }, { at: 4.8, pose: 'raise' }, { at: 5.4, pose: 'charge' }, { at: 6.0, pose: 'raise' }, { at: 6.6, pose: 'charge' }, { at: 7.2, pose: 'raise' }] },
      { id: 'worker2', x: 0.62, y: 0.88, facing: 'left', pose: 'hold', enter: { from: 'right', at: 0.2, dur: 1.4 } },
      { spec: Object.assign({}, S.cast.worker, { skin: 'brown', beard: 'full' }), x: 0.82, y: 0.9, scale: 0.92, facing: 'left', pose: 'point', look: 0 }],
    overlays: [{ type: 'date', at: r(t1200) - 0.2, text: 'um 1200 v. Chr.', size: 30 }, { type: 'keyword', at: 0.3, until: r(t1200) - 0.3, text: 'Archäologen finden einen Falaj', pos: [0.5, 0.12], size: 42, dark: true },
      { type: 'keyword', at: r(t3000), text: 'vor über 3.000 Jahren!', pos: [0.5, 0.12], size: 48, dark: true }],
    sfx: [{ at: 0.6, name: 'thunk', gain: -34 }, { at: 1.8, name: 'thunk', gain: -34 }, { at: 3.0, name: 'thunk', gain: -34 }, { at: 4.2, name: 'thunk', gain: -34 }, { at: 5.4, name: 'thunk', gain: -34 }, { at: 6.6, name: 'thunk', gain: -34 }],
  }));
  bed(tArch, tAelt, 'wind', -40);
  const tUnes = W('UNESCO'), tBis = W('Und manche'), tKueste = W('An der Küste war');
  sc('map', tAelt, (r) => ({
    camera: { center: [55.77, 24.24], span: 3.2 },
    regions: [{ polygon: [[55.6, 24.35], [55.95, 24.38], [55.98, 24.12], [55.62, 24.08]], color: 'gold', opacity: 0.45, at: r(tUnes), pulse: true }],
    pins: [{ label: 'Hili', pos: [55.79, 24.29], at: 0, color: 'gold', labelSize: 44 }, { label: 'Al Ain', pos: [55.74, 24.2], at: 0, side: 'left', color: 'yellow', labelSize: 40 }],
    anims: [{ draw: 'icon', at: r(tUnes), p: { icon: 'unesco', x: 0.78, y: 0.3, s: 1.3 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tUnes) - 0.1, text: 'eine der ältesten der Welt', pos: [0.5, 0.14], size: 48, dark: true },
      { type: 'emphasis', at: r(tUnes) + 0.3, text: 'UNESCO-Welterbe', pos: [0.78, 0.5], size: 34, color: '#1f5fa8' }],
  }));
  sc('stage', tBis, (r) => ({
    bg: { sky: 'day', ground: 'grass', backdrop: 'none', horizon: 0.62, seed: 3 }, ambience: 'none',
    props: [0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.9].map((x, i) => ({ type: 'anim', draw: 'beast', kind: 'palm', x, y: 0.66 + (i % 2) * 0.05, scale: 0.9 + (i % 3) * 0.12 })),
    layers: [{ draw: 'channel', fadeIn: 0, front: true, p: { y: 0.88 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'bis heute in Betrieb', pos: [0.5, 0.12], size: 50, dark: true }],
  }));
  bed(tBis, tKueste, 'wind', -42);
  const tAD = W('Nehmen wir mal'), tLeg = W('Der Legende nach');
  sc('map', tKueste, (r) => ({
    camera: [{ at: 0, center: [55.0, 24.4], span: 5 }, { at: r(tAD) + 0.2, center: [54.45, 24.4], span: 2.8, dur: 1.4 }],
    regions: [{ countries: ['United Arab Emirates'], color: '#efe6d2', opacity: 0.3 }],
    pins: [{ label: 'Abu Dhabi', pos: [54.37, 24.47], at: r(tAD) + 0.2, color: 'yellow', labelSize: 44 }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'An der Küste: noch härter', pos: [0.5, 0.14], size: 50, dark: true }],
  }));
  const tGaz = W('eine Gruppe Jäger'), tWas = W('Und dabei haben sie'), tName = W('Daher kommt auch'), tVater = W('Abu Dhabi heißt'), tBrack = W('Aber das Wasser dort');
  sc('stage', tLeg, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.58, seed: 9 }, ambience: 'none',
    props: [{ type: 'anim', draw: 'beast', kind: 'gazelle', run: true, x: -0.1, y: 0.8, scale: 0.7, moveX: 0.16, at: r(tGaz) - 0.6, until: r(tWas) + 1.2 },
      { type: 'anim', draw: 'beast', kind: 'palm', x: 0.9, y: 0.66, scale: 0.9 }],
    layers: [{ draw: 'spring', at: r(tWas), p: { x: 0.62, y: 0.86, r: 110 } }],
    actors: [{ id: 'beniyas', x: 0.24, y: 0.92, pose: 'point', look: 6, enter: { from: 'left', at: r(tGaz), dur: 2.2 }, poses: [{ at: r(tWas) + 0.3, pose: 'cheer', expr: 'happy' }] },
      { spec: Object.assign({}, S.cast.beniyas, { beard: 'short', color: '#e9dfc9', weapon: null }), x: 0.4, y: 0.95, scale: 0.96, pose: 'hold', look: 6, enter: { from: 'left', at: r(tGaz) + 0.4, dur: 2.4 }, poses: [{ at: r(tWas) + 0.5, pose: 'raise', expr: 'happy' }] }],
    overlays: [{ type: 'date', at: 0.1, text: '18. Jahrhundert', size: 28 }, { type: 'keyword', at: 0.3, until: r(tWas) - 0.2, text: 'Die Legende', pos: [0.5, 0.12], size: 44, dark: true },
      { type: 'keyword', at: r(tWas) + 0.2, until: r(tName) - 0.1, text: 'Wasser auf der Insel!', pos: [0.5, 0.12], size: 46, color: '#1565c0' },
      { type: 'name', at: r(tVater) - 0.1, title: 'Abu Dhabi = Vater der Gazelle', sub: 'Name nach der Legende', pos: [0.5, 0.14], size: 40 }],
  }));
  bed(tLeg, tBrack, 'sea', -38);
  const t1950 = W('Noch in den 1950'), tSalz = find('salzig', tBrack).s;
  sc('cards', tBrack, (r) => ({
    color: '#efe5d0', cardH: 0.55,
    cards: [{ at: 0.2, bg: { flat: '#eef6fb' }, draw: 'brackCard', caption: 'brackig = leicht salzig', captionSize: 32 }],
    overlays: [{ type: 'keyword', at: r(tSalz), text: 'schmeckt nicht gut', pos: [0.5, 0.08], size: 44, color: C.danger }],
  }));
  const tLoch = W('Löcher in den Sand'), tGes = W('Das Wasser, das sich darin'), tTrink = W('ein, zwei Tage'), tZuS = W('Danach war es zu salzig'), tWasch = W('Dann ging es nur noch'), tFisch = W('Die Menschen haben vom Fischen');
  sc('stage', t1950, (r) => ({
    bg: { sky: 'desert', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 5 }, ambience: 'none',
    layers: [{ draw: 'hole', fadeIn: 0, p: { x: 0.6, y: 0.86, fillAt: r(tGes) - 0.4 } }],
    props: [{ type: 'anim', draw: 'beast', kind: 'goat', x: 0.86, y: 0.86, scale: 0.8, at: r(tWasch) + 0.3 }],
    actors: [{ id: 'man1950', x: 0.38, y: 0.9, pose: 'charge', look: 6, poses: [{ at: 0.7, pose: 'hold' }, { at: 1.4, pose: 'charge' }, { at: 2.1, pose: 'hold' }, { at: 2.8, pose: 'charge' }, { at: 3.5, pose: 'hold' }, { at: 4.2, pose: 'charge' },
      { at: r(tTrink) - 0.6, pose: 'present', weapon: { type: 'cup', color: '#c9a24a' }, expr: 'happy' }, { at: r(tZuS) - 0.2, pose: 'worry', expr: 'angry', mouth: 'frown', weapon: null }] }],
    overlays: [{ type: 'date', at: 0.1, text: '1950er-Jahre', size: 28 }, { type: 'keyword', at: 0.3, until: r(tTrink) - 0.2, text: 'Löcher in den Sand', pos: [0.5, 0.12], size: 44, dark: true },
      { type: 'keyword', at: r(tTrink), until: r(tZuS) - 0.1, text: '1–2 Tage trinkbar', pos: [0.5, 0.12], size: 44, color: '#1565c0' },
      { type: 'emphasis', at: r(tZuS), until: r(tWasch) - 0.1, text: 'brackig', pos: [0.5, 0.14], size: 40, color: '#c0392b' },
      { type: 'keyword', at: r(tWasch), text: 'nur noch zum Waschen & für Tiere', pos: [0.5, 0.12], size: 40, dark: true }],
    sfx: [{ at: 0.7, name: 'thunk', gain: -36 }, { at: 2.1, name: 'thunk', gain: -36 }, { at: 3.5, name: 'thunk', gain: -36 }],
  }));
  bed(t1950, tFisch, 'sea', -40);
  const tDat = W('von Dattelpalmen'), tPerl = W('Perlen'), tViele = W('Viele Menschen waren'), tOel = W('Und dann kam das Öl');
  sc('cards', tFisch, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: 0.2, bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.58 }, actor: { id: 'fisher', pose: 'present', expr: 'happy' }, caption: 'Fischen', captionSize: 30 },
      { at: r(tDat), bg: { sky: 'day', ground: 'grass', horizon: 0.66 }, props: [{ type: 'anim', draw: 'datePalm', x: 0.5, y: 0.95, scale: 1.4 }], caption: 'Dattelpalmen', captionSize: 30 }],
  }));
  sc('stage', tPerl - 0.25, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.55, seed: 2 }, ambience: 'none',
    props: [{ type: 'anim', draw: 'boat', x: 0.66, y: 0.53, scale: 0.42, ph: 0 }, { type: 'anim', draw: 'boat', x: 0.86, y: 0.52, scale: 0.32, ph: 1.3 }, { type: 'anim', draw: 'boat', x: 0.12, y: 0.52, scale: 0.28, ph: 2.1 }],
    actors: [{ id: 'diver', x: 0.42, y: 0.92, pose: 'hold', look: 4, expr: 'neutral', enter: { from: 'pop', at: 0.1 } }],
    overlays: [{ type: 'name', at: 0.4, title: 'Perlentaucher', sub: 'Nasenklammer, Seil und Steingewicht', pos: [0.7, 0.75], size: 34 },
      { type: 'keyword', at: r(tViele), text: 'nur wenige Menschen', pos: [0.5, 0.12], size: 46, dark: true }],
  }));
  bed(tPerl - 0.25, tOel, 'sea', -34);
  S._ch3End = tOel;
}

// ================================================================= KAPITEL 4 – ÖL & DAS ERSTE WASSER AUS DEM MEER
const BISHT = `<path d="M-40,-262C-62,-200 -68,-80 -60,-16L-36,-16C-40,-110 -30,-200 -22,-262Z" fill="#7a4b2a" stroke="#3a2a20" stroke-width="2.6"/><path d="M40,-262C62,-200 68,-80 60,-16L36,-16C40,-110 30,-200 22,-262Z" fill="#7a4b2a" stroke="#3a2a20" stroke-width="2.6"/><path d="M-22,-262C-30,-200 -40,-110 -36,-16M22,-262C30,-200 40,-110 36,-16" stroke="#d4a72c" stroke-width="4" fill="none"/>`;
const HELMET = `<path d="M-46,-338C-44,-380 44,-380 46,-338Z" fill="#e8dcb8" stroke="#3a2a20" stroke-width="3"/><path d="M-60,-336H60C56,-326 -56,-326 -60,-336Z" fill="#e8dcb8" stroke="#3a2a20" stroke-width="3"/>`;
Object.assign(S.cast, {
  shakhbut: { skin: 'tan', beard: 'full', beardColor: 'black', mustache: 'thick', hairColor: 'black', headwear: { type: 'keffiyeh', color: '#fbfbf8' }, garment: 'robe', color: '#fbfbf8', cape: '#7a4b2a', extra: BISHT, shoes: '#8a5a32' },
  engineer: { skin: 'fair', hair: 'short', hairColor: 'brown', mustache: 'thin', garment: 'shirt', color: '#c8b07a', sleeve: '#c8b07a', trousers: '#c8b07a', puttees: '#f2c9a0', shoes: '#5d4a3a', headwear: { type: 'svg', svg: HELMET } },
  engineer2: { skin: 'fair', hair: 'short', hairColor: 'blonde', garment: 'shirt', color: '#bfa66e', sleeve: '#bfa66e', trousers: '#bfa66e', puttees: '#f2c9a0', shoes: '#5d4a3a', weapon: { type: 'svg', hold: 'spade' } },
  driver: { skin: 'brown', beard: 'short', hairColor: 'black', headwear: { type: 'keffiyeh', color: '#f3efe6' }, garment: 'robe', color: '#e6dcc4', shoes: '#8a5a32', weapon: { type: 'staff' } },
});
const EMIRATES = [
  ['Abu Dhabi', [[51.5, 24.25], [52.6, 24.2], [54.0, 24.1], [54.6, 24.55], [55.05, 24.85], [55.25, 24.62], [55.5, 24.25], [55.75, 24.25], [55.95, 24.0], [55.5, 23.0], [55.2, 22.7], [52.6, 22.6], [51.6, 24.0]], [53.6, 23.4]],
  ['Dubai', [[55.0, 24.88], [55.25, 25.28], [55.42, 25.3], [55.55, 25.05], [55.52, 24.75], [55.3, 24.65]], [55.25, 24.95]],
  ['Sharjah', [[55.42, 25.3], [55.5, 25.36], [55.62, 25.33], [55.8, 25.15], [56.0, 24.95], [55.8, 24.75], [55.55, 24.78], [55.57, 25.05]], [55.72, 25.02]],
  ['Ajman', [[55.47, 25.37], [55.53, 25.45], [55.6, 25.42], [55.58, 25.36]], [55.5, 25.42]],
  ['Umm al-Qaiwain', [[55.56, 25.47], [55.66, 25.6], [55.86, 25.53], [55.82, 25.38], [55.63, 25.42]], [55.75, 25.5]],
  ['Fudschaira', [[56.05, 25.62], [56.38, 25.62], [56.37, 25.0], [56.3, 24.95], [56.08, 25.08], [56.14, 25.4]], [56.25, 25.3]],
  ['Ras al-Chaima', [[55.72, 25.6], [56.05, 26.08], [56.15, 25.97], [56.06, 25.62], [56.0, 25.4], [55.86, 25.48]], [55.98, 25.78]],
];
{
  const t0 = W('Und dann kam das'), tGeld = W('Und mit dem Öl kam'), tHerr = W('Der Herrscher von'), tSch = find('Schachbut', tHerr).s, t1928 = W('1928'), tFuer = W('Und für ihn war');
  sc('stage', t0, (r) => ({
    bg: { sky: 'desert', ground: 'desert', backdrop: 'dunes', horizon: 0.72, seed: 8 }, ambience: 'none',
    layers: [{ draw: 'gusher', fadeIn: 0, p: { x: 0.5, y: 0.84, s: 1.05, gushAt: 0.5 } }],
    overlays: [chapterTag('Kapitel 4 · Öl & das erste Wasser aus dem Meer'), { type: 'keyword', at: 0.6, text: 'ÖL!', pos: [0.78, 0.2], size: 90, color: '#2b2b2b' }],
    sfx: [{ at: 0.5, name: 'rumble', gain: -28 }, { at: 0.7, name: 'whoosh', gain: -26 }],
  }));
  bed(t0, tHerr, 'wind', -40);
  sc('cards', tGeld - 0.1, (r) => ({
    color: '#efe5d0', cardH: 0.46,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>'<g transform="translate(150,200)"><rect x="-50" y="-70" width="100" height="140" rx="12" fill="#2b2b2b" stroke="#3a2a20" stroke-width="4"/><path d="M-50,-24H50M-50,24H50" stroke="#555" stroke-width="7"/></g>'`, caption: 'Öl', captionSize: 36 },
      { at: 0.8, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;let s='';for(let i=0;i<5;i++)s+='<g transform="translate(150,'+(260-i*40)+') scale(1.6)">'+X.ICON.money()+'</g>';return s}`, caption: 'Geld', captionSize: 36, captionColor: '#2e7d32' }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'Öl = Geld', pos: [0.5, 0.08], size: 60, color: '#b8860b' }],
    sfx: [{ at: 0.85, name: 'coins', gain: -28 }],
  }));
  sc('stage', tHerr, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'none', horizon: 0.66, seed: 12 }, ambience: 'none',
    layers: [{ draw: 'fort', fadeIn: 0, p: { x: 0.74, y: 0.68, s: 0.9 } }],
    actors: [{ id: 'shakhbut', x: 0.33, y: 0.93, scale: 1.12, pose: 'idle', look: 4, enter: { from: 'pop', at: 0.1 }, poses: [{ at: r(t1928), pose: 'present' }] }],
    overlays: [{ type: 'name', at: r(tSch) - 0.1, title: 'Scheich Schachbut', sub: 'Herrscher von Abu Dhabi', pos: [0.33, 0.12], size: 44 },
      { type: 'date', at: r(t1928) - 0.2, text: '1928–1966', size: 30 }],
  }));
  const tOel = W('genauso wichtig'), t1961 = W('1961');
  sc('stage', tFuer, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    layers: [{ draw: 'balance', at: 0.1, p: { x: 0.6, y: 0.9, s: 1.25, tilt: 14 } }],
    actors: [{ id: 'shakhbut', x: 0.18, y: 0.95, pose: 'think', look: 6, expr: 'neutral', poses: [{ at: r(tOel), pose: 'point', expr: 'happy' }] }],
    overlays: [{ type: 'keyword', at: 0.3, until: r(tOel) - 0.1, text: 'sauberes Wasser …', pos: [0.6, 0.1], size: 50, color: '#1565c0' },
      { type: 'keyword', at: r(tOel), text: 'Wasser = so wichtig wie Öl', pos: [0.6, 0.1], size: 50, dark: true }],
  }));
  const tMasch = W('die aus Meerwasser'), tEnt = W('Eine Entsalzungsanlage'), tStrand = W('Sie wird direkt am Strand');
  const ROUTE = [[-1.5, 51.0], [-6, 48.5], [-10, 43], [-9.8, 37], [-5.6, 36.0], [3, 37.6], [12, 37.2], [20, 34.5], [30, 32.3], [32.4, 30.5], [33.6, 27.5], [37.5, 21.5], [42.0, 14.5], [43.4, 12.6], [47, 12.6], [52, 14.5], [57, 19.0], [59.6, 22.6], [57.5, 25.5], [56.4, 26.5], [54.37, 24.47]];
  sc('map', t1961, (r) => ({
    camera: { center: [27, 31], span: 84 },
    pins: [{ label: 'England', pos: [-1.5, 51.8], at: 0.1, color: 'red', labelSize: 60 }, { label: 'Abu Dhabi', pos: [54.37, 24.47], at: 0.3, color: 'yellow', labelSize: 60, side: 'left' }],
    anims: [{ draw: 'mapShip', at: 0.4, p: { path: ROUTE, dur: r(tEnt) - 0.6, s: 0.7 } }],
    overlays: [{ type: 'date', at: 0.1, text: '1961', size: 34 }, { type: 'keyword', at: r(tMasch), text: 'Meerwasser → Trinkwasser', pos: [0.5, 0.88], size: 48 }],
  }));
  sc('cards', tEnt, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { flat: '#eef6fb' }, fn: `(t,A)=>{const X=window.X,k=Math.min(1,t/1.2);return '<rect x="0" y="230" width="300" height="170" fill="#1f6fb2"/><g transform="translate(70,150) scale(.9)">'+X.ICON.salt()+'</g><path d="M130,150H180" stroke="#3a2a20" stroke-width="8"/><path d="M170,135L190,150L170,165" stroke="#3a2a20" stroke-width="8" fill="none"/><g transform="translate(235,150) scale('+(0.4+0.6*k)+')">'+X.ICON.drop()+'</g>'}`, caption: 'Entsalzungsanlage', captionSize: 36 }],
  }));
  const tKorn = W('da wo heute'), tAnf = W('Am Anfang macht');
  sc('stage', tStrand, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.58, seed: 14 }, ambience: 'none',
    layers: [{ draw: 'plant62', fadeIn: 0.2, p: { x: 0.66, y: 0.86, s: 0.85 } }],
    actors: [{ id: 'engineer', x: 0.24, y: 0.92, pose: 'point', look: 6, enter: { from: 'left', at: 0.1, dur: 1.2 } }, { id: 'engineer2', x: 0.38, y: 0.95, scale: 0.95, pose: 'hold', look: 6, enter: { from: 'left', at: 0.3, dur: 1.3 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'direkt am Strand', pos: [0.5, 0.1], size: 48, dark: true }],
  }));
  sc('map', tKorn, (r) => ({
    camera: { center: [54.5, 24.35], span: 2.6 },
    regions: [{ countries: ['United Arab Emirates'], color: '#efe6d2', opacity: 0.3 }],
    pins: [{ label: 'Corniche', pos: [54.35, 24.48], at: 0.3, color: 'yellow', labelSize: 44 }],
    anims: [{ draw: 'icon', at: 0.5, p: { icon: 'flagpin', pos: [54.35, 24.49], s: 0.6 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'heute: die berühmte Corniche', pos: [0.5, 0.14], size: 50 }],
  }));
  const tHitzeP = find('Hitze', tAnf).s, t1962 = W('Aber 1962'), t50k = W('Rund 50'), tWie = W('Und wie kommt');
  sc('stage', tAnf, (r) => ({
    bg: { sky: 'desert', ground: 'sand', backdrop: 'sea', horizon: 0.58, seed: 14 }, ambience: 'none',
    layers: [{ draw: 'plant62', fadeIn: 0, p: { x: 0.62, y: 0.86, s: 0.85, heatAt: r(tHitzeP) - 0.3, runAt: r(t1962) + 0.6 } }],
    actors: [{ id: 'engineer', x: 0.2, y: 0.92, pose: 'worry', expr: 'angry', mouth: 'frown', look: 6, sweat: true, poses: [{ at: r(t1962) + 0.6, pose: 'cheer', expr: 'happy', mouth: 'smile' }] },
      { id: 'engineer2', x: 0.33, y: 0.95, scale: 0.95, pose: 'think', expr: 'neutral', look: 6, poses: [{ at: r(t1962) + 0.8, pose: 'raise', expr: 'happy' }] }],
    overlays: [{ type: 'keyword', at: r(tHitzeP), until: r(t1962) - 0.1, text: 'die Hitze macht Probleme', pos: [0.5, 0.1], size: 46, color: C.danger },
      { type: 'date', at: r(t1962) - 0.2, text: '1962', size: 34 }, { type: 'keyword', at: r(t1962) + 0.4, until: r(t50k) - 0.1, text: 'sie läuft!', pos: [0.5, 0.1], size: 56, color: '#2e7d32' },
      { type: 'counter', at: r(t50k), from: 0, to: 50000, dur: 1.8, suffix: ' Liter am Tag', icon: 'drop', pos: [0.5, 0.12], size: 58, color: '#1565c0' }],
    sfx: [{ at: r(tHitzeP), name: 'alarm', gain: -34 }],
  }));
  bed(tStrand, tWie, 'sea', -40);
  const tEsel = W('Mit Eseln'), tKan = W('Die schleppen'), tPal = W('Vorbei am alten'), tQasr = find('Kasseral', tPal).s, t50b = W('Liter am Tag', tPal) - 0.7;
  sc('stage', tWie, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'none', horizon: 0.66, seed: 21 }, ambience: 'none',
    camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.6] }, { at: r(tPal) - 0.35, zoom: 1.0, focus: [0.5, 0.6], dur: 0.1 }] },
    layers: [{ draw: 'fort', fadeIn: 0, at: r(tPal) - 0.5, p: { x: 0.72, y: 0.67, s: 0.85 } }],
    props: [{ type: 'anim', draw: 'beast', kind: 'donkey', cans: true, x: 0.12, y: 0.86, scale: 0.75, moveX: 0.08, at: 0 },
      { type: 'anim', draw: 'beast', kind: 'donkey', cans: true, x: -0.08, y: 0.9, scale: 0.8, moveX: 0.08, at: 0 }],
    actors: [{ id: 'driver', x: 0.08, y: 0.95, pose: 'hold', look: 6, march: 0.05, enter: { from: 'left', at: r(tEsel), dur: 1.4 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tEsel) - 0.1, text: 'Wie kommt das Wasser zu den Leuten?', pos: [0.5, 0.12], size: 44, dark: true },
      { type: 'keyword', at: r(tEsel), until: r(tPal) - 0.2, text: 'mit Eseln & Kanistern', pos: [0.5, 0.12], size: 48, dark: true },
      { type: 'name', at: r(tQasr) - 0.1, title: 'Qasr al-Hosn', sub: 'der alte Palast', pos: [0.72, 0.12], size: 40 }],
  }));
  const tKlingt = W('Das klingt erstmal'), tMerk = W('aber merkt ihr'), tGleich = W('Gleich kommt'), tSpaet = W('Später wird noch');
  sc('cards', t50b, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: 0.1, bg: { flat: '#eef6fb' }, fn: `(t,A)=>{const X=window.X;let s='';for(let i=0;i<12;i++){const x=40+(i%4)*72,y=120+Math.floor(i/4)*90,k=Math.min(1,Math.max(0,(t-i*0.08)/0.3));s+='<g transform="translate('+x+','+y+') scale('+(0.55*k)+')">'+X.ICON.drop()+'</g>'}return s}`, caption: '50.000 Liter am Tag', captionSize: 40, captionColor: '#1565c0' }],
    overlays: [{ type: 'keyword', at: r(tKlingt), until: r(tMerk) - 0.1, text: 'klingt nach viel …', pos: [0.5, 0.08], size: 46, dark: true },
      { type: 'emphasis', at: r(tMerk), text: 'Merk dir die Zahl!', pos: [0.5, 0.09], size: 40, color: '#c0392b' }],
  }));
  const tBrunn = W('Sie bringt Brunnenwasser'), t130 = W('Über 130'), t1971 = W('1971');
  sc('map', tSpaet, (r) => ({
    camera: { center: [55.0, 24.3], span: 3.2 },
    regions: [{ countries: ['United Arab Emirates'], color: '#efe6d2', opacity: 0.25 }],
    pins: [{ label: 'Al Ain', pos: [55.74, 24.2], at: 0.2, color: 'yellow', labelSize: 40 }, { label: 'Abu Dhabi', pos: [54.37, 24.47], at: 0.4, side: 'left', color: 'yellow', labelSize: 40 }],
    anims: [{ draw: 'mapLines', at: r(tBrunn), p: { lines: [[[55.74, 24.2], [55.4, 24.25], [55.0, 24.3], [54.7, 24.38], [54.37, 24.47]]], dur: 2.4, width: 9, flow: true, color: C.water } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(t130) - 0.1, text: 'eine Wasserleitung', pos: [0.5, 0.14], size: 46, dark: true },
      { type: 'counter', at: r(t130), from: 0, to: 130, dur: 1.4, prefix: 'über ', suffix: ' km', icon: 'none', pos: [0.5, 0.15], size: 62, color: '#1565c0' }],
  }));
  const tSechs = W('Erst sind es sechs'), tSieben = W('sieben'), t1973 = W('Ab 1973');
  sc('map', t1971, (r) => ({
    camera: { center: [55.2, 24.95], span: 4.0 },
    regions: EMIRATES.map(([name, poly, lab], i) => ({ polygon: poly, color: i === 6 ? C.uaeRed : [C.uaeGreen, '#2e7d32', '#43a047', '#1b5e20', '#388e3c', '#2e7d32'][i], opacity: 0.6, at: i === 6 ? r(tSieben) - 0.2 : 0.4 + i * 0.45, pulse: i === 6 })),
    labels: EMIRATES.map(([name, poly, lab], i) => ({ text: name, pos: lab, at: i === 6 ? r(tSieben) : 0.6 + i * 0.45, size: [48, 38, 34, 26, 26, 34, 34][i], color: '#fff' })),
    anims: [{ draw: 'flag', at: 0.2, p: { kind: 'trucial', x: 0.1, y: 0.62, w: 190, pole: true, morphTo: 'uae', morphAt: 1.6 } }],
    overlays: [{ type: 'date', at: 0.1, text: '2. Dezember 1971', size: 34 },
      { type: 'counter', at: r(tSechs) - 0.2, from: 0, to: 6, dur: 0.8, suffix: ' Emirate', icon: 'none', pos: [0.24, 0.8], size: 60 },
      { type: 'keyword', at: r(tSieben), text: '1972: + Ras al-Chaima = 7', pos: [0.3, 0.92], size: 44, color: '#ffd1d1' }],
  }));
  music(t1971 - 0.3, t1973 - 0.2, 'triumph', -38);
  const tGebaut = W('Und jetzt wird richtig'), tAnf80 = W('Anfang der 1980'), tAD = W('In Abu Dhabi', tAnf80), tStaedte = W('Die Städte wachsen');
  sc('stage', t1973, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    layers: [{ draw: 'priceChart', fadeIn: 0, p: { dur: 3.6 } }],
    overlays: [{ type: 'keyword', at: 1.2, text: 'Ölpreis schießt in die Höhe', pos: [0.36, 0.3], size: 46, color: C.danger }],
  }));
  sc('stage', tGebaut, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.72, seed: 3 }, ambience: 'none',
    layers: [{ draw: 'growCity', fadeIn: 0, p: { hz: 0.72, growAt: 0.1, dur: 2.2, from: 0.05 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'jetzt wird gebaut!', pos: [0.5, 0.12], size: 56, dark: true }],
    sfx: [{ at: 0.3, name: 'thunk', gain: -34 }, { at: 0.9, name: 'thunk', gain: -34 }, { at: 1.5, name: 'thunk', gain: -34 }],
  }));
  const PLANTS = [['Abu Dhabi', [54.37, 24.47], tAD], ['Dubai', [55.27, 25.2], W('in Dubai', tAD)], ['Sharjah', [55.4, 25.35], W('in Sharjah', tAD)]];
  sc('map', tAnf80, (r) => ({
    camera: { center: [54.9, 24.95], span: 2.8 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.25 }],
    pins: PLANTS.map(([n, pos, at]) => ({ label: n, pos, at: r(at), color: 'yellow', labelSize: 46, side: n === 'Abu Dhabi' ? undefined : 'left' })),
    anims: PLANTS.map(([n, pos, at]) => ({ draw: 'icon', at: r(at) + 0.15, p: { icon: 'faucet', pos: n === 'Abu Dhabi' ? [pos[0] + 0.05, pos[1] - 0.2] : [pos[0] + 0.22, pos[1] - 0.04], s: 0.9 } })),
    overlays: [{ type: 'date', at: 0.1, text: 'Anfang der 1980er', size: 32 }, { type: 'keyword', at: 0.3, text: 'große Entsalzungswerke gehen ans Netz', pos: [0.5, 0.9], size: 46 }],
  }));
  const tFisch = W('Aus kleinen Fischerdörfern'), tMio = W('Aus ein paar'), tAll = W('Und all diese'), tTag = W('Jeden Tag'), tTaw = W('Heute steht in');
  sc('stage', tStaedte, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.72, seed: 3 }, ambience: 'none',
    props: [{ type: 'anim', draw: 'boat', x: 0.1, y: 0.7, scale: 0.25, until: r(tFisch) + 1.5 }],
    layers: [{ draw: 'growCity', fadeIn: 0, p: { hz: 0.72, growAt: r(tFisch) - 0.2, dur: 4.5, from: 0.02, seed: 9 } }],
    overlays: [{ type: 'keyword', at: 0.3, until: r(tFisch) - 0.1, text: 'Die Städte wachsen …', pos: [0.5, 0.12], size: 48, dark: true },
      { type: 'keyword', at: r(tFisch), until: r(tMio) - 0.1, text: 'vom Fischerdorf zur Metropole', pos: [0.5, 0.12], size: 46, dark: true },
      { type: 'counter', at: r(tMio), from: 40000, to: 9000000, dur: 2.6, suffix: ' Menschen', icon: 'person', pos: [0.5, 0.13], size: 58 }],
    sfx: [{ at: r(tFisch), name: 'rumble', gain: -36 }],
  }));
  bed(tStaedte, tAll, 'city', -38);
  sc('cards', tAll, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { flat: '#eef6fb' }, fn: `(t,A)=>{const X=window.X,C=window.Char;let s='';for(let i=0;i<9;i++){const x=50+(i%3)*100,y=150+Math.floor(i/3)*110;s+='<g transform="translate('+x+','+(y+30)+') scale(.55)">'+X.SMALL.person()+'</g><g transform="translate('+(x+26)+','+(y-20)+') scale('+(0.22*Math.min(1,Math.max(0,(t-0.2-i*0.1)/0.3)))+')">'+X.ICON.drop()+'</g>'}return s}`, caption: 'alle brauchen Wasser', captionSize: 34, captionColor: '#1565c0' }],
    overlays: [{ type: 'keyword', at: r(tTag), text: 'jeden Tag!', pos: [0.5, 0.09], size: 52, color: C.danger }],
  }));
  S._ch4End = tTaw;
}

// ================================================================= KAPITEL 5 – HEUTE
{
  const t0 = W('Heute steht in'), t45 = W('etwa 45'), tGr = W('die größte'), tWas = W('Was heißt das');
  const TAW = [54.70, 24.78];
  sc('map', t0, (r) => ({
    camera: [{ at: 0, center: [54.6, 24.5], span: 2.6 }, { at: r(tGr) - 0.3, center: [54.7, 24.72], span: 1.4, dur: 1.4 }],
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.22 }],
    pins: [{ label: 'Abu Dhabi', pos: [54.37, 24.47], at: 0.2, color: 'yellow', labelSize: 44 }, { label: 'Taweelah', pos: TAW, at: 0.5, color: 'red', labelSize: 50 }],
    anims: [{ draw: 'mapLines', at: r(t45), until: r(tGr) - 0.2, p: { lines: [[[54.37, 24.47], [54.52, 24.62], [54.70, 24.78]]], dur: 1.2, width: 5, color: '#ffffff' } }],
    overlays: [chapterTag('Kapitel 5 · Heute'), { type: 'date', at: 0.1, text: 'heute', size: 30 },
      { type: 'keyword', at: r(t45), until: r(tGr) - 0.2, text: '~45 km nördlich', pos: [0.5, 0.14], size: 46 },
      { type: 'emphasis', at: r(tGr), text: 'größte Umkehrosmose-Anlage der Welt', pos: [0.5, 0.86], size: 38, color: '#c0392b' }],
  }));
  const tDruck = W('Das Meerwasser wird'), tSalz = W('Das Salz bleibt'), tSuess = W('Das Süßwasser kommt'), tSieb = W('Wie ein superfeines'), tVer = W('Und jetzt der versprochene');
  sc('stage', tWas, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    layers: [{ draw: 'membrane', fadeIn: 0.2, p: { pushAt: r(tDruck) + 0.6 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tDruck) - 0.1, text: 'Was heißt das?', pos: [0.5, 0.1], size: 50, dark: true },
      { type: 'keyword', at: r(tDruck), until: r(tSalz) - 0.1, text: 'hoher Druck → hauchdünne Membran', pos: [0.5, 0.1], size: 44, dark: true },
      { type: 'keyword', at: r(tSalz), until: r(tSuess) - 0.1, text: 'Salz bleibt hängen', pos: [0.32, 0.1], size: 46, color: '#6b7680' },
      { type: 'keyword', at: r(tSuess), until: r(tSieb) - 0.1, text: 'Süßwasser kommt durch', pos: [0.72, 0.1], size: 46, color: '#1565c0' },
      { type: 'emphasis', at: r(tSieb), text: 'wie ein Sieb', pos: [0.5, 0.1], size: 40, color: '#1565c0' }],
    sfx: [{ at: r(tDruck) + 0.6, name: 'whoosh', gain: -30 }],
  }));
  const t900 = W('Diese eine Anlage'), tHaus = W('Genug für mehr'), t1962 = W('Die erste Anlage'), t18k = W('Tawela macht also'), tIns = W('Insgesamt sieht');
  sc('stage', tVer, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 6 }, ambience: 'none',
    layers: [{ draw: 'taweelah', fadeIn: 0.2, p: { x: 0.56, y: 0.86, s: 0.82 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(t900) - 0.1, text: 'der versprochene Vergleich', pos: [0.5, 0.12], size: 48, dark: true },
      { type: 'counter', at: r(t900) + 0.3, from: 0, to: 909, dur: 2.2, suffix: ' Mio. Liter/Tag', icon: 'drop', pos: [0.5, 0.13], size: 62, color: '#1565c0' }],
  }));
  sc('cards', tHaus, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;let s='';for(let i=0;i<12;i++){const k=Math.min(1,Math.max(0,(t-i*0.07)/0.25));s+='<g transform="translate('+(50+(i%4)*68)+','+(110+Math.floor(i/4)*100)+') scale('+(0.7*k)+')">'+X.ICON.house()+'</g>'}return s}`, caption: 'über 350.000 Haushalte', captionSize: 36 }],
  }));
  sc('stage', t1962, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 6 }, ambience: 'none',
    layers: [{ draw: 'plant62', fadeIn: 0.1, p: { x: 0.2, y: 0.82, s: 0.36, runAt: -2 } }, { draw: 'taweelah', fadeIn: 0.1, p: { x: 0.68, y: 0.86, s: 0.68 } }],
    overlays: [{ type: 'keyword', at: 0.2, text: '1962: 50.000 Liter', pos: [0.18, 0.3], size: 40, dark: true },
      { type: 'keyword', at: 0.8, text: 'heute: 909 Mio. Liter', pos: [0.66, 0.24], size: 46, color: '#1565c0' },
      { type: 'emphasis', at: r(t18k) + 0.5, text: '18.000× mehr!', pos: [0.5, 0.1], size: 52, color: '#c0392b' }],
  }));
  bed(tVer, tIns, 'sea', -40);
  const tHaelf = W('Knapp die Hälfte'), tLand = W('Aber das geht'), tGut4 = W('Gut 4 von 10'), tRest = W('Und der Rest'), tPark = W('Damit werden'), tDub = W('Und das Wasser, das in Dubai'), tFast = W('das ist fast komplett'), tVerr = W('Jetzt kommt das eigentlich');
  sc('cards', tIns, (r) => ({
    color: '#efe5d0', cardH: 0.66,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, draw: 'shareCard', p: { at: [0.6, 1e4, 1e4] }, caption: 'Wasser in den VAE', captionSize: 34 }],
    overlays: [{ type: 'keyword', at: r(tHaelf), text: 'knapp die Hälfte: Grundwasser', pos: [0.5, 0.07], size: 42, dark: true }],
  }));
  sc('stage', tLand, (r) => ({
    bg: { sky: 'day', ground: 'grass', backdrop: 'none', horizon: 0.6, seed: 4 }, ambience: 'none',
    props: [0.1, 0.3, 0.5, 0.7, 0.9].map((x, i) => ({ type: 'anim', draw: 'beast', kind: 'palm', x, y: 0.62 + (i % 2) * 0.03, scale: 0.75 })).concat([{ type: 'svg', x: 0.2, y: 0.9, scale: 1.8, svg: '' }]),
    layers: [{ draw: 'sprinklers', fadeIn: 0, p: { n: 5, y: 0.86 } }, { draw: 'icon', at: 0.3, p: { icon: 'tractor', x: 0.84, y: 0.82, s: 1.8 } }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'fast alles für die Landwirtschaft', pos: [0.5, 0.12], size: 46, dark: true }],
  }));
  sc('cards', tGut4, (r) => ({
    color: '#efe5d0', cardH: 0.66,
    cards: [{ at: 0, bg: { flat: '#fbf6ea' }, draw: 'shareCard', p: { at: [-5, 0.3, r(tRest)] }, caption: 'Wasser in den VAE', captionSize: 34 }],
    overlays: [{ type: 'keyword', at: 0.3, until: r(tRest) - 0.1, text: 'gut 4 von 10 Litern: aus dem Meer', pos: [0.5, 0.07], size: 42, color: '#1565c0' },
      { type: 'keyword', at: r(tRest), text: 'Rest: aufbereitetes Abwasser', pos: [0.5, 0.07], size: 42, color: '#2e7d32' }],
  }));
  sc('stage', tPark, (r) => ({
    bg: { sky: 'day', ground: 'grass', backdrop: 'city', horizon: 0.62, seed: 7 }, ambience: 'none',
    props: [{ type: 'anim', draw: 'beast', kind: 'acacia', x: 0.12, y: 0.7, scale: 0.8 }, { type: 'anim', draw: 'beast', kind: 'palm', x: 0.88, y: 0.7, scale: 0.8 }],
    layers: [{ draw: 'sprinklers', fadeIn: 0, p: { n: 3, y: 0.88 } }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'Parks & Grünstreifen', pos: [0.5, 0.12], size: 48, color: '#2e7d32' }],
  }));
  sc('stage', tDub, (r) => ({
    bg: { flat: '#f3ead8' }, ambience: 'none',
    layers: [{ draw: 'sink', fadeIn: 0, p: { x: 0.62, y: 0.72, s: 1.2, fillAt: 0.6 } }],
    actors: [{ id: 'emirati', x: 0.3, y: 0.96, scale: 1.1, pose: 'point', look: 6, expr: 'neutral', poses: [{ at: r(tFast), pose: 'present', expr: 'happy' }] }],
    overlays: [{ type: 'name', at: 0.3, title: 'Dubai', sub: 'Wasser aus dem Hahn', pos: [0.62, 0.12], size: 40 },
      { type: 'emphasis', at: r(tFast), text: 'entsalztes Meerwasser', pos: [0.62, 0.3], size: 40, color: '#1565c0' }],
    sfx: [{ at: 0.6, name: 'splash', gain: -32 }],
  }));
  const tObw = W('Obwohl das Land'), tGroe = W('gehören die Menschen'), tOft = W('Oft wird die Zahl'), t550 = W('Rund 550'), tDE = W('In Deutschland sind'), t4x = W('Also mehr als viermal'), tMit = W('Mitten in der Wüste'), tKl = W('Klingt erstmal');
  sc('map', tVerr, (r) => ({
    camera: [{ at: 0, center: [54, 24], span: 20 }, { at: r(tGroe) - 0.2, center: [40, 25], span: 120, dur: 1.6 }],
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.6, pulse: true }],
    anims: [{ draw: 'icon', at: r(tGroe) + 1.2, p: { icon: 'faucet', pos: [54.5, 30], s: 1.6 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tObw) - 0.1, text: 'Jetzt wird’s verrückt …', pos: [0.5, 0.14], size: 48 },
      { type: 'keyword', at: r(tObw), until: r(tGroe) - 0.1, text: 'fast kein eigenes Wasser', pos: [0.5, 0.14], size: 46, color: '#ffb3ab' },
      { type: 'emphasis', at: r(tGroe) + 0.3, text: 'unter den größten Wasserverbrauchern der Welt', pos: [0.5, 0.86], size: 36, color: '#c0392b' }],
  }));
  sc('cards', tOft, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: r(t550) - 0.2, bg: { flat: '#eef6fb' }, draw: 'litreCard', p: { l: 550, per: 25, at: 0.2 }, caption: 'VAE: ~550 Liter', captionSize: 34, captionColor: '#c0392b' },
      { at: r(tDE), bg: { flat: '#eef6fb' }, draw: 'litreCard', p: { l: 125, per: 25, at: 0.2 }, caption: 'Deutschland: ~125 Liter', captionSize: 34 }],
    overlays: [{ type: 'keyword', at: 0.1, until: r(t4x) - 0.1, text: 'pro Kopf und Tag', pos: [0.5, 0.06], size: 44, dark: true },
      { type: 'emphasis', at: r(t4x), text: '4× mehr – mitten in der Wüste', pos: [0.5, 0.07], size: 40, color: '#c0392b' }],
  }));
  const tMeer = W('Meer gibt'), tAber = W('Aber ganz so einfach');
  sc('stage', tKl, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 13 }, ambience: 'none',
    actors: [{ id: 'emirati', x: 0.4, y: 0.94, scale: 1.05, pose: 'cheer', expr: 'happy', look: 6, poses: [{ at: r(tMeer), pose: 'point', expr: 'happy' }] }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tMeer) - 0.1, text: 'die perfekte Lösung?', pos: [0.5, 0.12], size: 50, dark: true },
      { type: 'keyword', at: r(tMeer), text: 'Meer gibt’s ja genug!', pos: [0.7, 0.3], size: 48, color: '#1565c0' }],
  }));
  bed(tKl, tAber, 'sea', -38);
  S._ch5End = tAber;
}

// ================================================================= KAPITEL 6 – DER HAKEN
const PROB = [
  ['Energie', `(t,A)=>{const X=window.X;return '<g transform="translate(105,190) scale(1.2)">'+X.ICON.flame()+'</g><g transform="translate(205,200) scale(1.1)">'+X.ICON.pylon()+'</g>'}`],
  ['Salz', `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.9)">'+X.ICON.salt()+'</g>'}`],
  ['Grundwasser', `(t,A)=>{const k=Math.min(1,t/2);return '<rect x="20" y="110" width="260" height="210" fill="#b8875a" stroke="#3a2a20" stroke-width="3"/><rect x="20" y="'+(210+50*k)+'" width="260" height="'+(80-50*k)+'" fill="#2e9bf0"/><path d="M150,130V'+(190+50*k)+'" stroke="#e0483e" stroke-width="12"/><path d="M128,'+(176+50*k)+'L150,'+(204+50*k)+'L172,'+(176+50*k)+'" stroke="#e0483e" stroke-width="12" fill="none"/>'}`],
  ['Verwundbar', `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.9)">'+X.ICON.warning()+'</g>'}`],
];
const probCards = (idx, r, openAt) => PROB.map(([cap, fn], i) => (i < idx
  ? { at: 0, bg: { flat: '#fbf6ea' }, fn, caption: cap, captionSize: 30, number: i + 1, dim: 0 }
  : i === idx
    ? { at: openAt, bg: { flat: '#fbf6ea' }, fn, caption: cap, captionSize: 32, captionColor: '#c0392b', number: i + 1 }
    : { at: 0, bg: { flat: '#e6dcc8' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.3)">'+X.ICON.question()+'</g>'}`, caption: '?', captionSize: 30, number: i + 1 }));
{
  const tAber = S._ch5End, tProb = W('Da gibt es ein paar'), t1 = W('Erstens'), tEn = W('Entsalzung frisst'), tGas = W('Und die kamen'), tImp = W('Die Emirate haben irgendwann'), tGrund = W('Und ein wichtiger Grund'), tStrom = W('Strom und Wasser'), t2 = W('Zweitens');
  sc('cards', tAber, (r) => ({
    color: '#efe5d0', cardH: 0.5, cards: probCards(0, r, r(t1)),
    overlays: [chapterTag('Kapitel 6 · Der Haken'), { type: 'keyword', at: 0.2, until: r(t1) - 0.1, text: 'Aber ganz so einfach ist es nicht …', pos: [0.5, 0.08], size: 44, dark: true }],
  }));
  sc('stage', tEn, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 6 }, ambience: 'none',
    layers: [{ draw: 'taweelah', fadeIn: 0, p: { x: 0.42, y: 0.86, s: 0.72, flame: r(tGas), pylons: 0.4 } }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'frisst Unmengen Energie', pos: [0.5, 0.1], size: 50, color: C.danger },
      { type: 'keyword', at: r(tGas) + 0.2, text: 'Energie aus Gas', pos: [0.24, 0.24], size: 40, dark: true }],
    sfx: [{ at: r(tGas), name: 'fire', gain: -34 }],
  }));
  sc('map', tImp, (r) => ({
    camera: { center: [53.5, 25.5], span: 12 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.45 }, { countries: ['Qatar'], color: '#8d1b3d', opacity: 0.35, at: 1.6, label: 'Katar', labelAt: [51.2, 25.4], size: 30 }],
    arrows: [{ path: [[54.5, 24.6], [57.5, 25.6], [60.5, 25.0]], color: 'red', at: 0.2, until: 1.6, width: 14 }, { path: [[51.6, 25.6], [53.0, 25.0], [54.3, 24.5]], color: 'blue', at: 1.8, width: 16 }],
    anims: [{ draw: 'icon', at: 0.2, until: 1.6, p: { icon: 'gas', pos: [59.0, 24.4], s: 1.1 } }, { draw: 'icon', at: 1.8, p: { icon: 'gas', pos: [52.4, 24.4], s: 1.1 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: 1.6, text: 'Gas-Export →', pos: [0.5, 0.14], size: 50 },
      { type: 'emphasis', at: 1.8, text: 'mehr Gas importiert als exportiert', pos: [0.5, 0.86], size: 38, color: '#c0392b' }],
  }));
  sc('stage', tStrom, (r) => ({
    bg: { sky: 'night', horizon: 0.64, ground: 'stone' }, ambience: 'none',
    bgLayers: [{ draw: 'dubai', p: DUBAI() }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'Strom & Wasser für die Städte', pos: [0.5, 0.14], size: 48 }],
  }));
  bed(tStrom, t2, 'city', -40);
  const tSole = W('Übrig bleibt'), tSohle = W('Die Sohle'), tZur = W('Und die wird zurück'), tGolf = W('Der persische Golf'), tTausch = W('Das Wasser tauscht'), tSalzig = W('Der Golf ist sowieso'), tMehr = W('Und jetzt kommt noch mehr'), tFisch = W('Für Fische und Korallen'), t3 = W('Drittens');
  sc('cards', t2, (r) => ({ color: '#efe5d0', cardH: 0.5, cards: probCards(1, r, 0.3) }));
  sc('stage', tSole, (r) => ({
    bg: { sky: 'day', ground: 'sand', backdrop: 'sea', horizon: 0.56, seed: 6 }, ambience: 'none',
    camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.6] }, { at: r(tZur) - 0.35, zoom: 1.35, focus: [0.7, 0.78], dur: 1.2 }] },
    layers: [{ draw: 'taweelah', fadeIn: 0, p: { x: 0.36, y: 0.8, s: 0.62, outfall: { at: r(tZur) } } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tSohle) - 0.1, text: 'superkonzentrierte Salzbrühe', pos: [0.5, 0.1], size: 46, dark: true },
      { type: 'name', at: r(tSohle), title: 'Sole', sub: 'sehr salziges Restwasser', pos: [0.5, 0.12], size: 46 }],
  }));
  const HORMUZ = [[55.8, 26.9], [56.6, 27.0], [57.0, 26.0], [56.3, 25.6], [55.9, 26.2]];
  sc('map', tGolf, (r) => ({
    camera: { center: [53.5, 26.5], span: 16 },
    regions: [{ polygon: HORMUZ, color: 'red', opacity: 0.5, overSea: true, at: r(tTausch), pulse: true, label: 'Straße von Hormus', labelAt: [58.6, 26.9], size: 28 }],
    labels: [{ text: 'Persischer Golf', pos: [51.0, 27.6], at: 0.3, size: 40, color: '#d4f0ff' }, { text: 'Ozean', pos: [61.0, 23.5], at: r(tTausch), size: 34, color: '#d4f0ff' }],
    arrows: [{ path: [[58.5, 24.8], [57.4, 25.7], [56.5, 26.4]], color: 'blue', at: r(tTausch) + 0.4, width: 8 }],
    anims: [{ draw: 'mapBlobs', at: r(tMehr), p: { blobs: [{ c: [54.6, 24.9], rx: 0.45, ry: 0.32, color: '#f2f4f6' }, { c: [55.3, 25.45], rx: 0.4, ry: 0.28, color: '#f2f4f6' }, { c: [52.6, 24.6], rx: 0.4, ry: 0.28, color: '#f2f4f6' }, { c: [50.3, 26.5], rx: 0.45, ry: 0.32, color: '#f2f4f6' }, { c: [49.9, 27.2], rx: 0.35, ry: 0.24, color: '#f2f4f6' }, { c: [51.6, 25.6], rx: 0.35, ry: 0.24, color: '#f2f4f6' }] } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tTausch) - 0.1, text: 'fast ein geschlossenes Meer', pos: [0.5, 0.12], size: 46 },
      { type: 'keyword', at: r(tTausch), until: r(tSalzig) - 0.1, text: 'Austausch nur ganz langsam', pos: [0.5, 0.12], size: 46 },
      { type: 'keyword', at: r(tSalzig), until: r(tMehr) - 0.1, text: 'schon sehr salzig', pos: [0.5, 0.12], size: 46, color: '#f2f4f6' },
      { type: 'emphasis', at: r(tMehr) + 0.2, text: '+ noch mehr Sole', pos: [0.5, 0.12], size: 40, color: '#c0392b' }],
  }));
  sc('stage', tFisch, (r) => ({
    bg: { flat: '#2a78b8' }, ambience: 'none',
    props: [{ type: 'anim', draw: 'beast', kind: 'coral', bleach: true, x: 0.3, y: 0.95, scale: 1.4 }, { type: 'anim', draw: 'beast', kind: 'coral', bleach: true, x: 0.8, y: 0.97, scale: 1.1 },
      { type: 'anim', draw: 'beast', kind: 'fish', sad: true, x: 0.55, y: 0.45, scale: 1.4, moveX: -0.02 }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'schlecht für Fische & Korallen', pos: [0.5, 0.12], size: 46, color: '#ffb3ab' }],
  }));
  bed(tSole, t3, 'sea', -40);
  const tGW = W('Das Grundwasser', t3), tErin = W('Du erinnerst'), tAlt = W('Das alte Wasser'), tAb = W('Das wird viel schneller'), tSinkt = W('Der Grundwasserspiegel'), tSalz2 = W('Und das Wasser wird immer'), tFor = W('Manche Forscher'), tJahr = W('dass es in ein paar'), tWeg = W('Und was einmal weg'), tReg = W('Dafür regnet es'), t4 = W('Und viertens');
  sc('cards', t3, (r) => ({ color: '#efe5d0', cardH: 0.5, cards: probCards(2, r, 0.3) }));
  sc('map', tErin, (r) => ({
    camera: { center: [48, 22], span: 30 },
    regions: [{ polygon: GREEN_AR, color: 'green', opacity: 0.55 }],
    grade: [{ at: 0, sepia: 0.45, dur: 0.1 }],
    overlays: [{ type: 'date', at: 0.1, text: 'vor 9.000 Jahren', size: 28 }, { type: 'keyword', at: 0.2, text: 'das alte Wasser aus dem grünen Arabien', pos: [0.5, 0.14], size: 42 }],
  }));
  sc('stage', tAb, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.62, aqBot: 0.88, thin: { at: 0.6, dur: r(tFor) - 1, to: 0.3 }, salty: { at: r(tSalz2), dur: 1.6 }, pumps: [{ x: 0.25, at: 0.1 }, { x: 0.5, at: 0.3 }, { x: 0.75, at: 0.5 }] } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tSinkt) - 0.1, text: 'schneller abgepumpt als neues nachkommt', pos: [0.5, 0.1], size: 42, dark: true },
      { type: 'emphasis', at: r(tSinkt), until: r(tSalz2) - 0.1, text: 'Grundwasserspiegel sinkt ↓', pos: [0.5, 0.1], size: 40, color: '#c0392b' },
      { type: 'keyword', at: r(tSalz2), text: 'immer salziger', pos: [0.5, 0.1], size: 48, color: '#eef1f4' }],
    sfx: [{ at: 0.2, name: 'rumble', gain: -38 }],
  }));
  sc('cards', tFor, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, actor: { spec: { skin: 'fair', hair: 'balding', hairColor: 'grey', mustache: 'thin', garment: 'coat', color: '#ffffff', trousers: '#4a5a6a', shoes: '#3a2a20' }, pose: 'point', expr: 'worried' }, caption: 'Forscher warnen', captionSize: 32, captionColor: '#c0392b' },
      { at: r(tJahr), bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,180) scale(1.6)">'+X.ICON.clock()+'</g>'}`, caption: 'in ein paar Jahrzehnten aufgebraucht?', captionSize: 26 }],
  }));
  sc('stage', tWeg, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.84, aqBot: 0.88, salty: { at: -5, dur: 0.1 } } }, { draw: 'icon', at: r(tReg), p: { icon: 'raincloud', x: 0.5, y: 0.2, s: 1.0 } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tReg) - 0.1, text: 'was weg ist, kommt nicht so schnell wieder', pos: [0.5, 0.1], size: 42, dark: true },
      { type: 'keyword', at: r(tReg), text: 'viel zu wenig Regen', pos: [0.5, 0.34], size: 44, color: C.danger }],
  }));
  bed(tAb, t4, 'wind', -40);
  const tTrink = W('Wenn fast das ganze'), tGef = W('an der Küste kommt'), tPest = W('Eine Ölpest'), tAlg = W('eine Algenblüte'), tKon = W('oder ein Konflikt'), tEng = W('und plötzlich'), tDesw = W('Deswegen hat Abu Dhabi'), tUnter = W('und dort unter der Erde'), tNot = W('Als Notreserve'), tAlso = W('Also, was machen');
  sc('cards', t4, (r) => ({ color: '#efe5d0', cardH: 0.5, cards: probCards(3, r, 0.3) }));
  const COAST = [['Abu Dhabi', [54.37, 24.47]], ['Taweelah', [54.70, 24.78]], ['Dubai', [55.27, 25.2]], ['Sharjah', [55.4, 25.35]], ['Fudschaira', [56.33, 25.12]]];
  sc('map', tGef - 0.6, (r) => ({
    camera: { center: [55.0, 25.0], span: 4.2 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.2 }],
    pins: COAST.map(([n, pos], i) => ({ pos, at: 0.1 + i * 0.12, color: 'yellow' })),
    anims: [{ draw: 'icon', at: r(tPest), p: { icon: 'oilslick', pos: [54.4, 25.15], s: 1.8 } }, { draw: 'icon', at: r(tAlg), p: { icon: 'algae', pos: [55.2, 25.75], s: 1.5 } }, { draw: 'icon', at: r(tKon), p: { icon: 'warning', pos: [56.4, 26.2], s: 1.4, pulse: true } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tPest) - 0.1, text: 'Trinkwasser aus wenigen Anlagen an der Küste', pos: [0.5, 0.14], size: 40 },
      { type: 'keyword', at: r(tPest), until: r(tAlg) - 0.05, text: 'Ölpest', pos: [0.5, 0.14], size: 50 }, { type: 'keyword', at: r(tAlg), until: r(tKon) - 0.05, text: 'Algenblüte', pos: [0.5, 0.14], size: 50, color: '#ffb3ab' },
      { type: 'keyword', at: r(tKon), text: 'Konflikt', pos: [0.5, 0.14], size: 50, color: '#ffd166' }],
  }));
  sc('stage', tEng, (r) => ({
    bg: { flat: '#f3ead8' }, ambience: 'none',
    layers: [{ draw: 'sink', fadeIn: 0, p: { x: 0.62, y: 0.72, s: 1.2, fillAt: 99 } }],
    actors: [{ id: 'emirati', x: 0.3, y: 0.96, scale: 1.1, pose: 'worry', look: 6, expr: 'worried', mouth: 'frown' }],
    grade: [{ at: 0.2, sat: 0.5, bright: 0.85, dur: 0.8 }],
    overlays: [{ type: 'emphasis', at: 0.3, text: 'plötzlich wird es eng', pos: [0.5, 0.14], size: 44, color: '#c0392b' }],
  }));
  sc('map', tDesw, (r) => ({
    camera: { center: [54.2, 23.7], span: 4.0 },
    regions: [{ countries: ['United Arab Emirates'], color: C.uaeGreen, opacity: 0.2 }, { polygon: [[53.3, 23.25], [54.0, 23.3], [54.1, 22.95], [53.4, 22.9]], color: 'blue', opacity: 0.55, at: 1.4, pulse: true }],
    pins: [{ label: 'Abu Dhabi', pos: [54.37, 24.47], at: 0.1, color: 'yellow', labelSize: 40 }, { label: 'Liwa', pos: [53.75, 23.12], at: 0.4, color: 'gold', labelSize: 40 }],
    anims: [{ draw: 'mapLines', at: 0.3, p: { lines: [[[54.37, 24.47], [54.1, 24.0], [53.9, 23.5], [53.75, 23.15]]], dur: 1.4, width: 9, flow: true, color: C.water } }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'entsalztes Wasser → Wüste', pos: [0.5, 0.14], size: 46 }],
  }));
  sc('stage', tUnter, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.62, aqBot: 0.86, fillAt: 0.6, inject: { at: 0.2, x: [0.3, 0.5, 0.7] }, glow: { at: r(tNot), until: 99 } } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tNot) - 0.1, text: 'unter der Erde gespeichert', pos: [0.5, 0.1], size: 46, dark: true },
      { type: 'name', at: r(tNot), title: 'Notreserve', sub: 'falls es hart auf hart kommt', pos: [0.5, 0.12], size: 50 }],
  }));
  bed(tDesw, tAlso, 'wind', -42);
  S._ch6End = tAlso;
}

// ================================================================= KAPITEL 7 – REGEN AUF BESTELLUNG
Object.assign(S.cast, {
  pilot: { skin: 'tan', hair: 'short', hairColor: 'black', mustache: 'thick', beard: 'stubble', garment: 'shirt', color: '#6b7d4a', sleeve: '#6b7d4a', trousers: '#6b7d4a', shoes: '#2b2b2b', headwear: { type: 'cap', color: '#3d4a2c' }, extra: `<rect x="10" y="-236" width="20" height="12" fill="#ce1126" stroke="#3a2a20" stroke-width="1.5"/>` },
  scientist: { skin: 'fair', hair: 'short', hairColor: 'grey', mustache: 'thin', garment: 'coat', color: '#ffffff', trousers: '#4a5a6a', shoes: '#3a2a20' },
  phoneguy: { skin: 'tan', hair: 'short', hairColor: 'black', beard: 'short', garment: 'shirt', color: '#3f6fb5', sleeve: '#3f6fb5', trousers: '#2b3a4a', shoes: '#2b2b2b', weapon: { type: 'svg', hold: 'phone' } },
});
{
  const t0 = S._ch6End, tHim = W('Sie versuchen den Himmel'), tWort = W('Und zwar wortwörtlich'), tSeit = W('Seit den 1990er'), tFack = find('Salzfackeln', tSeit).s, tIdee = W('Die Idee dahinter'), tGroe = W('Die werden größer'), tFall = W('und fallen dann'), tNenn = W('Das nennt man'), tNat = W('Das nationale Zentrum'), t900 = W('Jedes Jahr sind sie'), t8000 = W('Und eine einzige'), tApr = W('Und dann kommt der 16');
  sc('cards', t0, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,190) scale(1.6)">'+X.ICON.question()+'</g>'}`, caption: 'Was noch?', captionSize: 34 },
      { at: r(tHim), bg: { sky: 'day', horizon: 0.95 }, fn: `(t,A)=>{const X=window.X;return X.cloudSvg(150,170,0.55)+'<path d="M150,300V230" stroke="#3a2a20" stroke-width="10"/><path d="M130,250L150,226L170,250" stroke="#3a2a20" stroke-width="10" fill="none"/>'}`, caption: 'den Himmel anzapfen', captionSize: 32, captionColor: '#1565c0' }],
    overlays: [chapterTag('Kapitel 7 · Regen auf Bestellung'), { type: 'keyword', at: r(tWort), text: 'wortwörtlich!', pos: [0.5, 0.08], size: 50, dark: true }],
  }));
  sc('stage', tSeit, (r) => ({
    bg: { sky: 'day', horizon: 0.98 }, ambience: 'plane',
    layers: [{ draw: 'clouds', fadeIn: 0, p: { list: [[0.15, 0.3, 1.2], [0.55, 0.22, 1.8], [0.9, 0.36, 1.4], [0.35, 0.78, 1.5], [0.8, 0.82, 1.3]] } },
      { draw: 'seedPlane', fadeIn: 0, p: { x0: -0.25, x1: 1.2, y: 0.52, dur: r(tIdee) + 0.5, flareAt: r(tFack) - 0.2, s: 0.9 } }],
    overlays: [{ type: 'date', at: 0.1, text: 'seit den 1990ern', size: 30 }, { type: 'keyword', at: 0.3, until: r(tFack) - 0.1, text: 'kleine Flugzeuge in die Wolken', pos: [0.5, 0.1], size: 46, dark: true },
      { type: 'keyword', at: r(tFack), text: 'Salzfackeln', pos: [0.5, 0.1], size: 54, color: '#e67e22' }],
    sfx: [{ at: r(tFack), name: 'whoosh', gain: -30 }],
  }));
  sc('stage', tIdee, (r) => ({
    bg: { sky: 'day', horizon: 0.98 }, ambience: 'none',
    layers: [{ draw: 'seedDrop', fadeIn: 0, p: { growAt: r(tIdee) + 1.4, fallAt: r(tFall) + 0.4 } }],
    overlays: [{ type: 'keyword', at: r(tGroe), until: r(tFall) - 0.1, text: 'größer & schwerer', pos: [0.5, 0.86], size: 46, dark: true },
      { type: 'keyword', at: r(tFall), until: r(tNenn) - 0.1, text: '… und fällt als Regen', pos: [0.5, 0.86], size: 46, color: '#1565c0' },
      { type: 'name', at: r(tNenn), title: 'Wolkenimpfen', sub: 'englisch: cloud seeding', pos: [0.5, 0.82], size: 52 }],
  }));
  sc('cards', tNat, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { sky: 'day', ground: 'stone', horizon: 0.7 }, actor: { id: 'pilot', pose: 'present', expr: 'happy' }, caption: 'Pilot', captionSize: 32 },
      { at: 1.0, bg: { sky: 'day', horizon: 0.98 }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,210) scale(.5)">'+X.kingAir(t)+'</g>'}`, caption: 'umgebautes Flugzeug', captionSize: 30 }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'Nationales Zentrum für Meteorologie', pos: [0.5, 0.07], size: 40, dark: true }],
  }));
  sc('stage', t900, (r) => ({
    bg: { sky: 'day', horizon: 0.98 }, ambience: 'plane',
    layers: [{ draw: 'clouds', fadeIn: 0, p: { list: [[0.2, 0.7, 1.4], [0.7, 0.8, 1.7], [1.0, 0.62, 1.2]] } }, { draw: 'seedPlane', fadeIn: 0, p: { x0: 0.6, x1: 0.62, y: 0.4, dur: 99, s: 1.1 } }],
    overlays: [{ type: 'counter', at: 0.2, from: 0, to: 900, dur: 1.6, prefix: '', suffix: '+ Flugstunden/Jahr', icon: 'none', pos: [0.26, 0.12], size: 56 },
      { type: 'counter', at: r(t8000), from: 0, to: 8000, dur: 1.6, prefix: '~', suffix: ' $ pro Stunde', icon: 'none', pos: [0.26, 0.24], size: 56, color: '#2e7d32' }],
  }));
  // ---------------------------------------------------------- 16. April 2024
  const tPass = W('An diesem Tag passiert'), tCh = W('In Chatham'), t250 = W('über 250'), tZwei = W('Mehr als sonst in zwei'), tStark = W('Es ist der stärkste'), t1949 = find('1949', tStark).s, tDub = W('Dubai steht unter'), tAuto = W('Autos schwimmen'), tFlug = W('am Flughafen'), tTote = W('Und es gibt sogar'), tNet = W('Im Internet heißt'), tFach = W('Viele Fachleute'), tGolf = W('über der ganzen Golfregion'), tKlein = W('kann man mit ein paar'), tSys = W('Dahinter steckte'), tKlima = W('Und wahrscheinlich auch'), tWarm = W('Denn wärmere Luft'), tSchl = W('Und das kommt dann'), tPoin = W('Und jetzt die bittere');
  sc('stage', tApr, (r) => ({
    bg: { sky: 'dusk', ground: 'desert', backdrop: 'dunes', horizon: 0.76, seed: 3 }, ambience: 'none',
    layers: [{ draw: 'clouds', fadeIn: 0.4, p: { dark: true, list: [[0.1, 0.18, 1.6], [0.45, 0.12, 2.2], [0.85, 0.2, 1.8], [0.3, 0.36, 1.4], [0.7, 0.38, 1.6]] } }],
    grade: [{ at: 0, sat: 0.55, bright: 0.75, dur: 1.2 }],
    overlays: [{ type: 'anim', draw: 'bigDate', at: 0.1, until: r(tPass) - 0.1, fadeIn: 0, p: { text: '16. April 2024', y: 0.5, size: 90 } }, { type: 'date', at: r(tPass), text: '16. April 2024', size: 34 }, { type: 'keyword', at: r(tPass), text: 'womit keiner rechnet …', pos: [0.5, 0.6], size: 50 }],
    sfx: [{ at: 0.3, name: 'thunder', gain: -26 }, { at: r(tPass) + 1.2, name: 'thunder', gain: -30 }],
  }));
  const KS = [55.9, 24.3];
  sc('map', tCh, (r) => ({
    camera: [{ at: 0, center: [55.2, 24.6], span: 4 }, { at: 0.8, center: [55.6, 24.4], span: 2.4, dur: 1.4 }],
    regions: [{ countries: ['United Arab Emirates'], color: '#efe6d2', opacity: 0.2 }],
    pins: [{ label: 'Chatm asch-Schakla', pos: KS, at: 0.3, color: 'red', labelSize: 44 }, { label: 'Al Ain', pos: [55.74, 24.2], at: 0.5, side: 'left', color: 'yellow', labelSize: 36 }],
    anims: [{ draw: 'icon', at: 0.6, p: { icon: 'raincloud', pos: [55.9, 24.62], s: 2.2, pulse: true } }],
    overlays: [{ type: 'keyword', at: 0.4, until: r(t250) - 0.1, text: 'weniger als 24 Stunden', pos: [0.5, 0.14], size: 46 },
      { type: 'counter', at: r(t250), from: 0, to: 254.8, decimals: 1, dur: 1.4, suffix: ' mm', icon: 'drop', pos: [0.5, 0.15], size: 70, color: '#8fd6ff' }],
    sfx: [{ at: 0.6, name: 'rain', gain: -32 }],
  }));
  sc('cards', tZwei, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, draw: 'gaugeCard', p: { mm: 200, max: 255, at: 0.2 }, caption: 'sonst: 2 ganze Jahre', captionSize: 30 },
      { at: 0.6, bg: { flat: '#fbf6ea' }, draw: 'gaugeCard', p: { mm: 255, max: 255, at: 0.2 }, caption: 'an 1 Tag: 254,8 mm', captionSize: 30, captionColor: '#c0392b' }],
    overlays: [{ type: 'emphasis', at: r(tStark) + 0.3, text: 'Rekord seit 1949', pos: [0.5, 0.08], size: 44, color: '#c0392b' }],
  }));
  sc('stage', tDub, (r) => ({
    bg: { sky: 'dusk', horizon: 0.64, ground: 'stone' }, ambience: 'rain',
    bgLayers: [{ draw: 'dubai', p: DUBAI({ day: true }) }],
    layers: [{ draw: 'clouds', fadeIn: 0, p: { dark: true, list: [[0.15, 0.1, 1.5], [0.6, 0.06, 2], [0.95, 0.12, 1.5]] } }, { draw: 'flood', fadeIn: 0, p: { riseAt: 0.2 } },
      { draw: 'icon', at: r(tFlug) - 0.1, p: { icon: 'plane', x: 0.8, y: 0.34, s: 1.8 } }, { draw: 'icon', at: r(tFlug) + 0.3, p: { icon: 'x', x: 0.8, y: 0.34, s: 1.5 } }],
    grade: [{ at: 0, sat: 0.7, bright: 0.85, dur: 0.1 }],
    overlays: [{ type: 'keyword', at: 0.3, until: r(tAuto) - 0.1, text: 'Dubai unter Wasser', pos: [0.5, 0.12], size: 52 },
      { type: 'keyword', at: r(tAuto), until: r(tTote) - 0.1, text: 'Autos schwimmen', pos: [0.32, 0.12], size: 48 },
      { type: 'keyword', at: r(tTote), text: 'sogar Todesopfer', pos: [0.5, 0.12], size: 48, color: '#ffb3ab' }],
  }));
  music(tApr - 0.2, tNet, 'tension', -38);
  sc('cards', tNet, (r) => ({
    color: '#efe5d0', cardH: 0.56,
    cards: [{ at: 0.1, bg: { flat: '#e3eef8' }, actor: { id: 'phoneguy', pose: 'point', expr: 'angry', mouth: 'shout' }, caption: 'im Internet', captionSize: 30 }],
    overlays: [{ type: 'emphasis', at: 0.5, text: 'Wolkenimpfen?!', pos: [0.5, 0.08], size: 50, color: '#c0392b' }],
  }));
  sc('stage', tFach, (r) => ({
    bg: { flat: '#e9eef3' }, ambience: 'none',
    layers: [{ draw: 'storm', at: 0.3, p: { x: 0.64, y: 0.42, s: 1.1 } }, { draw: 'seedPlane', at: r(tKlein), p: { x0: 0.5, x1: 0.52, y: 0.7, dur: 99, s: 0.22 } }],
    actors: [{ id: 'scientist', x: 0.2, y: 0.95, scale: 1.05, pose: 'point', look: 6, expr: 'neutral' }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tKlein) - 0.1, text: 'riesiges Unwetter', pos: [0.6, 0.1], size: 48, dark: true },
      { type: 'keyword', at: r(tKlein), text: 'mit ein paar kleinen Flugzeugen? Nein.', pos: [0.6, 0.1], size: 42, color: C.danger }],
  }));
  sc('map', tSys, (r) => ({
    camera: { center: [52, 26], span: 22 },
    anims: [{ draw: 'storm', at: 0.1, p: { x: 0.5, y: 0.45, s: 1.6 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'großes Wettersystem', pos: [0.5, 0.12], size: 50 },
      { type: 'keyword', at: r(tKlima), text: '+ Klimawandel', pos: [0.5, 0.86], size: 50, color: '#ffb3ab' }],
  }));
  sc('stage', tWarm, (r) => ({
    bg: { sky: 'day', ground: 'stone', horizon: 0.82 }, ambience: 'none',
    layers: [{ draw: 'clouds', fadeIn: 0, p: { dark: true, list: [[0.5, 0.25, 2.4]] } }, { draw: 'icon', at: 0.2, p: { icon: 'sun', x: 0.14, y: 0.2, s: 1.4 } }],
    actors: [{ id: 'scientist', x: 0.14, y: 0.98, scale: 0.9, pose: 'present', look: 6 }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'wärmere Luft = mehr Wasser', pos: [0.5, 0.58], size: 48, dark: true },
      { type: 'emphasis', at: r(tSchl), text: 'auf einen Schlag!', pos: [0.5, 0.7], size: 44, color: '#1565c0' }],
    sfx: [{ at: r(tSchl), name: 'rain', gain: -30 }],
  }));
  const tSelbst = W('Selbst so ein'), tAbfl = W('Das meiste Wasser'), tLand = W('landet im Meer'), tIns = W('Ins Grundwasser kommt'), tWarum = W('Also, warum haben');
  sc('cards', tPoin, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: 0.2, bg: { sky: 'day', horizon: 0.95 }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,190) scale(1.6)">'+X.ICON.raincloud()+'</g><g transform="translate(150,200) scale(1.6)">'+(t>1.6?X.ICON.x():'')+'</g>'}`, caption: 'Rekordregen ≠ Lösung', captionSize: 32, captionColor: '#c0392b' }],
    overlays: [{ type: 'keyword', at: 0.2, text: 'die bittere Pointe', pos: [0.5, 0.08], size: 48, dark: true }],
  }));
  sc('stage', tAbfl, (r) => ({
    bg: { sky: 'day', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.7, aqBot: 0.86, sea: { x0: 0.78 }, rain: { at: 0, until: 2.5 }, runoff: { at: 0.4 }, evap: { at: r(tLand) + 0.8 }, seep: { at: r(tIns), dur: 1.5, n: 3 } } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tLand) - 0.1, text: 'fließt einfach ab', pos: [0.4, 0.1], size: 46, dark: true },
      { type: 'keyword', at: r(tLand), until: r(tIns) - 0.1, text: 'ins Meer · verdunstet', pos: [0.4, 0.1], size: 46, dark: true },
      { type: 'emphasis', at: r(tIns), text: 'kaum Grundwasser', pos: [0.4, 0.1], size: 42, color: '#c0392b' }],
  }));
  bed(tAbfl, tWarum, 'wind', -40);
  S._ch7End = tWarum;
}

// ================================================================= FINALE
{
  const t0 = S._ch7End, tGurt = W('Weil sie in einem'), tKaum = W('Weil es kaum regnet'), tVerd = W('Und das Bisschenregen'), tAlt = W('Und weil das alte'), tNeige = W('langsam zur Neige'), tMio = W('Dass hier heute'), tSpr = W('mit Springbrunnen'), tKunst = W('das ist eigentlich'), tOel = W('Möglich gemacht'), tTrinkt = W('Man kann fast sagen'), tReg = W('Die Regierung weiß'), tStrat = W('Mit ihrer Wasserstrategie'), tSenk = W('will sie den Verbrauch'), tWieder = W('mehr Wasser wiederverwenden'), tSchutz = W('und das Grundwasser als'), tOb = W('Ob das klappt'), tKlar = W('Aber eins ist klar'), tWert = W('in der Wüste ist Wasser'), tDas = W('Das wussten schon'), t3000 = W('die vor über 3000'), tVideo = W('Wenn dir das Video'), tAbo = W('dann lass gerne'), tKomm = W('und schreib mir'), tLand = W('welches Land'), tBis = W('Bis zum nächsten');
  const SUM = [
    ['trockener Gürtel', `(t,A)=>{const X=window.X;return '<g transform="translate(150,130) scale(1.2)">'+X.ICON.sun()+'</g>'+[90,150,210].map(x=>'<path d="M'+x+',210V290" stroke="#e0483e" stroke-width="10"/><path d="M'+(x-14)+',276L'+x+',296L'+(x+14)+',276" stroke="#e0483e" stroke-width="10" fill="none"/>').join('')}`],
    ['kaum Regen', `(t,A)=>{const X=window.X;return '<g transform="translate(150,170) scale(1.5)">'+X.ICON.raincloud()+'</g><g transform="translate(150,170) scale(1.2)">'+X.ICON.x()+'</g>'}`],
    ['altes Wasser geht zur Neige', `(t,A)=>{const k=Math.min(1,t/2);return '<rect x="20" y="110" width="260" height="210" fill="#b8875a" stroke="#3a2a20" stroke-width="3"/><rect x="20" y="'+(210+80*k)+'" width="260" height="'+(110-80*k)+'" fill="#2e9bf0"/>'}`],
  ];
  sc('cards', t0, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: r(tGurt), bg: { flat: '#fbf6ea' }, fn: SUM[0][1], caption: SUM[0][0], captionSize: 30, number: 1 }, { at: r(tKaum), bg: { flat: '#fbf6ea' }, fn: SUM[1][1], caption: SUM[1][0], captionSize: 30, number: 2 }],
    overlays: [chapterTag('Finale'), { type: 'keyword', at: 0.2, until: r(tGurt) - 0.1, text: 'Warum haben die Emirate kein Wasser?', pos: [0.5, 0.45], size: 64, dark: true },
      { type: 'keyword', at: r(tVerd), text: '… und verdunstet sofort', pos: [0.5, 0.94], size: 40, color: C.danger }],
  }));
  sc('stage', tAlt, (r) => ({
    bg: { sky: 'desert', ground: 'desert', horizon: 0.42 }, ambience: 'none',
    layers: [{ draw: 'section', fadeIn: 0, p: { surf: 0.42, aqTop: 0.62, aqBot: 0.88, thin: { at: 0.4, dur: 4, to: 0.15 }, glow: { at: 0, until: 2 } } }],
    overlays: [{ type: 'keyword', at: 0.2, until: r(tNeige) - 0.1, text: 'das alte Wasser aus der grünen Zeit', pos: [0.5, 0.1], size: 44, dark: true }],
  }));
  sc('cards', tNeige, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: SUM.map(([cap, fn], i) => ({ at: i === 2 ? 0.1 : 0, bg: { flat: '#fbf6ea' }, fn, caption: cap, captionSize: 28, number: i + 1, captionColor: i === 2 ? '#c0392b' : undefined })),
  }));
  sc('stage', tMio, (r) => ({
    bg: { sky: 'night', horizon: 0.64, ground: 'stone' }, ambience: 'none',
    bgLayers: [{ draw: 'dubai', p: DUBAI() }],
    layers: [{ draw: 'fountains', p: { hz: 0.64, burstAt: r(tSpr) - 0.2, stopAt: 999 }, fadeIn: 0 }, { draw: 'sparkles', at: r(tKunst), p: { n: 22, seed: 5 } }],
    camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.6] }, { at: r(tSpr) - 0.35, zoom: 1.35, focus: [0.52, 0.7], dur: 1.0 }, { at: r(tKunst) - 0.35, zoom: 1.0, focus: [0.5, 0.6], dur: 1.0 }] },
    overlays: [{ type: 'keyword', at: 0.2, until: r(tSpr) - 0.1, text: 'trotzdem: Millionen Menschen', pos: [0.5, 0.14], size: 46 },
      { type: 'keyword', at: r(tSpr), until: r(tKunst) - 0.1, text: 'Springbrunnen · Pools · Parks', pos: [0.5, 0.14], size: 46, color: C.waterL },
      { type: 'keyword', at: r(tKunst), text: 'ein Kunststück', pos: [0.5, 0.14], size: 54, color: '#ffd166' }],
  }));
  sc('cards', tOel, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: 0.1, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>'<g transform="translate(150,200)"><rect x="-50" y="-70" width="100" height="140" rx="12" fill="#2b2b2b" stroke="#3a2a20" stroke-width="4"/><path d="M-50,-24H50M-50,24H50" stroke="#555" stroke-width="7"/></g>'`, caption: 'Öl', captionSize: 34 },
      { at: 0.7, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.8)">'+X.ICON.money()+'</g>'}`, caption: 'Geld', captionSize: 34 },
      { at: 1.3, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.8)">'+X.ICON.faucet()+'</g>'}`, caption: 'Technik', captionSize: 34 }],
  }));
  sc('stage', tTrinkt, (r) => ({
    bg: { sky: 'night', horizon: 0.64, ground: 'stone' }, ambience: 'none',
    bgLayers: [{ draw: 'dubai', p: DUBAI() }],
    layers: [{ draw: 'fountains', p: { hz: 0.64, burstAt: -1, stopAt: 999 }, fadeIn: 0 }, { draw: 'seaPipe', fadeIn: 0, p: { flowAt: 0.1 } }],
    overlays: [{ type: 'emphasis', at: 0.8, text: 'Dieses Land trinkt das Meer.', pos: [0.5, 0.16], size: 56, color: '#1565c0' }],
  }));
  bed(tMio, tReg, 'city', -36);
  music(tMio - 0.2, tReg, 'triumph', -40);
  sc('stage', tReg, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    actors: [{ id: 'emirati', x: 0.32, y: 0.95, scale: 1.1, pose: 'think', look: 6, expr: 'worried' }],
    layers: [{ draw: 'icon', at: 0.3, p: { icon: 'clock', x: 0.68, y: 0.5, s: 2.4 } }],
    overlays: [{ type: 'keyword', at: 0.3, text: 'so nicht ewig', pos: [0.68, 0.2], size: 52, color: C.danger }],
  }));
  sc('cards', tStrat, (r) => ({
    color: '#efe5d0', cardH: 0.5,
    cards: [{ at: r(tSenk), bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,190) scale(1.5)">'+X.ICON.drop()+'</g><path d="M230,130V250" stroke="#e0483e" stroke-width="12"/><path d="M210,230L230,256L250,230" stroke="#e0483e" stroke-width="12" fill="none"/>'}`, caption: 'Verbrauch senken', captionSize: 30, number: 1 },
      { at: r(tWieder), bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.8) rotate('+(t*40)+')">'+X.ICON.recycle()+'</g>'}`, caption: 'wiederverwenden', captionSize: 30, number: 2 },
      { at: r(tSchutz), bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,200) scale(1.8)">'+X.ICON.shield()+'</g>'}`, caption: 'Grundwasser = Notreserve', captionSize: 28, number: 3 }],
    overlays: [{ type: 'anim', draw: 'icon', at: 0.1, until: r(tSenk) - 0.1, p: { icon: 'target', x: 0.5, y: 0.5, s: 2.6 } },
      { type: 'keyword', at: 0.2, text: 'Wasserstrategie 2036', pos: [0.5, 0.08], size: 52, color: C.uaeGreen }],
  }));
  sc('cards', tOb, (r) => ({
    color: '#efe5d0', cardH: 0.52,
    cards: [{ at: 0.05, bg: { flat: '#fbf6ea' }, actor: { id: 'emirati', pose: 'think', expr: 'neutral' }, caption: 'Ob das klappt?', captionSize: 34 },
      { at: 0.5, bg: { flat: '#fbf6ea' }, fn: `(t,A)=>{const X=window.X;return '<g transform="translate(150,190) scale(1.8)">'+X.ICON.question()+'</g>'}`, caption: 'das wird sich zeigen', captionSize: 30 }],
  }));
  sc('stage', tKlar, (r) => ({
    bg: { sky: 'desert', ground: 'grass', backdrop: 'dunes', horizon: 0.62, seed: 5 }, ambience: 'none',
    props: [0.05, 0.16, 0.27, 0.38].map((x, i) => ({ type: 'anim', draw: 'beast', kind: 'palm', x, y: 0.66 + (i % 2) * 0.04, scale: 0.85 + (i % 2) * 0.15 })),
    layers: [{ draw: 'taweelah', fadeIn: 0, p: { x: 0.78, y: 0.64, s: 0.38 } }, { draw: 'channel', fadeIn: 0, front: true, p: { y: 0.88 } }],
    actors: [{ id: 'oldman', x: 0.48, y: 0.97, pose: 'present', look: 6, expr: 'happy', scale: 0.95 }],
    camera: { keys: [{ at: 0, zoom: 1.08, focus: [0.4, 0.6] }, { at: 1, zoom: 1.0, focus: [0.5, 0.6], dur: 6 }] },
    overlays: [{ type: 'emphasis', at: r(tWert), until: r(tDas) + 0.3, text: 'In der Wüste ist Wasser wertvoller als Öl.', pos: [0.5, 0.12], size: 46, color: '#1565c0' },
      { type: 'keyword', at: r(t3000), text: 'Falaj: über 3.000 Jahre alt', pos: [0.3, 0.3], size: 42, dark: true },
      { type: 'keyword', at: r(t3000) + 0.6, text: 'Taweelah: heute', pos: [0.78, 0.3], size: 42, dark: true }],
  }));
  music(tKlar, tBis + 2, 'oriental', -40);
  sc('stage', tVideo, (r) => ({
    bg: { flat: '#efe5d0' }, ambience: 'none',
    layers: [{ draw: 'subscribe', fadeIn: 0, p: { clickAt: r(tAbo) + 0.6, commentAt: r(tKomm) } }],
    overlays: [{ type: 'keyword', at: r(tLand), text: 'Welches Land als Nächstes?', pos: [0.5, 0.78], size: 50, dark: true }],
    grade: [{ at: r(tBis) + 0.6, bright: 0.0, dur: 1.4 }],
    sfx: [{ at: r(tAbo) + 0.6, name: 'pop', gain: -26 }, { at: r(tKomm), name: 'pop', gain: -30 }],
  }));
}

// ================================================================= write
const upto = process.argv.includes('--upto') ? +process.argv[process.argv.indexOf('--upto') + 1] : null;
fs.writeFileSync(path.join(DIR, 'script.json'), JSON.stringify(S, null, 1));
console.log(`scenes: ${S.scenes.length}, last start ${S.scenes[S.scenes.length - 1].start}s, end ${tEnd.toFixed(2)}s`);
