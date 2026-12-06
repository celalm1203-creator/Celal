#!/usr/bin/env node
/* Builds script.json for the Shorts "Der Hauptmann von Köpenick".
   Timing: align.json (sentence table from tools/align.py on voice.mp3). Word times inside a sentence are
   interpolated by letter count (ElevenLabs reads at an even pace). Without align.json a placeholder timing
   is estimated from the text so the video can be previewed silently.
   node build.js            -> script.json (+ prints the sentence table)  */
const fs = require('fs'), path = require('path');
const cp = require('child_process');
const DIR = __dirname;
const TEXT = fs.readFileSync(path.join(DIR, 'text.txt'), 'utf8');
const norm = (x) => x.toLowerCase().replace(/[^a-z0-9äöüß]/g, '');
const splitSent = (text) => text.replace(/\s+/g, ' ').trim().split(/(?<=[.!?…:;])\s+/).filter((s) => /\w/.test(s));

// ---------------------------------------------------------------- sentence timing
let SENTS, HAVE_VOICE = fs.existsSync(path.join(DIR, 'voice.mp3')) && fs.existsSync(path.join(DIR, 'align.json'));
if (HAVE_VOICE) SENTS = JSON.parse(fs.readFileSync(path.join(DIR, 'align.json'), 'utf8')).sentences;
else { // placeholder: ~14.5 letters per second, short pauses
  let t = 0.05; SENTS = [];
  const paras = TEXT.split(/\n\s*\n/);
  paras.forEach((para) => splitSent(para).forEach((s, i, arr) => {
    const d = (s.replace(/[^\wäöüß]/gi, '').length + 4) / 14.5;
    SENTS.push({ start: +t.toFixed(2), end: +(t + d).toFixed(2), text: s }); t += d + (i === arr.length - 1 ? 0.55 : 0.32);
  }));
}
// word times inside sentences
const WORDS = [];
SENTS.forEach((s) => {
  const toks = s.text.split(/\s+/).filter(Boolean);
  const w = toks.map((x) => norm(x).length + 1.5 + (/[,;:]$/.test(x) ? 3 : 0));
  const tot = w.reduce((a, b) => a + b, 0); let acc = 0;
  toks.forEach((x, i) => { const st = s.start + (acc / tot) * (s.end - s.start); acc += w[i]; WORDS.push({ s: st, e: s.start + (acc / tot) * (s.end - s.start), w: norm(x) }); });
});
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
const W = (phrase) => { const r = find(phrase, CUR); CUR = r.s; return r.s; };
const END = SENTS[SENTS.length - 1].end;

const S = { title: 'Der Hauptmann von Köpenick (Shorts)', format: 'short', fps: 30, tail: 0.3, duck: 0.45, sfxLevel: 0, musicLevel: 0, music: [], sfx: [], beds: [], cast: {}, scenes: [] };
if (HAVE_VOICE) S.audio = 'voice.mp3'; else S.duration = +(END + 0.6).toFixed(2);
function sc(type, t0, f) { const r = (x) => +(x - t0).toFixed(2); const o = f(r); S.scenes.push(Object.assign({ type, start: +t0.toFixed(2) }, o)); return o; }
const music = (from, to, mood, gain = -34) => S.music.push({ from: +from.toFixed(2), to: +to.toFixed(2), mood, gain });
const bed = (from, to, name, gain = -36) => S.beds.push({ from: +from.toFixed(2), to: +to.toFixed(2), name, gain });

