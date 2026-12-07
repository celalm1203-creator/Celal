#!/usr/bin/env node
/* Builds script.json for the Short "Hiroo Onoda – 29 Jahre im Dschungel" (vertical, German).
   Timing, best source first:
     whisper.json  word timestamps  -> exact keyword sync
     align.json    sentence table from tools/align.py (words spread inside each sentence)
     (none)        estimate from letter counts -> silent draft before the voice exists
   node build.js            writes script.json */
const fs = require('fs'), path = require('path');
const DIR = __dirname;
const has = (f) => fs.existsSync(path.join(DIR, f));
const norm = (x) => x.toLowerCase().replace(/[^a-z0-9äöüß]/g, '');

// ---------------------------------------------------------------- timing backbone
function sentencesOf(text) { // same split as tools/align.py
  text = text.replace(/\n/g, ' \n ').replace(/[ \t\r\f\v]+/g, ' ').replace(/ ?\n ?/g, '\n').trim();
  return text.split(/(?<=[.!?…:;])\s+|\s*\n\s*/).map((s) => s.trim()).filter((s) => /\w/.test(s));
}
const weight = (s) => (s.match(/[\p{L}\p{N}_]/gu) || []).length + (s.match(/\d/g) || []).length * 2.5 + 4;
let SENT, DUR, SOURCE;
if (has('align.json')) {
  const a = JSON.parse(fs.readFileSync(path.join(DIR, 'align.json'), 'utf8'));
  SENT = a.sentences.map((s) => ({ s: s.start, e: s.end, text: s.text })); DUR = a.duration; SOURCE = 'align.json';
} else {
  const RATE = 15.5, GAP = 0.32; let t = 0.1;
  SENT = sentencesOf(fs.readFileSync(path.join(DIR, 'text.txt'), 'utf8')).map((text) => { const d = weight(text) / RATE; const o = { s: t, e: t + d, text }; t += d + GAP; return o; });
  DUR = SENT[SENT.length - 1].e + 0.3; SOURCE = 'estimate';
}
let WORDS;
if (has('whisper.json')) {
  WORDS = JSON.parse(fs.readFileSync(path.join(DIR, 'whisper.json'), 'utf8')).flatMap((s) => s.words.map((w) => ({ s: w[0], e: w[1], w: norm(w[2]) }))).filter((w) => w.w);
  SOURCE += ' + whisper';
} else { // spread the words of each sentence by letter count
  WORDS = SENT.flatMap((st) => {
    const ws = st.text.split(/\s+/).filter((w) => norm(w)); const wt = ws.map((w) => norm(w).length + 1); const tot = wt.reduce((a, b) => a + b, 0);
    let acc = 0; return ws.map((w, i) => { const s = st.s + (st.e - st.s) * acc / tot; acc += wt[i]; return { s, e: st.s + (st.e - st.s) * acc / tot, w: norm(w) }; });
  });
}
// find a phrase (or one of several spellings) at/after `from`
function find(phrase, from = 0) {
  for (const alt of [].concat(phrase)) {
    const toks = alt.split(/\s+/).map(norm).filter(Boolean);
    for (let i = 0; i < WORDS.length; i++) {
      if (WORDS[i].s < from - 0.05) continue;
      let ok = true;
      for (let k = 0; k < toks.length; k++) { const w = WORDS[i + k]; if (!w || !(w.w === toks[k] || w.w.startsWith(toks[k]))) { ok = false; break; } }
      if (ok) return { s: WORDS[i].s, e: WORDS[i + toks.length - 1].e };
    }
  }
  throw new Error(`phrase not found after ${from}: "${phrase}"`);
}
let CUR = 0;
const W = (phrase, from) => { const r = find(phrase, from != null ? from : CUR); CUR = r.s; return r.s; };
const WE = (phrase, from) => find(phrase, from != null ? from : CUR).e;

