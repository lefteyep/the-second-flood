// Regie: spielt kurze Filmszenen über dem laufenden Spiel. Auftritt des Helden, Fall der Kaserne, Sieg und Niederlage.
// Regeln: Jede Szene lässt sich mit jeder Taste, jedem Klick und dem Mausrad beenden. Mitten in der Schlacht nimmt eine Szene die Kamera nur,
// wenn der Spieler sie selbst auslöst (er kauft einen Helden) und das Spiel dabei stillstehen kann. Online läuft dann nur die Wirkung in der Welt.
//   const regie = createRegie({ view, ton: () => audio, an: () => 'an' });
//   await regie.bereite(['HE_Captain'])           hinter dem Ladebild
//   regie.auftritt({ sim, u, art: 'anfang'|'kauf', spiel, vorhang, fertig })
//   regie.untergang({ sim, team, fertig })        die letzte Kaserne eines Teams fällt
//   regie.ende({ sim, me, won, vorhang, fertig })
//   regie.takt(dt) -> dt für das Bild, einmal je Bild vor view.frame;  regie.ereignisse(ev, sim) danach
import { BUEHNE, BUEHNENWAHL } from '../render/figurenlicht.js';
import { filmAt } from '../render/film.js';
import { heightAt } from '../shared/map.js';
import { clock } from '../render/vfx/core.js';
import { FX } from '../render/vfx/particles.js';
import { createVollLader } from './voll-lader.js';
import { createFigur } from './figur.js';
import { STIL, HELD, schwert, sprung, einsturz, sieg, niederlage } from './drehbuch.js';

const D2R = Math.PI / 180, clamp = (v, a, b) => v < a ? a : v > b ? b : v, misch = (a, b, k) => a + (b - a) * k;
const KURVE = { weich: k => k * k * (3 - 2 * k), aus: k => 1 - (1 - k) ** 2.4, gerade: k => k };
const SCHLAG = 4.3;      // Sekunde, bei der die Musik des Volkes zuschlägt (audio.js, intro)
const BUCH = { schwert, sprung }, rnd = (a, b) => a + Math.random() * (b - a);

