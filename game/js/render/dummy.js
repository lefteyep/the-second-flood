// Ersatzfigur, solange ein Einheitenmodell fehlt: gegliederter Krieger mit Rüstung, Umhang und Waffe, echte Knochen und Bewegungen.
// Liefert dieselbe Form wie ein geladenes GLB: { scene, animations }.
import * as THREE from 'three';

const B = [ // Name, Eltern, Lage relativ zu den Eltern
  ['hips', -1, 0, 1.0, 0], ['spine', 0, 0, .16, 0], ['chest', 1, 0, .22, 0], ['head', 2, 0, .30, .02],
  ['armL', 2, .24, .17, 0], ['foreL', 4, .05, -.30, 0], ['handL', 5, 0, -.27, .02],
  ['armR', 2, -.24, .17, 0], ['foreR', 7, -.05, -.30, 0], ['handR', 8, 0, -.27, .02],
  ['legL', 0, .11, -.06, 0], ['shinL', 10, .02, -.45, .01], ['footL', 11, 0, -.43, -.02],
  ['legR', 0, -.11, -.06, 0], ['shinR', 13, -.02, -.45, .01], ['footR', 14, 0, -.43, -.02],
  ['cape', 2, 0, .16, -.15], ['cape2', 16, 0, -.45, -.06], ['weapon', 9, 0, -.03, .04]];
const I = Object.fromEntries(B.map((b, i) => [b[0], i]));

function paint(orc) { // 4x4 Felder: Farbe + Teammaske, Rauheit/Metall
  const S = 256, g = S / 4, col = new Uint8Array(S * S * 4), orm = new Uint8Array(S * S * 4);
  //        Stahl          Stahl dunkel   Leder        Haut                       Stoff(Team)      Gold             Holz          Knochen
  const T = [[150, 158, 170, 0, .34, 1], [70, 74, 82, 0, .5, 1], [84, 58, 40, 0, .8, 0], orc ? [98, 122, 58, 0, .62, 0] : [196, 146, 116, 0, .6, 0], [190, 190, 190, 1, .88, 0], [205, 160, 78, 0, .36, 1], [92, 66, 44, 0, .85, 0], [210, 200, 170, 0, .6, 0]];
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const c = T[((y / g | 0) * 4 + (x / g | 0)) % 8], o = (y * S + x) * 4, v = (y % g) / g, n = .86 + rnd() * .12 + .16 * v - (Math.abs(v - .5) > .46 ? .25 : 0);
    col[o] = Math.min(255, c[0] * n); col[o + 1] = Math.min(255, c[1] * n); col[o + 2] = Math.min(255, c[2] * n); col[o + 3] = c[3] * 255;
    orm[o] = 255 * (.75 + .25 * v); orm[o + 1] = 255 * Math.min(1, c[4] + rnd() * .1); orm[o + 2] = 255 * c[5]; orm[o + 3] = 255;
  }
  const t = (d, cs) => { const x = new THREE.DataTexture(d, S, S); x.colorSpace = cs; x.magFilter = THREE.LinearFilter; x.minFilter = THREE.LinearMipmapLinearFilter; x.generateMipmaps = true; x.needsUpdate = true; return x; };
  return { map: t(col, THREE.SRGBColorSpace), orm: t(orm, THREE.NoColorSpace) };
}