const S = { title: 'Hiroo Onoda – 29 Jahre im Dschungel', format: 'short', fps: 30, duck: 0.62, sfxLevel: 0, musicLevel: 0, music: [], sfx: [], beds: [], cast: {}, scenes: [] };
const HAS_CTA = SENT.some((s) => /abonniere/i.test(s.text));
const CTA_TAIL = 3.6; // seconds of visual-only call to action when the recording has none
const END = HAS_CTA ? DUR + 0.6 : SENT[SENT.length - 1].e + 0.5 + CTA_TAIL;
if (has('voice.mp3')) { S.audio = 'voice.mp3'; S.tail = +(END - DUR).toFixed(2); } else S.duration = +END.toFixed(2);
function sc(type, t0, f) { const r = (x) => +(x - t0).toFixed(2); const o = f(r); S.scenes.push(Object.assign({ type, start: +t0.toFixed(2) }, o)); return o; }
const bed = (from, to, name, gain = -36) => S.beds.push({ from: +from.toFixed(2), to: +to.toFixed(2), name, gain });
const music = (from, to, mood, gain = -38) => S.music.push({ from: +from.toFixed(2), to: +to.toFixed(2), mood, gain });

// ---------------------------------------------------------------- colours (fixed for the whole video)
const C = { japan: '#c62828', phil: '#e3b23c', gold: '#ffd54a', khaki: '#8a7a4c', khakiD: '#7d6c40' };
const OL = '#3a2a20';
const GEO = { tokyo: [139.7, 35.7], lubang: [120.12, 13.82], manila: [120.98, 14.6] };

// ---------------------------------------------------------------- cast (research: Type 98 field uniform, olive-khaki; field cap with yellow star;
// officers: peaked cap with red band; Taniguchi in 1974 a civilian bookseller; Suzuki a 24-year-old traveller with a camera)
const CAP = `<path d="M-48,-338C-50,-392 48,-392 48,-338Z" fill="${C.khakiD}" stroke="${OL}" stroke-width="3.4" stroke-linejoin="round"/>` +
  `<path d="M-30,-342H58C52,-330 12,-328 -30,-334Z" fill="#5c4f2e" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/>` +
  `<path d="M4,-375L6.2,-367.1L12.6,-366.8L7.6,-362.8L9.3,-356.7L4,-360.2L-1.3,-356.7L0.4,-362.8L-4.6,-366.8L1.8,-367.1Z" fill="#e3b23c" stroke="${OL}" stroke-width="1.6" stroke-linejoin="round"/>`;
const TABS = `<rect x="-24" y="-278" width="13" height="9" fill="#c62828" stroke="${OL}" stroke-width="1.6"/><rect x="11" y="-278" width="13" height="9" fill="#c62828" stroke="${OL}" stroke-width="1.6"/>`;
const PATCHES = `<rect x="-26" y="-214" width="18" height="15" fill="#a3925f" stroke="${OL}" stroke-width="1.8" transform="rotate(-8 -17 -206)"/><rect x="12" y="-190" width="16" height="13" fill="#6f6238" stroke="${OL}" stroke-width="1.8" transform="rotate(10 20 -183)"/>`;
const CAMERA = `<g transform="translate(6,-6)"><rect x="-16" y="-21" width="12" height="8" fill="#2b2b2b" stroke="${OL}" stroke-width="2"/><rect x="-20" y="-14" width="40" height="26" rx="4" fill="#2b2b2b" stroke="${OL}" stroke-width="2.6"/><circle cx="3" cy="-1" r="9" fill="#7d8a96" stroke="${OL}" stroke-width="2.4"/><circle cx="3" cy="-1" r="4" fill="#2b2b2b"/></g>`;
const RIFLE_GROUND = `<g transform="translate(0,-10)"><path d="M-96,-6H74V2H-72L-84,16H-102L-98,0Z" fill="#7a4b2a" stroke="${OL}" stroke-width="2.6" stroke-linejoin="round"/><rect x="-72" y="-10" width="146" height="6" fill="#444" stroke="${OL}" stroke-width="2"/></g>`;
const soldier = (o) => Object.assign({ skin: '#f2c9a0', hair: 'short', hairColor: 'black', headwear: { type: 'svg', svg: CAP }, garment: 'jacket', color: C.khaki, pockets: true, belt: '#5a3a22', buckle: '#9a8a6a', trousers: C.khaki, puttees: C.khaki, shoes: '#4a3020', extra: TABS, weapon: { type: 'rifle-upright' } }, o || {});
S.cast = {
  onoda: soldier(),
  onoda74: soldier({ extra: TABS + PATCHES }),
  akatsu: soldier({ skin: '#eec39a' }),
  shimada: soldier({ skin: '#e9bd93', mustache: 'thin', hairColor: 'black' }),
  kozuka: soldier({ skin: '#f0c69c' }),
  taniguchi44: { skin: '#edc298', hairColor: 'black', mustache: 'thin', headwear: { type: 'peaked-cap', color: C.khakiD, band: '#a8242a', emblem: { type: 'star', color: '#e3b23c' } }, garment: 'jacket', color: C.khaki, pockets: true, belt: '#5a3a22', buckle: '#c9a24a', trousers: C.khaki, boots: '#4a3020', bootsHigh: true, epaulettes: '#c9a24a', extra: TABS },
  taniguchi74: { skin: '#e8bd94', hair: 'balding', hairColor: 'grey', mustache: 'thin', beardColor: 'grey', glasses: true, garment: 'jacket', color: '#5a5f6a', lapels: '#474c57', tie: '#7a1f1f', trousers: '#5a5f6a', shoes: '#222', weapon: { type: 'scroll' } },
  suzuki: { skin: '#f2c9a0', hair: 'shoulder', hairColor: 'black', garment: 'shirt', color: '#d9773a', trousers: '#3d5a80', shoes: '#5a3a22', weapon: { type: 'svg', svg: CAMERA } },
};

