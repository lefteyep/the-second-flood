// Hilfe für Screenshots: import {open} from './browser.mjs'
import { chromium } from 'playwright-core'; import { spawn } from 'node:child_process';
export async function open(url, { w = 1920, h = 1080 } = {}) {
  const port = 9000 + Math.floor(Math.random() * 900);
  const srv = spawn('node', [import.meta.dirname + '/serve.mjs', port], { stdio: 'ignore' }); await new Promise(r => setTimeout(r, 400));
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await b.newPage({ viewport: { width: w, height: h } }); page.setDefaultTimeout(180000);
  page.on('console', m => ['error', 'warning'].includes(m.type()) && !/404|GPU stall/.test(m.text()) && console.log('[' + m.type() + ']', m.text().slice(0, 400))); page.on('pageerror', e => console.log('[pageerror]', e.stack || e.message));
  await page.goto(`http://localhost:${port}/${url}`);
  return { page, port, close: async () => { await b.close(); srv.kill(); } };
}
