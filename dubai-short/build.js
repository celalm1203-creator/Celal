#!/usr/bin/env node
/* Builds script.json for the Short "Dubai hat keinen einzigen Fluss" (vertical, ~27 s).
   Timing: speech segments from the recording's pauses (ffmpeg silencedetect), words spread inside
   each segment by letter count. Renderer + drawing engine: ../emirate-wasser/tools, extra drawings: short.js
   node build.js   ->  script.json */
const fs = require('fs'), path = require('path');
const DIR = __dirname;

// ---------------------------------------------------------------- speech segments (seconds in voice.mp3)
const SEGS = [
  [0.13, 1.52, 'Dubai hat keinen einzigen Fluss.'],
  [1.88, 2.33, 'Trotzdem:'],
  [2.65, 3.0, 'Pools,'],
  [3.28, 3.97, 'Springbrunnen,'],
  [4.35, 5.26, 'sogar eine Skihalle'],
  [5.5, 6.43, 'mitten in der Wüste.'],
  [6.73, 8.1, 'Woher kriegen die Menschen ihr Wasser?'],
  [8.54, 9.22, 'Aus dem Meer!'],
  [9.87, 12.14, 'Riesige Anlagen an der Küste holen das Salz raus.'],
  [12.52, 15.0, 'Fast jeder Tropfen aus dem Wasserhahn war vorher Meerwasser.'],
  [15.4, 16.43, 'Aber das hat einen Haken:'],
  [16.62, 19.06, 'Die salzige Restbrühe wird zurück ins Meer gepumpt.'],
  [19.38, 20.94, 'Das schadet Fischen und Korallen.'],
  [21.36, 22.43, 'Dubai trinkt das Meer –'],
  [22.74, 24.15, 'und das Meer zahlt den Preis.'],
];
const norm = (x) => x.toLowerCase().replace(/[^a-z0-9äöüß]/g, '');
const WORDS = [];
for (const [s, e, text] of SEGS) {
  const ws = text.split(/\s+/).filter((w) => norm(w));
  const wt = ws.map((w) => norm(w).length + 1.6 + (/[,:;]$/.test(w) ? 1.5 : 0));
  const tot = wt.reduce((a, b) => a + b, 0);
  let acc = 0;
  ws.forEach((w, i) => { const ws0 = s + (acc / tot) * (e - s); acc += wt[i]; WORDS.push({ s: +ws0.toFixed(2), e: +(s + (acc / tot) * (e - s)).toFixed(2), w: norm(w), seg: e }); });
}
let CUR = 0;
function W(phrase, from) { // start time of a phrase at/after `from`
  const toks = phrase.split(/\s+/).map(norm).filter(Boolean), f = from != null ? from : CUR;
  for (let i = 0; i < WORDS.length; i++) {
    if (WORDS[i].s < f - 0.05) continue;
    if (toks.every((t, k) => WORDS[i + k] && WORDS[i + k].w.startsWith(t))) { CUR = WORDS[i].s; return WORDS[i].s; }
  }
  throw new Error('phrase not found: ' + phrase);
}

// ---------------------------------------------------------------- subtitles: 1-4 words per line, *word* = highlighted
const CAP = [
  'Dubai hat', 'keinen einzigen *Fluss.', '*Trotzdem:', '*Pools,', '*Springbrunnen,', 'sogar eine *Skihalle', 'mitten in der *Wüste.',
  'Woher kriegen', 'die Menschen', 'ihr *Wasser?', 'Aus dem *Meer!', 'Riesige Anlagen', 'an der Küste', 'holen das *Salz raus.',
  'Fast jeder Tropfen', 'aus dem *Wasserhahn', 'war vorher *Meerwasser.', 'Aber das hat', 'einen *Haken:',
  'Die salzige *Restbrühe', 'wird zurück', 'ins *Meer gepumpt.', 'Das schadet', '*Fischen und *Korallen.',
  'Dubai *trinkt das *Meer –', 'und das Meer', 'zahlt den *Preis.',
];
const CHUNKS = []; { let wi = 0;
  for (const line of CAP) {
    const n = line.split(' ').filter((w) => norm(w)).length, first = WORDS[wi], last = WORDS[wi + n - 1];
    CHUNKS.push({ s: +(first.s - 0.06).toFixed(2), e: 0, last, text: line }); wi += n;
  }
  if (wi !== WORDS.length) throw new Error(`subtitle words ${wi} != narration words ${WORDS.length}`);
  CHUNKS.forEach((c, i) => { const nx = CHUNKS[i + 1]; const endSeg = c.last.seg + 0.3; c.e = +(nx ? Math.min(nx.s, Math.max(c.last.e + 0.15, nx.s - 0.6 > endSeg ? endSeg : nx.s)) : endSeg).toFixed(2); delete c.last; });
}

