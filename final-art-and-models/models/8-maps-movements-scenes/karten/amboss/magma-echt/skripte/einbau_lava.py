import re,shutil,sys
z=sys.argv[1]; A=z+'/game/js/render/arena/amboss.js'; s=open(A).read(); L=sys.argv[2] if len(sys.argv)>2 else '/root/lava'
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r("  return { T, N, G: { ...G, d: null, g: roh(G.g, Uint8Array) } };","""  // Kruste (skripte/platten.py): je Zeitpunkt ein graues Bild, oben Glut (Wurzel), unten Relief; hier zu einer Bildreihe mit zwei Kanälen gepackt
  const kb = await fetch(basis + 'kruste.bin').then(r => { if (!r.ok) throw new Error('kruste.bin ' + r.status); return r.arrayBuffer(); }), kl = new DataView(kb).getUint32(0, true), Q = JSON.parse(new TextDecoder().decode(new Uint8Array(kb, 4, kl))), m = R.fwWenig ? Q.m / 2 : Q.m, dicht = R.extensions.has('EXT_texture_compression_rgtc'), kd = dicht ? null : new Uint8Array(m * m * 2 * Q.f), stufen = [], cv = document.createElement('canvas'); cv.width = m; cv.height = 2 * m;
  const cx = cv.getContext('2d', { willReadFrequently: true }); let ko = 4 + kl; for (let f = 0; f < Q.f; f++) { const b = await createImageBitmap(new Blob([new Uint8Array(kb, ko, Q.n[f])], { type: 'image/webp' }), { colorSpaceConversion: 'none' }); ko += Q.n[f]; cx.drawImage(b, 0, 0, m, 2 * m); b.close(); const d = cx.getImageData(0, 0, m, 2 * m).data, n = m * m; if (dicht) dichtPacken(d, m, f, Q.f, stufen); else for (let i = 0, o = f * n * 2; i < n; i++, o += 2) { kd[o] = d[i * 4]; kd[o + 1] = d[(i + n) * 4]; } }
  const kruste = T.kruste = dicht ? new THREE.CompressedArrayTexture(stufen, m, m, Q.f, THREE.RED_GREEN_RGTC2_Format, THREE.UnsignedByteType) : new THREE.DataArrayTexture(kd, m, m, Q.f); if (!dicht) { kruste.format = THREE.RGFormat; kruste.generateMipmaps = true; kruste.unpackAlignment = 1; }
  kruste.minFilter = THREE.LinearMipmapLinearFilter; kruste.magFilter = THREE.LinearFilter; kruste.anisotropy = 4; kruste.needsUpdate = true; kruste.onUpdate = () => { if (dicht) for (const s of stufen) s.data = null; else kruste.image.data = null; };
  return { T, N, G: { ...G, d: null, g: roh(G.g, Uint8Array), kl: Q.l } };""")
