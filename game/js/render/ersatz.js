// Platzhalter der drei neuen Völker: Welche Einheit leiht sich welche Figur, solange ihre eigene fehlt? Immer eine Figur DESSELBEN Volks, nie eines fremden.
// Eine echte Figur einbauen: assets/units/<Einheit>.glb + .json hinlegen und die Zeile hier löschen. Mehr ist nicht nötig.
// datei = Figur, groesse = Maßstab dazu. ?ohnemarken blendet die gelben Platzhalter-Zeichen aus.
import * as THREE from 'three';
export const ERSATZ = {
  BH_HornArcher: { datei: 'BH_MaskWarrior', groesse: .96 }, BH_Axeman: { datei: 'BH_MaskWarrior', groesse: 1.07 }, BH_AmberCaller: { datei: 'BH_MaskWarrior', groesse: .93 }, BH_TentOx: { datei: 'BH_Ox', groesse: 1.65 }, SU_Zeltochse: { datei: 'BH_Ox', groesse: 1.65 }, HE_Nara: { datei: 'BH_OxRider', groesse: .86 },
  TS_Harpooner: { datei: 'TS_ShieldSoldier', groesse: .96 }, TS_ShearFighter: { datei: 'TS_ShieldSoldier', groesse: 1.03 }, TS_TidePriestess: { datei: 'TS_ShieldSoldier', groesse: .93 }, TS_CrabRider: { datei: 'TS_HarpoonCrab', groesse: .54 }, HE_Anchor: { datei: 'TS_ShieldSoldier', groesse: 1.1 },
  DF_TuskThrower: { datei: 'DF_HyenaWarrior', groesse: .95 }, DF_SaltCaller: { datei: 'DF_HyenaWarrior', groesse: .92 }, DF_WolfBlade: { datei: 'HE_Rauk', groesse: .88 }, HE_Hekka: { datei: 'DF_HyenaWarrior', groesse: .95 },
};
/** Einheiten mit zwei Figuren: jede dritte bekommt die andere */
export const WECHSEL = { DF_JawHyena: 'DF_GoldWolf' };
/** Was eine Einheit sonst noch braucht, etwa Tiere, die erst im Spiel dazukommen */
export const DAZU = { HE_Shaman: ['SU_FireTotem'], BH_MaskWarrior: ['SU_Zeltochse'], DF_JawHyena: ['DF_GoldWolf'] };
export const istErsatz = name => name in ERSATZ;

/** Schwebende Zeichen über Platzhaltern: ein gelbes Dreieck mit Ausrufezeichen, ein Zeichenaufruf für alle */
export function createMarken(scene, cap = 512) {
  if (/[?&]ohnemarken\b/.test(globalThis.location?.search ?? '')) return null;
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); g.lineJoin = 'round'; g.lineWidth = 7; g.beginPath(); g.moveTo(32, 8); g.lineTo(58, 54); g.lineTo(6, 54); g.closePath(); g.strokeStyle = '#17120a'; g.stroke(); g.fillStyle = '#ffc928'; g.fill(); g.fillStyle = '#17120a'; g.fillRect(29, 22, 6, 17); g.fillRect(29, 43, 6, 6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); geo.setIndex([0, 1, 2, 0, 2, 3]); const ort = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); ort.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('ort', ort); geo.instanceCount = 0;
  const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: t } }, vertexShader: 'attribute vec4 ort; varying vec2 v; void main(){ v=position.xy*.5+.5; vec4 p=viewMatrix*vec4(ort.xyz,1.); p.xy+=position.xy*ort.w; gl_Position=projectionMatrix*p; }', fragmentShader: 'uniform sampler2D t; varying vec2 v; void main(){ vec4 c=texture2D(t,v); if(c.a<.05) discard; gl_FragColor=vec4(c.rgb,c.a*.92); }' }));
  m.name = 'platzhalter'; m.frustumCulled = false; m.renderOrder = 30; scene.add(m); let n = 0;
  return { mesh: m, leer() { n = 0; }, setze(x, y, z, s) { if (n < cap) ort.setXYZW(n++, x, y, z, s); }, fertig() { geo.instanceCount = n; m.visible = n > 0; ort.needsUpdate = n > 0; } };
}
