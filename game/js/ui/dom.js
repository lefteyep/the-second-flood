// Kleine Helfer für die Oberfläche. Fremde Texte landen nur über textContent im Dokument.
import { lager } from '../lager.js';
import { ORT } from '../texte/index.js';
export function h(tag, props, ...kids) {
  const [name, ...cls] = tag.split('.'), el = document.createElement(name || 'div');
  if (cls.length) el.className = cls.join(' ');
  if (props != null && (props.nodeType || typeof props !== 'object' || Array.isArray(props))) { kids.unshift(props); props = null; }
  for (const k in props) {
    const v = props[k]; if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'style') for (const s in v) s.startsWith('--') ? el.style.setProperty(s, v[s]) : (el.style[s] = v[s]);
    else if (k === 'html') el.innerHTML = v;                      // nur für eigene, feste SVG-Zeichnungen
    else if (k in el && k !== 'list' && k !== 'role') el[k] = v; else el.setAttribute(k, v === true ? '' : v);
  }
  add(el, kids); return el;
}
function add(el, kids) { for (const k of kids) if (Array.isArray(k)) add(el, k); else if (k != null && k !== false) el.append(k.nodeType ? k : String(k)); }
export function set(el, text) { text = String(text); if (el._t !== text) { el._t = text; el.textContent = text; } }
export function cls(el, name, on) { on = !!on; const m = el._c ??= {}; if (m[name] !== on) { m[name] = on; el.classList.toggle(name, on); } }
export function css(el, name, v) { const m = el._s ??= {}; if (m[name] !== v) { m[name] = v; name.startsWith('--') ? el.style.setProperty(name, v) : (el.style[name] = v); } }
export function attr(el, name, v) { const m = el._a ??= {}; if (m[name] !== v) { m[name] = v; v == null ? el.removeAttribute(name) : el.setAttribute(name, v); } }
export function clear(el) { while (el.firstChild) el.firstChild.remove(); return el; }
export const clock = s => { s = Math.max(0, Math.floor(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
export const num = n => Math.round(n).toLocaleString(ORT);
export const dec = n => (Math.round(n * 10) / 10).toLocaleString(ORT);
export const ASSET = new URL('../../assets/ui/', import.meta.url).href;
/** Adresse eines Bildes der Oberfläche; Bilder der neuen Völker kommen in der Spielseite aus dem Lager */
export const bildUrl = n => lager?.bild('assets/ui/' + n) || ASSET + n;
/** Bild, das bei Fehlen einen Ersatz zeigt (Adresse oder Liste) */
export function img(src, className, fallback) {
  const i = h('img', { className: className || '', alt: '', draggable: false, decoding: 'async' });
  const next = [fallback].flat().filter(Boolean); i.addEventListener('error', () => { if (next.length) { i.dataset.f = '1'; i.dataset.src = src; i.src = next.shift(); } else i.style.visibility = 'hidden'; });
  i.src = src; return i;
}
export const store = {
  get(k, d) { try { const v = localStorage.getItem('fw.' + k); return v == null ? d : JSON.parse(v); } catch { return this._m?.[k] ?? d; } },
  set(k, v) { (this._m ??= {})[k] = v; try { localStorage.setItem('fw.' + k, JSON.stringify(v)); } catch { /* Rahmen ohne Speicher */ } },
};
export const SVG = {
  haus: '<svg viewBox="0 0 24 28"><path d="M12 0 23 9v19H1V9z"/></svg>',
  menue: '<svg viewBox="0 0 24 24"><path d="M3 4h18v3H3zM3 10.500h18v3H3zM3 17h18v3H3z"/></svg>',
  voll: '<svg viewBox="0 0 24 24"><path d="M2 2h8v3H5v5H2zM14 2h8v8h-3V5h-5zM2 14h3v5h5v3H2zM19 14h3v8h-8v-3h5z"/></svg>',
  tafel: '<svg viewBox="0 0 24 24"><path d="M3 21V11h5v10zM9.500 21V3h5v18zM16 21V8h5v13z"/></svg>',
  held: '<svg viewBox="0 0 24 24"><path d="M12 2c5 0 8 4 8 9v6l-4 5-1-8-2-2V9h-2v3l-2 2-1 8-4-5v-6c0-5 3-9 8-9z"/></svg>',
  truppen: '<svg viewBox="0 0 24 24"><path d="M6.500 3.500a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM17.500 3.500a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM12 7a3.400 3.400 0 1 1 0 6.800A3.400 3.400 0 0 1 12 7zM1 19c0-5 2-8 5.500-8 .9 0 1.700.2 2.300.6C7 14 6.200 16 6 19zM23 19c0-5-2-8-5.500-8-.9 0-1.700.2-2.300.6C17 14 17.800 16 18 19zM7.500 22c0-4.500 1.500-7 4.500-7s4.500 2.500 4.500 7z"/></svg>',
  ping: '<svg viewBox="0 0 24 24"><path d="M12 1 14 15h-4zM12 17a2.800 2.800 0 1 1 0 5.600 2.800 2.800 0 0 1 0-5.600z"/></svg>',
  schwert: '<svg viewBox="0 0 24 24"><path d="M21 2 20 8 10 18l1.500 1.500-1.500 1.500-2.700-2.700L4 21.600 2.400 20l3.300-3.300L3 14l1.500-1.500L6 14 16 3z"/></svg>',
  haken: '<svg viewBox="0 0 24 24"><path d="M9 20 1.500 12.500l3-3L9 14 19.500 3.500l3 3z"/></svg>',
};
export const svg = (n, c = '') => h('i.sym' + (c ? '.' + c : ''), { html: SVG[n], 'aria-hidden': 'true' });
