// Grafikstufe von selbst wählen. Senkt nach 6 s unter 28 Bildern je Sekunde um eine Stufe und kehrt zurück, sobald es lange genug gut läuft.
// Jeder Rückfall kurz nach einer Rückkehr verdoppelt die Wartezeit, damit es nicht hin und her springt.
export const STUFEN = ['low', 'medium', 'high'];
const FENSTER = 6000, LANGSAM = 28, GUT = 50, WARTEN = 30000, RUECKFALL = 60000, MAX = 480000;
export function createStufe(wunsch) {
  let t = 0, n = 0, gut = 0, warten = WARTEN, seitHoch = Infinity;
  const neu = () => { t = n = 0; };
  return {
    /** Bei Film, Flut, Pause oder verdecktem Fenster: angefangenes Fenster verwerfen, die gute Strecke bleibt stehen */
    aussetzen: neu,
    /** dt in ms, jetzige Stufe. Gibt die neue Stufe zurück oder null. */
    bild(dt, stufe) {
      t += dt; n++; seitHoch += dt; if (t < FENSTER) return null;
      const fps = n * 1000 / t, i = STUFEN.indexOf(stufe), dauer = t; neu();
      if (fps < LANGSAM) { gut = 0; if (i <= 0) return null; if (seitHoch < RUECKFALL) warten = Math.min(MAX, warten * 2); seitHoch = Infinity; return STUFEN[i - 1]; }
      gut = fps >= GUT ? gut + dauer : 0;
      if (gut < warten || i >= STUFEN.indexOf(wunsch)) return null;
      gut = 0; seitHoch = 0; return STUFEN[i + 1];
    },
  };
}
