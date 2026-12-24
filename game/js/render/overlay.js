// Bodenringe, Zielvorschau, Befehlsmarken (im Bild, mit Tiefe) und Lebensbalken, Namensschilder, Zahlen (scharf, über dem Bild).
// Zwei Zeichenaufrufe insgesamt.
import { FLECK } from './figurenlicht.js';
import * as THREE from 'three';
import { MAP } from '../shared/map.js';
import { SANFT, SANFT_GLSL } from './bild/sanft.js'; import { TEAM_GLOW } from './materials.js'; import { AN } from './arena/schnell.js';

export const SHAPE = { SELECT: 0, HERO: 1, BLOB: 2, AREA: 3, RANGE: 4, LINE: 5, CONE: 6, ORDER: 7, HOVER: 8, FUSS: 9 };
const P = MAP.plateau, fl = n => Number(n).toFixed(4);

// ---------- Boden ----------
export function createGround({ scene }) {
  const CAP = 2600, N = 16, data = new Float32Array(CAP * N), buf = new THREE.InstancedInterleavedBuffer(data, N, 1); buf.setUsage(THREE.DynamicDrawUsage);
  const plane = new THREE.PlaneGeometry(2, 2, 10, 10), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', plane.attributes.position); g.setIndex(plane.index);
  ['gA', 'gB', 'gC', 'gD'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); g.instanceCount = 0;
  const mat = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -8, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { time: { value: 0 }, gain: { value: 1 }, ...SANFT },
    vertexShader: `attribute vec4 gA, gB, gC, gD; varying vec2 p; varying vec4 col, par; varying vec2 ext; varying vec3 ort;
      float H(vec2 w){ vec2 d = abs(w) - ${fl(P.c)}; float l = (d.x > 0. && d.y > 0.) ? 0. : length(d); float t = clamp(1. - (l - ${fl(P.r)}) / ${fl(P.ramp)}, 0., 1.); return ${fl(P.h)} * t*t*(3.-2.*t); }
      void main(){ vec2 e = position.xy; if (gB.z == 2. || gB.z == 9.) e *= sqrt(1. - .5 * e.yx * e.yx) * ${AN.flecken ? '.97' : '1.'};      // Fleck unter Figuren: Kreis statt Viereck, die leeren Ecken kosten sonst ein Fünftel
        p = e * gB.xy + vec2(0., gD.w); ext = gB.xy; col = gC; par = vec4(gB.z, gB.w, gD.x, gD.y);
        float s = sin(gA.w), c = cos(gA.w); vec2 w = gA.xz + vec2(p.x*c + p.y*s, p.y*c - p.x*s);
        ort = vec3(w.x, H(w) + gA.y, w.y); gl_Position = projectionMatrix * viewMatrix * vec4(ort, 1.); }`,
    // par: x Form, y Radius/Länge, z Fortschritt oder Breite, w Zusatz
    fragmentShader: `varying vec2 p; varying vec4 col, par; varying vec2 ext; varying vec3 ort; uniform float time, gain; ${SANFT_GLSL}
      float fleck(float q){ return ${FLECK}; }
      float schein(float q){ return smoothstep(1., .72, q) * smoothstep(.25, .72, q) * .13 * max(0., gain * 2. - 1.); }
      float band(float d, float w){ float a = fwidth(d)*1.1; return smoothstep(w + a, w - a*.3, abs(d)); }
      void main(){ int k = int(par.x + .5); if (k == 9) { vec2 e = p/ext; float q = max(0., 1. - dot(e, e)); gl_FragColor = vec4(0., 0., 0., .88 * q * q * col.a); return; }   // Kontaktschatten unter Fuß, Pfote, Huf (standfuss.js)
       ${AN.flecken ? ` if (k == 2) { float q = length(p/ext), g = schein(q) * col.a * gain; gl_FragColor = vec4(col.rgb * g * mix(1., gain, .8), max(g * .22, fleck(q) * col.a)); return; }   // Flecken sind fast die ganze Fläche: ohne Winkel und Ringe` : ''}
        float R = par.y, l = length(p), a = 0., glow = 0., dark = 0.; vec3 c = col.rgb; float I = 1.0;
        float ang = atan(p.x, p.y);
        // Ringe unter Figuren: weicher Strich statt harter Kante, und auf der abgewandten Seite blasser, dort liegen Säume und Mäntel davor
        if (k == 0) { float d = l - R, h = mix(.35, 1., smoothstep(-.95, -.15, cos(ang))); a = exp(-d*d*1500.)*.85*h; glow = (exp(-abs(d)*8.)*.32 + (d < 0. ? .05*l/R : 0.))*h; I = .9; }
        else if (k == 1) { float d = l - R, h = mix(.22, 1., smoothstep(-.95, -.05, cos(ang))), tick = smoothstep(.80, .97, cos(ang*3. + time*.7));
          a = exp(-d*d*mix(1100., 420., tick))*mix(.72, .95, tick)*h; glow = (exp(-abs(d)*4.6)*.40 + (d < 0. ? .14*pow(l/R,3.) : 0.))*h; I = 1.; }
        else if (k == 2) { float q = length(p/ext); dark = fleck(q); glow = schein(q); }
        else if (k == 3) { float d = l - R; float dash = smoothstep(.15,.3, abs(fract(ang*${fl(12 / Math.PI / 2)} + time*.10)-.5)*2.);
          a = max(band(d, .06), band(l - R*.93, .025)*dash*.7); glow = exp(-abs(d)*3.)*.35*step(-R, d) + (d < 0. ? .10 + .16*pow(l/R, 4.) : 0.);
          float w = fract(time*.9); glow += (d < 0.) ? .16*smoothstep(.12,0.,abs(l/R - w))*(1.-w) : 0.; I = 1.4; }
        else if (k == 4) { float d = l - R; float n = floor(R*2.2+.5); a = band(d, .035) * mix(.35, 1., smoothstep(.25,.35, abs(fract(ang/6.2832*n)-.5)*2.)); glow = exp(-abs(d)*4.)*.14 + (d < 0. ? .025 + .05*pow(l/R,8.) : 0.); }
        else if (k == 5) { float w = par.z, y = p.y; vec2 q = vec2(abs(p.x)-w, abs(y - R*.5) - R*.5); float d = max(q.x,q.y); if (d > .4) discard;
          a = band(d, .05); glow = exp(-abs(d)*4.)*.3; if (d < 0.) { float ch = fract((y - abs(p.x)*.8)/1.6 - time*1.4); glow += .08 + .20*smoothstep(.0,.12,ch)*smoothstep(.45,.2,ch)*smoothstep(0.,1.5,y) + .10*smoothstep(R*.4,R,y); } I = 1.35; }
        else if (k == 6) { float h = par.z; float e = (abs(ang) - h) * l; float d = max(l - R, e); if (d > .5) discard; a = band(d, .05); glow = exp(-abs(d)*4.)*.3 + (d < 0. ? .08 + .22*pow(l/R,3.) + .10*smoothstep(.1,0.,abs(l/R-fract(time*1.1))) : 0.); I = 1.35; }
        else if (k == 7) { float t = par.z; float r = mix(R, R*.35, 1.-pow(1.-t,3.)); float d = l - r; a = band(d, .045*(1.-t)+.01);
          float s = 1.5708; float q = mod(ang + s*.5, s) - s*.5; vec2 m = vec2(sin(q), cos(q))*l; float y = m.y - r - .12; float tri = max(abs(m.x) - y*.55, max(-y, y - .42)); a = max(a, smoothstep(.02, -.03, tri)); glow = exp(-abs(d)*6.)*.3 + (d<0.?.10:0.); a *= 1.-t*t; glow *= 1.-t; I = .95; }
        else { a = band(l - R, .026)*.8; glow = exp(-abs(l-R)*10.)*.14; }
        if (k != 2 && a + glow > .004) { float f = sanft(ort); a *= f; glow *= f; }      // an Beinen und Mauern weich auslaufen
        a *= col.a; glow *= col.a * gain; I *= mix(1., gain, .8); dark *= col.a;
        // heller Kern, farbiger Schein; ein Hauch Deckung, damit der Ring auf hellem Stein lesbar bleibt
        gl_FragColor = vec4((mix(c, vec3(1.), .08)*a*I*1.35 + c*glow*I), max(a*.75 + glow*.22, dark)); if (gl_FragColor.a + gl_FragColor.r + gl_FragColor.g + gl_FragColor.b < .004) discard; }` });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = -10; mesh.matrixAutoUpdate = false; mesh.name = 'bodenringe'; scene.add(mesh);
  const range = { start: 0, count: 0 }; let n = 0;
  return { mesh, set gain(k) { mat.uniforms.gain.value = k; },
    begin(time) { n = 0; mat.uniforms.time.value = time; },
    /** Form auflegen. R Radius oder Länge, z Breite/halber Winkel/Fortschritt, pad Rand für den Schein */
    add(shape, x, z, R, color, alpha, extra = 0, yaw = 0, lift = .06) {
      if (n >= CAP) return; const o = n++ * N, line = shape === 5; let hx, hz, off = 0;
      if (line) { hx = extra + .5; hz = R / 2 + .5; off = R / 2; } else if (shape === 2 || shape === 9) { hx = R; hz = R * (extra || 1); } else hx = hz = R + (shape === 7 ? .8 : shape === 0 || shape === 8 ? .35 : .8);
      data[o] = x; data[o + 1] = lift; data[o + 2] = z; data[o + 3] = yaw; data[o + 4] = hx; data[o + 5] = hz; data[o + 6] = shape; data[o + 7] = R;
      data[o + 8] = color.r; data[o + 9] = color.g; data[o + 10] = color.b; data[o + 11] = alpha; data[o + 12] = extra; data[o + 13] = 0; data[o + 14] = 0; data[o + 15] = off;
    },
    get count() { return n; },
    end() { g.instanceCount = n; mesh.visible = n > 0; range.start = 0; range.count = n * N; buf.updateRanges.length = 0; if (n) { buf.updateRanges.push(range); buf.version++; } } };
}

// ---------- Balken, Schilder, Zahlen ----------
const GL = '0123456789+-!', CELL = 64, AW = 1024, AH = 1024;
const T_BAR = 0, T_TEX = 1, T_HERO = 2, T_MANA = 3, T_BADGE = 4;
const WHITE = new THREE.Color(1, 1, 1), GOLD = new THREE.Color(1, .82, .36), CRIT = new THREE.Color(1, .30, .16), HEAL = new THREE.Color(.45, 1, .5), LEVEL = new THREE.Color(1, .92, .6);
export function createHud() {
  const cv = document.createElement('canvas'); cv.width = AW; cv.height = AH; const cx = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true; tex.anisotropy = 2; tex.colorSpace = THREE.NoColorSpace; tex.premultiplyAlpha = false;
  const adv = new Float32Array(GL.length + 1), names = new Map(); let nameRow = 0;
  function glyphs() {
    cx.clearRect(0, 0, AW, CELL); cx.font = '700 50px Grenze, "Palatino Linotype", Georgia, serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.lineJoin = 'round';
    for (let i = 0; i < GL.length; i++) { const x = i * CELL + CELL / 2; cx.lineWidth = 9; cx.strokeStyle = 'rgba(10,8,6,.92)'; cx.strokeText(GL[i], x, 35); cx.fillStyle = '#fff'; cx.fillText(GL[i], x, 35); adv[i] = (cx.measureText(GL[i]).width + 2) / CELL; }
    // Münze
    const i = GL.length, x = i * CELL + 32, gr = cx.createRadialGradient(x - 7, 24, 2, x, 32, 24); gr.addColorStop(0, '#fff'); gr.addColorStop(.5, '#d8d8d8'); gr.addColorStop(1, '#8a8a8a');
    cx.fillStyle = 'rgba(10,8,6,.9)'; cx.beginPath(); cx.arc(x, 32, 25, 0, 7); cx.fill(); cx.fillStyle = gr; cx.beginPath(); cx.arc(x, 32, 21, 0, 7); cx.fill(); cx.strokeStyle = 'rgba(60,40,10,.7)'; cx.lineWidth = 3; cx.beginPath(); cx.arc(x, 32, 14, 0, 7); cx.stroke(); adv[i] = .86;
    tex.needsUpdate = true;
  }
  glyphs();
  document.fonts?.load?.('700 50px Grenze').then(() => { glyphs(); const old = [...names.keys()]; names.clear(); nameRow = 0; old.forEach(nameOf); }).catch(() => {});
  function nameOf(text) {
    let r = names.get(text); if (r) return r;
    const nr = nameRow++ % 36, y = CELL + 4 + (nr >> 1) * 52, x = (nr & 1) * AW / 2, B = AW / 2 - 24; for (const [k, v] of names) if (v.nr === nr) names.delete(k); // 36 Plätze (24 Helden); der Platz gehört jetzt dem neuen Namen
    cx.clearRect(x, y, AW / 2, 50); cx.font = '600 38px Grenze, "Palatino Linotype", Georgia, serif'; cx.textAlign = 'left'; cx.textBaseline = 'middle'; cx.lineJoin = 'round';
    const w = Math.min(B, cx.measureText(text).width); cx.lineWidth = 8; cx.strokeStyle = 'rgba(8,8,10,.9)'; cx.strokeText(text, x + 8, y + 25, B); cx.fillStyle = '#fff'; cx.fillText(text, x + 8, y + 25, B);
    r = { nr, u: x / AW, v: y / AH, w: (w + 16) / AW, h: 50 / AH, asp: (w + 16) / 50 }; names.set(text, r); tex.needsUpdate = true; return r;
  }
  const CAP = 1600, N = 16, data = new Float32Array(CAP * N), buf = new THREE.InstancedInterleavedBuffer(data, N, 1); buf.setUsage(THREE.DynamicDrawUsage);
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 2, 1, 0, 3, 2]);
  ['hA', 'hB', 'hC', 'hD'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); g.instanceCount = 0;
  const mat = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { t: { value: tex }, res: { value: new THREE.Vector2(1, 1) } }, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `attribute vec4 hA, hB, hC, hD; uniform vec2 res; varying vec2 q, px; varying vec4 b, c; varying vec2 uvT;
      void main(){ q = position.xy; px = hA.zw; b = hB; c = hC; uvT = hD.xy + q*hD.zw; vec2 s = (hA.xy + q*hA.zw)/res*2.-1.; gl_Position = vec4(s.x, -s.y, 0., 1.); }`,
    // hB: Art, Füllung, Nachlauf, Teilstriche
    fragmentShader: `uniform sampler2D t; varying vec2 q, px; varying vec4 b, c; varying vec2 uvT;
      void main(){ int k = int(b.x + .5); vec2 p = q*px; float A = c.a;
        if (k == 1) { vec4 s = texture2D(t, vec2(uvT.x, 1. - uvT.y)); float a = s.a*A; gl_FragColor = vec4(s.rgb*c.rgb*a, a); return; }   // Kontur ist dunkel, Füllung weiß
        if (k == 4) { vec2 d = abs(q-.5)*px.x; float m = d.x + d.y - px.x*.5; float a = smoothstep(.6,-.6,m); vec3 col = mix(vec3(.05,.05,.06), c.rgb*.42, smoothstep(-1.4,-2.8,m)*(.55+.45*(1.-q.y))); col = mix(col, vec3(.86,.70,.40), smoothstep(-.4,-1.,m)*smoothstep(-2.6,-1.8,m)); gl_FragColor = vec4(col*a*A, a*A); return; }
        float e = k == 0 ? 1. : 1.5; vec2 i = min(p, px-p); float inside = step(e, min(i.x,i.y));
        vec3 frame = k == 0 ? vec3(.03,.03,.04) : mix(vec3(.02), vec3(.20,.17,.13), step(.99, min(i.x,i.y)) );
        float f = (p.x-e)/(px.x-2.*e), y = (p.y-e)/(px.y-2.*e);
        vec3 full = c.rgb * mix(1.18, .66, smoothstep(.1,.95,y)); full += vec3(.20)*smoothstep(.42,.1,y);
        vec3 col = f < b.y ? full : f < b.z ? vec3(.93,.86,.74) : vec3(.07,.065,.07);
        if (k == 2 && b.w > 0. && f < b.y) { float s = fract(f*b.w)*(px.x-2.*e)/b.w; col *= s < 1. && f*b.w > 1. ? .45 : 1.; }
        float a = (inside > .5 ? (f < b.z ? 1. : .78) : .88)*A; gl_FragColor = vec4(mix(frame, col, inside)*a, a); }` });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), range = { start: 0, count: 0 };
  let n = 0;
  function quad(x, y, w, h, type, a, b2, c, col, al, u = 0, v = 0, uw = 0, vh = 0) { if (n >= CAP) return; const o = n++ * N; data[o] = x; data[o + 1] = y; data[o + 2] = w; data[o + 3] = h; data[o + 4] = type; data[o + 5] = a; data[o + 6] = b2; data[o + 7] = c; data[o + 8] = col.r; data[o + 9] = col.g; data[o + 10] = col.b; data[o + 11] = al; data[o + 12] = u; data[o + 13] = v; data[o + 14] = uw; data[o + 15] = vh; }
  const digits = new Uint8Array(12);
  /** Zahl mittig bei x zeichnen; pre: Zeichen davor (Index in GL) oder -1, post danach, coin: Münze */
  function number(val, x, y, size, col, al, pre = -1, post = -1, coin = false) {
    let k = 0, v = Math.max(0, Math.round(val)); do { digits[k++] = v % 10; v = v / 10 | 0; } while (v && k < 10);
    let w = 0; for (let i = 0; i < k; i++) w += adv[digits[i]]; if (pre >= 0) w += adv[pre]; if (post >= 0) w += adv[post]; if (coin) w += adv[GL.length] + .06;
    let px = x - w * size / 2; const put = (gi, c) => { const a = adv[gi]; quad(px - (1 - a) * size / 2, y - size / 2, size, size, T_TEX, 0, 0, 0, c, al, gi * CELL / AW, 0, CELL / AW, CELL / AH); px += a * size; };
    if (pre >= 0) put(pre, col); for (let i = k - 1; i >= 0; i--) put(digits[i], col); if (post >= 0) put(post, col); if (coin) { px += .06 * size; put(GL.length, GOLD); }
  }
  // schwebende Zahlen
  const floats = Array.from({ length: 72 }, () => ({ on: false, x: 0, y: 0, z: 0, t: 0, v: 0, kind: 0, dx: 0 })); let fi = 0;
  const F = { GOLD: 0, CRIT: 1, HEAL: 2, LEVEL: 3, HURT: 4 };
  return { FLOAT: F, dpr: 1,
    float(kind, v, x, y, z) { const f = floats[fi++ % floats.length]; f.on = true; f.t = 0; f.v = v; f.kind = kind; f.x = x; f.y = y; f.z = z; f.dx = ((fi * 7919) % 13 - 6) * .05; },
    begin(w, h, dpr) { n = 0; mat.uniforms.res.value.set(w, h); this.dpr = dpr; },
    soldier(x, y, w, hp, lag, col, al, big) { const h = Math.round((big ? 5 : 4) * this.dpr); w = Math.round(w); quad(Math.round(x - w / 2), Math.round(y - h), w, h, T_BAR, hp, lag, 0, col, al); },
    barracks(x, y, w, hp, col) { const h = Math.round(11 * this.dpr); w = Math.round(w); quad(Math.round(x - w / 2), Math.round(y - h), w, h, T_HERO, hp, hp, 10, col, 1); },
    hero(x, y, w, u, lag, col, name, own) {
      const d = this.dpr, h = Math.round(10 * d), mh = Math.round(5 * d), bs = Math.round(25 * d); w = Math.round(w); const x0 = Math.round(x - w / 2 + bs * .3), y0 = Math.round(y - h - mh);
      quad(x0, y0, w, h, T_HERO, u.hp / u.maxHp, lag, u.maxHp / 250, col, 1); if (u.maxMana > 0) quad(x0, y0 + h - Math.round(d), w, mh, T_MANA, u.mana / u.maxMana, 0, 0, MANA, 1);
      quad(x0 - bs * .78, y0 + (h + mh) / 2 - bs / 2, bs, bs, T_BADGE, 0, 0, 0, col, 1); number(u.level || 1, x0 - bs * .28, y0 + (h + mh) / 2 + d * .5, 16 * d, WHITE, 1);
      if (name) { const r = nameOf(name), th = (own ? 19 : 16) * d, tw = th * r.asp; quad(x0 + w / 2 - tw / 2, y0 - th - d, tw, th, T_TEX, 0, 0, 0, own ? LEVEL : WHITE, 1, r.u, r.v, r.w, r.h); }
    },
    floats(dt, project, out) {
      for (const f of floats) { if (!f.on) continue; f.t += dt; const life = f.kind === F.CRIT ? 1 : 1.35; if (f.t > life) { f.on = false; continue; }
        const k = f.t / life; project(f.x + f.dx, f.y + (1 - (1 - k) * (1 - k)) * 1.3, f.z, out); if (!out.visible) continue; const d = this.dpr, al = Math.min(1, (1 - k) * 2.6), pop = f.t < .14 ? 1.7 - f.t * 5 : 1;
        if (f.kind === F.GOLD) number(f.v, out.x, out.y, 27 * d, GOLD, al, 10, -1, true); else if (f.kind === F.CRIT) number(f.v, out.x, out.y, 34 * d * pop, CRIT, al, -1, 12);
        else if (f.kind === F.HEAL) number(f.v, out.x, out.y, 25 * d, HEAL, al, 10); else if (f.kind === F.HURT) number(f.v, out.x, out.y, 24 * d, CRIT, al, 11); }
    },
    draw(renderer) { if (!n) return; g.instanceCount = n; range.start = 0; range.count = n * N; buf.updateRanges.length = 0; buf.updateRanges.push(range); buf.version++; const a = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(null); renderer.render(mesh, cam); renderer.autoClear = a; },
    get count() { return n; } };
}
const MANA = new THREE.Color(.25, .50, .95);
export const barColor = TEAM_GLOW.map(c => c.clone().convertLinearToSRGB());
