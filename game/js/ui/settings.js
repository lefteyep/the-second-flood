import { store } from './dom.js';
const mobile = /Mobi|Android/i.test(navigator.userAgent);
export const touched = () => store.get('settings', {}).quality != null;
export const DEFAULTS = { quality: mobile ? 'low' : 'high', master: .8, music: .5, sfx: .8, edgePan: true, fang: true, camSpeed: 1, cast: 'hold', hints: true, szenen: 'an' };
export const settings = { ...DEFAULTS, ...store.get('settings', {}) };
const L = new Set();
export function change(k, v, auto) { settings[k] = v; { const o = store.get('settings', {}); if (k !== 'quality' || !auto) o[k] = v; store.set('settings', o); } for (const f of L) f(k, v); }
export function onChange(f) { L.add(f); return () => L.delete(f); }