// ---------------------------------------------------------------- colours + cast (1906, Prussian Garde)
const C = { navy: '#26324f', navyD: '#1a2238', red: '#c62828', silver: '#dfe3e8', gold: '#e3b23c', ink: '#2b2a33' };
const capt = { type: 'peaked-cap', color: C.navyD, band: C.red, emblem: { type: 'circle', color: '#f4f4f0', color2: C.red } };
S.cast = {
  voigt_civil: { skin: 'fair', hair: 'balding', hairColor: 'grey', mustache: 'walrus', beardColor: '#d8d4cc', headwear: { type: 'bowler', color: '#3b3530' }, garment: 'coat', color: '#5d5348', trousers: '#4a423a', shoes: '#2a2420', buttons: '#3a2a20' },
  voigt: { skin: 'fair', hair: 'balding', hairColor: 'grey', mustache: 'walrus', beardColor: '#d8d4cc', headwear: capt, garment: 'coat', color: C.navy, collar: C.red, cuff: C.red, buttons: C.silver, epaulettes: C.silver, belt: C.silver, buckle: '#f0f0f0', trousers: '#1d1d24', boots: '#111', bootsHigh: true, weapon: { type: 'sword', hilt: C.silver } },
  grenadier: { skin: 'fair', mustache: 'thick', hairColor: 'brown', headwear: { type: 'pickelhaube', color: '#1d1d1d', emblem: { type: 'star', color: '#eeeeee' } }, garment: 'jacket', color: C.navy, collar: C.red, cuff: C.red, buttons: '#e3e3e3', belt: '#2a2420', buckle: '#c9c9c9', trousers: '#1d1d24', boots: '#111', bootsHigh: true, weapon: { type: 'rifle-upright', bayonet: true } },
  grenadier2: { skin: 'fair', hairColor: 'blond', headwear: { type: 'pickelhaube', color: '#1d1d1d', emblem: { type: 'star', color: '#eeeeee' } }, garment: 'jacket', color: C.navy, collar: C.red, cuff: C.red, buttons: '#e3e3e3', belt: '#2a2420', buckle: '#c9c9c9', trousers: '#1d1d24', boots: '#111', bootsHigh: true, weapon: { type: 'rifle-upright', bayonet: true } },
  police: { skin: 'fair', mustache: 'handlebar', hairColor: 'brown', headwear: { type: 'pickelhaube', color: '#1d1d1d', emblem: { type: 'eagle', color: '#e3e3e3' } }, garment: 'coat', color: '#1f2a44', collar: '#1f2a44', buttons: '#e3e3e3', belt: '#2a2420', buckle: '#c9c9c9', trousers: '#1d1d24', boots: '#111', bootsHigh: true },
  mayor: { skin: 'fair', hair: 'side-part', hairColor: 'brown', mustache: 'handlebar', glasses: true, garment: 'jacket', color: '#2e2e2e', lapels: '#1d1d1d', tie: '#7a1f1f', trousers: '#3a3a3a', shoes: '#111' },
  kaiser: { skin: 'fair', hairColor: 'brown', mustache: 'handlebar', headwear: { type: 'pickelhaube', color: '#1d1d1d', emblem: { type: 'eagle', color: '#d4a72c' } }, garment: 'coat', color: C.navy, collar: C.red, cuff: C.red, buttons: '#d4a72c', epaulettes: '#d4a72c', sash: '#e8a33c', medals: ['#d4a72c', '#c62828', '#e9e9e9'], trousers: '#1d1d24', boots: '#111', bootsHigh: true },
  citizen1: { skin: 'fair', hairColor: 'brown', mustache: 'thick', headwear: { type: 'flat-cap', color: '#6d6252' }, garment: 'jacket', color: '#7a6a52', trousers: '#4a423a', shoes: '#2a2420' },
  citizen2: { skin: 'fair', hair: 'bun', hairColor: 'red', garment: 'dress', color: '#8e4a6a', collar: '#f4efe2' },
  citizen3: { skin: 'fair', hairColor: 'black', mustache: 'handlebar', headwear: { type: 'top-hat', color: '#1b1b1b' }, garment: 'jacket', color: '#2e3a4a', lapels: '#1d2430', tie: '#c9a24a', trousers: '#2a2a2a', shoes: '#111' },
};