r("uStrom: { value: T.magma },","uStrom: { value: T.magma }, uKr: { value: T.kruste },")
# Boden: Schein aus der wirklich sichtbaren Glut
a=s.index("float w=textureLod(uStrom,vec3(u,l),4.).g*.6"); b=s.index("}`), // Druckwelle, Schein")
s=s[:a]+"""vec2 uk=clamp(vP.xz/${G.kl.toFixed(1)}+.5,.02,.98); vec3 k5=vec3(uk,l); float w=textureLod(uKr,k5,4.).r*.18+textureLod(uKr,k5,5.5).r*.55+textureLod(uKr,k5,7.).r*.75; w=pow(w,1.25)*(1.-smoothstep(46.,60.,uZ.y)); gl_FragColor.rgb+=(diffuseColor.rgb*3.4+.006)*vec3(5.2,1.25,.16)*w*f; """+s[b:]
s=s.replace('/** Heiße Luft statt blauem Dunst',open(L+'/dicht.js').read()+'/** Heiße Luft statt blauem Dunst',1); assert 'function dichtPacken' in s
open(A,'w').write(s)
# Kopf der Bahn: uKr anmelden
print(re.findall(r".{60}uniform.{0,20}sampler2DArray uStrom.{80}",s))
import json; q=json.load(open(L+'/strom.json')); q['k0']=1.6; json.dump(q,open(z+'/game/assets/amboss/magma.json','w'))  # Ablauf 1,6-mal langsamer als gerechnet: schwerer Fluss
shutil.copy(L+'/kruste.bin',z+'/game/assets/amboss/kruste.bin')
s=open(A).read()
r("export async function ladeAmboss(basis, R) {","export async function ladeAmboss(basis, R, lite = false) {")
r("m = R.fwWenig ? Q.m / 2 : Q.m","m = lite ? Q.m / 2 : Q.m"); r("kl: Q.l } };","kl: Q.l, km: m } };")
r("uniform highp sampler2DArray uStrom; uniform vec2 uSo;","uniform highp sampler2DArray uStrom, uKr; uniform vec2 uSo;")
r("vec3 k5=vec3(uk,l); float w=textureLod(uKr,k5,4.).r*.18+textureLod(uKr,k5,5.5).r*.55+textureLod(uKr,k5,7.).r*.75;","vec3 k5=vec3(uk,l); const float lk=${Math.log2(G.km / 768).toFixed(1)}; float w=textureLod(uKr,k5,4.+lk).r*.18+textureLod(uKr,k5,5.5+lk).r*.55+textureLod(uKr,k5,7.+lk).r*.75;")
r("const n = 144, L = G.l","const n = lite ? 144 : 208, L = G.l")
a=s.index("    const KOPF_M ="); b=s.index("    const n_ = new THREE.Mesh(g, m); n_.frustumCulled = false; n_.renderOrder = 3; n_.visible = false; n_.name = 'amboss-magma'")
s=s[:a]+open(L+'/magma_stoff.js').read()+s[b:]
a=s.index("  // Der zähe Strom ist vorausberechnet"); b=s.index("\n",a)
s=s[:a]+"  // Vorausberechnet: der zähe Strom (skripte/strom.py: Höhe, Wärme, Weg) und die Kruste darauf (skripte/platten.py: Schollen treiben, reißen auf, schieben sich übereinander; Glut und Relief). Hier läuft beides ab, zwischen zwei Zeitpunkten mit dem Strom verschoben. Nur Bild, keine Regel"+s[b:]
open(A,'w').write(s)
s=open(A).read(); s=s.replace('${G.k0}','${G.k0.toFixed(3)}'); open(A,'w').write(s)
I=z+'/game/js/render/arena/index.js'; s=open(I).read()
if "import.meta.url).href, renderer) }) : null" in s: r("assets/amboss/', import.meta.url).href, renderer) }) : null","assets/amboss/', import.meta.url).href, renderer, quality === 'low') }) : null"); open(I,'w').write(s)

s=open(A).read()
r("  let t = 0, stern = 0; const teile =","""  // Licht des Magmas auf Figuren und Boden: sechs Einträge in der Feuerliste der Arena, die Lichtkarte (render/lichtkraft) nimmt sie auf; k = Stärke
  const schein = [[.4, 3.9], [2.9, 4.3], [4.4, 3.8], [1.5, 4.4], [5.5, 4.4], [3.6, 2.2]].map(([w, r], i) => ({ p: dreh, l: new THREE.Vector3(Math.cos(w) * r, -60, Math.sin(w) * r), w: new THREE.Vector3(), art: 0, s: i * 2.4 + 90, k: 0 })); a.FEUER.push(...schein);
  let t = 0, stern = 0; const teile =""")
r("    z.z = seit < 90 ?","    { const k = teile.magma && seit > .1 && seit < 40 ? glatt(.1, .8, seit) * Math.exp(-Math.max(0, seit - 4) * .10) : 0; for (const f of schein) { f.k = 2.3 * k; f.l.y = k > .03 ? 1.1 : -60; } }\n    z.z = seit < 90 ?")
open(A,'w').write(s)
W=z+'/game/js/render/umwelt/index.js'; s=open(W).read()
if 'STARK[f.art] * (f.k ?? 1)' not in s: r("const k = an * STARK[f.art] *","const k = an * STARK[f.art] * (f.k ?? 1) *"); r('r: WEIT[f.art], fest: 1 }','r: WEIT[f.art], fest: 1, hof: f.k === undefined ? 1.3 : 0 }'); r('l.fest ? 1.3 : l.flug','l.fest ? l.hof : l.flug'); open(W,'w').write(s)
