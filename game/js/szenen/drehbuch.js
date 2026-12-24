// Drehbücher der Szenen: reine Angaben, kein Zeichnen. Ort und Richtung gelten vor der Figur: seit = rechts von ihr, hoch, vor = Blickrichtung.
// Kamera: blick [seit, hoch, vor], d = Abstand, p = Neigung nach unten in Grad, w = Winkel um die Figur (0 = genau vor ihrem Gesicht), f = Brennweite als Bildwinkel (klein = Tele)
// Einstellung: { von, bis, a, b, kurve }, a und b sind Anfang und Ende. Zwischen zwei Einstellungen ist ein Schnitt, außer b und a sind gleich.
// folgt: Bewegung an einer Einstellung, der die Kamera in der Höhe folgt. Sie steigt nur so weit, dass der Kopf auch im Sprung im Bild bleibt.
// tempo: [von, bis, Faktor] verlangsamt Figuren, Staub und Einsturz, nicht die Kamera.
const K = (blick, d, p, w, f = 38) => ({ blick, d, p, w, f });

// kopf: { was, von, bis } an einer Einstellung: blick und w gelten dann vom Gesicht aus, so wie die Figur den Kopf in dieser Bewegung hält (Mittel der Sekunden von bis bis).
//   w = 0 schaut ihr also immer genau ins Gesicht, egal wie sie sich dreht. wer: 'sieger' nimmt das Gesicht des Siegers.

/** Ausnahmen je Held. seite: von welcher Seite des Gesichts die Kamera schaut (Waffe, Schild oder Schulter verdecken die andere); ton: Helligkeit der Figur aus der Nähe;
 *  zauber, stand, bruell, jubel: andere Bewegungen als die üblichen, wenn dort eine Hand oder die Waffe das Gesicht verdeckt oder eine offene Hand ins Bild ragt; kopfNr: Knochen des Kopfes;
 *  schlag: Sekunde der Bewegung zauber, die auf den Höhepunkt fällt (sonst ihr Treffer); weit: Faktor für den Abstand der Nahaufnahmen, wenn Horn oder Waffe sonst aus dem Bild ragen; tot: Todesbewegung für die Niederlage, lage: Drehung des Liegenden zur Kamera in Grad, damit das Gesicht zu sehen ist; fern: Helligkeit in der Weite (sonst 1);
 *  mit: der Kopf hebt oder senkt sich in bruell und jubel weit, die Kamera zieht mit;
 *  ab: Sekunde, bei der bruell und jubel einsetzen, wenn die Bewegung mit einer Verbeugung beginnt und das Gesicht erst danach zu sehen ist */
export const HELD = {
  HE_WarPriest: { ton: .98, zauber: ['victory', 'castw'] }, HE_StormMage: { stand: ['ready3', 'ready'] },
  HE_BladeDancer: { ab: .7 },
  HE_Warlord: { ton: .98, bruell: ['ready3', 'ready'], jubel: ['ready3', 'ready'] }, HE_Shaman: { ton: .98, bruell: ['ready2', 'ready'], jubel: ['ready2', 'ready'] },
  HE_Huntress: { zauber: ['victory', 'cast'] }, HE_MothSeer: { zauber: ['ult', 'cast'], stand: ['victory2', 'idle'], jubel: ['ult', 'victory2'] },
  HE_GraveKing: { ton: .9, zauber: ['victory', 'castw'] }, HE_Gaoler: { ton: 1.02, zauber: ['victory', 'castw'], stand: ['ready'] }, HE_Mourner: { ton: .9, zauber: ['ult', 'cast'], jubel: ['ult', 'cast'] },
  HE_Iva: { zauber: ['victory2', 'cast'] }, HE_Anchor: { zauber: ['victory'], schlag: 1.75, stand: ['victory2'], weit: 1.12, tot: ['death2'], lage: 140 },
  HE_Haldor: { weit: 1.25, tot: ['death2'], lage: 140 }, HE_Batur: { ton: .48, fern: .8, tot: ['death'], lage: 260, schlag: .62, stand: ['victory'], weit: 1.12 },
  HE_Nara: { kopfNr: 39 }, HE_Rauk: { ton: 1.15, tot: ['death3', 'death'], bruell: ['victory2', 'ready'], jubel: ['victory2', 'ready'] }, HE_Varga: { ton: 1.15, ab: .5, weit: 1.15, mit: true, tot: ['death2'], lage: 235 }, HE_Hekka: { bruell: ['victory2', 'ready'], jubel: ['victory2', 'ready'] },
};

