// Sprache des Spiels. Der deutsche Satz ist der Schlüssel: T('Weiter') oder T`Stufe ${n}` (Schlüssel "Stufe {0}").
// Eine Datei je Sprache (de.js, en.js), gleiche Schlüssel. Fehlt ein Eintrag, erscheint der deutsche Satz.
// Neue Texte einsammeln und Lücken zeigen: node tools/texte.mjs
import de from './de.js'; import en from './en.js';
export const SPRACHEN = { de: 'Deutsch', en: 'English' };
const imBrowser = typeof document !== 'undefined';
function waehle() { if (!imBrowser) return 'de'; let s = new URLSearchParams(location.search).get('sprache'); try { s ||= JSON.parse(localStorage.getItem('fw.sprache')); } catch { /* Rahmen ohne Speicher */ } return SPRACHEN[s] ? s : /^de/i.test(navigator.language || '') ? 'de' : 'en'; }
export const LANG = waehle(), ORT = LANG === 'de' ? 'de-DE' : 'en-GB';
const tafel = LANG === 'de' ? de : en, pruef = imBrowser && /[?&]textprobe/.test(location.search);
export function T(s, ...v) {
  const key = Array.isArray(s) ? s.reduce((a, x, i) => a + '{' + (i - 1) + '}' + x) : String(s ?? ''); let t = tafel[key] || key;
  if (Array.isArray(s)) t = t.replace(/\{(\d)\}/g, (_, i) => v[i]);
  return pruef && t.trim() ? '‹' + t + '›' : t;
}
if (imBrowser) document.documentElement.lang = LANG;
/** speichert die Wahl und lädt die Seite neu */
export function sprache(neu) { try { localStorage.setItem('fw.sprache', JSON.stringify(neu)); } catch { return false; } location.reload(); return true; }