// ---------------------------------------------------------------- map data (Berlin / Köpenick, approximate)
const SPREE = [[13.20, 52.535], [13.26, 52.525], [13.30, 52.52], [13.34, 52.518], [13.38, 52.52], [13.41, 52.512], [13.44, 52.502], [13.47, 52.49], [13.50, 52.478], [13.525, 52.462], [13.55, 52.455], [13.575, 52.447], [13.60, 52.442], [13.616, 52.44]];
const DAHME = [[13.60, 52.34], [13.592, 52.38], [13.585, 52.415], [13.578, 52.446]];
const MUEGGEL = [[13.613, 52.44], [13.625, 52.449], [13.65, 52.453], [13.672, 52.447], [13.68, 52.434], [13.662, 52.425], [13.636, 52.424], [13.618, 52.43]];
const BERLIN1906 = [[13.33, 52.555], [13.40, 52.566], [13.45, 52.552], [13.47, 52.526], [13.466, 52.50], [13.43, 52.486], [13.39, 52.485], [13.35, 52.494], [13.32, 52.51], [13.315, 52.536]];
const KOEPENICK = [[13.552, 52.462], [13.60, 52.464], [13.612, 52.447], [13.60, 52.424], [13.565, 52.424], [13.548, 52.44]];
const RATHAUS = [13.5747, 52.4456], MITTE = [13.40, 52.518];
const FOREST1 = [[13.60, 52.425], [13.66, 52.42], [13.72, 52.425], [13.74, 52.40], [13.70, 52.37], [13.62, 52.37], [13.595, 52.395]];
const FOREST2 = [[13.515, 52.47], [13.545, 52.474], [13.56, 52.466], [13.54, 52.458], [13.515, 52.462]];
const REICH = [[7.2, 53.3], [7.0, 52.6], [6.7, 52.0], [6.0, 51.8], [6.1, 50.8], [6.4, 50.3], [6.1, 49.5], [5.9, 49.2], [6.6, 48.7], [7.1, 48.5], [6.9, 47.9], [7.5, 47.55], [8.6, 47.6], [9.5, 47.55], [10.5, 47.3], [12.2, 47.6], [13.0, 47.6], [12.9, 48.2], [13.7, 48.6], [12.5, 49.6], [12.1, 50.3], [14.3, 50.9], [16.3, 50.6], [18.0, 50.0], [19.0, 50.4], [18.0, 51.8], [18.8, 52.3], [19.4, 52.9], [21.5, 53.4], [22.5, 53.5], [22.8, 54.3], [21.3, 55.9], [21.0, 55.7], [16.5, 54.6], [13.0, 54.6], [10.9, 54.4], [9.6, 55.5], [8.6, 55.45], [8.6, 54.9], [8.9, 53.9], [8.0, 53.6]];

// ---------------------------------------------------------------- scenes
const tWie = W('Wie erobert'), tGanze = W('eine ganze Stadt'), tMan = W('Man braucht'), tUniform = W('Uniform');
const tBerlin = W('Berlin'), t1906 = W('neunzehnhundertsechs');
const tEin = W('Ein vorbestrafter'), tSchuster = W('Schuster'), tBeim = W('beim Trödler'), tGebr = W('eine gebrauchte'), tHaupt = W('Hauptmannsuniform');
const tDann = W('Dann stellt'), tTrupp = W('Trupp Soldaten'), tUeber = W('und übernimmt'), tKommando = W('Kommando');
const tGeh = W('Und die Soldaten'), tGehorchen = W('gehorchen'), tOhne = W('Ohne eine'), tFrage = W('Frage');
const tZieht = W('Er zieht'), tKoepenick = W('nach Köpenick'), tBesetzt = W('besetzt das Rathaus'), tLaesst = W('lässt den Bürgermeister'), tVerhaften = W('verhaften'), tKasse = W('und sich die Stadtkasse'), tAushaend = W('aushändigen');
const tUnt = W('Er unterschreibt'), tQuitt = W('Quittung');
const tTage = W('Ein paar Tage'), tGeschnappt = W('geschnappt'), tAber = W('Aber ganz'), tLacht = W('lacht');
const tKaiser = W('Und der Kaiser'), tBegn = W('begnadigt');
const tBis = W('Bis heute'), tStreich = W('so einen Streich'), tKoep = W('Köpenickiade');

// 1 — hook: the fake captain in front of the town hall
sc('stage', 0, (r) => ({
  bg: { sky: 'dusk', ground: 'stone', horizon: 0.78 }, ambience: 'none', whoosh: false,
  bgLayers: [{ draw: 'rathaus', p: { hz: 0.8, s: 0.64, x: 0.55 } }],
  layers: [{ draw: 'vignette', front: true, fadeIn: 0, p: { a: 0.5 } }],
  armies: [{ unit: 'grenadier', rows: 1, cols: 6, x0: 0.16, x1: 0.94, yBack: 0.8, yFront: 0.8, scale: 0.42, facing: 'left', pose: 'salute' }],
  actors: [{ id: 'voigt', x: 0.3, y: 1.0, scale: 1.3, facing: 'right', pose: 'point', expr: 'happy', mouth: 'smile', look: 6 }],
  camera: { keys: [{ at: 0, zoom: 1.12, focus: [0.4, 0.75] }, { at: 0.1, zoom: 1.0, focus: [0.5, 0.6], dur: r(tMan) - 0.1 }] },
  overlays: [
    { type: 'keyword', at: 0.0, text: 'Wie erobert man', pos: [0.5, 0.09], size: 60 },
    { type: 'keyword', at: r(tGanze), text: 'eine ganze Stadt?', pos: [0.5, 0.155], size: 66, color: C.gold },
  ],
  sfx: [{ at: r(tGanze), name: 'impact', gain: -30 }],
}));

