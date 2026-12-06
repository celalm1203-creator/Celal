#!/usr/bin/env node
/* Render a history-video script (JSON) to MP4.

   node render.js script.json --out video.mp4            full render (frames + sound design + your voice)
   node render.js script.json --stills out_dir           one PNG per scene (mid-point) + contact sheet, fast check
   node render.js script.json --stills out_dir --at 12.5,40   PNGs at given seconds
   node render.js script.json --out test.mp4 --from 20 --to 35 --draft   quick partial preview (low fps, small)
   node render.js script.json --audio-only --out mix.wav  only rebuild the soundtrack

   Options: --voice file.mp3 (overrides script.audio), --fps 30, --draft, --no-sfx, --silent (no voice)
*/
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');

const HOME = process.env.TARIH_VIDEO_HOME || path.join(os.homedir(), '.cache', 'tarih-videosu');
const NM = path.join(HOME, 'node_modules');
const ENGINE = path.join(__dirname, 'engine');

function req(name) { try { return require(name); } catch (e) { return require(path.join(NM, name)); } }

function args() {
  const a = process.argv.slice(2), o = { _: [] };
  for (let i = 0; i < a.length; i++) {
    if (a[i].startsWith('--')) { const k = a[i].slice(2); const v = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; o[k] = v; }
    else o._.push(a[i]);
  }
  return o;
}

function ffprobeDur(f) {
  return parseFloat(cp.execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString());
}

function ensureWorldData() {
  const out = {};
  for (const [k, file, obj] of [['WORLD_LAND50', 'land-50m.json'], ['WORLD_LAND10', 'land-10m.json'], ['WORLD_C50', 'countries-50m.json']]) {
    const js = path.join(HOME, k + '.js');
    if (!fs.existsSync(js)) {
      const src = path.join(NM, 'world-atlas', file);
      if (!fs.existsSync(src)) throw new Error('Map data missing. Run scripts/setup.sh first.');
      fs.writeFileSync(js, `window.${k}=` + fs.readFileSync(src, 'utf8') + ';');
    }
    out[k] = js;
  }
  return out;
}

function fontFace() {
  const dir = path.join(NM, '@fontsource', 'patrick-hand', 'files');
  const files = ['patrick-hand-latin-400-normal.woff2', 'patrick-hand-latin-ext-400-normal.woff2'].map((f) => path.join(dir, f)).filter(fs.existsSync);
  return files.map((f) => `@font-face{font-family:'Patrick Hand';src:url('file://${f}') format('woff2');}`).join('\n');
}

function validate(S) {
  const errs = [];
  if (!Array.isArray(S.scenes) || !S.scenes.length) errs.push('script.scenes must be a non-empty array');
  let last = -1;
  (S.scenes || []).forEach((sc, i) => {
    if (typeof sc.start !== 'number') errs.push(`scene ${i}: "start" (seconds) missing`);
    if (sc.start <= last) errs.push(`scene ${i}: start ${sc.start} must be after previous start ${last}`);
    last = sc.start;
    const t = sc.type || 'stage';
    if (!['map', 'stage', 'cards', 'image', 'title'].includes(t)) errs.push(`scene ${i}: unknown type "${t}"`);
    if (t === 'map' && !sc.camera) errs.push(`scene ${i}: map scene needs "camera" {center:[lon,lat], span}`);
    if (t === 'image' && (!sc.src || !fs.existsSync(sc.src))) errs.push(`scene ${i}: image file not found: ${sc.src}`);
    (sc.actors || []).forEach((a, k) => { if (typeof a.id === 'string' && !(S.cast || {})[a.id] && !a.spec) errs.push(`scene ${i} actor ${k}: id "${a.id}" not in cast`); });
  });
  if (S.scenes && S.scenes[0] && S.scenes[0].start !== 0) errs.push('first scene must start at 0');
  return errs;
}