function build(seg, orc, weapon) {
  const pos = [], nor = [], uv = [], si = [], sw = [], idx = [], world = [];
  for (const b of B) { const p = b[1] < 0 ? [0, 0, 0] : world[b[1]]; world.push([p[0] + b[2], p[1] + b[3], p[2] + b[4]]); }
  const k = orc ? 1.18 : 1;
  // Rohr entlang von Stützringen [y, rx, rz, z?] im Raum des Knochens; bis zu zwei Knochen gemischt
  function tube(bone, rings, tex, { off = [0, 0, 0], blend = null, n = seg } = {}) {
    const w = world[bone], base = pos.length / 3, tu = (tex % 4 + .06) / 4, tv = ((tex / 4 | 0) + .06) / 4;
    rings.forEach((r, j) => { for (let i = 0; i <= n; i++) {
      const a = i / n * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
      pos.push(w[0] + off[0] + c * r[1], w[1] + off[1] + r[0], w[2] + off[2] + (r[3] || 0) + s * r[2]);
      const q = rings[Math.min(j + 1, rings.length - 1)], pq = rings[Math.max(j - 1, 0)], dy = q[0] - pq[0] || 1e-3, dr = (q[1] - pq[1]);
      const N = new THREE.Vector3(c / Math.max(r[1], .01) * Math.abs(dy), -dr / Math.max(r[1], .01) * Math.sign(dy) * .8 * (Math.abs(dy) < .01 ? 40 : 1), s / Math.max(r[2], .01) * Math.abs(dy)).normalize(); nor.push(N.x, N.y, N.z);
      uv.push(tu + i / n * .22, tv + j / Math.max(1, rings.length - 1) * .22);
      const m = blend ? blend[1][j] : 0; si.push(bone, blend ? blend[0] : 0, 0, 0); sw.push(1 - m, m, 0, 0);
    } });
    const up = rings[rings.length - 1][0] > rings[0][0];
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < n; i++) { const a = base + j * (n + 1) + i, b = a + n + 1; up ? idx.push(a, b, a + 1, b, b + 1, a + 1) : idx.push(a, a + 1, b, b, a + 1, b + 1); }
  }
  const E = .004, main = orc ? 1 : 0;
  tube(I.hips, [[-.17, E, E], [-.16, .15 * k, .12 * k], [.0, .165 * k, .13 * k], [.12, .14 * k, .11 * k], [.17, E, E]], 2);
  tube(I.hips, [[.08, .17 * k, .14 * k], [-.1, .2 * k, .17 * k], [-.38, .23 * k, .2 * k]], 4);
  tube(I.spine, [[-.08, .15 * k, .12 * k], [.1, .17 * k, .13 * k], [.24, .22 * k, .155 * k]], orc ? 3 : 0, { blend: [I.chest, [0, .4, 1]] });
  tube(I.chest, [[-.02, .215 * k, .15 * k], [.1, .245 * k, .175 * k], [.2, .2 * k, .14 * k], [.27, .085 * k, .085 * k], [.33, .07 * k, .07 * k]], orc ? 3 : 0);
  if (orc) tube(I.chest, [[-.04, .22 * k, .16 * k], [.06, .252 * k, .185 * k]], 2);
  tube(I.head, [[-.02, .05, .055, .01], [.03, .085, .1, .02], [.12, .108 * (orc ? 1.1 : 1), .125, .01], [.2, .1, .115], [.27, .055, .065], [.3, E, E]], orc ? 3 : 0);
  if (orc) { for (const s of [-1, 1]) tube(I.head, [[0, .022, .022], [.09, E, E]], 7, { off: [s * .05, .04, .125], n: 5 }); tube(I.head, [[.13, .118, .132], [.2, .112, .125], [.29, .05, .06], [.42, E, E]], 1); }
  else { tube(I.head, [[.25, .012, .1, -.02], [.36, .02, .17, -.06], [.40, E, .08, -.08]], 4, { n: 6 }); tube(I.head, [[.09, .114, .13], [.12, .116, .134], [.15, .113, .13]], 5); }
  for (const [a, f, h, l, s, t, d] of [[I.armL, I.foreL, I.handL, I.legL, I.shinL, I.footL, 1], [I.armR, I.foreR, I.handR, I.legR, I.shinR, I.footR, -1]]) {
    tube(a, [[.09, E, E], [.08, .09 * k, .1 * k], [.0, .135 * k, .135 * k], [-.08, .12 * k, .12 * k], [-.11, .07, .07]], main, { off: [d * .02, .02, 0] });
    tube(a, [[-.05, .066 * k, .07 * k], [-.2, .062 * k, .066 * k], [-.32, .05 * k, .055 * k]], orc ? 3 : 2, { blend: [f, [0, 0, .6]] });
    tube(f, [[.03, .056 * k, .06 * k], [-.05, .07 * k, .072 * k], [-.24, .052 * k, .054 * k]], main, { blend: [a, [.4, 0, 0]] });
    tube(h, [[.03, .04, .045], [-.03, .058 * k, .06 * k], [-.11, .045 * k, .052 * k], [-.13, E, E]], orc ? 3 : 2);
    tube(l, [[.04, .1 * k, .11 * k], [-.15, .095 * k, .1 * k], [-.44, .066 * k, .072 * k]], orc ? 2 : 0, { blend: [s, [0, 0, .5]] });
    tube(s, [[.06, .07 * k, .078 * k], [0, .082 * k, .092 * k], [-.18, .078 * k, .086 * k], [-.38, .056 * k, .06 * k]], orc ? 2 : 0, { blend: [l, [.5, 0, 0, 0]] });
    tube(t, [[.06, .055, .065, .0], [.0, .062 * k, .09 * k, .03], [-.05, .07 * k, .14 * k, .06], [-.062, E, E, .06]], 2);
  }
  // Umhang: flacher Körper
  tube(I.cape, [[.06, .2 * k, .03, .02], [-.2, .24 * k, .035, -.02], [-.5, .27 * k, .04, -.06]], 4, { blend: [I.cape2, [0, .2, 1]] });
  tube(I.cape2, [[-.03, .27 * k, .04, 0], [-.25, .3 * k, .035, -.04], [-.5, .31 * k, .02, -.09]], 4);
  const W = (r, t, o) => { // Waffe zeigt nach vorn (+z): Ringe entlang z
    const s0 = pos.length / 3; tube(I.weapon, r, t, o); const w = world[I.weapon];
    for (let i = s0; i < pos.length / 3; i++) { const y = pos[i * 3 + 1] - w[1], z = pos[i * 3 + 2] - w[2]; pos[i * 3 + 1] = w[1] - z; pos[i * 3 + 2] = w[2] + y; const b = nor[i * 3 + 1]; nor[i * 3 + 1] = -nor[i * 3 + 2]; nor[i * 3 + 2] = b; }
  };
  if (weapon === 'sword') { W([[-.16, .018, .018], [.1, .018, .018]], 2, { n: 6 }); W([[.1, .02, .11], [.13, .02, .11]], 5, { n: 6 }); W([[.13, .012, .042], [.85, .01, .034], [1.0, E, E]], 0, { n: 6 }); }
  else if (weapon === 'axe') { W([[-.25, .02, .02], [.8, .02, .02]], 6, { n: 6 }); W([[.5, .012, .05, .05], [.56, .02, .16, .13], [.7, .02, .19, .15], [.8, .012, .06, .06]], 1, { n: 8 }); }
  else if (weapon === 'bow') { W([[-.2, .03, .04], [.5, .025, .035]], 6, { n: 6 }); W([[.4, .32, .012], [.44, .3, .016], [.47, .2, .014]], 0, { n: 12 }); }
  else { W([[-.7, .018, .018], [1.2, .018, .018]], 6, { n: 6 }); W([[1.1, .012, .02], [1.2, .02, .08], [1.55, E, E]], 0, { n: 6 }); }
  if (weapon === 'sword' || weapon === 'axe') tube(I.foreL, orc ? [[.0, E, E], [.0, .3, .03], [-.02, .3, .05]] : [[.28, .17, .02], [.1, .21, .035], [-.2, .15, .03], [-.42, .01, .02]], orc ? 6 : 4, { off: [.1, -.1, .1], n: 10 });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); g.setIndex(idx); return g;
}