// 2 — "nur eine Uniform"
sc('stage', tMan, (r) => ({
  bg: { flat: '#1b2133' }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'uniform', fadeIn: 0, p: { x: 0.5, y: 0.58, s: 1.45, rays: true, cap: true } }, { draw: 'vignette', front: true, fadeIn: 0 }],
  camera: { zoom: [1.0, 1.06], focus: [0.5, 0.55] },
  overlays: [{ type: 'keyword', at: 0.1, text: 'Nur eine', pos: [0.5, 0.11], size: 58 }, { type: 'keyword', at: r(tUniform) - 0.1, text: 'UNIFORM.', pos: [0.5, 0.185], size: 84, color: C.gold }],
  sfx: [{ at: r(tUniform), name: 'pop', gain: -24 }],
}));

// 3 — Berlin, 1906 (map)
sc('map', tBerlin, (r) => ({
  camera: [{ at: 0, center: [12.2, 51.6], span: 13 }, { at: r(t1906) + 0.7, center: [13.2, 52.3], span: 6.5, dur: r(t1906) + 0.6 }],
  regions: [{ label: 'Deutsches Kaiserreich', polygon: REICH, color: '#5d7396', at: 0.0, opacity: 0.62, size: 34, labelAt: [11.4, 50.9], labelAt_t: 0.1 }],
  pins: [{ label: 'Berlin', pos: MITTE, at: 0.25, side: 'right', color: 'red', size: 1.8, labelSize: 44 }],
  overlays: [{ type: 'anim', draw: 'bigDate', at: r(t1906) - 0.05, fadeIn: 0, p: { text: '1906', y: 0.18, size: 110 } }],
  sfx: [{ at: r(t1906), name: 'impact', gain: -30 }],
}));

// 4 — vorbestraft + Schuster (cards)
sc('cards', tEin, (r) => ({
  color: '#efe5d0', cardW: 0.44, cardY: 0.5,
  cards: [
    { at: 0.05, bg: { flat: '#8b8f96' }, draw: 'cell', actor: { id: 'voigt_civil', pose: 'sad', expr: 'sad', scale: 0.95 }, caption: 'vorbestraft', captionColor: C.red, captionSize: 40 },
    { at: Math.max(0.6, r(tSchuster) - 0.05), bg: { flat: '#8a6a46' }, draw: 'cobbler', actor: { id: 'voigt_civil', pose: 'hold', expr: 'neutral', scale: 0.95 }, caption: 'Schuster', captionSize: 40 },
  ],
  overlays: [{ type: 'name', at: 0.15, title: 'Wilhelm Voigt', sub: '57 Jahre alt', pos: [0.5, 0.13], size: 40 }],
}));

// 5 — beim Trödler: a used captain's uniform
sc('stage', tBeim, (r) => ({
  bg: { flat: '#7a5a3c' }, ambience: 'city',
  bgLayers: [{ draw: 'shop', p: { floor: 0.82 } }],
  layers: [{ draw: 'uniform', at: 0.05, p: { x: 0.68, y: 0.5, s: 0.95, tag: 'gebraucht', rays: false, sparkle: true } }],
  actors: [{ id: 'voigt_civil', x: 0.24, y: 0.95, scale: 1.2, facing: 'right', pose: 'think', expr: 'neutral', look: 6, poses: [{ at: r(tHaupt) - 0.2, pose: 'point', expr: 'happy', mouth: 'smile' }] }],
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.6] }, { at: r(tHaupt) - 0.2, zoom: 1.12, focus: [0.6, 0.5], dur: 0.8 }] },
  overlays: [{ type: 'keyword', at: 0.1, until: r(tHaupt) - 0.25, text: 'beim Trödler', pos: [0.5, 0.1], size: 60 }, { type: 'keyword', at: r(tHaupt) - 0.1, text: 'Hauptmannsuniform!', pos: [0.5, 0.1], size: 58, color: C.gold }],
  sfx: [{ at: r(tHaupt), name: 'pop', gain: -26 }],
}));