export function createRegie({ view, ton = () => null, an = () => 'an' }) {
  const lader = createVollLader({ renderer: view.renderer }), ruhig = () => !!globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let szene = null, uhr = 0; const spaeter = [], vorgestellt = new Set();
  const w = { x: 0, z: 0 };

  // ---------- Hilfen ----------
  const klang = (n, o) => { try { ton()?.play?.(n, o); } catch { /* ohne Ton */ } };
  /** Punkt vor der Figur in die Welt */
  const welt = (o, seit, vor, out = w) => { const s = Math.sin(o.yaw), c = Math.cos(o.yaw); out.x = o.x + seit * c + vor * s; out.z = o.z - seit * s + vor * c; return out; };
  const nach = (t, f) => spaeter.push({ t: uhr + t, f });
  const a = () => view.vfx?.api, teilchen = () => view.wucht?.teilchen;
  function staub(x, z, n, r, v, gr, deckung = .5) { const p = teilchen(); if (!p) return; for (let i = 0; i < n; i++) { const q = i / n * 6.283 + rnd(-.2, .2), dx = Math.cos(q), dz = Math.sin(q); p.dust(clock.value, x + dx * r, z + dz * r, 1, dx, dz, v, gr, deckung, .1); } }
  function glut(x, y, z, n, r, pal, gr = 1, f = FX.ember) { a()?.p.burst(f, x, y, z, n, pal, gr, 0, 0, 0, 1, r, clock.value); }

  // ---------- Kamera ----------
  const roh = { blick: [0, 0, 0] }, einstellung = (sz, t) => sz.buch.kamera.findLast(e => t >= e.von) || sz.buch.kamera[0];
  function stelle(sz, t) {
    const k = einstellung(sz, t); let u = clamp((t - k.von) / (k.bis - k.von), 0, 1); if (ruhig()) u = 1; u = KURVE[k.kurve || 'weich'](u);
    for (let i = 0; i < 3; i++) roh.blick[i] = misch(k.a.blick[i], k.b.blick[i], u); for (const q of ['d', 'p', 'w', 'f']) roh[q] = misch(k.a[q], k.b[q], u);
    if (k.spur) { const q = clamp((t - k.von) * SPUR, 0, k.spur.length - 1.001), i = q | 0; roh.blick[1] = misch(k.spur[i], k.spur[i + 1], q - i); } return roh;
  }
  /** wird von view.js je Bild gerufen und schreibt Blickpunkt, Abstand und Winkel */
  function bild(shot) {
    const sz = szene; if (!sz) return; { const k = einstellung(sz, sz.t); if (k.flug) { flug(shot, sz, clamp(sz.t / k.bis, 0, 1)); return raeume(sz, shot.x, shot.z, shot.d, shot.p, shot.w, 0); } } const r = stelle(sz, sz.t), o = sz.ort, m = o.mass || 1, p = welt(o, r.blick[0] * m, r.blick[2] * m), y = o.y + r.blick[1] * m;
    // eine Hand hält die Kamera: kaum sichtbar, aber nichts steht wie festgeschraubt
    const n = ruhig() ? 0 : 1, zt = sz.t; let W = o.yaw / D2R + r.w + n * (Math.sin(zt * 1.7) * .22 + Math.sin(zt * 3.1 + 1) * .1), P = r.p + n * (Math.sin(zt * 1.3 + 2) * .16 + Math.sin(zt * 2.7) * .08), d = r.d * m, f = r.f, x = p.x, z = p.z, h = y;
    const heim = sz.buch.heim; if (heim && sz.heim && zt > heim[0]) { const k = KURVE.weich(clamp((zt - heim[0]) / (heim[1] - heim[0]), 0, 1)), e = sz.heim; let dw = W % 360; if (dw > 180) dw -= 360; if (dw < -180) dw += 360; x = misch(x, e.x, k); z = misch(z, e.z, k); h = misch(h, heightAt(e.x, e.z) * .8, k); const k2 = 1 - (1 - k) ** 2; d = misch(d, e.d, k); P = misch(P, e.p, k2);   // erst hoch, dann hinüber: sonst fliegt die Kamera durch Dächer
      W = misch(dw, 0, k); f = misch(f, 38, k); }
    shot.x = x; shot.z = z; shot.h = h - heightAt(x, z) * .8; shot.d = d; shot.p = P; shot.w = W; shot.f = f; raeume(sz, x, z, d, P, W);
  }
  /** Anflug zu Beginn: tief über die Sonnenuhr auf die eigene Ecke zu */
  function flug(shot, sz, u) {
    const o = sz.ort, s = o.x < 0 ? 1 : -1;
    if (sz.anflug) { const b = sz.buch.kamera[0].bis; sz.pfad ||= [...sz.anflug, { t: b, x: o.x * .62, z: o.z * .62, h: 2, d: 27, p: 25, w: s * 24 }]; filmAt(sz.pfad, sz.t, shot); shot.f = 38; return; }   // Heimatkarten zeigen zuerst ihr Wahrzeichen (auftakt in arena/<Karte>.js)
    const k = misch(.02, .62, u * (2 - u) * .5 + u * .5); Object.assign(shot, { x: o.x * k, z: o.z * k, h: 2, d: misch(46, 27, u), p: misch(31, 25, u), w: s * misch(58, 24, u), f: 38 });
  }
  /** Wer zwischen Kamera und Blickpunkt steht, ist für dieses Bild nicht da. Auf der Bühne fehlen auch die Gefallenen der Schlacht, sonst liegt derselbe Held zweimal im Bild */
  function raeume(sz, x, z, d, p, W, eng = sz.frei) {
    const fl = Math.cos(p * D2R) * d, cx = x + Math.sin(W * D2R) * fl, cz = z + Math.cos(W * D2R) * fl, ex = x - cx, ez = z - cz, l = ex * ex + ez * ez || 1, o = sz.ort, um = (r, m) => (r.x - o.x) ** 2 + (r.z - o.z) ** 2 < m * m;
    const platz = sz.platz && !(sz.heim && sz.buch.heim && sz.t > sz.buch.heim[0] + .3) ? sz.platz : 0;
    view.crowd.ausblenden = r => {
      if (sz.verdeckt === r.id || platz && um(r, platz) || sz.bleibt && r.id >= 0 && (r.t.hero || um(r, 7))) return true; if (!(eng > 0)) return false;
      const k = clamp(((r.x - cx) * ex + (r.z - cz) * ez) / l, -.2, 1), qx = r.x - cx - ex * k, qz = r.z - cz - ez * k; return k < .97 && qx * qx + qz * qz < eng * eng;
    };
  }
  const zeigeAlle = () => { view.crowd.ausblenden = null; };

  // ---------- Licht ----------
  // Führungs- und Kantenlicht auf der Hauptfigur, gerechnet im Stoff der Figuren (BUEHNE in render/figurenlicht.js): keine neue Lichtquelle, also kein neuer Shader.
  // Kommt die Sonne von hinten, hebt das Führungslicht das Gesicht heraus; scheint sie ins Gesicht, wird sie gedämpft, sonst brennt die Haut aus.
  let still = null;
  function dimme(auf) {
    const R = view.arena?.raw; if (!R) return; const luft = ['luft', 'nebel'].map(n => view.scene?.getObjectByName?.('umwelt:' + n)).filter(Boolean);
    if (auf && !still) still = { sonne: R.sun.intensity, kontur: R.U.kontur?.value, luft: luft.map(o => o.visible) };
    else if (!auf && still) { R.sun.intensity = still.sonne; if (R.U.kontur) R.U.kontur.value = still.kontur; luft.forEach((o, i) => { o.visible = still.luft[i]; }); BUEHNE.uBa.value = 0; still = null; }
    if (still) { if (R.U.kontur) R.U.kontur.value = 0; for (const o of luft) o.visible = false; }   // Umrisslinien, schwebende Flocken und Nebelbänke sind für die Sicht von oben gemacht: aus der Nähe schneiden die Nebelflächen gerade Kanten in Gebäude
  }
  function licht() {
    const sz = szene, f = sz && (sz.licht || sz.sieger && sz.t > sz.buch.sieger.bis && sz.sieger || sz.held); if (!f || !still) return;
    const R = view.arena.raw, c = view.camera.position, S = R.SUN, q = Math.hypot(c.x - f.x, c.z - f.z) || 1, dx = (c.x - f.x) / q, dz = (c.z - f.z) / q, sl = Math.hypot(S.x, S.z) || 1, vorn = (dx * S.x + dz * S.z) / sl, g = f.hoehe / 2.33;
    const heim = sz.buch.heim && sz.heim ? 1 - clamp((sz.t - sz.buch.heim[0]) / (sz.buch.heim[1] - sz.buch.heim[0]), 0, 1) : 1, da = heim * clamp((sz.t - (sz.buch.lichtAb || 0)) / .25, 0, 1);
    const nah = HELD[f.art]?.ton ?? (/^OR_/.test(f.art) ? .98 : .74); f.ton = misch(nah, HELD[f.art]?.fern ?? 1, clamp((q - 3.2) / 5, 0, 1));
    R.sun.intensity = still.sonne * (1 - .38 * Math.max(0, vorn) * da);
    const seite = dx * S.z - dz * S.x > 0 ? 1 : -1, K = view.camera; K.updateMatrixWorld(); BUEHNE.uBa.value = BUEHNENWAHL.an ? da : 0; BUEHNE.uBh.value.set(0, 1, 0).transformDirection(K.matrixWorldInverse);
    const lege = (l, w, weit, hoch, r, gr, b, I) => { const co = Math.cos(w), si = Math.sin(w); const P = BUEHNE.uBp.value[l]; P.set(f.x + (dx * co - dz * si) * weit * g, f.y + hoch * g, f.z + (dx * si + dz * co) * weit * g, 1).applyMatrix4(K.matrixWorldInverse); P.w = 9 * g; BUEHNE.uBf.value[l].set(r, gr, b).multiplyScalar(I * Math.pow(g, 1.6)); };
    lege(0, seite * .75, 3.1, 3.0, 1, .93, .86, 9 + 15 * clamp(.5 - vorn, 0, 1)); lege(1, seite * -2.45, 2.6, 3.2, .62, .78, 1, 34);
  }

  // ---------- Ablauf ----------
  const TASTEN = ['pointerdown', 'keydown', 'wheel'];
  function beginne(o) {
    if (szene) schliesse(szene, false, true); const sz = szene = { t: 0, i: 0, frei: 1.15, figuren: [], abAb: .35, ...o }; sz.spiel = [...(sz.buch.spiel || [])].sort((p, q) => p.t - q.t);
    sz.ab = e => { if (szene !== sz) return; if (e.key === 'Escape') e.stopPropagation(); if (sz.t < sz.abAb || e.type === 'keydown' && e.repeat) return; schliesse(sz, true); };
    for (const t of TASTEN) window.addEventListener(t, sz.ab, { capture: true, passive: true });
    if (sz.kamera !== false) { view.film(bild); view.vorBild = licht; dimme(true); } return sz;
  }
  /** abgebrochen = der Spieler hat sie beendet */
  function schliesse(sz, abgebrochen, weiter = false) {
    if (szene !== sz) return; szene = null; for (const t of TASTEN) window.removeEventListener(t, sz.ab, { capture: true });
    for (const f of sz.figuren) f.weg(); zeigeAlle(); view.vorBild = null; dimme(false); if (sz.kamera !== false && view.filming) view.film(null); if (!sz.bleibt) view.buehne = null; view.buildings?.freihalten?.(null); sz.zu?.(); sz.fertig?.(abgebrochen);
    if (!szene && !weiter) lader.leer();   // keine Szene folgt: die vollen Modelle sofort wieder von der Karte
  }
  const figur = (sz, art, team, o = {}) => { const f = createFigur({ crowd: view.crowd, art, team, gruppe: view.crowd.group, lader, kopfNr: HELD[art]?.kopfNr ?? 4, ...o }); if (f) sz.figuren.push(f); return f; };
  const setze = (f, o, seit = 0, vor = 0, dreh = 0) => { const p = welt(o, seit, vor); f.x = p.x; f.z = p.z; f.y = heightAt(p.x, p.z); f.yaw = o.yaw + dreh; };

  /** Einstellungen mit kopf: Blickpunkt und Winkel vom Gesicht der Figur aus. Einmal je Szene, damit die Fahrt ruhig bleibt */
  function ausrichten(sz) {
    const m = sz.ort.mass || 1; for (const k of sz.buch.kamera) { if (k.folgt && sz.held) k.spur = spur(sz, k, m); const e = k.kopf; if (!e) continue; const f = e.wer === 'sieger' ? sz.sieger : sz.held; if (!f) { k.a.blick = [0, 1.3, -1.6]; k.b.blick = [0, 1.35, -1.6]; continue; } let v = e.von || 0, b = e.bis; if (e.treffer !== undefined) { const c = f.typ.clips[e.was.find(q => f.hat(q))] || f.typ.idle, h = e.schlag ?? c.dur * c.hit; v = Math.max(0, h + e.treffer); b = h + e.bis; }
      const q = f.kopf(e.was, v, b), wo = e.mit ? { a: f.kopf(e.was, v, v + .3), b: f.kopf(e.was, b - .3, b) } : { a: q, b: q }, gg = sz.buch.gang, pl = e.wer === 'sieger' ? sz.buch.sieger.platz : [0, gg?.hoch && k.bis <= gg.bis ? -gg.weit : 0];   // vor dem Sprung steht der Held noch hinter seinem Platz
      for (const n of ['a', 'b']) { const r = k[n], O = wo[n].ort; r.blick = [O[0] / m + r.blick[0] + pl[0] / m, O[1] / m + r.blick[1], O[2] / m + r.blick[2] + pl[1] / m]; r.w += q.w; const y = r.blick[1] * m, d = r.d * m; r.p = Math.max(r.p - clamp(q.p, -14, 34) * .62, -Math.asin(clamp((y - .3) / d, 0, 1)) / D2R); } }   // gesenkter Kopf: Kamera tiefer, aber nie im Boden
  }

  /** Wie hoch muss der Blickpunkt im Sprung mindestens liegen, damit Kopf, Mähne und Hörner im Bild sind? Vorab für die ganze Einstellung, weit geglättet: die Kamera hebt sich vor dem Sprung und ruckt nicht */
  const SPUR = 30, FREI = .82;   // Werte je Sekunde; Anteil der Bildhöhe zwischen den beiden Filmbalken (.film in ui.css, je 9vh)
  function spur(sz, k, m) {
    const f = sz.held, e = sz.buch.spiel.find(q => q.tut === 'spiele' && String(q.was) === String(k.folgt)), g = sz.buch.gang; if (!e) return null;
    const c = f.typ.clips[e.was.find(q => f.hat(q))] || f.typ.idle, ab = e.treffer === undefined ? 0 : Math.max(0, c.dur * c.hit - (e.treffer - e.t)), n = Math.ceil((k.bis - k.von) * SPUR) + 1, roh = [];
    for (let i = 0; i < n; i++) { const t = k.von + i / SPUR, u = clamp((t - g.von) / (g.bis - g.von), 0, 1), v = KURVE[k.kurve || 'weich'](clamp((t - k.von) / (k.bis - k.von), 0, 1)), halb = Math.tan(misch(k.a.f, k.b.f, v) / 2 * D2R) * misch(k.a.d, k.b.d, v) * m;
      const y = f.kopf(e.was, clamp(ab + t - e.t, 0, c.dur - .01)).ort[1] + (g.hoch || 0) * Math.sin(u * Math.PI) + .72 * m; roh.push(Math.max(misch(k.a.blick[1], k.b.blick[1], v), (y - halb * FREI) / m)); }
    const R = 4, hoch = roh.map((_, i) => Math.max(...roh.slice(Math.max(0, i - R), i + R + 1))); return hoch.map((_, i) => { let s = 0; for (let j = -R; j <= R; j++) s += hoch[clamp(i + j, 0, n - 1)]; return s / (2 * R + 1); });
  }
  const TUT = {
    spiele(sz, e) { const f = sz.held, c = e.treffer !== undefined; let ab = e.ab || 0; if (c) { const n = e.was.find(q => f.hat(q)), cl = f.typ.clips[n] || f.typ.idle, vor = e.treffer - e.t; ab = Math.max(0, (e.schlag ?? cl.dur * cl.hit) - vor); } let tempo = 1; if (!c && f.bewegung === e.was.find(q => f.hat(q))) return; if (e.gehen) { const g = sz.buch.gang, cl = f.typ.clips.walk; tempo = cl ? clamp(g.weit / (g.bis - g.von) / (cl.speed * f.groesse), .6, 1.7) : 1; } f.spiele(e.was, { ab, blende: e.blende, dann: e.dann, tempo }); },
    ton(sz, e) { if (sz.stumm) return; klang(e.was, e.o); },
    schritt(sz) { const f = sz.held; staub(f.x, f.z, 3, .15, .7, .5, .34); klang('stomp', { vol: -13, rate: 1.5, prio: 2 }); },
    /** das Schwert ist oben: kurzer Glanz an der Spitze, Funken fallen */
    glanz(sz) { const f = sz.held, p = welt(f, .12, .2), A = a(); if (!A) return; const y = f.y + f.hoehe * 1.52, t = clock.value, g = view.vfx.palettes.holy || view.vfx.palettes.steel; f.leuchten = .10; A.p.burst(FX.flare, p.x, y, p.z, 1, g, .55, 0, 0, 0, 1, 0, t); glut(p.x, y - .25, p.z, 9, .12, g, .5); staub(f.x, f.z, 10, .5, 1.7, .62, .4); view.shake(.10); },
    einschlag(sz) { const f = sz.held, p = welt(f, 0, .75), T = teilchen(), t = clock.value; if (T) { T.cracks(t, p.x, p.z, 2.3, 9, Math.atan2(view.camera.position.x - p.x, view.camera.position.z - p.z)); T.chips(t, p.x, p.z, 16, 0, 0, 4.4, .17); T.sparks(t, p.x, f.y + .2, p.z, 12, Math.sin(f.yaw), Math.cos(f.yaw), 7); } staub(p.x, p.z, 14, .6, 4.6, .6, .42); view.shake(.62); },
    bruellen(sz) { const f = sz.held; for (let i = 0; i < 3; i++) nach(i * .16, () => { if (szene !== sz) return; view.shake(.14); staub(f.x, f.z, 4, .7, 2.6, .45, .22); }); },
    siegerspiel(sz, e) { sz.sieger?.spiele(e.was, { blende: e.blende, dann: e.dann }); },
    siegerruf(sz) { const f = sz.sieger; if (!f) return; const orc = /^OR_/.test(f.art); klang(orc ? 'roar_beast' : 'attack_human', { vol: orc ? 0 : -2, rate: orc ? 1.15 : .95, prio: 9 }); view.shake(.16); staub(f.x, f.z, 8, .5, 2, .7, .35); },
  };

  /** einmal je Bild vor view.frame. Liefert die Zeit, die im Bild vergehen soll */
  function takt(dt) {
    lader.schritt(); const sz = szene; let k = 1;
    if (sz) {
      sz.t += dt; if (sz.halt && !sz.halt()) { schliesse(sz, false); return dt; }
      for (const [v, b, f] of sz.buch.tempo || []) if (sz.t >= v && sz.t < b) { const rand = Math.min(1, (sz.t - v) / .06, (b - sz.t) / .12); k = misch(1, f, clamp(rand, 0, 1)); }
      const g = sz.buch.gang; if (g && sz.held) { const u = clamp((sz.t - g.von) / (g.bis - g.von), 0, 1), v = g.hoch ? u : u - Math.max(0, u - .8) ** 2; setze(sz.held, sz.ort, 0, -g.weit * (1 - (g.hoch ? v : v / .96))); if (g.hoch) sz.held.y += Math.sin(u * Math.PI) * g.hoch; }
      const s = sz.buch.sieger; if (s && sz.sieger) { const u = clamp((sz.t - s.von) / (s.bis - s.von), 0, 1); setze(sz.sieger, sz.ort, s.platz[0], s.platz[1] - s.weit * (1 - u)); }
      while (sz.i < sz.spiel.length && sz.spiel[sz.i].t <= sz.t) { const e = sz.spiel[sz.i++]; try { TUT[e.tut](sz, e); } catch (x) { console.warn('Szene:', x); } if (szene !== sz) return dt; }
      sz.jeBild?.(dt * k); for (const f of sz.figuren) { f.leuchten = Math.max(0, f.leuchten - dt * .25); f.update(dt * k); }
      if (sz.t >= sz.buch.dauer) schliesse(sz, false);
    }
    uhr += dt * k; for (let i = spaeter.length - 1; i >= 0; i--) if (spaeter[i].t <= uhr) { const f = spaeter[i].f; spaeter.splice(i, 1); try { f(); } catch (e) { console.warn('Szene:', e); } }
    return dt * k;
  }

  // ---------- Auftritt ----------
  /** Platz und Blick: vor der eigenen Kaserne, das Gesicht zur Mitte der Arena, zum Licht hin gedreht. So liegt die Kaserne im Rücken */
  function richte(u) { let x = -u.x, z = -u.z; const l = Math.hypot(x, z) || 1; x /= l; z /= l; const s = view.arena?.raw?.SUN; if (s) { const q = Math.hypot(s.x, s.z) || 1; x += s.x / q * .35; z += s.z / q * .35; } return Math.atan2(x, z); }
  function auftritt({ sim, u, art = 'kauf', vorhang, fertig, held = u.type, volk = u.race }) {
    if (an() === 'aus') return false; const anfang = art === 'anfang', neu = !vorgestellt.has(held); vorgestellt.add(held);
    if (!anfang && (!neu || an() !== 'an' || ruhig())) { welle(u); return false; }
    const ort = { x: u.x, z: u.z, y: heightAt(u.x, u.z), yaw: richte(u) }, seite = ort.x < 0 ? 1 : -1, buch = BUCH[STIL[volk] || 'schwert'](seite, HELD[held]), cam = view.cam, karte = anfang ? view.auftakt?.() : null, vor = SCHLAG + (karte?.plus || 0) - buch.mal; if (anfang) versetze(buch, vor);
    const sz = beginne({ art: 'auftritt', buch, ort, verdeckt: u.id, heim: { x: cam.tx, z: cam.tz, d: cam.th, p: cam.pitch }, fertig });
    sz.anflug = karte?.weg; sz.held = figur(sz, held, u.team); if (!sz.held) { sz.fertig = null; schliesse(sz, false); welle(u); return false; } ort.mass = Math.min(1.18, sz.held.hoehe / 2.33); ausrichten(sz); sz.platz = 4.2; if (anfang) buch.lichtAb = vor; setze(sz.held, ort); sz.zu = vorhang?.(buch.titel); lader.hole(sz.held.typ.datei);
    return true;
  }
  /** Zu Beginn geht der Anflug voran, und der Höhepunkt fällt auf den Schlag der Musik */
  function versetze(b, v) { for (const k of b.kamera) { k.von += v; k.bis += v; } b.kamera.unshift({ von: 0, bis: v, flug: true }); for (const e of b.spiel) { if (e.t) e.t += v; if (e.treffer) e.treffer += v; } for (const e of b.tempo) { e[0] += v; e[1] += v; } b.heim = b.heim.map(t => t + v); b.gang.von += v; b.gang.bis += v; b.dauer += v; b.titel += v; }
  /** ohne Kamera: Staub, Licht in der Teamfarbe und Risse dort, wo der Held steht. Stört niemanden */
  function welle(u) { view.vfx?.beam?.(u.x, u.z, u.team, u.race); staub(u.x, u.z, 14, .6, 3, .8, .5); }

  // ---------- Kaserne ----------
  const stockwerk = b => b.tier >= 4 ? 12 : b.tier >= 2 ? 9.5 : 7.5;
  /** Jeder Einsturz, auch ohne Kamera: Staubwand am Boden, nachrutschende Trümmer, Glut. Die Angreifer daneben jubeln */
  function einbruch(e, sim) {
    const b = sim.barracks.find(q => q.id === e.id) || e, T = teilchen();
    for (const [t, n, r, v, gr] of [[.12, 16, 4.6, 3.2, 1.1], [.75, 26, 5.2, 6.4, 1.7], [1.35, 20, 4, 4.2, 2.0]]) nach(t, () => staub(e.x, e.z, n, r, v, gr, .6));
    if (T) { nach(.7, () => { for (let i = 0; i < 4; i++) { const q = i * 1.57 + rnd(0, .8); T.cracks(clock.value, e.x + Math.cos(q) * 6.4, e.z + Math.sin(q) * 6.4, rnd(1.5, 2.3), 14, rnd(0, 6)); } T.chips(clock.value, e.x, e.z, 22, 0, 0, 6.5, .26); }); nach(1.3, () => T.chips(clock.value, e.x, e.z, 14, 0, 0, 5, .2)); }
    const pal = view.vfx?.palettes?.earth; if (pal) for (let i = 0; i < 10; i++) nach(.6 + i * .5, () => glut(e.x, heightAt(e.x, e.z) + rnd(.6, 2.2), e.z, 6, 3.6, pal, 1.2));
    const von = sim.players?.[e.by]?.team; if (von === undefined || von === b.team) return;
    nach(1.1, () => view.crowd.recs.forEach(r => { if (r.team !== von || r.act || r.speed > .5 || !r.t.cheers || (r.x - e.x) ** 2 + (r.z - e.z) ** 2 > 400 || Math.random() < .3) return; const c = r.t.cheers[Math.random() * r.t.cheers.length | 0]; r.play(c, .25); r.act = 3; r.rate = rnd(.9, 1.15); }));
  }
  const ortKaserne = b => ({ x: b.x, z: b.z, y: heightAt(b.x, b.z), yaw: Math.atan2(-b.x, -b.z) });
  /** Kamera auf die letzte Kaserne eines Teams, während sie fällt */
  function untergang({ sim, team, fertig, vorhang }) {
    if (an() === 'aus') return false; const b = gefallen(sim, team); if (!b) return false;
    const sz = beginne({ art: 'einsturz', buch: einsturz(stockwerk(b)), ort: ortKaserne(b), frei: 1.6, abAb: .3, fertig }); sz.zu = vorhang?.(0); return true;
  }
  let letzte = null; const gefallen = (sim, team) => letzte && (team === undefined || letzte.team === team) ? sim.barracks.find(b => b.id === letzte.id) : sim.barracks.find(b => !b.alive && (team === undefined || b.team === team));

  // ---------- Sieg und Niederlage ----------
  let nr = -1;
  /** Statisten: Einheiten, die nur auf der Bühne stehen. Die Simulation weiß nichts von ihnen */
  function statist(sim, art, team, o, seit, vor, dreh = 0) { const p = { x: 0, z: 0 }; welt(o, seit, vor, p); const d = sim.data?.units?.[art] || {}, y = o.yaw + dreh; return { id: nr--, type: art, kind: 'soldier', team, slot: -1, race: d.Race, x: p.x, z: p.z, px: p.x, pz: p.z, dx: Math.sin(y), dz: Math.cos(y), hp: 1, maxHp: 1, radius: (+d.Radius || .5), attackSeq: 0, state: 'idle', buffs: null, def: d, armorType: 'Heavy' }; }
  function buehne(sim, leute) { const m = new Map(leute.map(l => [l.id, l])); view.buehne = Object.create(sim, { units: { value: m }, projectiles: { value: new Map() }, zones: { value: [] } }); view.vfx?.reset?.(); }
  /** Vom Einsturz fliegen Steine bis auf die Bühne. Um die Figuren herum bleiben sie weg */
  const freihalten = o => view.buildings?.freihalten?.({ x: o.x, z: o.z, r: 6.5 });
  function heer(sim, team, n) { const z = new Map(); for (const u of sim.units.values()) if (u.team === team && u.kind === 'soldier' && view.crowd.types.has(u.type)) z.set(u.type, (z.get(u.type) || 0) + 1); let l = [...z].sort((p, q) => q[1] - p[1]).map(q => q[0]); if (!l.length) { const v = sim.players.find(p => p && p.team === team)?.race; l = (sim.data?.race?.[v]?.units || []).filter(q => view.crowd.types.has(q)).slice(0, 3); } const out = []; const klein = l.filter(q => view.crowd.types.get(q).height < 2.5), gross = l.filter(q => view.crowd.types.get(q).height >= 2.5); for (let i = 0; i < n; i++) out.push(i > n - 4 && gross.length ? gross[i % gross.length] : (klein.length ? klein : l)[i % (klein.length || l.length || 1)]); return out.filter(Boolean); }
  const heldVon = (sim, team, me) => { const p = sim.players, q = p[me]?.team === team ? p[me] : p.find(x => x && x.team === team && x.hero); return q?.hero; };
  /** Die äußeren Kasernen einer Ecke stehen in Feldern, Beeten und Büschen. Frei ist nur der Platz vor der mittleren, also spielt die Szene dort */
  const mittlere = (sim, b) => sim.barracks.find(q => q.team === b.team && q.slot % 3 === 0 && !q.alive) || b;
  /** Bühne: ein freier Platz vor der Ruine, Blick zur Mitte. Stehen drei Kasernen in der Ecke, liegt er 10 m weiter vorn, sonst verdecken die äußeren Ruinen das Heer */
  function platzVor(sim, b, weit) { if (sim.barracks.some(q => q !== b && q.team === b.team)) weit += 10; const y = Math.atan2(-b.x, -b.z), x = b.x + Math.sin(y) * weit, z = b.z + Math.cos(y) * weit; return { x, z, y: heightAt(x, z), yaw: y }; }

  function ende({ sim, me, won, vorhang, fertig }) {
    if (an() === 'aus') return false; const w0 = sim.winner, mein = Math.floor(me / 3), b1 = gefallen(sim), zweiter = abgebrochen => { if (abgebrochen) return fertig?.(true); (won ? siegBild : verlorenBild)(); };
    // was die zweite Szene braucht, schon jetzt holen: die erste gibt ihr zwei Sekunden Vorsprung
    const haupt = won ? heldVon(sim, w0, me) : siegerArt(sim, w0, me); if (haupt) lader.hole(haupt); if (won && sim.players.find(p => p && p.team === w0)?.race === 'Orc') lader.hole('OR_Warrior');
    if (!won && letzte && letzte.team !== mein) return verlorenBild(), true; if (!b1) return zweiter(false), true;
    beginne({ art: 'einsturz', buch: einsturz(stockwerk(b1)), ort: ortKaserne(b1), frei: 1.6, abAb: .6, fertig: zweiter }); return true;

    function siegBild() {
      const b = mittlere(sim, b1 || sim.barracks.find(q => q.team !== w0) || { x: 60, z: 60 }), ort = platzVor(sim, b, 13), seite = ort.x < 0 ? 1 : -1, art = heldVon(sim, w0, me), volk = sim.players.find(p => p && p.team === w0)?.race, L = heer(sim, w0, 17), leute = [];
      const orc = volk === 'Orc' && view.crowd.types.has('OR_Warrior');
      L.forEach((q, i) => { const s = i & 1 ? 1 : -1, r = i >> 1, gr = view.crowd.types.get(q)?.height >= 2.5; const seit = s * (1.9 + (r % 4) * 1.35 + rnd(-.25, .25)) + (r > 3 ? s * -.6 : 0), vor = -1.5 - (r % 4) * .55 - (r > 3 ? 2.0 : 0) - (gr ? 1.6 : 0) + rnd(-.3, .3); if (orc && r === 0) return; leute.push(statist(sim, q, w0, ort, seit, vor, -s * .12)); });
      buehne(sim, leute); const sz = beginne({ art: 'sieg', buch: sieg(seite, HELD[art]), ort, frei: 1.0, abAb: .3, bleibt: true, fertig }); sz.held = figur(sz, art || L[0], w0); if (!sz.held) return schliesse(sz, false); ort.mass = Math.min(1.18, sz.held.hoehe / 2.33); ausrichten(sz); setze(sz.held, ort); freihalten(ort);
      if (orc) for (const s of [-1, 1]) { const f = figur(sz, 'OR_Warrior', w0); setze(f, ort, s * 2.0, -1.1, -s * .15); f.spiele(s > 0 ? ['victory'] : ['victory2', 'victory'], { blende: 0, ab: s > 0 ? .3 : .9 }); }
      sz.zu = vorhang?.(sz.buch.titel); rauch(sz, b);
    }
    function verlorenBild() {
      const b = mittlere(sim, sim.barracks.find(q => q.slot === me) || b1), ort = platzVor(sim, b, 12), seite = ort.x < 0 ? 1 : -1, wa = siegerArt(sim, w0, me), leute = heer(sim, w0, 8).map((q, i) => { const s = i & 1 ? 1 : -1, r = i >> 1; return statist(sim, q, w0, ort, s * (2.4 + r * 1.5), -4.2 - r * .8 + rnd(-.4, .4), rnd(-.3, .3)); });
      buehne(sim, leute); const sz = beginne({ art: 'niederlage', buch: niederlage(seite, HELD[wa]), ort, frei: 1.0, abAb: .3, bleibt: true, fertig }), art = sim.players[me]?.hero;
      sz.held = art && figur(sz, art, mein); if (sz.held) { const f = sz.held, l = f.liegt(HELD[art]?.tot || ['death3', 'death2', 'death']), r = clamp(f.hoehe / 2.33, 1, 1.4), W = HELD[art]?.lage === undefined ? 2.2 : (seite * 40 + HELD[art].lage) * D2R, c = Math.cos(W), n = Math.sin(W); setze(f, ort, 0, .1, W); f.dunkel = .86; f.spiele([l?.name || 'death'], { blende: 0, ab: 9 });
        if (l) { f.y -= Math.min(.3 * r, l.ueber); const m = [l.mitte[0] * c + l.mitte[1] * n, l.mitte[1] * c - l.mitte[0] * n]; for (const k of [sz.buch.kamera[0].a, sz.buch.kamera[0].b]) { k.blick[0] += m[0] * .7; k.blick[2] += m[1] * .7; k.d *= r; } } }
      sz.sieger = wa && figur(sz, wa, w0); if (sz.sieger) { sz.sieger.spiele(['walk'], { blende: 0, tempo: .9 }); setze(sz.sieger, ort, 0, -4); ort.mass = clamp(sz.sieger.hoehe / 2.33, 1, 1.18); }
      ausrichten(sz); freihalten(ort);
      sz.zu = vorhang?.(sz.buch.titel); rauch(sz, b);
    }
  }
  const siegerArt = (sim, team, me) => { const v = sim.players.find(p => p && p.team === team)?.race; return v === 'Orc' && view.crowd.types.has('OR_Warrior') ? 'OR_Warrior' : heldVon(sim, team, me); };
  /** Glut und Rauch der Ruine ziehen durchs Bild */
  function rauch(sz, b) { let q = 0; const pal = view.vfx?.palettes?.earth; if (!pal) return; sz.jeBild = dt => { q += dt; while (q > .09) { q -= .09; const p = welt(sz.ort, rnd(-6, 6), rnd(-9, 1)); glut(p.x, sz.ort.y + rnd(.1, 1.2), p.z, 1, .4, pal, .85); } }; }

  // ---------- nach außen ----------
  const api = {
    lader, get laeuft() { return szene?.art || null; }, get szene() { return szene; }, takt, auftritt, untergang, ende, einbruch, welle,
    /** hinter dem Ladebild: die Modelle für den ersten Auftritt */
    async bereite(namen) { if (an() === 'aus') return; for (const n of namen.slice(0, 2)) await lader.sofort(n); },
    /** Ereignisse des Bildes. Holt rechtzeitig vor dem Ende die Modelle der Schlussszene */
    ereignisse(ev, sim) { for (const e of ev) if (e.type === 'barracksDown') { letzte = e; einbruch(e, sim); } },
    neu() { if (szene) { szene.fertig = null; schliesse(szene, false); } spaeter.length = 0; letzte = null; vorgestellt.clear(); view.buehne = null; lader.leer(); },
    beende() { if (szene) schliesse(szene, true); }, beginne, figur, setze,
  };
  return api;
}
