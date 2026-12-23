// Neue Oberfläche (Entwurf vom 23.12.2026), eingeschaltet mit ?ui=neu. Ersetzt nur die Darstellung; Ablauf, Steuerung und Regeln bleiben gleich.
import { onChange } from '../ui/settings.js';
import { createTutorial } from '../ui/tutorial.js';
import { titleScreen, setupScreen, loadingScreen, endScreen, errorScreen, settingsBox } from './bilder.js';
import { lobbyScreen } from './raum.js';
import { createHud } from './hud.js';
import { fit } from './teile.js';
/** Lädt das Aussehen und liefert die Bausteine für main.js. Klappt das Laden nicht, bleibt die bisherige Oberfläche. */
export async function open(app) {
  const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = new URL('../../css/ui2.css', import.meta.url).href;
  await new Promise((ok, no) => { l.onload = ok; l.onerror = () => { l.remove(); no(new Error('ui2.css fehlt')); }; document.head.append(l); });
  for (const x of document.querySelectorAll('link[href*="css/ui.css"], link[rel=preload][as=font]')) x.remove();
  document.documentElement.classList.add('neu'); fit(); addEventListener('resize', fit); onChange(k => k === 'uiSize' && fit());
  await Promise.allSettled(['32px Marcellus', '20px "Faculty Glyphic"'].map(f => document.fonts.load(f, 'Aä1')));
  return { titleScreen, setupScreen, loadingScreen, endScreen, errorScreen, lobbyScreen, createHud, createTutorial, settingsBox: () => settingsBox(app), paintPortraits() {} };
}
