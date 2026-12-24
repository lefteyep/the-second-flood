// Was im Wasser treibt. Die Rechnung läuft auf der Grafikkarte; ein kleines Abbild davon (2 m je Zelle) kommt ein, zwei Bilder später zum Prozessor, daran schwimmen Trümmer und Gefallene.
import * as THREE from 'three';
import { FELD } from './fluss.js';
import { uni, KOPF } from './glsl.js';

export function createStrom(R, fluss, n = 110) {
  const L = FELD.L, rt = new THREE.WebGLRenderTarget(n, n, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, generateMipmaps: false }); rt.texture.name = 'flut:strom';
  const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { zeig: fluss.uni.zeig }, depthTest: false, depthWrite: false, vertexShader: 'in vec3 position;out vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'precision highp float;uniform sampler2D zeig;in vec2 q;out vec4 o;void main(){o=texture(zeig,q);}' });
  const netz = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), S = new THREE.Scene(), K = new THREE.Camera(); netz.frustumCulled = false; S.add(netz);
  let da = new Float32Array(n * n * 4), neu = new Float32Array(n * n * 4), offen = 0, stand = 0, gilt = false; const W = { y: 0, h: 0, vx: 0, vz: 0, grund: 0 };
  const T = {
    stoff: m,
    /** einmal je Bild nach der Rechnung */
    lesen() {
      if (offen && ++offen < 12) return; const a = [R.getRenderTarget(), R.autoClear]; R.autoClear = false; R.setRenderTarget(rt); R.render(S, K); R.setRenderTarget(a[0]); R.autoClear = a[1]; const nr = ++stand;
      if (offen) { R.readRenderTargetPixels(rt, 0, 0, n, n, da); offen = 0; gilt = true; return; }                 // die Antwort blieb aus: einmal warten
      offen = 1; const ziel = neu; R.readRenderTargetPixelsAsync(rt, 0, 0, n, n, ziel).then(() => { if (nr !== stand) return; neu = da; da = ziel; offen = 0; gilt = true; }, () => { });
    },
    /** Wasser am Ort: y Oberfläche, h Tiefe (unter 0 trocken), vx, vz, grund */
    an(x, z) {
      if (!gilt) { W.y = W.h = W.vx = W.vz = W.grund = 0; return W; } const u = Math.min(n - 1.001, Math.max(0, (x / L + .5) * n - .5)), v = Math.min(n - 1.001, Math.max(0, (z / L + .5) * n - .5)), i = u | 0, j = v | 0, a = u - i, b = v - j, k = (j * n + i) * 4, l = k + n * 4;
      const q = c => (da[k + c] * (1 - a) + da[k + 4 + c] * a) * (1 - b) + (da[l + c] * (1 - a) + da[l + 4 + c] * a) * b; W.y = q(0); W.h = q(1); W.vx = q(2); W.vz = q(3); W.grund = W.y - W.h; return W;
    },
    /** ein Körper k = { x, y, z, vx, vy, vz } schwimmt, liegt auf dem Boden oder stürzt in die Schlucht; tauch = so tief liegt sein Ursprung unter der Oberfläche */
    schwimmt(k, dt, tauch) {
      const w = T.an(k.x, k.z); k.nass = w.h > .25;
      if (k.nass) { const e = 1 - Math.exp(-dt * 3.2); k.vx += (w.vx - k.vx) * e; k.vz += (w.vz - k.vz) * e; k.vy += ((w.y - tauch - k.y) * 34 - k.vy * 8) * dt; k.vy = Math.min(9, Math.max(-14, k.vy)); }
      else k.vy -= 16 * dt;
      k.x += k.vx * dt; k.z += k.vz * dt; k.y += k.vy * dt; if (w.grund > -4 && k.y < w.grund + .1) { k.y = w.grund + .1; k.vy = Math.max(0, k.vy); if (!k.nass) { const b = Math.exp(-dt * 7); k.vx *= b; k.vz *= b; } } return k;
    },
    reset() { gilt = false; stand++; offen = 0; }, dispose() { rt.dispose(); m.dispose(); netz.geometry.dispose(); },
  };
  return T;
}