// jungle stage base
const JUNGLE = (seed, o) => Object.assign({ bg: { sky: 'day', ground: 'grass', horizon: 0.64, seed }, ambience: 'none', bgLayers: [{ draw: 'jungleBack', p: { hz: 0.64, seed } }] }, o || {});
const FRONT = (p) => ({ draw: 'jungleFront', front: true, fadeIn: 0, p: p || {} });
const JAPAN = (o) => Object.assign({ countries: ['Japan'], color: C.japan, opacity: 0.62 }, o || {});
const PHIL = (o) => Object.assign({ countries: ['Philippines'], color: C.phil, opacity: 0.62 }, o || {});

// ================================================================= 1. hook
const t1945 = W(['neunzehnhundertfünfundvierzig', '1945'], 0);
const tDoch = W('Doch ein Soldat'), t29 = W(['neunundzwanzig', '29']), tWeiter = W('weiter');
const t1944 = W(['Neunzehnhundertvierundvierzig', '1944']);
sc('map', 0, (r) => ({
  camera: [{ at: 0, center: [138, 24], span: 62 }, { at: r(tDoch), center: [134, 30], span: 40, dur: r(tDoch) }],
  regions: [JAPAN({ at: 0.15, label: 'Japan', labelAt: [141.5, 41.5], size: 30 })],
  labels: [{ text: 'Pazifik', pos: [150, 22], at: 0.3, size: 26 }],
  overlays: [
    { type: 'date', text: '1945', at: 0 },
    { type: 'keyword', text: 'Zweiter Weltkrieg', at: 0.1, pos: [0.5, 0.17], size: 52 },
    { type: 'emphasis', text: 'ENDE: 1945', at: r(t1945), pos: [0.5, 0.27], size: 46 },
  ],
}));
sc('stage', tDoch, (r) => JUNGLE(4, {
  transition: 'flash',
  camera: { keys: [{ at: 0, zoom: 1.18, focus: [0.5, 0.7] }, { at: 0.2, zoom: 1.0, focus: [0.5, 0.62], dur: 2.4 }] },
  actors: [{ id: 'onoda', x: 0.5, y: 0.93, scale: 1.18, pose: 'aim', expr: 'angry', weapon: { type: 'rifle' } }],
  layers: [FRONT()],
  overlays: [
    { type: 'keyword', text: 'Doch EIN Soldat…', at: 0.05, pos: [0.5, 0.13], size: 52 },
    { type: 'counter', from: 0, to: 29, dur: 0.9, at: r(t29) - 0.1, suffix: ' Jahre', icon: 'none', pos: [0.5, 0.27], size: 96, color: C.gold },
    { type: 'keyword', text: '…kämpfte weiter!', at: r(tWeiter) - 0.1, pos: [0.5, 0.37], size: 50 },
  ],
  sfx: [{ at: 0.25, name: 'gunshot', gain: -27 }],
}));

