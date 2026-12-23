// Warme Sonne, kühles Himmelslicht, erzeugte Spiegelungsumgebung, ruhiger Schatten.
import * as THREE from 'three';
import './materials.js';

export const SUN_DIR = new THREE.Vector3(-0.45, 0.80, 0.35).normalize();   // Richtung ZUM Licht

/** Himmel für Spiegelungen: weicher Verlauf, warmes Sonnenfeld, helle Wolkenbank, dunkler Boden. Kein Download. */
export function createEnvironment(renderer, { warm = 1 } = {}) {
  const scene = new THREE.Scene();
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { sun: { value: SUN_DIR }, warm: { value: warm } },
    vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 sun; uniform float warm;
      void main(){ vec3 n = normalize(d); float y = n.y;
        vec3 zenith = vec3(.20,.31,.52), hor = mix(vec3(.62,.70,.82), vec3(.95,.78,.58), warm*.55*smoothstep(-.6,.9,dot(normalize(vec3(n.x,0.,n.z)+1e-5),normalize(vec3(sun.x,0.,sun.z)))));
        vec3 c = mix(hor, zenith, pow(max(y,0.),.55));
        c = mix(c, vec3(.105,.095,.085), smoothstep(.04,-.22,y));                       // Boden
        float s = max(dot(n,sun),0.);
        c += vec3(1.,.80,.52) * (pow(s,14.)*1.3 + smoothstep(.955,.985,s)*13.);          // Sonne als weiches Feld
        float strip = smoothstep(.10,.0,abs(y-.42)) * smoothstep(-.2,.5,sin(atan(n.z,n.x)*3.+1.1));  // helle Wolkenbänder geben Metall Zeichnung
        c += vec3(.72,.84,1.) * strip * .85;
        gl_FragColor = vec4(c,1.); }` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(50, 48, 24), mat); scene.add(mesh);
  const p = new THREE.PMREMGenerator(renderer), rt = p.fromScene(scene, 0, 0.1, 100);
  p.dispose(); mesh.geometry.dispose(); mat.dispose();
  return rt.texture;
}

export function createLighting({ renderer, scene, quality = 'high' }) {
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const env = createEnvironment(renderer);
  scene.environment = env; scene.environmentIntensity = 0.52;
  scene.fog = new THREE.FogExp2(new THREE.Color(0.115, 0.150, 0.200), 0.0085);
  const sun = new THREE.DirectionalLight(new THREE.Color(1.0, 0.845, 0.64), 4.5), sky = new THREE.HemisphereLight(new THREE.Color(0.50, 0.66, 1.0), new THREE.Color(0.25, 0.20, 0.155), 0.80);
  sun.castShadow = true; sun.name = 'sonne';
  sun.shadow.camera.layers.enable(1);               // Ebene 1 = nur Schatten (Einheiten)
  scene.add(sun, sun.target, sky);
  const sc = sun.shadow.camera; sc.near = 1; sc.far = 220;
  // feste Achsen des Lichts
  const F = SUN_DIR.clone().negate(), R = new THREE.Vector3().crossVectors(F, new THREE.Vector3(0, 1, 0)).normalize(), U = new THREE.Vector3().crossVectors(R, F).normalize();
  const p = new THREE.Vector3(), ray = new THREE.Vector3();
  let mapSize = 0, every = 1, count = 0, halfW = 0, halfH = 0;
  const lum = { sun, sky, env, quality,
    setQuality(q) {
      const size = q === 'low' ? 1536 : q === 'medium' ? 2048 : 3072;
      every = q === 'low' ? 2 : 1; count = 0;
      if (size !== mapSize) { mapSize = size; sun.shadow.mapSize.set(size, size); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } halfW = 0; }
      sun.shadow.radius = q === 'high' ? 1.25 : 1.05;
    },
    /** Schattenkarte auf den sichtbaren Boden legen. Größe in festen Stufen, Mitte auf ganze Texel gerundet: nichts flimmert beim Schwenken. */
    fit(camera) {
      if (count++ % every) return false;
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      for (let i = 0; i < 8; i++) {
        ray.set(i & 1 ? 1 : -1, i & 2 ? 1 : -1, 0.5).unproject(camera).sub(camera.position).normalize();
        const h = i & 4 ? 4.5 : 0;                   // Boden und Kopfhöhe
        let t = ray.y < -0.05 ? (h - camera.position.y) / ray.y : 90; if (t > 90) t = 90;
        p.copy(camera.position).addScaledVector(ray, t);
        const a = p.dot(R), b = p.dot(U); if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b;
      }
      const w = Math.ceil((x1 - x0) / 2 / 3 + 0.34) * 3, h = Math.ceil((y1 - y0) / 2 / 3 + 0.34) * 3;
      if (w > halfW || h > halfH || w < halfW - 3 || h < halfH - 3) {
        halfW = w; halfH = h; sc.left = -w; sc.right = w; sc.top = h; sc.bottom = -h; sc.updateProjectionMatrix();
        const texel = 2 * Math.max(w, h) / mapSize; sun.shadow.normalBias = texel * 1.6; sun.shadow.bias = -0.00012;
      }
      const tx = 2 * halfW / mapSize, ty = 2 * halfH / mapSize;
      const cx = Math.round((x0 + x1) / 2 / tx) * tx, cy = Math.round((y0 + y1) / 2 / ty) * ty;
      // Punkt mit den Lichtkoordinaten cx, cy; Tiefe bleibt konstant
      p.set(0, 0, 0).addScaledVector(R, cx).addScaledVector(U, cy);
      const lift = -p.y / SUN_DIR.y; p.addScaledVector(SUN_DIR, lift);       // auf Bodenhöhe schieben
      const k = Math.round(p.dot(F) / 4) * 4; p.addScaledVector(F, k - p.dot(F));
      sun.target.position.copy(p); sun.position.copy(p).addScaledVector(SUN_DIR, 110);
      sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
      renderer.shadowMap.needsUpdate = true;
      return true;
    } };
  lum.setQuality(quality);
  return lum;
}
