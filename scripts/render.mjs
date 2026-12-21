import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

function parseArgs(argv) {
  const args = {
    html: './render/scene.html',
    out: './render/frames',
    frames: 211,
    width: 1920,
    height: 1080,
    port: 9333,
    fonts: '',
    chrome: process.env.CHROME_PATH || findChrome(),
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--html' && v) { args.html = v; i++; }
    else if (k === '--out' && v) { args.out = v; i++; }
    else if (k === '--frames' && v) { args.frames = Number(v); i++; }
    else if (k === '--width' && v) { args.width = Number(v); i++; }
    else if (k === '--height' && v) { args.height = Number(v); i++; }
    else if (k === '--port' && v) { args.port = Number(v); i++; }
    else if (k === '--fonts' && v) { args.fonts = v; i++; }
    else if (k === '--chrome' && v) { args.chrome = v; i++; }
  }
  return args;
}

function findChrome() {
  const candidates = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ];
  return candidates.find((p) => fs.existsSync(p)) || 'google-chrome';
}

const opts = parseArgs(process.argv);
const htmlPath = path.resolve(opts.html);
const outDir = path.resolve(opts.out);
const htmlUrl = 'file://' + htmlPath;

fs.mkdirSync(outDir, { recursive: true });

const chrome = spawn(opts.chrome, [
  '--headless=new',
  `--remote-debugging-port=${opts.port}`,
  `--window-size=${opts.width},${opts.height}`,
  '--disable-gpu-sandbox',
  '--no-sandbox',
  '--disable-dev-shm-usage',
  '--force-device-scale-factor=1',
  '--hide-scrollbars',
  '--allow-file-access-from-files',
  'about:blank',
], { stdio: 'ignore' });

async function waitForEndpoint() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${opts.port}/json/list`);
      if (r.ok) return await r.json();
    } catch {}
    await new Promise((r) => setTimeout(r, 150));
  }
  throw new Error('Chrome DevTools endpoint did not start');
}

function createCDP(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let id = 0;
    const pending = new Map();
    ws.addEventListener('open', () => {
      resolve({
        send(method, params = {}) {
          const msgId = ++id;
          return new Promise((res, rej) => {
            pending.set(msgId, { res, rej });
            ws.send(JSON.stringify({ id: msgId, method, params }));
          });
        },
        close() {
          ws.close();
        },
      });
    });
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) {
        const { res, rej } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) rej(new Error(JSON.stringify(msg.error)));
        else res(msg.result);
      }
    });
    ws.addEventListener('error', reject);
  });
}

const fontSpecs = opts.fonts
  ? opts.fonts.split(',').map((s) => s.trim()).filter(Boolean)
  : ['400 44px "Geist"', '600 44px "Geist"', '700 84px "Geist"', '800 108px "Geist"', '500 28px "Geist Mono"', '600 44px "Geist Mono"'];

try {
  const targets = await waitForEndpoint();
  const page = targets.find((t) => t.type === 'page') || targets[0];
  const cdp = await createCDP(page.webSocketDebuggerUrl);

  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: opts.width,
    height: opts.height,
    deviceScaleFactor: 1,
    mobile: false,
  });

  await cdp.send('Page.navigate', { url: htmlUrl });
  await new Promise((r) => setTimeout(r, 1200));

  const fontLoads = JSON.stringify(fontSpecs);
  const loaded = await cdp.send('Runtime.evaluate', {
    awaitPromise: true,
    expression: `Promise.all([
      ...${fontLoads}.map(spec => document.fonts.load(spec).catch(() => null)),
      document.fonts.ready,
      ...Array.from(document.images).map(img => img.complete ? Promise.resolve() : new Promise(res => { img.onload = res; img.onerror = res; }))
    ]).then(() => Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family + ':' + f.weight).join(', '))`,
  });
  console.log('Fonts loaded:', loaded.result.value);

  const t0 = Date.now();
  for (let f = 0; f < opts.frames; f++) {
    await cdp.send('Runtime.evaluate', { expression: `window.renderFrame(${f}); true;` });
    await cdp.send('Runtime.evaluate', {
      awaitPromise: true,
      expression: 'new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))',
    });
    const { data } = await cdp.send('Page.captureScreenshot', {
      format: 'png',
      fromSurface: true,
    });
    fs.writeFileSync(path.join(outDir, `frame_${String(f).padStart(4, '0')}.png`), Buffer.from(data, 'base64'));
    if (f % 30 === 0 || f === opts.frames - 1) {
      console.log(`Rendered frame ${f}/${opts.frames - 1} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    }
  }

  cdp.close();
} finally {
  chrome.kill('SIGKILL');
}
console.log(`DONE rendering ${opts.frames} frames to ${outDir}`);
