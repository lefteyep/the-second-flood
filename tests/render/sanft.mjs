// node tests/render/sanft.mjs: Bilder, die während einer Partie in Stücken gepackt werden, müssen Punkt für Punkt gleich denen vom Laden sein. Zwischen den Stücken zeichnet das Spiel weiter.
import { spawn } from 'node:child_process'; import { chromium } from 'playwright-core';
const port = 9000 + Math.floor(Math.random() * 900), srv = spawn('node', [import.meta.dirname + '/../../tools/serve.mjs', port], { stdio: 'ignore', env: { ...process.env, FW_CSP: '1' } }); await new Promise(r => setTimeout(r, 600));
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
try {
  const p = await b.newPage({ viewport: { width: 320, height: 180 } }); p.setDefaultTimeout(500000); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/404|ReadPixels|parallel_shader/.test(m.text()) && console.log(m.text().slice(0, 300))); p.on('pageerror', e => { console.log('FEHLER', e.message); process.exitCode = 1; });
  await p.goto(`http://localhost:${port}/index.html?ohnevorladen`); await p.waitForFunction(() => window.__fwStart);
  const r = await p.evaluate(async () => {
    const [THREE, K, L] = await Promise.all([import('three'), import('./js/render/kompakt.js'), import('./js/render/luft.js')]);
    const R = new THREE.WebGLRenderer({ canvas: document.createElement('canvas') }); K.kompaktMit(R); const out = [];
    const bild = async (w, h) => { const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); let z = 9; const zu = () => (z = (Math.imul(z, 1103515245) + 12345) >>> 0) / 4294967296; for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${zu() * 255 | 0},${zu() * 255 | 0},${zu() * 255 | 0},${.3 + zu() * .7})`; x.fillRect(zu() * w, zu() * h, zu() * w / 5, zu() * h / 5); } return createImageBitmap(c, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); };
    const neben = new THREE.Scene(), nk = new THREE.PerspectiveCamera(); neben.add(new THREE.Mesh(new THREE.SphereGeometry(1), new THREE.MeshNormalMaterial())); nk.position.z = 3;
    const lies = (t, w, h, stufe) => { const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { t: { value: t }, s: { value: stufe } }, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'uniform highp sampler2D t; uniform int s; layout(location=0) out vec4 a; void main(){ a=texelFetch(t,ivec2(gl_FragCoord.xy),s); }', blending: THREE.NoBlending, depthTest: false }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), s = new THREE.Scene(), rt = new THREE.WebGLRenderTarget(w >> stufe, h >> stufe); q.frustumCulled = false; s.add(q); R.setRenderTarget(rt); R.render(s, new THREE.Camera()); const d = new Uint8Array((w >> stufe) * (h >> stufe) * 4); R.readRenderTargetPixels(rt, 0, 0, w >> stufe, h >> stufe, d); R.setRenderTarget(null); rt.dispose(); return d; };
    const packe = async (w, h, art, srgb) => { const t = new THREE.Texture(await bild(w, h)); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; const n = K.kompakt(R, t, 512, art); await K.gepackt(); return n; };
    for (const [w, h, art, srgb] of [[2048, 2048, 'farbe', true], [2048, 1024, 'farbe', false], [1024, 2048, 'normal', false]]) {
      const a = await packe(w, h, art, srgb); L.sanft(true); const uhr = setInterval(() => R.render(neben, nk), 5), b = await packe(w, h, art, srgb); clearInterval(uhr); L.sanft(false); let max = 0, voll = 0;
      for (const s of [0, 1, 2, 5, 8]) { const x = lies(a, w, h, s), y = lies(b, w, h, s); for (let i = 0; i < x.length; i++) { max = Math.max(max, Math.abs(x[i] - y[i])); if (x[i] && i % 4 < 3) voll++; } } out.push([w, h, art, 'gepackt', a.isCompressedTexture && b.isCompressedTexture, 'größte Abweichung', max, 'nicht schwarz', voll > 1e5]); }
    return { out, gl: R.getContext().getError(), n: K.speicher };
  });
  console.log(JSON.stringify(r)); const ok = r.out.every(z => z[4] && z[6] === 0 && z[8]) && !r.gl; console.log(ok ? 'ok' : 'FEHLER'); if (!ok) process.exitCode = 1;
} finally { await b.close(); srv.kill(); }