// ---------------------------------------------------------------- script
const VOICE_END = 24.42, TAIL = 2.6;
const S = { title: 'Dubai hat keinen einzigen Fluss', audio: 'voice.mp3', format: 'short', fps: 30, tail: TAIL, engine: ['short.js'],
  duck: 0.45, sfxLevel: -3, musicLevel: 0, music: [], sfx: [], beds: [], cast: {}, scenes: [] };
function sc(type, t0, f) { const r = (x) => +(x - t0).toFixed(2); const o = f(r); S.scenes.push(Object.assign({ type, start: +t0.toFixed(2) }, o)); return o; }
const sfx = (at, name, gain = -28) => S.sfx.push({ at: +at.toFixed(2), name, gain });
const bed = (from, to, name, gain = -36) => S.beds.push({ from: +from.toFixed(2), to: +to.toFixed(2), name, gain });
const C = { water: '#2e9bf0', danger: '#e0483e', blue: '#1565c0' };

const OL = '#3a2a20';
const glass = `<g transform="translate(4,-24)"><path d="M-15,-28H15L11,22H-11Z" fill="#e6f6ff" fill-opacity=".55" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><path d="M-10,-22L-7,14" stroke="#fff" stroke-width="3" opacity=".8" stroke-linecap="round"/></g>`;
const skis = `<g transform="translate(0,-40)"><rect x="-16" y="-190" width="14" height="330" rx="7" fill="#fdd835" stroke="${OL}" stroke-width="3"/><rect x="2" y="-196" width="14" height="330" rx="7" fill="#29b6f6" stroke="${OL}" stroke-width="3"/><path d="M-16,-150H16" stroke="${OL}" stroke-width="3"/></g>`;
S.cast = {
  emirati: { skin: 'tan', hairColor: 'black', beard: 'short', mustache: 'thick', headwear: { type: 'keffiyeh', color: '#fbfbf8' }, garment: 'robe', color: '#f7f6f1', collar: '#e9e6dc', shoes: '#8a5a32' },
  tourist: { skin: 'fair', hair: 'short', hairColor: 'brown', garment: 'shirt', color: '#ff8a65', sleeve: '#ff8a65', trousers: '#1e88e5', shoes: '#f5f5f5', glasses: true, blush: true },
  skier: { skin: 'fair', hair: 'short', hairColor: 'blond', garment: 'jacket', color: '#e53935', trousers: '#283593', shoes: '#37474f', headwear: { type: 'cap', color: '#1e88e5' }, glasses: true, blush: true, weapon: { type: 'svg', svg: skis } },
};
S.cast.emirati_glass = Object.assign({}, S.cast.emirati, { backItem: { type: 'svg', svg: glass } });

const DUBAI = (extra) => Object.assign({ hz: 0.6, seed: 11 }, extra || {});

// A ---- 0: Dubai skyline at night, "no river" badge
const tKein = W('keinen einzigen'), tTrotz = W('Trotzdem');
const sB = tTrotz - 0.08;
sc('stage', 0, (r) => ({
  bg: { sky: 'night', horizon: 0.6, ground: 'stone' }, ambience: 'none',
  bgLayers: [{ draw: 'dubai', p: DUBAI() }],
  layers: [{ draw: 'sparkles', at: 0, p: { n: 22, seed: 4, y1: 0.58 }, fadeIn: 0 }, { draw: 'noRiver', at: r(tKein) + 0.1, fadeIn: 0, p: { x: 0.27, y: 0.27, s: 0.95 } }],
  camera: { keys: [{ at: 0, zoom: 1.12, focus: [0.5, 0.45] }, { at: 0.05, zoom: 1.0, focus: [0.5, 0.5], dur: 1.6 }] },
  overlays: [{ type: 'keyword', at: 0.05, text: 'Dubai', pos: [0.5, 0.1], size: 84 }],
  sfx: [{ at: r(tKein) + 0.1, name: 'pop', gain: -24 }, { at: r(tKein) + 0.45, name: 'thunk', gain: -26 }],
}));