// 6 — the captain appears, a squad of soldiers comes along
sc('stage', tDann, (r) => ({
  bg: { sky: 'day', ground: 'stone', horizon: 0.76 }, ambience: 'city', transition: 'flash',
  bgLayers: [{ draw: 'berlinStreet', p: { hz: 0.76, seed: 4, signs: [null, 'Kolonialwaren'], lamps: [0.08], litfass: 0.9 } }],
  actors: [
    { id: 'voigt', x: 0.24, y: 0.96, scale: 1.15, facing: 'right', pose: 'hips', expr: 'neutral', enter: { from: 'pop', at: 0, dur: 0.4 } },
    { id: 'grenadier', x: 0.58, y: 0.93, scale: 1.0, facing: 'left', pose: 'hold', enter: { from: 'right', at: Math.max(0, r(tTrupp) - 0.6), dur: 1.0 } },
    { id: 'grenadier2', x: 0.73, y: 0.93, scale: 1.0, facing: 'left', pose: 'hold', enter: { from: 'right', at: Math.max(0, r(tTrupp) - 0.45), dur: 1.0 } },
    { id: 'grenadier', x: 0.88, y: 0.93, scale: 1.0, facing: 'left', pose: 'hold', enter: { from: 'right', at: Math.max(0, r(tTrupp) - 0.3), dur: 1.0 } },
  ],
  overlays: [{ type: 'keyword', at: r(tTrupp) - 0.1, text: 'ein Trupp Soldaten', pos: [0.5, 0.1], size: 58 }],
  beds: [{ from: Math.max(0, r(tTrupp) - 0.6), to: r(tUeber), name: 'march', gain: -30 }],
}));

// 7 — "übernimmt einfach das Kommando"
sc('stage', tUeber, (r) => ({
  bg: { flat: '#c62828' }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'burst', fadeIn: 0, p: { c1: '#b71c1c', c2: '#d84a3a', cy: 0.62, spin: 0.4 } }, { draw: 'speedLines', fadeIn: 0, p: { cy: 0.6, color: '#ffe3d6' } }],
  actors: [{ id: 'voigt', x: 0.5, y: 1.22, scale: 2.4, facing: 'right', pose: 'point', expr: 'angry', mouth: 'shout', look: 6, weapon: null, talk: [[0, 1.6]] }],
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.55] }, { at: r(tKommando) - 0.05, zoom: 1.12, focus: [0.5, 0.55], dur: 0.25 }] },
  overlays: [{ type: 'keyword', at: 0.1, text: 'übernimmt einfach', pos: [0.5, 0.1], size: 54 }, { type: 'keyword', at: r(tKommando) - 0.1, text: 'das KOMMANDO!', pos: [0.5, 0.18], size: 80, color: C.gold }],
  sfx: [{ at: r(tKommando), name: 'impact', gain: -26 }],
}));

// 8 — the soldiers obey
sc('stage', tGeh, (r) => ({
  bg: { sky: 'day', ground: 'stone', horizon: 0.76 }, ambience: 'none',
  bgLayers: [{ draw: 'berlinStreet', p: { hz: 0.76, seed: 9, lamps: [0.92] } }],
  actors: [0.2, 0.5, 0.8].map((x, i) => ({ id: i === 1 ? 'grenadier2' : 'grenadier', x, y: 0.96, scale: 1.15, facing: 'right', pose: 'hold', look: 0, poses: [{ at: r(tGehorchen) - 0.15, pose: 'salute', weapon: null, expr: 'neutral' }] })),
  camera: { keys: [{ at: 0, zoom: 1.08, focus: [0.5, 0.7] }, { at: r(tGehorchen) - 0.15, zoom: 1.0, focus: [0.5, 0.62], dur: 0.25 }] },
  overlays: [{ type: 'keyword', at: r(tGehorchen) - 0.1, text: 'Sie gehorchen.', pos: [0.5, 0.12], size: 66 }],
  sfx: [{ at: r(tGehorchen) - 0.1, name: 'thunk', gain: -22 }, { at: r(tGehorchen) + 0.02, name: 'thunk', gain: -24 }],
}));