/** Stil des Auftritts je Volk. mal = Zeitpunkt des Höhepunkts, dort schlägt auch die Musik des Volkes zu */
export const STIL = { Human: 'schwert', Elf: 'schwert', Undead: 'schwert', Orc: 'sprung', Tideshell: 'schwert', Bronzehorn: 'schwert', Dunefang: 'sprung' };

const ZAUBER = ['castw', 'cast', 'ult'], STAND = ['ready2', 'ready', 'idle'], BRUELL = ['victory', 'ult', 'cast'];

/** Auftritt Mensch: Schritte aus dem Staub, das Schwert fährt zum Himmel, dann steht sie da. seite 1 oder -1 spiegelt */
export function schwert(seite = 1, h = {}) {
  const s = seite, g = h.seite || s, n = h.weit || 1; return {
    mal: 2.3, dauer: 5.2, titel: 2.75,
    kamera: [
      { von: 0, bis: 1.35, a: K([s * .1, .42, .5], 3.3, 3, s * 24, 30), b: K([s * .05, .62, .5], 2.9, 2, s * 17, 30) },
      { von: 1.35, bis: 2.75, kopf: { was: h.zauber || ZAUBER, treffer: -.25, bis: .35, schlag: h.schlag }, a: K([0, -.06, 0], 2.3 * n, 2, g * 30, 27), b: K([0, .16, 0], 2.8 * n, -5, g * 20, 30), kurve: 'aus' },
      { von: 2.75, bis: 4.3, kopf: { was: h.stand || STAND, von: 0, bis: 1.2 }, a: K([0, -.14, 0], 3.0 * n, 0, g * 24, 32), b: K([0, -.3, 0], 3.9, 0, g * 12, 34) },
    ],
    heim: [4.3, 5.2],
    gang: { von: 0, bis: 1.3, weit: 2.1 },
    tempo: [[2.28, 2.62, .28]],
    spiel: [
      { t: 0, tut: 'spiele', was: ['walk'], ab: 0, blende: 0, gehen: true },
      { t: 1.32, tut: 'spiele', was: h.zauber || ZAUBER, treffer: 2.3, schlag: h.schlag, blende: .16 },
      { t: 3.0, tut: 'spiele', was: h.stand || STAND, blende: .55 },
      { t: .12, tut: 'schritt' }, { t: .66, tut: 'schritt' }, { t: 1.18, tut: 'schritt' },
      { t: 1.4, tut: 'ton', was: 'steel', o: { vol: -6, rate: .8 } }, { t: 2.3, tut: 'glanz' }, { t: 2.3, tut: 'ton', was: 'steel_h', o: { vol: 1, prio: 9 } },
    ],
  };
}