// B ---- Trotzdem: pools, fountains (day skyline + pool in front)
const tPools = W('Pools'), tSpring = W('Springbrunnen'), tSogar = W('sogar');
const sC = tSogar - 0.12;
sc('stage', sB, (r) => ({
  bg: { sky: 'day', horizon: 0.6, ground: 'stone' }, ambience: 'none', transition: 'flash',
  bgLayers: [{ draw: 'dubai', p: DUBAI({ day: true }) }],
  layers: [{ draw: 'fountains', fadeIn: 0, p: { hz: 0.6, burstAt: r(tSpring), stopAt: 99, x0: 0.18, x1: 0.82, n: 9 } },
    { draw: 'pool', front: true, fadeIn: 0, p: { y: 0.7, ringX: 0.32, ringY: 0.715 } }],
  actors: [{ id: 'tourist', x: 0.32, y: 0.8, scale: 1.0, facing: 'right', pose: 'wave', expr: 'happy', mouth: 'smile', poses: [{ at: r(tSpring), pose: 'point', expr: 'happy' }] }],
  camera: { zoom: [1.0, 1.06], focus: [0.5, 0.6] },
  overlays: [{ type: 'emphasis', at: r(tPools), text: 'Pools', pos: [0.24, 0.13], size: 40, color: '#1e88e5' },
    { type: 'emphasis', at: r(tSpring), text: 'Springbrunnen', pos: [0.62, 0.21], size: 40, color: '#1e88e5' }],
  sfx: [{ at: r(tPools) + 0.1, name: 'splash', gain: -30 }, { at: r(tSpring) + 0.1, name: 'splash', gain: -27 }],
}));
bed(sB, sC, 'city', -42);

// C ---- ski hall in the desert
const tSki = W('Skihalle'), tWueste = W('Wüste'), tWoher = W('Woher');
const sD = tWoher - 0.12;
sc('stage', sC, (r) => ({
  bg: { sky: 'desert', ground: 'desert', backdrop: 'dunes', horizon: 0.6, seed: 3 }, ambience: 'none',
  layers: [{ draw: 'hotSun', fadeIn: 0, p: { x: 0.82, y: 0.11, s: 0.9, shimmerY: 0.58 } }, { draw: 'skiHall', fadeIn: 0, p: { x: 0.52, y: 0.62, s: 0.98 } }],
  actors: [{ id: 'skier', x: 0.24, y: 0.9, scale: 0.95, facing: 'right', pose: 'idle', expr: 'happy', mouth: 'smile', enter: { from: 'left', at: 0, dur: 0.6 }, poses: [{ at: r(tWueste) - 0.1, pose: 'worry', expr: 'surprised', mouth: 'o' }] }],
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.55] }, { at: r(tWueste) - 0.2, zoom: 1.08, focus: [0.5, 0.5], dur: 1.0 }] },
  overlays: [{ type: 'emphasis', at: r(tSki), text: 'Skihalle', pos: [0.34, 0.12], size: 44, color: '#1e88e5' },
    { type: 'emphasis', at: r(tWueste), text: 'in der Wüste!', pos: [0.46, 0.2], size: 40, color: C.danger }],
}));
bed(sC, sD, 'wind', -40);

// D ---- where does the water come from?
const tAus = W('Aus dem Meer');
const sE = tAus - 0.22;
sc('stage', sD, (r) => ({
  bg: { sky: 'desert', ground: 'sand', backdrop: 'dunes', horizon: 0.6, seed: 8 }, ambience: 'none',
  layers: [{ draw: 'bigQ', at: 0.25, fadeIn: 0, p: { x: 0.7, y: 0.26, s: 1.15 } }],
  actors: [{ id: 'emirati_glass', x: 0.38, y: 0.88, scale: 1.25, facing: 'right', pose: 'shrug', expr: 'worried', talk: [[0, 1.3]], look: 4 }],
  camera: { zoom: [1.0, 1.07], focus: [0.45, 0.55] },
  sfx: [{ at: 0.3, name: 'pop', gain: -26 }],
}));
bed(sD, sE, 'wind', -42);

