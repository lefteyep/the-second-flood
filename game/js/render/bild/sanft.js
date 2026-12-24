// Weiche Bodenringe: ein Ring blendet aus, bevor er an einem Bein, einer Pranke oder einer Mauer hart abgeschnitten wird.
// bild.js rechnet dafür aus der Tiefe, die es ohnehin hat, ein kleines Bild (ein Achtel je Seite): 1 = etwas verdeckt hier den Boden, weich verwischt.
// Die Ringe des nächsten Bildes lesen es mit einem einzigen Griff; das laufende Bild kann beim Zeichnen nicht aus sich selbst lesen, darum merkt sich mSanft die Kamera dazu.
import * as THREE from 'three';
import { MAP } from '../../shared/map.js';

/** Vergleich auf dem PC: ?ohnesanft, im laufenden Spiel __fw.view.sanft.an = false */
export const SANFTWAHL = { an: !/[?&]ohnesanft\b/.test(globalThis.location?.search || '') };
export const SANFT = { tSanft: { value: null }, lSanft: { value: new THREE.Vector4(1, 1, 1, 1) }, anSanft: { value: 0 }, mSanft: { value: new THREE.Matrix4() } };
/** aus bild.js, sobald das Bild der verdeckten Stellen steht */
export function sanftMerken(ziel, cam) { SANFT.tSanft.value = ziel.texture; SANFT.lSanft.value.copy(ziel.l.value); SANFT.anSanft.value = 1; SANFT.mSanft.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); }
export function sanftAus() { SANFT.anSanft.value = 0; }

const P = MAP.plateau, f = n => n.toFixed(3);
/** Bodenhöhe wie shared/map.js heightAt */
export const BODEN = `float boden(vec2 w){ vec2 d=abs(w)-${f(P.c)}; float l=(d.x>0.&&d.y>0.)?0.:length(d), t=clamp(1.-(l-${f(P.r)})/${f(P.ramp)},0.,1.); return ${f(P.h)}*t*t*(3.-2.*t); }`;
/** sanft(w): 1 = freier Boden um den Weltpunkt w, 0 = dicht daran steht etwas */
export const SANFT_GLSL = /* glsl */`
uniform sampler2D tSanft; uniform vec4 lSanft; uniform float anSanft; uniform mat4 mSanft;
float sanft(vec3 w){ vec4 c = mSanft * vec4(w, 1.); return 1. - anSanft * smoothstep(.05, .40, textureLod(tSanft, clamp((c.xy / c.w * .5 + .5) * lSanft.xy, vec2(0.), lSanft.zw), 0.).r); }
`;