// 9 — "ohne eine einzige Frage"
sc('stage', tOhne, (r) => ({
  bg: { flat: '#e9dfc9' }, ambience: 'none',
  actors: [{ id: 'grenadier', x: 0.36, y: 1.25, scale: 2.5, facing: 'right', pose: 'salute', expr: 'neutral', look: 0, poses: [{ at: 0, pose: 'salute', weapon: null }] }],
  layers: [{ draw: 'noQuestion', at: 0.05, p: { x: 0.74, y: 0.32, s: 1.0, crossAt: r(tFrage) - 0.05 } }],
  overlays: [{ type: 'emphasis', at: r(tFrage) - 0.05, text: 'Ohne eine einzige Frage!', pos: [0.5, 0.11], size: 40 }],
}));

// 10 — map: Berlin -> Köpenick
sc('map', tZieht, (r) => ({
  camera: [{ at: 0, center: [13.47, 52.49], span: 0.5 }, { at: r(tBesetzt) - 0.1, center: [13.53, 52.465], span: 0.32, dur: r(tBesetzt) - 0.3 }],
  regions: [
    { polygon: FOREST1, color: '#5f8f4e', at: 0, opacity: 0.55 }, { polygon: FOREST2, color: '#5f8f4e', at: 0, opacity: 0.55 },
    { label: 'Berlin', polygon: BERLIN1906, color: '#9aa7b8', at: 0.0, opacity: 0.7, size: 44 },
    { label: 'Köpenick', polygon: KOEPENICK, color: 'yellow', at: Math.max(0.2, r(tKoepenick) - 0.1), opacity: 0.8, size: 42, pulse: true, labelAt: [13.58, 52.476] },
  ],
  labels: [{ text: 'Müggelsee', pos: [13.647, 52.418], size: 24, at: 0.3 }, { text: 'Spree', pos: [13.44, 52.493], size: 22, at: 0.3 }],
  rivers: [{ path: SPREE, width: 5 }, { path: DAHME, width: 4 }],
  lakes: [{ polygon: MUEGGEL }],
  marches: [{ path: [MITTE, [13.45, 52.5], [13.5, 52.478], [13.54, 52.458], RATHAUS], at: 0.15, dur: Math.max(1.2, r(tBesetzt) - 0.3), color: 'yellow', sound: 'march', size: 10 }],
  pins: [{ label: 'Rathaus', pos: RATHAUS, at: Math.max(0.5, r(tKoepenick) + 0.3), side: 'left', color: 'red', size: 1.6, labelSize: 32 }],
  overlays: [{ type: 'date', at: 0.1, text: '16. Oktober 1906', size: 30 }, { type: 'keyword', at: Math.max(0.2, r(tKoepenick) - 0.1), text: 'nach Köpenick', pos: [0.5, 0.14], size: 66, color: C.gold }],
}));

// 11 — Rathaus besetzt
sc('stage', tBesetzt, (r) => ({
  bg: { sky: 'day', ground: 'stone', horizon: 0.82 }, ambience: 'city',
  bgLayers: [{ draw: 'rathaus', p: { hz: 0.82, s: 0.68, x: 0.55 } }],
  actors: [
    { id: 'grenadier', x: 0.47, y: 0.86, scale: 0.7, facing: 'right', pose: 'hold' },
    { id: 'grenadier2', x: 0.66, y: 0.86, scale: 0.7, facing: 'left', pose: 'hold' },
    { id: 'voigt', x: 0.2, y: 0.98, scale: 1.1, facing: 'right', pose: 'point', expr: 'happy', look: 6 },
  ],
  camera: { zoom: [1.0, 1.07], focus: [0.5, 0.7] },
  overlays: [{ type: 'keyword', at: 0.1, text: 'Rathaus besetzt!', pos: [0.5, 0.06], size: 62, color: C.gold }],
  sfx: [{ at: 0.15, name: 'thunk', gain: -26 }],
}));

// 12 — mayor arrested
sc('stage', tLaesst, (r) => ({
  bg: { interior: 'office', color: '#d8cbb0' }, ambience: 'none',
  props: [{ type: 'table', x: 0.86, y: 0.97, scale: 1.3 }],
  actors: [
    { id: 'grenadier', x: 0.22, y: 0.95, scale: 1.05, facing: 'right', pose: 'hold', look: 6 },
    { id: 'mayor', x: 0.62, y: 0.95, scale: 1.15, facing: 'left', pose: 'idle', expr: 'surprised', mouth: 'o', poses: [{ at: r(tVerhaften) - 0.15, pose: 'surrender', expr: 'worried', mouth: 'o' }] },
  ],
  overlays: [{ type: 'name', at: 0.1, title: 'Georg Langerhans', sub: 'Bürgermeister von Köpenick', pos: [0.5, 0.1], size: 34 }, { type: 'emphasis', at: r(tVerhaften) - 0.05, text: 'verhaftet!', pos: [0.5, 0.23], size: 46 }],
}));