/** Auftritt Orc: er springt ins Bild, der Boden reißt, dann brüllt er in die Kamera */
export function sprung(seite = 1, h = {}) {
  const s = seite, g = h.seite || s, n = h.weit || 1; return {
    mal: 1.75, dauer: 5.4, titel: 2.9,
    kamera: [
      { von: 0, bis: 1.0, kopf: { was: ['ready', 'idle'], von: 0, bis: .9 }, a: K([0, -.1, 0], 3.3, 4, g * 32, 30), b: K([0, -.04, 0], 2.9, 2, g * 22, 30) },
      { von: 1.0, bis: 2.45, folgt: ['attack6', 'ult', 'attack'], a: K([0, .95, .3], 7.0, 4, s * -26, 38), b: K([0, .8, .3], 5.2, 3, s * -20, 38), kurve: 'aus' },
      { von: 2.45, bis: 4.5, kopf: { was: h.bruell || BRUELL, von: .2 + (h.ab || 0), bis: 1.8 + (h.ab || 0), mit: h.mit }, a: K([0, -.05, 0], 2.9 * n, -3, g * 18, 32), b: K([0, -.25, 0], 4.3, 2, g * 10, 34) },
    ],
    heim: [4.5, 5.4],
    gang: { von: .95, bis: 1.75, weit: 2.6, hoch: .9 },
    tempo: [[1.76, 2.0, .22]],
    spiel: [
      { t: 0, tut: 'spiele', was: ['ready', 'idle'], blende: 0 },
      { t: .95, tut: 'spiele', was: ['attack6', 'ult', 'attack'], treffer: 1.75, blende: .12 },
      { t: 2.38, tut: 'spiele', was: h.bruell || BRUELL, ab: h.ab, blende: .2, dann: ['ready', 'idle'] },
      { t: .25, tut: 'ton', was: 'attack_orc', o: { vol: -4, rate: .85 } }, { t: 1.75, tut: 'einschlag' }, { t: 1.75, tut: 'ton', was: 'stomp', o: { vol: 3, prio: 9 } }, { t: 2.6, tut: 'bruellen' }, { t: 2.6, tut: 'ton', was: 'roar_beast', o: { vol: 1, prio: 9, rate: 1.15 } },
    ],
  };
}

/** Fall der Kaserne. Hier gilt der Ort der Kaserne, w = 0 blickt von der Mitte der Arena auf sie. weg = um wie viel das Gebäude hoch ist */
export function einsturz(hoehe = 9) {
  const h = hoehe; return { dauer: 2.5, tempo: [[.25, 2.5, .62]], kamera: [{ von: 0, bis: 2.5, a: K([0, h * .52, 0], h * 2.5, 7, 24, 38), b: K([0, h * .22, 0], h * 2.05, 4, 13, 38), kurve: 'gerade' }] };
}

const JUBEL = ['victory', 'castw', 'ult', 'cast'];
/** Sieg, nach dem Einsturz: der Held vor der Ruine, das Heer jubelt */
export function sieg(seite = 1, h = {}) {
  const s = seite, g = h.seite || s, n = h.weit || 1; return {
    dauer: 6.2, titel: 1.9,
    kamera: [
      { von: 0, bis: 1.75, kopf: { was: h.jubel || JUBEL, von: h.ab || 0, bis: 1.75 + (h.ab || 0), mit: h.mit }, a: K([0, -.08, 0], 2.5 * n, -1, g * 30, 28), b: K([0, .06, 0], 3.0 * n, -6, g * 18, 30) },
      { von: 1.75, bis: 6.2, a: K([0, 1.6, -.4], 6.2, 2, s * 22, 40), b: K([0, 1.6, -.6], 7.8, 4, s * -8, 42), kurve: 'aus' },
    ],
    spiel: [{ t: 0, tut: 'spiele', was: h.jubel || JUBEL, ab: h.ab, blende: 0, dann: ['victory2', 'ready', 'idle'] }, { t: .55, tut: 'glanz' }],
  };
}

/** Niederlage: der eigene Held liegt vor der Ruine, der Sieger tritt über ihn */
export function niederlage(seite = 1, h = {}) {
  const s = seite, g = h.seite || s; return {
    dauer: 6.6, titel: 2.5,
    kamera: [
      { von: 0, bis: 2.3, a: K([s * -.2, .34, .5], 3.6, 6, s * 40, 30), b: K([s * -.1, .42, .2], 3.2, 5, s * 30, 30), kurve: 'gerade' },
      { von: 2.3, bis: 6.6, kopf: { wer: 'sieger', was: h.jubel || JUBEL, von: 0, bis: 1.8 }, a: K([0, -.35, 0], 4.6, 1, g * 18, 34), b: K([0, -.6, .2], 8.6, 6, g * 6, 40), kurve: 'aus' },
    ],
    sieger: { von: .2, bis: 2.3, weit: 2.4, platz: [s * .35, -2.0] },
    spiel: [{ t: 2.35, tut: 'siegerspiel', was: h.jubel || JUBEL, blende: .25, dann: ['victory2', 'ready', 'idle'] }, { t: 2.9, tut: 'siegerruf' }],
  };
}