export function dummyModel(name, height = 1.9) {
  const orc = /^OR|Warlord|Blade|Shaman/.test(name), hero = /^HE/.test(name);
  const weapon = /Cross|Thrower|Mage|Shaman|Cannon/.test(name) ? 'bow' : /Halb|Rune|Knight|Priest|Boar/.test(name) ? 'spear' : orc ? 'axe' : 'sword';
  const tex = paint(orc), mat = new THREE.MeshStandardMaterial({ name, map: tex.map, roughnessMap: tex.orm, metalnessMap: tex.orm, aoMap: tex.orm, side: THREE.DoubleSide });
  const root = new THREE.Group(), bones = B.map(b => { const o = new THREE.Bone(); o.name = b[0]; o.position.set(b[2], b[3], b[4]); return o; });
  B.forEach((b, i) => b[1] >= 0 && bones[b[1]].add(bones[i]));
  const s = height / 1.86; root.scale.setScalar(s); root.add(bones[0]); root.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(bones, bones.map((b, i) => { let p = [0, 0, 0], j = i; while (j >= 0) { p[0] += B[j][2]; p[1] += B[j][3]; p[2] += B[j][4]; j = B[j][1]; } return new THREE.Matrix4().makeTranslation(-p[0], -p[1], -p[2]); }));
  for (const [n, seg] of [['LOD0', hero ? 16 : 12], ['LOD1', 6]]) { const m = new THREE.SkinnedMesh(build(seg, orc, weapon), mat); m.name = n; m.bind(sk, new THREE.Matrix4()); root.add(m); }
  // Bewegungen: Euler-Winkel je Knochen als Funktion der Zeit
  const S = Math.sin, P = Math.PI * 2, lerp = (a, b, t) => a + (b - a) * Math.max(0, Math.min(1, t)), ease = t => t * t * (3 - 2 * t);
  const base = { armL: [-.35, 0, .16], foreL: [-1.0, 0, 0], armR: [-.15, 0, -.2], foreR: [-.75, 0, 0], legL: [-.12, 0, .06], legR: [.1, 0, -.06], shinL: [.2, 0, 0], shinR: [.22, 0, 0], footL: [-.08, 0, 0], footR: [-.3, 0, 0], cape: [.12, 0, 0], cape2: [.08, 0, 0], spine: [orc ? .2 : .06, 0, 0], head: [orc ? -.15 : 0, 0, 0] };
  const clip = (cn, dur, fn) => { const n = Math.round(dur * 30), t = [], q = bones.map(() => []), h = []; const e = new THREE.Euler(), Q = new THREE.Quaternion();
    for (let i = 0; i <= n; i++) { t.push(i / 30); const r = fn(i / n, i / 30); B.forEach((b, j) => { const v = r[b[0]] || base[b[0]] || [0, 0, 0]; e.set(v[0], v[1], v[2]); Q.setFromEuler(e); q[j].push(Q.x, Q.y, Q.z, Q.w); }); h.push(r.pos?.[0] || 0, 1 + (r.pos?.[1] || 0), r.pos?.[2] || 0); }
    return new THREE.AnimationClip(cn, dur, [...q.map((v, j) => new THREE.QuaternionKeyframeTrack(B[j][0] + '.quaternion', t, v)), new THREE.VectorKeyframeTrack('hips.position', t, h)]); };
  const idle = clip('idle', 2, u => { const a = S(u * P); return { ...base, spine: [base.spine[0] + a * .03, .05, 0], armR: [-.15 + a * .04, 0, -.2], armL: [-.35 - a * .03, 0, .16], cape: [.12 + a * .04, 0, 0], pos: [0, -.03 + a * .008, 0] }; });
  const walk = clip('walk', 1, u => { const a = S(u * P), k = (p) => Math.max(0, S(u * P + p)); return { ...base, legL: [-.55 * a - .1, 0, .04], legR: [.55 * a - .1, 0, -.04], shinL: [.25 + .8 * k(1.9), 0, 0], shinR: [.25 + .8 * k(1.9 + Math.PI), 0, 0], footL: [-.1, 0, 0], footR: [-.1, 0, 0], armR: [-.1 - .5 * a, 0, -.2], armL: [-.4 + .25 * a, 0, .16], hips: [0, .12 * a, 0], spine: [base.spine[0] + .1, -.2 * a, 0], cape: [.45 + .08 * S(u * P * 2), 0, 0], cape2: [.2 + .1 * S(u * P * 2 + 1), 0, 0], pos: [0, -.05 + .035 * S(u * P * 2 + 1), 0] }; });
  const swing = (cn, dur, big) => clip(cn, dur, u => { const w = ease(lerp(0, 1, u / .26)), h = ease(lerp(0, 1, (u - .27) / .13)), r = ease(lerp(0, 1, (u - .55) / .45)), a = lerp(lerp(lerp(-.15, -2.7 * big, w), -.5, h), -.15, r), f = lerp(lerp(lerp(-.75, -1.3, w), -.15, h), -.75, r), tw = lerp(lerp(lerp(0, -.5, w), .55, h), 0, r); return { ...base, armR: [a, 0, -.25], foreR: [f, 0, 0], spine: [base.spine[0] + lerp(lerp(0, -.15, w), .3, h) * (1 - r), tw, 0], hips: [0, tw * .4, 0], legL: [-.45 * h * (1 - r) - .12, 0, .06], shinL: [.2 + .35 * h * (1 - r), 0, 0], legR: [.1 + .3 * h * (1 - r), 0, -.06], pos: [0, -.08 * h * (1 - r), .1 * h * (1 - r)] }; });
  const death = clip('death', 1.2, u => { const k = ease(lerp(0, 1, u / .8)); return { ...base, hips: [-1.5 * k, .25 * k, 0], spine: [-.12 * k, 0, 0], armL: [-.6, 0, .16 + 1.0 * k], armR: [-.4, 0, -.2 - 1.2 * k], foreL: [-1 + .7 * k, 0, 0], legL: [-.12 - .35 * k, 0, .06 + .15 * k], shinL: [.2 + .6 * k, 0, 0], head: [.3 * k, .4 * k, 0], pos: [0, -.84 * k, -.3 * k] }; });
  return { scene: root, dummy: true, animations: [idle, walk, swing('attack', 1, 1), death, swing('cast', 1, .9), swing('ult', 1.4, 1.1)], meta: { walkSpeed: 2.1 * s, height, hitFrac: .4, muzzle: [-.3, 1.4 * s, .8] } };
}
