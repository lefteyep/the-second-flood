// node tests/render/packen.mjs: Bilder kommen in jedem Augenblick einer Packrunde an, auch genau am Ende. Jedes muss fertig werden, auch wenn eines kaputt ist
import { open } from '../../tools/browser.mjs';
const { page, close } = await open('index.html?ohnevorladen', { w: 640, h: 360 }); let ok = false;
try {
  const r = await page.evaluate(async () => {
    const THREE = await import('three'), K = await import('./js/render/kompakt.js'); const c = document.createElement('canvas'); c.width = c.height = 64; c.getContext('2d').fillRect(0, 0, 40, 40);
    const R = new THREE.WebGLRenderer({ canvas: document.createElement('canvas') }), kann = K.packbar(R, 64, 64, 64); K.kompaktMit(R); let frei = 0, n = 0; const warte = ms => new Promise(r => setTimeout(r, ms));
    const neu = kaputt => { n++; const t = new THREE.Texture(c); t.userData.frei = () => frei++; if (kaputt) Object.defineProperty(t, 'generateMipmaps', { set() { throw new Error('Probe'); }, get: () => true }); K.kompakt(R, t, 64); };
    for (let i = 0; i < 60; i++) { neu(); let z = i % 12; while (z--) await (z % 2 ? Promise.resolve() : warte(1)); neu(i % 9 === 4); if (i % 3 === 0) { await K.gepackt(); neu(); } }
    // genau im Augenblick zwischen letzter Runde und Aufräumen
    for (let i = 0; i < 40; i++) { neu(); const g = K.gepackt(); let k = i; g.then(async () => { while (k--) await null; }); await g; neu(); neu(); }
    const t0 = performance.now(); while (frei < n && performance.now() - t0 < 20000) { await K.gepackt(); await warte(20); } return { kann, n, frei };
  }); console.log(r); ok = r.kann && r.n === r.frei; console.log(ok ? 'ok' : 'FEHLER');
} finally { await close(); } process.exit(ok ? 0 : 1);
