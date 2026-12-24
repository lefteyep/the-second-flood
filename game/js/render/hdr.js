// Echtes HDR: Feuer, Zauber und Glanz strahlen auf einem HDR-Bildschirm heller als Weiß. Das normale Bild bleibt, wie es ist;
// darüber liegt eine kleine zweite Leinwand (WebGPU, ein Viertel der Kanten), die nur das Licht oberhalb von Weiß dazugibt.
// Weg eines Bildes: bild.js malt diesen Überschuss kurz in die Ecke der Spielleinwand, hier wird die Ecke herauskopiert, dann malt bild.js das fertige Bild darüber.
// Zwei Fallen in Chrome 159, beide nachgemessen: Deckkraft 0 mit Farbe (reines Dazugeben) verschwindet auf HDR-Bildschirmen, daher 1/256;
// und mix-blend-mode: plus-lighter hört bei Weiß auf.
export const TEIL = +(/[?&]hdrteil=([2-8])/.exec(globalThis.location?.search || '')?.[1] || 4);
/** nimm(b, h) übernimmt die Ecke links unten der Spielleinwand; null = aus. kraft: 1 = normal, ?hdrkraft=1.5 zum Ausprobieren */
export const HDR = { nimm: null, kraft: { value: Math.min(3, +(/[?&]hdrkraft=(\d*\.?\d+)/.exec(globalThis.location?.search || '')?.[1] || 1)) } };
const frage = globalThis.matchMedia?.('(dynamic-range: high)');
/** Meldet der Browser einen HDR-Bildschirm? Nur dann erscheint der Schalter in den Einstellungen */
export const hdrMoeglich = () => !!frage?.matches && !!globalThis.navigator?.gpu;
const CODE = `@group(0) @binding(0) var t:texture_2d<f32>;
@vertex fn v(@builtin(vertex_index) i:u32)->@builtin(position) vec4f{ return vec4f(f32(i32(i&1u)*4-1),f32(i32(i>>1u)*4-1),0.,1.); }
@fragment fn f(@builtin(position) p:vec4f)->@location(0) vec4f{ let c=textureLoad(t,vec2i(p.xy),0).rgb; let m=max(c.r,max(c.g,c.b)); if(m<.006){ return vec4f(0.); } return vec4f(c,1./256.); }`;
let jetzt = null, wunsch = false, lauf = 0;

async function baue(canvas) {
  const karte = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); if (!karte) throw new Error('keine Karte');
  const d = await karte.requestDevice(), el = document.createElement('canvas'), k = el.getContext('webgpu'), format = 'rgba16float'; let b = 0, h = 0, tex = null, gruppe = null, letztes = 0, uhr = 0, tot = false;
  const richte = () => k.configure({ device: d, format, alphaMode: 'premultiplied', toneMapping: { mode: 'extended' } }); richte(); if (k.getConfiguration?.()?.toneMapping?.mode !== 'extended') { d.destroy(); throw new Error('kein erweiterter Bereich'); }
  const m = d.createShaderModule({ code: CODE }), rohr = await d.createRenderPipelineAsync({ layout: 'auto', vertex: { module: m, entryPoint: 'v' }, fragment: { module: m, entryPoint: 'f', targets: [{ format }] }, primitive: { topology: 'triangle-list' } });
  el.id = 'hdr'; el.setAttribute('aria-hidden', 'true'); el.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;display:none'; canvas.after(el);
  const weg = () => { if (tot) return; tot = true; clearInterval(uhr); el.remove(); tex?.destroy(); d.destroy(); if (jetzt === s) { jetzt = null; HDR.nimm = null; } };
  // Im Menü und in der Pause entsteht kein neues Bild der Schlacht: dann darf auch kein altes Leuchten stehen bleiben
  uhr = setInterval(() => { if (performance.now() - letztes > 250) el.style.display = 'none'; }, 100);
  const s = { weg, nimm(nb, nh) {
    try {
      if (nb !== b || nh !== h) { b = el.width = nb; h = el.height = nh; tex?.destroy(); tex = d.createTexture({ size: [b, h], format: 'rgba8unorm', usage: GPUTextureUsage.COPY_DST | GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.RENDER_ATTACHMENT }); gruppe = d.createBindGroup({ layout: rohr.getBindGroupLayout(0), entries: [{ binding: 0, resource: tex.createView() }] }); }
      d.queue.copyExternalImageToTexture({ source: canvas, origin: { x: 0, y: canvas.height - h } }, { texture: tex }, [b, h]);
      const e = d.createCommandEncoder(), p = e.beginRenderPass({ colorAttachments: [{ view: k.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'store', clearValue: [0, 0, 0, 0] }] }); p.setPipeline(rohr); p.setBindGroup(0, gruppe); p.draw(3); p.end(); d.queue.submit([e.finish()]);
      letztes = performance.now(); if (el.style.display) el.style.display = '';
    } catch (x) { console.warn('HDR aus:', x); weg(); }
  } };
  d.lost.then(weg); return s;
}
/** an oder aus; canvas = Spielleinwand. Geht das Fenster auf einen Bildschirm ohne HDR, schläft die zweite Leinwand */
export async function hdr(an, canvas) {
  wunsch = an && canvas; const n = ++lauf; if (!wunsch || !hdrMoeglich()) { jetzt?.weg(); return false; } if (jetzt) return true;
  try { const s = await baue(canvas); if (n !== lauf) { s.weg(); return false; } jetzt = s; HDR.nimm = s.nimm; return true; } catch (e) { console.warn('HDR:', e); return false; }
}
/** Zum Messen von der Konsole aus, auch in der gepackten Seite: __hdr(true), __hdr(false) */
globalThis.__hdr = an => hdr(an, globalThis.document?.getElementById('spiel'));
frage?.addEventListener?.('change', () => { if (wunsch) hdr(true, wunsch); });