async function main() {
  const o = args();
  if (!o._[0]) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(1); }
  const scriptPath = path.resolve(o._[0]);
  const S = JSON.parse(fs.readFileSync(scriptPath, 'utf8'));
  const base = path.dirname(scriptPath);
  const voice = o.silent ? null : (o.voice || S.audio) ? path.resolve(base, o.voice || S.audio) : null;
  if (voice && !fs.existsSync(voice)) throw new Error('voice file not found: ' + voice);
  const vdur = voice ? ffprobeDur(voice) : 0;
  S.duration = Math.max(S.duration || 0, vdur + (S.tail != null ? S.tail : 0.6));
  (S.scenes || []).forEach((sc) => { if (sc.src) sc.src = path.resolve(base, sc.src); });
  (S.music || []).forEach((m) => { if (m.file) { m.file = path.resolve(base, m.file); if (!fs.existsSync(m.file)) throw new Error('music file not found: ' + m.file); } });
  const errs = validate(S);
  if (errs.length) { console.error('Script problems:\n - ' + errs.join('\n - ')); process.exit(2); }

  const short = S.format === 'short' || S.format === 'vertical';
  const W = short ? 720 : 1280, H = short ? 1280 : 720;
  const draft = !!o.draft;
  const dsf = draft ? 0.75 : 1.5; // 1.5 -> 1920x1080 (or 1080x1920)
  const fps = +(o.fps || (draft ? 12 : S.fps || 30));

  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'tv-'));
  const world = ensureWorldData();
  const scripts = [path.join(NM, 'd3', 'dist', 'd3.min.js'), path.join(NM, 'topojson-client', 'dist', 'topojson-client.min.js'), world.WORLD_LAND50, world.WORLD_LAND10, world.WORLD_C50, path.join(ENGINE, 'chars.js'), path.join(ENGINE, 'bg.js'), path.join(ENGINE, 'core.js'), path.join(ENGINE, 'extra.js'), path.join(ENGINE, 'koep.js')];
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${fontFace()}html,body{margin:0;background:#000;overflow:hidden}</style>${scripts.map((s) => `<script src="file://${s}"></script>`).join('')}</head><body></body></html>`;
  const page_html = path.join(work, 'index.html');
  fs.writeFileSync(page_html, html);

  const { chromium } = req('playwright');
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: dsf });
  const pageErrors = [];
  page.on('pageerror', (e) => pageErrors.push(e.message));
  await page.goto('file://' + page_html);
  await page.evaluate(() => document.fonts.load("40px 'Patrick Hand'"));
  await page.evaluate(([s, w, h]) => Engine.init(s, w, h), [S, W, H]);
  const renderAt = async (t) => { await page.evaluate((x) => Engine.render(x), t); if (pageErrors.length) throw new Error('Engine error: ' + pageErrors.join('; ')); };

  if (o.stills) {
    const dir = path.resolve(o.stills); fs.mkdirSync(dir, { recursive: true });
    const times = o.at ? String(o.at).split(',').map(Number) : S.scenes.map((sc, i) => { const end = i + 1 < S.scenes.length ? S.scenes[i + 1].start : S.duration; return Math.min(end - 0.05, sc.start + Math.max(0.6, (end - sc.start) * 0.75)); });
    const files = [];
    for (let i = 0; i < times.length; i++) {
      await renderAt(times[i]);
      const f = path.join(dir, `still_${String(i).padStart(2, '0')}_${times[i].toFixed(1)}s.png`);
      await page.screenshot({ path: f }); files.push(f);
    }
    if (files.length > 1) {
      const cols = 3, list = path.join(work, 'l.txt');
      fs.writeFileSync(list, files.map((f) => `file '${f}'`).join('\n'));
      try { cp.execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-vf', `scale=640:-1,tile=${cols}x${Math.ceil(files.length / cols)}:padding=6:color=white`, '-frames:v', '1', path.join(dir, 'contact_sheet.jpg')]); } catch (e) { }
    }
    console.log(`stills: ${files.length} PNG in ${dir}` + (files.length > 1 ? ' (+ contact_sheet.jpg)' : ''));
    await browser.close(); return;
  }

  const out = path.resolve(o.out || scriptPath.replace(/\.json$/, '.mp4'));
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const from = +(o.from || 0), to = Math.min(+(o.to || S.duration), S.duration);

  // ---- sound design plan
  const plan = await page.evaluate(() => Engine.sfxPlan());
  plan.duration = S.duration; plan.sfxLevel = S.sfxLevel || 0; plan.musicLevel = S.musicLevel || 0; plan.duck = S.duck != null ? S.duck : 0.6;
  if (o['no-sfx']) { plan.events = []; plan.beds = []; plan.music = []; }
  const planFile = path.join(work, 'plan.json'); fs.writeFileSync(planFile, JSON.stringify(plan, null, 1));
  const mixWav = path.join(work, 'mix.wav');
  const audioPy = path.join(__dirname, 'audio.py');
  const doMix = () => cp.execFileSync('python3', [audioPy, 'mix', planFile, voice || '-', mixWav], { stdio: 'inherit' });

  if (o['audio-only']) { doMix(); fs.copyFileSync(mixWav, out); console.log('audio:', out); await browser.close(); return; }

  // ---- frames -> ffmpeg
  const vtmp = path.join(work, 'video.mp4');
  const ff = cp.spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', draft ? 'veryfast' : 'medium', '-crf', draft ? '26' : '19', '-pix_fmt', 'yuv420p', vtmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.round((to - from) * fps), t0 = Date.now();
  for (let f = 0; f < N; f++) {
    await renderAt(from + f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: draft ? 80 : 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % (fps * 5) === 0) { const el = (Date.now() - t0) / 1000, eta = f ? el / f * (N - f) : 0; process.stdout.write(`\rframes ${f}/${N}  ${(f / fps + from).toFixed(1)}s  eta ${Math.round(eta)}s   `); }
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log(`\nvideo frames done in ${Math.round((Date.now() - t0) / 1000)}s`);

  doMix();
  cp.execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', vtmp, '-ss', String(from), '-t', String(to - from), '-i', mixWav,
    '-filter:a', voice ? 'loudnorm=I=-14:TP=-1.5:LRA=11' : 'loudnorm=I=-21:TP=-3:LRA=11', '-ar', '48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.writeFileSync(out.replace(/\.mp4$/, '') + '.sfx-plan.json', JSON.stringify(plan, null, 1));
  console.log('done:', out);
}

main().catch((e) => { console.error(e.message || e); process.exit(1); });