// 13 — die Stadtkasse
sc('stage', tKasse, (r) => ({
  bg: { flat: '#1f3a2c' }, ambience: 'none',
  layers: [{ draw: 'burst', fadeIn: 0, p: { c1: '#1f3a2c', c2: '#28503b', cy: 0.55, spin: 0.2 } }, { draw: 'cashbox', at: 0, fadeIn: 0, p: { x: 0.5, y: 0.6, s: 1.15, openAt: Math.max(0.3, r(tAushaend) - 0.2) } }, { draw: 'vignette', front: true, fadeIn: 0 }],
  overlays: [{ type: 'keyword', at: 0.1, text: 'die Stadtkasse', pos: [0.5, 0.13], size: 70, color: C.gold }],
  sfx: [{ at: Math.max(0.3, r(tAushaend) - 0.2), name: 'coins', gain: -22 }, { at: Math.max(0.3, r(tAushaend) - 0.2) + 0.3, name: 'coins', gain: -28 }],
}));

// 14 — sogar eine Quittung
sc('stage', tUnt, (r) => ({
  bg: { flat: '#2a3550' }, ambience: 'none',
  layers: [{ draw: 'receipt', at: 0, fadeIn: 0, p: { x: 0.5, y: 0.58, s: 1.0, signAt: Math.max(0.4, r(tQuitt) - 0.3), date: 'Köpenick, 16.10.1906' } }, { draw: 'vignette', front: true, fadeIn: 0 }],
  overlays: [{ type: 'keyword', at: r(tQuitt) - 0.15, text: 'Sogar mit Quittung!', pos: [0.5, 0.1], size: 64, color: C.gold }],
  sfx: [{ at: 0.05, name: 'paper', gain: -24 }, { at: Math.max(0.4, r(tQuitt) - 0.3), name: 'paper', gain: -30 }],
}));

// 15 — geschnappt
sc('stage', tTage, (r) => ({
  bg: { sky: 'night', ground: 'stone', horizon: 0.76 }, ambience: 'none',
  bgLayers: [{ draw: 'berlinStreet', p: { hz: 0.76, seed: 6, night: true, lamps: [0.5] } }],
  actors: [
    { id: 'police', x: 0.22, y: 0.95, scale: 1.0, facing: 'right', pose: 'point', expr: 'angry', enter: { from: 'left', at: 0.0, dur: 0.6 } },
    { id: 'voigt_civil', x: 0.52, y: 0.96, scale: 1.05, facing: 'left', pose: 'idle', expr: 'worried', poses: [{ at: r(tGeschnappt) - 0.2, pose: 'surrender', expr: 'surprised', mouth: 'o' }] },
    { id: 'police', x: 0.82, y: 0.95, scale: 1.0, facing: 'left', pose: 'point', expr: 'angry', enter: { from: 'right', at: 0.1, dur: 0.6 } },
  ],
  layers: [{ draw: 'bars', front: true, at: r(tGeschnappt) - 0.25, fadeIn: 0 }],
  overlays: [{ type: 'caption', at: 0.05, text: 'Ein paar Tage später', pos: [0.5, 0.11], size: 40 }, { type: 'emphasis', at: r(tGeschnappt) - 0.05, text: 'geschnappt!', pos: [0.5, 0.21], size: 50 }],
  sfx: [{ at: r(tGeschnappt) - 0.05, name: 'thunk', gain: -18 }, { at: 0.1, name: 'alarm', gain: -38 }],
}));