/** Bretter, Fässer, Schilde, Kisten, Palisadenstücke, Banner */
export function createTruemmer(anzahl, farben, strom) {
  const lege = teile => { const P = [], N = [], T = []; for (let [g, x, y, z, rz = 0, rx = 0, t = 0] of teile) { g = g.toNonIndexed(); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) T.push(t); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('tuch', new THREE.Float32BufferAttribute(T, 1)); return g; };
  const pfahl = [], stange = new THREE.PlaneGeometry(2.3, 1.7, 8, 3); for (let i = 0; i < 6; i++) { const l = 4.2 + .7 * Math.sin(i * 2.4); if (i !== 4) pfahl.push([new THREE.CylinderGeometry(.24, .27, l, 8), l / 2 - 2, 0, (i - 2.5) * .56, -Math.PI / 2], [new THREE.ConeGeometry(.24, .7, 8), l - 1.65, 0, (i - 2.5) * .56, -Math.PI / 2]); } pfahl.push([new THREE.BoxGeometry(.24, .2, 3.6), -.7, .28, 0], [new THREE.BoxGeometry(.24, .2, 3.2), 1.2, .28, .1]);
  stange.attributes.position.array.forEach((v, i, a) => { if (i % 3 === 2) a[i] = .16 * Math.sin(a[i - 2] * 3.1) * (1 + a[i - 2] * .4); });
  const formen = [new THREE.BoxGeometry(3.6, .16, .42, 6, 1, 1), new THREE.CylinderGeometry(.42, .42, 1.15, 12, 3), lege([[new THREE.CylinderGeometry(.86, .86, .10, 22, 1), 0, 0, 0, 0, 0, 1], [new THREE.TorusGeometry(.86, .07, 6, 22), 0, 0, 0, 0, Math.PI / 2], [new THREE.SphereGeometry(.24, 10, 6), 0, .08, 0]]), new THREE.BoxGeometry(1.7, .12, 1.3, 4, 1, 3), lege(pfahl), lege([[new THREE.CylinderGeometry(.07, .08, 5.2, 7), 0, 0, 0, -Math.PI / 2], [stange, 1.3, 0, .95, 0, Math.PI / 2, 1]])];
  formen[0].attributes.position.array.forEach((v, i, a) => { if (i % 3 === 1) a[i] = v + .10 * Math.sin(a[i - 1] * 1.3); }); formen[1].attributes.position.array.forEach((v, i, a) => { if (i % 3 === 0) { const b = 1 + .16 * (1 - (a[i + 1] / .575) ** 2); a[i] *= b; a[i + 2] *= b; } }); formen.forEach(f => { f.computeVertexNormals(); if (!f.attributes.tuch) f.setAttribute('tuch', new THREE.Float32BufferAttribute(new Float32Array(f.attributes.position.count), 1)); });
  const m = new THREE.ShaderMaterial({ uniforms: { ...uni, uF: { value: farben.map(h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); }) } }, side: THREE.DoubleSide,
    vertexShader: 'attribute vec3 iF; attribute float tuch; varying vec3 P,N,q,f; varying float tu; void main(){ mat4 M=modelMatrix*instanceMatrix; P=(M*vec4(position,1.)).xyz; N=mat3(M)*normal; q=position; f=iF; tu=tuch; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }',
    fragmentShader: `${KOPF} uniform vec3 uF[5]; varying vec3 P,N,f,q; varying float tu; void main(){ vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.), V=normalize(cameraPosition-P); float h=texture2D(uN,q.xz*vec2(.12,.9)+q.y*.3+f.z).a; vec3 c=mix(uF[int(f.x+.5)],uF[f.y>.5?4:3],tu)*(.26+.72*h); vec3 o=c*(uSonne*max(dot(n,uSun),0.)*2.2+uHor*(.75+.4*n.y)); o+=uSonne*.35*pow(max(dot(n,normalize(V+uSun)),0.),40.); gl_FragColor=vec4(o,1.); }` });
  const g = new THREE.Group(), z = Math.random, alle = [], Q = new THREE.Quaternion(), E = new THREE.Euler(), O = new THREE.Vector3(), G = new THREE.Vector3(), M = new THREE.Matrix4(); g.name = 'flut:truemmer';
  [.30, .15, .17, .12, .14, .12].forEach((teil, j) => {
    const n = Math.ceil(anzahl * teil), o = new THREE.InstancedMesh(formen[j], m, n), F = new Float32Array(n * 3); for (let i = 0; i < n; i++) { F.set([Math.floor(z() * 3), z(), z()], i * 3); alle.push({ o, i, gr: .7 + .4 * z(), v: z(), w: z() }); }
    formen[j].setAttribute('iF', new THREE.InstancedBufferAttribute(F, 3)); o.name = 'flut:truemmer' + j; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 2; o.userData.n = n; g.add(o);
  });
  g.neu = () => { for (const k of alle) { do { k.x = (z() * 2 - 1) * 88; k.z = (z() * 2 - 1) * 86; } while (Math.hypot(k.x, k.z) > 14 && Math.hypot(k.x, k.z) < 47); k.y = -99; k.vx = k.vy = k.vz = 0; k.an = false; k.gier = z() * 6.28; k.roll = z() * 3; } };
  /** front = Wellenfront; weg 0..1: am Ende sinkt, was liegen blieb, in den Boden */
  g.zieht = (dt, front, weg) => {
    for (const k of alle) {
      if (!k.an) { if (front < k.z + 1) { M.makeScale(0, 0, 0); k.o.setMatrixAt(k.i, M); continue; } k.an = true; k.y = strom.an(k.x, k.z).grund; k.vz = 8; }
      if (k.y > -26) strom.schwimmt(k, dt, .12 + .1 * k.v); const s = Math.hypot(k.vx, k.vz), wild = k.nass ? Math.min(1, Math.max(0, (s - 5) / 9)) : 0;
      k.roll += dt * wild * (4 + 4 * k.v); if (!wild) k.roll += (Math.round(k.roll / Math.PI) * Math.PI - k.roll) * Math.min(1, dt * 2.5); k.gier += dt * (k.w - .5) * Math.min(2.5, s * .35);
      E.set(k.roll + (k.nass ? .16 * Math.sin(uni.uT.value * 1.9 + k.v * 9) : 0), k.gier, k.nass ? .14 * Math.sin(uni.uT.value * 1.5 + k.w * 9) : 0, 'YXZ'); O.set(k.x, k.y - weg * 1.6, k.z); M.compose(O, Q.setFromEuler(E), G.setScalar(k.gr)); k.o.setMatrixAt(k.i, M);
    }
    for (const o of g.children) o.instanceMatrix.needsUpdate = true;
  };
  g.neu(); return g;
}