// ================================================================= 2. 1944: Onoda is sent to Lubang
const tDer = W('Der japanische'), tHiroo = W('Hiroo'), tWird = W('wird auf'), tLubang = W('Lubang'), tBefehl = W('Sein Befehl'), tErgib = W('Ergib');
sc('map', t1944, (r) => ({
  camera: { center: [131, 26], span: 40 },
  regions: [JAPAN({ at: 0 })],
  overlays: [{ type: 'date', text: '1944' }, { type: 'anim', draw: 'bigDate', at: 0.0, fadeIn: 0, p: { text: '1944', y: 0.22, size: 96 } }],
  sfx: [{ at: 0.05, name: 'impact', gain: -30 }],
}));
sc('stage', tDer, (r) => ({
  bg: { flat: '#efe5d0' }, ambience: 'none',
  props: [{ type: 'flagpole', x: 0.76, y: 0.9, scale: 1.1, color: '#ffffff', emblem: { type: 'rising-sun', color: '#c62828' } }],
  actors: [{ id: 'onoda', x: 0.42, y: 0.92, scale: 1.2, pose: 'idle', expr: 'neutral', enter: { from: 'pop', at: 0 }, poses: [{ at: r(tHiroo) + 0.1, pose: 'salute' }] }],
  overlays: [{ type: 'name', title: 'Hiroo Onoda', sub: 'Leutnant · Japanische Armee', at: r(tHiroo) - 0.1, pos: [0.5, 0.16], size: 46 }],
}));
sc('map', tWird, (r) => ({
  camera: [{ at: 0, center: [131, 25], span: 38 }, { at: Math.max(1.4, r(tLubang) + 0.1), center: [120.45, 14.05], span: 2.4, dur: Math.max(1.0, r(tLubang) - 0.6) }],
  regions: [JAPAN({ at: 0 }), PHIL({ at: 0.25, label: 'Philippinen', labelAt: [124.5, 9.5], size: 28 })],
  arrows: [{ path: [GEO.tokyo, [131, 27], [124, 19], [120.4, 14.3]], color: 'red', at: 0.1, dur: 0.9, width: 12, until: r(tLubang) - 0.5 }],
  pins: [{ label: 'Lubang', pos: GEO.lubang, at: r(tLubang), side: 'left', color: 'yellow' }, { label: 'Manila', pos: GEO.manila, at: r(tLubang) + 0.3, side: 'right', color: 'white' }],
  overlays: [{ type: 'date', text: '1944' }, { type: 'keyword', text: 'Insel Lubang', at: r(tLubang), pos: [0.5, 0.2], size: 58 }],
}));
sc('stage', tBefehl, (r) => ({
  bg: { interior: 'war-room' }, ambience: 'none',
  actors: [
    { id: 'taniguchi44', x: 0.27, y: 0.92, scale: 1.05, pose: 'point', expr: 'angry', talk: [[0, r(tErgib) + 1.2]] },
    { id: 'onoda', x: 0.74, y: 0.92, scale: 1.05, facing: 'left', pose: 'salute', expr: 'neutral' },
  ],
  overlays: [
    { type: 'name', title: 'Major Taniguchi', sub: 'sein Kommandant', at: 0.05, pos: [0.5, 0.2], size: 34 },
    { type: 'keyword', text: 'Sein Befehl:', at: 0.05, pos: [0.5, 0.07], size: 46 },
    { type: 'emphasis', text: 'ERGIB DICH NIEMALS!', at: r(tErgib), pos: [0.5, 0.42], size: 46 },
  ],
  sfx: [{ at: r(tErgib), name: 'drum', gain: -26 }],
}));

