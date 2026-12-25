// Lichtkraft: bewegtes Licht, Leuchten, glühende Luft, nasser Stein. Alles auf WebGL 2.
// ?ohnelichtkraft schaltet alles aus, ?ohnelichtkraft=karte,schatten,luft,glanz,nass,auge nur einzelne Teile (zum Vergleichen und Messen).
const t = typeof location === 'undefined' ? null : /[?&]ohnelichtkraft(?:=([\w,]+))?/.exec(location.search), aus = t ? (t[1] ? t[1].split(',') : null) : [];
const an = n => !!aus && !aus.includes(n);
/** Wie kräftig das neue Licht wirkt: 1 = wie auf den Bildern, .6 = ruhig. Gilt für bewegtes Licht, Feuer, Lichthöfe und Leuchten zusammen.
 *  Ruhiger machen: nur diese Zahl ändern. ?lichtstaerke=0.6 in der Adresse geht vor, zum Ausprobieren. */
export const STAERKE = { value: 1 };
{ const z = typeof location === 'undefined' ? null : /[?&]lichtstaerke=(\d*\.?\d+)/.exec(location.search); if (z) STAERKE.value = Math.min(1.5, +z[1]); }
export const LK = {
  karte: an('karte'),                          // Lichtkarte von oben statt acht Lichter in jedem Bildpunkt, Feuer der Arena inbegriffen
  schatten: an('karte') && an('schatten'),     // Figuren werfen Schatten im Zauberlicht
  luft: an('karte') && an('luft'),             // Lichthof in der Luft um jede Lichtquelle
  glanz: an('glanz'),                          // Leuchten im linearen Licht mit weicher Schulter
  blass: an('blass'),                          // helle Stoffe der Figuren behalten in der Sonne ihre Zeichnung
  nass: an('nass'),                            // Spiegelungen in Pfützen
  auge: an('auge'),                            // Bild wird bei großen Blitzen kurz etwas dunkler
};