// 16 — ganz Deutschland lacht
sc('stage', tAber, (r) => ({
  bg: { flat: '#f2c94c' }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'burst', fadeIn: 0, p: { c1: '#f2c94c', c2: '#f7dc7a', cy: 0.42 } }, { draw: 'newspaper', at: 0, fadeIn: 0, p: { x: 0.5, y: 0.42, s: 0.92 } }, { draw: 'haha', front: true, at: r(tLacht) - 0.2, p: { y0: 0.6, n: 8 } }],
  actors: [
    { id: 'citizen1', x: 0.16, y: 1.06, scale: 0.95, facing: 'right', pose: 'cheer', expr: 'happy', mouth: 'open', talk: [[0.2, 2]] },
    { id: 'citizen2', x: 0.5, y: 1.08, scale: 0.95, facing: 'right', pose: 'cheer', expr: 'happy', mouth: 'open', talk: [[0.2, 2]] },
    { id: 'citizen3', x: 0.84, y: 1.06, scale: 0.95, facing: 'left', pose: 'cheer', expr: 'happy', mouth: 'open', talk: [[0.2, 2]] },
  ],
  overlays: [{ type: 'keyword', at: 0.15, text: 'Ganz Deutschland lacht!', pos: [0.5, 0.06], size: 58, dark: true }],
  sfx: [{ at: 0.05, name: 'whoosh', gain: -24 }, { at: 0.75, name: 'paper', gain: -26 }],
  beds: [{ from: r(tLacht) - 0.3, to: r(tKaiser) + 0.2, name: 'crowd', gain: -30 }],
}));

// 17 — the Kaiser pardons him
sc('stage', tKaiser, (r) => ({
  bg: { interior: 'palace', color: '#ecdcb8', carpet: '#8e2b2b' }, ambience: 'none',
  actors: [{ id: 'kaiser', x: 0.24, y: 0.97, scale: 1.2, facing: 'right', pose: 'explain', expr: 'happy', mouth: 'smile', look: 6 }],
  layers: [{ draw: 'stampDoc', at: 0.05, p: { x: 0.68, y: 0.55, s: 0.62, stampAt: Math.max(0.5, r(tBegn) + 0.05) } }],
  overlays: [{ type: 'name', at: 0.1, title: 'Kaiser Wilhelm II.', sub: 'Deutscher Kaiser', pos: [0.5, 0.1], size: 38 }],
  sfx: [{ at: Math.max(0.5, r(tBegn) + 0.05) + 0.15, name: 'thunk', gain: -18 }],
}));

// 18 — Köpenickiade
sc('stage', tBis, (r) => ({
  bg: { flat: '#1b2133' }, ambience: 'none', transition: 'flash',
  layers: [{ draw: 'burst', fadeIn: 0, p: { c1: '#1b2133', c2: '#232b42', cy: 0.36, spin: 0.15 } }, { draw: 'dictCard', at: r(tStreich) - 0.1, p: { x: 0.5, y: 0.36, s: 1.0, defAt: 0.3, typeAt: r(tKoep) - r(tStreich) + 0.1 } }],
  actors: [{ id: 'voigt', x: 0.5, y: 1.08, scale: 1.4, facing: 'right', pose: 'idle', expr: 'happy', mouth: 'smile', look: 0, poses: [{ at: Math.max(0.3, r(tKoep)), pose: 'salute', weapon: null, expr: 'happy', mouth: 'smile' }] }],
  overlays: [{ type: 'keyword', at: 0.05, text: 'Bis heute nennt man das:', pos: [0.5, 0.09], size: 52 }],
  sfx: [{ at: Math.max(0.3, r(tKoep)), name: 'pop', gain: -24 }],
}));
// background score: original march composed for this video (tools/score.py -> music.wav)
S.music = [{ from: 0, to: +(END + 0.6).toFixed(2), file: 'music.wav', gain: -15 }];

S.scenes.forEach((x) => (x.overlays || []).forEach((o) => { if (o.type === 'keyword' && !o.cps) o.cps = 0.026; })); // fast typing for Shorts
fs.writeFileSync(path.join(DIR, 'script.json'), JSON.stringify(S, null, 1));
if (HAVE_VOICE) { cp.execFileSync('python3', [path.join(DIR, 'tools', 'score.py'), path.join(DIR, 'music.wav'), '--dur', String(+(END + 0.6).toFixed(2))], { stdio: 'inherit' }); }
console.log((HAVE_VOICE ? 'voice timing' : 'PLACEHOLDER timing (no voice yet)') + `, ${S.scenes.length} scenes, ends ${END.toFixed(2)} s`);
SENTS.forEach((s) => console.log(`${s.start.toFixed(2).padStart(6)} ${s.end.toFixed(2).padStart(6)}  ${s.text}`));
