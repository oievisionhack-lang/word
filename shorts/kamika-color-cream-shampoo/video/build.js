// 台本 N7 の試作動画を作るスクリプト。
//   node build.js            … mp4 を書き出す
//   node build.js --stills   … 各カットの確認用の静止画だけ書き出す
// 必要なもの: ffmpeg, open_jtalk, 日本語フォント (Noto Sans CJK JP), playwright
// 声のデータ (HTS Voice "Mei") は同梱していない。VOICE でパスを指定する。
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const WORK = process.env.WORK || path.join(HERE, '.work');
const OUT = process.env.OUT || path.join(HERE, 'n7-prototype.mp4');
const DIC = process.env.DIC || '/var/lib/mecab/dic/open-jtalk/naist-jdic';
const VOICE = process.env.VOICE || '/usr/share/hts-voice/nitech-jp-atr503-m001/nitech_jp_atr503_m001.htsvoice';
const RATE = process.env.RATE || '1.15';
const FPS = 30;
const LEAD = 0.25;   // カットの頭から声が出るまで
const TAIL = 0.35;   // 声が終わってから次のカットまで
const LAST_TAIL = 1.6;

// 読み上げ用の文。数字は読み間違えないよう全角かひらがなで書く。
const cuts = [
  { id: 'c1', narr: 'カミカのカラークリームシャンプーを紹介しますが、先に、向かない人を言います。' },
  { id: 'c2', narr: 'ひとつめ。一度でしっかり染めたい人。これは、３回から５回かけて、少しずつ染まるタイプです。' },
  { id: 'c3', narr: 'ふたつめ。毎月、美容院でカラーしている人。カラーの前後、いち、にしゅうかんは、使用を控えるよう案内されていて、使える日が少なくなります。' },
  { id: 'c4', narr: 'みっつめ。温泉やジムで髪を洗う人。注意書きに、公衆浴場などでの使用は控えるように、とあります。' },
  { id: 'c5', narr: 'よっつめ。１回だけ試したい人。申し込みは定期コースで、約はつかごに、２回目の、９９８０円が届きます。' },
  { id: 'c6', narr: '逆に、毎日のシャンプーを替えるだけで、少しずつしらがをなじませたい人には合います。' },
  { id: 'c7', narr: '当てはまらなかったかたは、概要欄のリンクから購入できます。' },
];

function tts() {
  fs.mkdirSync(WORK, { recursive: true });
  let t = 0;
  cuts.forEach((c, i) => {
    c.wav = path.join(WORK, `${c.id}.wav`);
    execFileSync('open_jtalk', ['-x', DIC, '-m', VOICE, '-r', RATE, '-ow', c.wav], { input: c.narr + '\n' });
    c.voice = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', c.wav]).toString());
    c.start = t;
    c.dur = LEAD + c.voice + (i === cuts.length - 1 ? LAST_TAIL : TAIL);
    c.dur = Math.round(c.dur * FPS) / FPS;
    t += c.dur;
  });
  return t;
}

async function main() {
  const stills = process.argv.includes('--stills');
  const total = tts();
  console.log(cuts.map(c => `${c.id} ${c.start.toFixed(2)}–${(c.start + c.dur).toFixed(2)} (声 ${c.voice.toFixed(2)}秒)`).join('\n'));
  console.log('合計', total.toFixed(2), '秒');

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(HERE, 'n7.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(([tl, tot]) => window.setup(tl, tot), [cuts.map(c => ({ id: c.id, start: c.start, dur: c.dur })), total]);

  if (stills) {
    for (const c of cuts) {
      await page.evaluate(t => window.render(t), c.start + c.dur - 0.5);
      await page.screenshot({ path: path.join(WORK, `still-${c.id}.png`) });
    }
    await browser.close();
    return;
  }

  // 映像: フレームを1枚ずつ撮って ffmpeg に流す
  const silent = path.join(WORK, 'video.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.round(total * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', code => code === 0 ? res() : rej(new Error('ffmpeg ' + code))));
  await browser.close();

  // 音声: 各カットの声を開始位置に置いて重ね、音量をそろえる
  const args = ['-y', '-loglevel', 'error', '-i', silent];
  cuts.forEach(c => args.push('-i', c.wav));
  const chains = cuts.map((c, i) => `[${i + 1}:a]adelay=${Math.round((c.start + LEAD) * 1000)}:all=1[a${i}]`);
  const mix = cuts.map((_, i) => `[a${i}]`).join('') + `amix=inputs=${cuts.length}:normalize=0,apad,loudnorm=I=-16:TP=-1.5:LRA=11[a]`;
  args.push('-filter_complex', chains.join(';') + ';' + mix, '-map', '0:v', '-map', '[a]',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', total.toFixed(3), '-movflags', '+faststart', OUT);
  execFileSync('ffmpeg', args, { stdio: 'inherit' });
  console.log('書き出し', OUT);
}

main().catch(e => { console.error(e); process.exit(1); });