// ================================================================= 3. the war ends, leaflets, he stays in the jungle
const tKurz = W('Kurz darauf'), tEndet = W('endet der Krieg'), tFlug = W('Flugblätter'), tDoch2 = W('Doch Onoda hält'), tTrick = W('Trick'), tUnd = W('und bleibt'), tDsch = W('Dschungel');
sc('stage', tKurz, (r) => ({
  bg: { sky: 'overcast', ground: 'grass', horizon: 0.66, seed: 8, backdrop: 'hills' }, ambience: 'none',
  props: [{ type: 'flagpole', x: 0.5, y: 0.8, scale: 1.25, color: '#ffffff', emblem: null, at: 0.1 }],
  armies: [{ unit: 'onoda', rows: 2, cols: 6, x0: 0.06, x1: 0.94, yBack: 0.86, yFront: 0.96, scale: 0.55, facing: 'right', pose: 'idle' }],
  overlays: [
    { type: 'date', text: 'August 1945' },
    { type: 'emphasis', text: 'DER KRIEG IST VORBEI', at: Math.min(0.3, r(tEndet)), pos: [0.5, 0.22], size: 44, color: '#2e7d32' },
  ],
}));
sc('stage', tFlug, (r) => JUNGLE(6, {
  props: [{ type: 'plane', x: -0.25, y: 0.2, scale: 0.65, color: '#9aa3ad', moveX: 0.75 }],
  layers: [{ draw: 'leaflets', at: 0.1, fadeIn: 0, p: { n: 18, seed: 5, fall: 1.25, stagger: 0.045, y1a: 0.74, y1b: 0.97 } }, FRONT()],
  actors: [{ id: 'onoda', x: 0.22, y: 0.97, scale: 0.9, pose: 'idle', expr: 'surprised', look: 2 }],
  overlays: [{ type: 'keyword', text: 'Flugblätter', at: 0.1, pos: [0.5, 0.36], size: 56 }, { type: 'caption', text: '„Der Krieg ist vorbei!“', at: 0.8, pos: [0.5, 0.45], size: 30 }],
  beds: [{ from: 0, name: 'plane', gain: -32 }],
}));
sc('stage', tDoch2, (r) => JUNGLE(7, {
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.62] }, { at: 0.2, zoom: 1.22, focus: [0.5, 0.66], dur: 2.0 }] },
  layers: [{ draw: 'leaflets', fadeIn: 0, p: { n: 9, seed: 11, still: true, y1a: 0.86, y1b: 0.98 } }],
  actors: [{ id: 'onoda', x: 0.5, y: 0.93, scale: 1.15, pose: 'read', expr: 'neutral', weapon: { type: 'letter' },
    poses: [{ at: r(tTrick) - 0.25, pose: 'fist', expr: 'angry', mouth: 'shout', weapon: { type: 'letter' } }], talk: [[r(tTrick) - 0.2, r(tTrick) + 0.6]] }],
  overlays: [{ type: 'bubble', text: 'Ein Trick des Feindes!', at: r(tTrick) - 0.15, pos: [0.6, 0.36], size: 32 }],
}));
sc('stage', tUnd, (r) => JUNGLE(9, {
  dark: 0.25,
  actors: [{ id: 'onoda', x: 0.38, y: 0.95, scale: 1.0, pose: 'idle', expr: 'angry', moves: [{ at: 0.1, to: 0.72, dur: 1.6 }], exit: { to: 'fade', at: 1.1, dur: 0.6 } }],
  layers: [FRONT({ s: 1.15 })],
  overlays: [{ type: 'keyword', text: '…und bleibt im Dschungel', at: 0.05, pos: [0.5, 0.18], size: 48 }],
}));

