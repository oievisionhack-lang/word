// 使い方: node render.js still 1920x1080 45,90,150   /  node render.js video 1920x1080 out.mp4
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http'), { execFileSync } = require('child_process');
const D = __dirname, OUT = process.env.OUT || path.join(D, 'out'), [, , cmd, size, arg] = process.argv, [W, H] = size.split('x').map(Number);
const T = JSON.parse(fs.readFileSync(D + '/timeline.json')), L = JSON.parse(fs.readFileSync(D + '/look.json'));
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp' };
(async () => {
  const srv = http.createServer((q, r) => { const p = path.join(D, path.normalize(q.url.split('?')[0])); if (!p.startsWith(D) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  const url = `http://127.0.0.1:${srv.address().port}/index.html`; fs.mkdirSync(OUT, { recursive: true });
  const open = async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H } }); p.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; }); await p.goto(url); const n = await p.evaluate(([w, h, t, l]) => setup(w, h, t, l, l.logo), [W, H, T, L]); return [b, p, n]; };
  if (cmd === 'still') { const [b, p, n] = await open(); console.log('読み込んだフォント分割数', n); for (const f of arg.split(',').map(Number)) { fs.writeFileSync(`${OUT}/still_${size}_${String(f).padStart(3, '0')}.png`, Buffer.from(await p.evaluate(f => frame(f), f), 'base64')); } await b.close(); }
  else {
    const dir = `${OUT}/frames_${size}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); let next = 0; const t0 = Date.now();
    await Promise.all([0, 1, 2, 3].map(async () => { const [b, p] = await open(); while (next < T.frames) { const f = next++; fs.writeFileSync(`${dir}/${String(f).padStart(4, '0')}.png`, Buffer.from(await p.evaluate(f => frame(f), f), 'base64')); } await b.close(); }));
    const n = fs.readdirSync(dir).length; if (n !== T.frames) throw new Error(`フレーム数不一致 ${n}`); console.log(size, n, 'frames', ((Date.now() - t0) / 1000).toFixed(0) + 's');
    const a = ['-y', '-v', 'error', '-framerate', T.fps, '-i', `${dir}/%04d.png`, '-i', `${OUT}/audio.wav`, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', String(T.frames / T.fps), '-movflags', '+faststart', arg].map(String); execFileSync('ffmpeg', a, { stdio: 'inherit' });
  } srv.close();
})().catch(e => { console.error(e); process.exit(1); });