// E ---- map: from the sea!
const tRies = W('Riesige');
const sF = tRies - 0.1;
sc('map', sE, (r) => ({
  transition: 'flash',
  camera: [{ at: 0, center: [55.0, 25.6], span: 5.0 }, { at: r(sF), center: [55.2, 25.35], span: 2.6, dur: r(sF) - 0.1 }],
  regions: [{ countries: ['United Arab Emirates'], color: '#00843d', opacity: 0.32 }],
  pins: [{ label: 'Dubai', pos: [55.27, 25.2], at: 0.05, side: 'right', color: 'yellow', size: 1.8, labelSize: 42 }],
  arrows: [{ path: [[54.2, 26.4], [54.75, 25.85], [55.18, 25.3]], color: 'blue', at: 0.2, dur: 0.6, width: 18 }],
  anims: [{ draw: 'icon', at: 0.15, p: { icon: 'drop', pos: [54.15, 26.55], s: 0.9, pulse: true } }],
  labels: [{ text: 'Persischer Golf', pos: [54.0, 26.05], at: 0, size: 36, color: '#d4f0ff' }],
  overlays: [{ type: 'emphasis', at: 0.3, text: 'Aus dem Meer!', pos: [0.5, 0.13], size: 50, color: C.blue }],
  sfx: [{ at: 0.25, name: 'splash', gain: -26 }],
}));

// F ---- desalination plant takes the salt out
const tSalz = W('Salz'), tFast = W('Fast jeder');
const sG = tFast - 0.1;
sc('stage', sF, (r) => ({
  bg: { sky: 'day', ground: 'sand', horizon: 0.44, seed: 5 }, ambience: 'none',
  layers: [{ draw: 'desalV', fadeIn: 0, p: { saltAt: r(tSalz) - 0.1 } }],
  camera: { zoom: [1.1, 1.18], focus: [0.56, 0.5] },
  overlays: [{ type: 'name', at: 0.15, title: 'Entsalzungsanlage', sub: 'macht aus Meerwasser Trinkwasser', pos: [0.5, 0.12], size: 40 },
    { type: 'keyword', at: 0.5, text: 'Meerwasser', pos: [0.2, 0.57], size: 38 }],
  sfx: [{ at: r(tSalz), name: 'tick', gain: -26 }],
}));
bed(sF, sG, 'sea', -40);

// G ---- tap water was sea water
const tHahn = W('Wasserhahn'), tMeerw = W('Meerwasser'), tAber = W('Aber das hat');
const sH = tAber - 0.15;
sc('stage', sG, (r) => ({
  bg: { flat: '#d9ecf2' }, ambience: 'none',
  layers: [{ draw: 'tiles', fadeIn: 0, p: { y1: 0.6 } }, { draw: 'sinkSea', fadeIn: 0, p: { x: 0.46, y: 0.6, s: 1.25, fillAt: 0.25, seaAt: r(tMeerw) - 0.05 } }],
  camera: { zoom: [1.0, 1.07], focus: [0.5, 0.5] },
  overlays: [{ type: 'name', at: 0.15, title: 'Leitungswasser', pos: [0.5, 0.1], size: 42 }, { type: 'emphasis', at: r(tMeerw), text: '= Meerwasser', pos: [0.5, 0.19], size: 46, color: C.blue }],
  sfx: [{ at: 0.3, name: 'splash', gain: -32 }, { at: r(tMeerw), name: 'pop', gain: -26 }],
}));

// H ---- "Aber das hat einen Haken" (a real hook drops in)
const tHaken = W('Haken'), tDie = W('Die salzige');
const sI = tDie - 0.12;
sc('stage', sH, (r) => ({
  bg: { flat: '#22303d' }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'hook', at: 0.05, fadeIn: 0, p: { x: 0.56 } }],
  overlays: [{ type: 'emphasis', at: 0.1, text: 'ABER…', pos: [0.5, 0.12], size: 56, color: C.danger }],
  sfx: [{ at: 0.05, name: 'whoosh', gain: -24 }, { at: 0.55, name: 'impact', gain: -24 }],
}));

// I ---- brine back into the sea
const tZur = W('zurück'), tDas = W('Das schadet');
const sJ = tDas - 0.12;
sc('stage', sI, (r) => ({
  bg: { sky: 'day', ground: 'sand', horizon: 0.3 }, ambience: 'none',
  layers: [{ draw: 'brineV', fadeIn: 0, p: { flowAt: 0.1, plumeDur: r(tZur) + 0.6 } }],
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.5] }, { at: r(tZur), zoom: 1.12, focus: [0.4, 0.55], dur: 1.2 }] },
  overlays: [{ type: 'name', at: 0.15, title: 'Salzbrühe', sub: 'zurück ins Meer', pos: [0.5, 0.1], size: 44 }],
  sfx: [{ at: 0.2, name: 'rumble', gain: -32 }],
}));
bed(sI, sJ, 'sea', -38);