// ================================================================= 4. comrades gone, alone
const tKam = W('Seine Kameraden'), tErg = W('ergeben sich'), tSterb = W('sterben'), tAllein = W('Onoda ist allein');
sc('stage', tKam, (r) => JUNGLE(12, {
  actors: [
    { id: 'akatsu', x: 0.16, y: 0.94, scale: 0.85, pose: 'idle', poses: [{ at: r(tErg) - 0.15, pose: 'surrender', expr: 'worried', weapon: null }], exit: { to: 'left', at: r(tErg) + 0.3, dur: 0.9 } },
    { id: 'onoda', x: 0.4, y: 0.95, scale: 0.9, pose: 'idle', expr: 'neutral', poses: [{ at: r(tSterb) + 0.1, expr: 'sad' }] },
    { id: 'shimada', x: 0.63, y: 0.94, scale: 0.85, facing: 'left', pose: 'idle', exit: { to: 'fade', at: r(tSterb) - 0.15, dur: 0.5 } },
    { id: 'kozuka', x: 0.85, y: 0.94, scale: 0.85, facing: 'left', pose: 'idle', exit: { to: 'fade', at: r(tSterb) + 0.25, dur: 0.5 } },
  ],
  overlays: [
    { type: 'keyword', text: 'Seine Kameraden', at: 0.05, pos: [0.5, 0.14], size: 50 },
    { type: 'keyword', text: '1950', at: r(tErg) - 0.1, pos: [0.2, 0.42], size: 40 },
    { type: 'keyword', text: '† 1954', at: r(tSterb) - 0.15, pos: [0.62, 0.36], size: 40, color: '#ff8a80' },
    { type: 'keyword', text: '† 1972', at: r(tSterb) + 0.25, pos: [0.84, 0.44], size: 40, color: '#ff8a80' },
  ],
}));
sc('stage', tAllein, (r) => JUNGLE(13, {
  bg: { sky: 'night', ground: 'grass', horizon: 0.64, seed: 13 }, dark: 0.18,
  camera: { keys: [{ at: 0, zoom: 1.35, focus: [0.5, 0.72] }, { at: 0.1, zoom: 1.0, focus: [0.5, 0.62], dur: 2.2 }] },
  actors: [{ id: 'onoda', x: 0.5, y: 0.94, scale: 0.95, pose: 'sad', expr: 'sad' }],
  layers: [FRONT()],
  overlays: [{ type: 'keyword', text: 'allein.', at: 0.15, pos: [0.5, 0.32], size: 70 }],
}));

// ================================================================= 5. 1974: Suzuki finds him
const t1974 = W(['Neunzehnhundertvierundsiebzig', '1974']), tFindet = W('findet ihn'), tAbent = W('Abenteurer');
const tSagt = W('Doch Onoda sagt'), tOhne = W('Ohne Befehl'), tNicht = WE('mich nicht');
sc('stage', t1974, (r) => JUNGLE(15, {
  props: [{ type: 'tent', x: 0.14, y: 0.86, scale: 0.75, color: '#3d6fa8', at: 0 }, { type: 'campfire', x: 0.34, y: 0.92, scale: 0.8, at: 0 }],
  actors: [
    { id: 'suzuki', x: 0.3, y: 0.96, scale: 0.95, pose: 'present', expr: 'surprised', mouth: 'o', enter: { from: 'left', at: Math.max(0.2, r(tFindet) - 0.2), dur: 0.9 } },
    { id: 'onoda74', x: 0.74, y: 0.95, scale: 1.0, facing: 'left', pose: 'idle', expr: 'surprised', enter: { from: 'right', at: Math.max(0.4, r(tFindet)), dur: 0.9 } },
  ],
  overlays: [
    { type: 'date', text: '1974' },
    { type: 'counter', from: 1945, to: 1974, dur: Math.max(0.8, r(tFindet) - 0.1), at: 0, locale: 'es-ES', icon: 'none', pos: [0.5, 0.17], size: 100, color: C.gold },
    { type: 'name', title: 'Norio Suzuki', sub: 'Abenteurer aus Japan, 24', at: r(tAbent), pos: [0.5, 0.34], size: 36 },
  ],
  beds: [{ from: 0, name: 'fire', gain: -40 }],
}));
sc('stage', tSagt, (r) => JUNGLE(16, {
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.62] }, { at: 0.2, zoom: 1.12, focus: [0.42, 0.64], dur: 2.5 }] },
  actors: [
    { id: 'onoda74', x: 0.3, y: 0.95, scale: 1.05, pose: 'fold', expr: 'angry', talk: [[Math.max(0, r(tOhne) - 0.05), r(tNicht)]], poses: [{ at: r(tOhne), pose: 'talk' }] },
    { id: 'suzuki', x: 0.74, y: 0.96, scale: 0.98, facing: 'left', pose: 'idle', expr: 'worried' },
  ],
  overlays: [{ type: 'bubble', text: 'Ohne Befehl? NIEMALS!', at: Math.max(0.1, r(tOhne) - 0.05), pos: [0.54, 0.4], size: 34 },
    { type: 'caption', text: '„…meines Kommandanten“', at: r(find('Kommandanten', tOhne).s), pos: [0.5, 0.15], size: 30 }],
}));