// J ---- fish and corals suffer
const tKor = W('Korallen'), tTrinkt = W('Dubai trinkt');
const sK = tTrinkt - 0.1;
sc('stage', sJ, (r) => ({
  bg: { flat: '#2a78b8' }, ambience: 'none',
  layers: [{ draw: 'reef', fadeIn: 0, p: { bleachAt: 0.35 } }],
  camera: { zoom: [1.06, 1.0], focus: [0.5, 0.5] },
  overlays: [{ type: 'emphasis', at: 0.25, text: 'schlecht für Fische', pos: [0.5, 0.1], size: 40, color: C.danger },
    { type: 'emphasis', at: r(tKor), text: '& Korallen', pos: [0.5, 0.17], size: 40, color: C.danger }],
}));
bed(sJ, sK, 'sea', -38);

// K ---- punchline: Dubai drinks the sea, the sea pays the price
const tZahlt = W('zahlt den Preis');
const sL = VOICE_END - 0.05;
sc('stage', sK, (r) => ({
  bg: { sky: 'day', ground: 'sand', horizon: 0.5, seed: 9 }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'drinkSea', fadeIn: 0, p: { hz: 0.5, mx: 0.257, my: 0.606, sx: 0.8, drainAt: 0.2, sadAt: r(tZahlt) - 0.6 } }],
  actors: [{ id: 'emirati', x: 0.24, y: 0.84, scale: 1.08, facing: 'right', pose: 'hips', expr: 'happy', mouth: 'o' }],
  camera: { zoom: [1.0, 1.05], focus: [0.5, 0.5] },
  overlays: [{ type: 'keyword', at: 0.1, text: 'Dubai trinkt das Meer', pos: [0.5, 0.1], size: 58, dark: true },
    { type: 'emphasis', at: r(tZahlt) - 0.6, text: '… und das Meer zahlt den Preis', pos: [0.5, 0.18], size: 36, color: C.danger }],
  sfx: [{ at: 0.3, name: 'splash', gain: -30 }, { at: r(tZahlt) - 0.6, name: 'impact', gain: -26 }],
}));
bed(sK, sL, 'sea', -40);

// L ---- end card: like + subscribe
sc('stage', sL, (r) => ({
  bg: { flat: '#efe5d0' }, ambience: 'none',
  layers: [{ draw: 'endV', fadeIn: 0, p: { likeAt: 0.75, subAt: 1.55 } }],
  overlays: [{ type: 'keyword', at: 0.05, text: 'Mehr solche Fakten?', pos: [0.5, 0.16], size: 60, dark: true }],
  sfx: [{ at: 0.75, name: 'pop', gain: -22 }, { at: 1.55, name: 'pop', gain: -22 }, { at: 1.6, name: 'bell', gain: -26 }],
}));

// ---------------------------------------------------------------- subtitles into every spoken scene
S.scenes.forEach((s, i) => {
  if (s.start >= VOICE_END - 0.1) return;
  s.overlays = (s.overlays || []).concat([{ type: 'anim', draw: 'subs', at: 0, fadeIn: 0, p: { t0: s.start, chunks: CHUNKS, y: 0.745, size: 58 } }]);
});

// ---------------------------------------------------------------- music: bright groove -> dark after "Aber" -> outro with final hit
const END = VOICE_END + TAIL;
S.music.push({ from: 0, to: +(sH + 0.1).toFixed(2), mood: 'groove', gain: -15, seed: 2 });
S.music.push({ from: +(sH + 0.1).toFixed(2), to: +sL.toFixed(2), mood: 'groove_dark', gain: -16, seed: 3 });
S.music.push({ from: +sL.toFixed(2), to: +END.toFixed(2), mood: 'groove_outro', gain: -14, seed: 4 });

fs.writeFileSync(path.join(DIR, 'script.json'), JSON.stringify(S, null, 1));
console.log(`scenes: ${S.scenes.map((s) => s.start).join(', ')}  | end ${END.toFixed(2)}s | chunks ${CHUNKS.length}`);