// ================================================================= 6. the commander comes, Onoda lays down his rifle
const tAlso = W('Also reist'), tVerl = W('verliest'), tErst = W('Erst dann'), tWaffe = W('Waffe nieder'), tNach = W('nach'), tUniform = W('noch immer in Uniform');
const tMap2End = Math.min(tVerl - 0.15, tAlso + 2.2);
sc('map', tAlso, (r) => ({
  camera: { center: [130, 25], span: 36 },
  regions: [JAPAN({ at: 0 }), PHIL({ at: 0 })],
  arrows: [{ path: [GEO.tokyo, [131, 27], [124, 19], [120.4, 14.3]], color: 'yellow', at: 0.15, dur: 1.1, width: 12 }],
  pins: [{ label: 'Lubang', pos: GEO.lubang, at: 0.1, side: 'left', color: 'yellow' }],
  overlays: [{ type: 'date', text: 'März 1974' }, { type: 'keyword', text: 'sein alter Kommandant', at: 0.2, pos: [0.5, 0.16], size: 46 }],
  beds: [{ from: 0, name: 'plane', gain: -34 }],
}));
sc('stage', tMap2End, (r) => JUNGLE(18, {
  actors: [
    { id: 'taniguchi74', x: 0.28, y: 0.95, scale: 1.0, pose: 'read', expr: 'neutral', talk: [[0.1, r(tErst) - 0.1]] },
    { id: 'onoda74', x: 0.72, y: 0.95, scale: 1.02, facing: 'left', pose: 'idle', expr: 'surprised', poses: [{ at: 0.5, pose: 'salute', expr: 'neutral' }] },
  ],
  overlays: [{ type: 'name', title: 'Yoshimi Taniguchi', sub: 'sein Kommandant von 1944', at: 0.1, pos: [0.5, 0.16], size: 38 }],
}));
sc('stage', tErst, (r) => JUNGLE(19, {
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.62] }, { at: 0.2, zoom: 1.18, focus: [0.56, 0.66], dur: 1.8 }] },
  props: [{ type: 'svg', svg: RIFLE_GROUND, x: 0.6, y: 0.965, scale: 1.25, at: r(tWaffe) + 0.15 }],
  actors: [
    { id: 'taniguchi74', x: 0.2, y: 0.95, scale: 0.95, pose: 'idle', expr: 'sad', weapon: null },
    { id: 'onoda74', x: 0.6, y: 0.95, scale: 1.08, facing: 'left', pose: 'present', expr: 'sad', weapon: { type: 'rifle' }, poses: [{ at: r(tWaffe) + 0.1, pose: 'sad', weapon: null }] },
  ],
  overlays: [{ type: 'keyword', text: 'Er legt die Waffe nieder', at: r(tWaffe) - 0.1, pos: [0.5, 0.18], size: 46 }],
  sfx: [{ at: r(tWaffe) + 0.15, name: 'thunk', gain: -24 }],
}));
sc('stage', tNach, (r) => ({
  bg: { sky: 'sunset', ground: 'grass', horizon: 0.64, seed: 21 }, ambience: 'none', bgLayers: [{ draw: 'jungleBack', p: { hz: 0.64, seed: 21 } }],
  camera: { keys: [{ at: 0, zoom: 1.0, focus: [0.5, 0.62] }, { at: 0.1, zoom: 1.12, focus: [0.5, 0.6], dur: 3.0 }] },
  grade: [{ at: 0.2, sepia: 0.3, sat: 0.9, dur: 1.6 }],
  actors: [{ id: 'onoda74', x: 0.5, y: 0.95, scale: 1.2, pose: 'salute', expr: 'neutral', weapon: null }],
  overlays: [
    { type: 'counter', from: 0, to: 29, dur: 1.0, at: 0, suffix: ' Jahre', icon: 'none', pos: [0.5, 0.17], size: 100, color: C.gold },
    { type: 'caption', text: 'noch immer in Uniform', at: r(tUniform), pos: [0.5, 0.3], size: 36 },
  ],
}));

// ================================================================= 7. question + call to action
const tWaerst = W('Wärst du');
let tWenn, tAbo, tLike;
if (HAS_CTA) { tWenn = W('Wenn dir das Video'); tAbo = W('abonniere'); tLike = W('Like'); }
else { tWenn = WE('geblieben') + 0.5; tAbo = tWenn + 0.75; tLike = tWenn + 1.85; }
sc('stage', tWaerst, (r) => ({
  bg: { flat: '#2b2420' }, ambience: 'none', transition: 'fade',
  actors: [{ id: 'onoda74', x: 0.5, y: 0.95, scale: 1.15, pose: 'idle', expr: 'neutral', look: 0, weapon: { type: 'rifle-upright' } }],
  overlays: [{ type: 'keyword', text: 'Wärst DU', at: 0.05, pos: [0.5, 0.17], size: 74, color: C.gold }, { type: 'keyword', text: 'so treu geblieben?', at: 0.35, pos: [0.5, 0.26], size: 58 }],
}));
sc('stage', tWenn, (r) => JUNGLE(23, {
  actors: [
    { id: 'onoda74', x: 0.28, y: 0.97, scale: 0.95, pose: 'wave', expr: 'happy', mouth: 'smile', weapon: null },
    { id: 'suzuki', x: 0.74, y: 0.97, scale: 0.92, facing: 'left', pose: 'wave', expr: 'happy', mouth: 'smile', weapon: null },
  ],
  layers: [{ draw: 'subscribeV', at: 0.1, fadeIn: 0, front: true, p: { y: 0.3, clickAt: r(tAbo) + 0.35, likeAt: r(tLike) + 0.15 } }],
  overlays: [{ type: 'keyword', text: 'Hat dir das Video gefallen?', at: 0.05, pos: [0.5, 0.12], size: 44 }].concat(HAS_CTA ? [] : [{ type: 'keyword', text: 'Abonnieren & Like!', at: r(tLike) + 0.4, pos: [0.5, 0.55], size: 50, color: C.gold }]),
  sfx: [{ at: r(tAbo) + 0.35, name: 'pop', gain: -24 }, { at: r(tLike) + 0.15, name: 'pop', gain: -24 }],
}));

// one composed score for the whole video (tools/audio.py score): sections follow the story
S.musicDuck = 0.35; // music dips about 4 dB under the voice (effects keep the stronger duck)
S.music = [{ from: 0, to: +END.toFixed(2), gain: -18.5, seed: 7, score: [
  { at: 0, style: 'intro' },
  { at: tDoch, style: 'march', hits: [tErgib] },
  { at: tKurz, style: 'tension' },
  { at: tKam, style: 'sad' },
  { at: t1974, style: 'build' },
  { at: tAlso, style: 'climax', hits: [tWaffe + 0.1, tNach] },
  { at: tWaerst, style: 'still' },
  { at: tWenn, style: 'outro' },
].map((c) => Object.assign(c, { at: +c.at.toFixed(2), hits: (c.hits || []).map((h) => +h.toFixed(2)) })) }];

// jungle ambience under every jungle scene, wind elsewhere is off
S.scenes.forEach((s, i) => { if (s.bgLayers && s.bgLayers.some((l) => l.draw === 'jungleBack')) { const end = i + 1 < S.scenes.length ? S.scenes[i + 1].start : END; bed(s.start, end, 'jungle', -37); } });

// vertical frame: characters bigger than the engine default
const ACTOR_K = 1.3;
S.scenes.forEach((s) => (s.actors || []).forEach((a) => { a.scale = +((a.scale || 1) * ACTOR_K).toFixed(3); }));

fs.writeFileSync(path.join(DIR, 'script.json'), JSON.stringify(S, null, 1));
console.log(`timing: ${SOURCE}; scenes: ${S.scenes.length}; length ${END.toFixed(1)}s; spoken CTA: ${HAS_CTA}`);
S.scenes.forEach((s, i) => console.log(String(i).padStart(2), s.start.toFixed(2).padStart(6), s.type));
