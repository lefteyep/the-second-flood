"""Stimmen der drei neuen Völker: Dunefang, Bronzehorn, Tideshell. Aufruf wie stimmen.py: python stimmen3.py [Namensanfang ...]
Namen: attack|hurt|die|ack_<volk>_<n>, Helden HE_<Rolle>_<satz>_<n>. Deutsche Fassung: gleicher Name mit _de vor der Nummer.
Die Helden heißen nach ihrer Rolle, weil ihre Namen noch Vorschläge sind; kein Satz nennt einen Namen. Welche Figur welche Stimme hat, steht in game/js/audio/stimmen.js (ROLLE)."""
import stimmen as St
from stimmen import *
from stimmkunst import *
from deutsch import sag
St.R.clear()
SRC.update({'sfxhund': ('80-cc0-creature-sfx', 'rubberduck'), 'hund': ('dog-sounds', None), 'bell': ('dog-barking-mono', None), 'hundk': ('dog-snarl-grunt-grumble', None), 'lachen': ('maniacal-laughter-pack-1', 'Nocturnal_Vanguard'), 'kicher': ('evil-cackle-laugh-1', 'Nocturnal_Vanguard'), 'kicher2': ('evil-cackle-laugh-2', 'Nocturnal_Vanguard'), 'qlach': ('evil-laughter', 'qubodup'), 'gier': ('goblin-feast', None),
            'gesang': ('creepy-incoherent-chanting', None), 'kamel': ('camel-groan', 'AntumDeluge'), 'kamel2': ('fantasy-desert-ride-able-camel', None), 'kuh': ('baby-animals-sounds-pack', None), 'monster': ('16-monster-growls', None), 'moewe': ('solo-seagull-sound-effects', 'Rango Mango'), 'brandung': ('beach-ocean-waves', 'jasinski'), 'baer': ('bear-growls', 'AntumDeluge'), 'gorilla': ('gorilla-sounds', 'AntumDeluge')})
def Q(k, name, a=None, b=None):
    f = find(k, name) if '/' not in name else glob.glob(f'{OGA}/*/{SRC[k][0]}/**/{name}.wav', recursive=True)[0]; x = read(f).mean(1); used.setdefault(CUR[0], []).append(f'{SRC[k][0]}/{os.path.basename(f)}'); return x if a is None else x[n_(a):n_(b)]
def lay(*P, tail=.05):
    """P: (Ton, Beginn s, dB)"""
    o = np.zeros(max(n_(a) + len(x) for x, a, _ in P) + n_(tail))
    for x, a, g in P: o[n_(a):n_(a) + len(x)] += norm(x) * db(g)
    return o
STELLE = (4.1, 14.1, 10.2, 22.1, 4.9, 14.8)
def knurr(s=0., d=.8, r=.8):
    """Hundeknurren aus einer langen Aufnahme; s wählt eine Stelle ohne Fressgeräusche"""
    a = STELLE[int(s) % 6]; x = lp(rs(Q('gier', 'goblinseating', a, a + 1.9), r), 3800); return fade(np.resize(x, n_(d)), .04, .15)
def rau(x, amt=.35, f=52):
    """Rauheit ohne tiefere Oktave"""
    w = lp(np.random.default_rng(len(x) % 997).standard_normal(len(x)), 16); w /= w.std() + 1e-9; return norm(x) * (1 - amt * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * w)) / SR)) ** 1.5)
wild = lambda x, w=.1: room(sat(norm(x) * 1.6, 1.2), 'field', w, .35)
def heul(hz=470, d=2.4, k=16, form=.8):
    L = laut(Q('gesang', f'chant{k}'), 0, 2.5); return geheul(L, hz, d, form, k + int(hz))
def rudel(d=2.6, n=3, hz=440): return lay(*[(heul(hz * q, d * e, k), a, g) for q, e, k, a, g in ((1, 1, 16, 0, 0), (1.19, .8, 23, .35, -4), (.84, .9, 16, .6, -5), (1.41, .6, 23, .9, -8))[:n]])
# Zerteilte Lacher: Hyänen kichern in kurzen, steigenden Stößen
LA = {0: (.15, 2.88), 1: (4.28, 6.64), 2: (7.59, 9.73), 5: (15.46, 17.72), 6: (18.71, 20.96), 8: (25.78, 29.24), 9: (29.88, 32.29)}
def lacht(i, r=1.15, d=1.3, von=0., amt=.3):
    a, b = LA[i]; x = Q('lachen', 'maniacal_laughter_pack_1', a + von, min(b, a + von + d * r)); return fade(rau(rs(x, r), amt, 60), .004, .12)
def W_(k, nm, r=.8, g=.35, kn=None, knd=-6, a=None, b=None):  # Tier: Aufnahme tiefer, Knurren darunter
    def f():
        x = trim(Q(k, nm, a, b)); x = rau(rs(x, r), g) if g else rs(x, r); P = [(x, .03, 0)]
        if kn is not None: P.append((knurr(kn, len(x) / SR + .25, .72), 0, knd))
        return wild(lay(*P))
    return f
LACH = lambda i, r, d, von=0., kn=None: (lambda: wild(lay((lacht(i, r, d, von), .02, 0), *([(knurr(kn, d * .8), 0, -9)] if kn is not None else []))))
# ================= Dunefang: nur Tierlaute, deshalb für beide Sprachen gleich
BELL = lambda i, r=.84, kn=0, d=-11: W_(*[('bell', 'dog_barking_mono'), ('hund', 'Raw/Dog Bark'), ('hund', 'Raw/Dog Bark'), ('sfxhund', 'barking_01'), ('bell', 'dog_barking')][i], r, 0, kn, d, *[(0, .9), (0, 1.35), (8.05, 8.7), (0, 1.1), (4.2, 5.4)][i])
group('attack_dunefang', [BELL(1, .84, 0), BELL(3, .82, 1), W_('demon', 'DL DEMON SNARL 1', .95, .2, 0, -8), LACH(0, 1.15, .8, 0., 3), BELL(2, .8, 2), W_('sfxhund', 'barking_01', .7, .15, 1, -10), LACH(9, 1.25, .8, .2, 0), BELL(0, .82, 4), W_('monster3', 'monster_07', .8, 0) if 'monster3' in SRC else BELL(3, .76, 3), BELL(1, .76, 5)])
group('hurt_dunefang', [W_('hund', 'Dog 1', 1.05, 0, a=0, b=.6), W_('hund', 'Dog 2', .92, 0, a=8.8, b=9.5), W_('sfxhund', 'barking_01', 1.02, 0, a=0, b=.6), LACH(5, 1.35, .4, .3), W_('hund', 'Dog', .95, 0, a=0, b=.8)])
group('die_dunefang', [W_('hund', 'Dog 1', .85, 0, 4, -12, 5.04, 6.4), W_('hund', 'Dog 2', .85, 0, 1, -12, .04, 1.5), W_('hund', 'Dog', .82, 0, 0, -12, 5.42, 6.6), lambda: wild(lay((rs(Q('hund', 'Raw/Dog Bark', 8.05, 8.7), .8), 0, 0), (heul(330, 1.3, 16), .35, -3)), .16), LACH(6, .95, 1.3, .1, 1)])
group('ack_dunefang', [W_('gier', 'goblinseating', .85, 0, a=4.1, b=5.2), LACH(2, 1.2, .9, 0.), W_('gier', 'goblinseating', .82, 0, a=14.1, b=15.1), LACH(8, 1.3, .8, .3), BELL(2, .86, 0), BELL(3, .8, 5), lambda: room(heul(500, 1.5, 16), 'field', .2, .6)])
# ================= Bausteine Mensch
def DE(text, ch, gefuehl='angry', stimme='thorsten', f0=1., form=1., ex=1.2, tempo=1., **o):
    def f():
        x, sr = sag(text, stimme, gefuehl, tempo); TEXT[CUR[0]] = text; used.setdefault(CUR[0], []).append('Piper, Stimme ' + ('Eva K. (M-AILABS)' if stimme == 'eva' and not gefuehl else 'Thorsten Müller (CC0)')); y = np.pad(resample_poly(x, {22050: 2, 16000: 441}[sr], {22050: 1, 16000: 160}[sr]), (1500, 1500)); y = world(trim(y, -50), f0, form, ex); return ch(np.pad(y, (600, 0)), **o)
    return f
def berg(x, r=.9, p=.7, w=.12): return room(peak(shelf(press(big(x, r), p), 170, 3.5, False), 420, 2, .9), 'field', w, .45)
def matrose(x, r=.88, p=1., k=.22): return room(rau(shelf(press(big(x, r), p), 200, 2.5, False), k, 44), 'field', .1, .3)
SV = lambda n, ch, **o: (lambda: ch(src('steam', n), **o))
SCR = lambda a, b, ch, **o: (lambda: ch(A('scribe', 'rts voice2', t=(a, b)), **o))
def doppel(k, saetze, ch, **o):
    """deutsche Fassung einer Soldatengruppe, abwechselnd zwei Körper"""
    group(k + '_de', [DE(t, ch, None if g == 'neutral' else g, f0=(.96, 1.06, .88)[i % 3] * (.8 if g == 'angry' else 1), form=(.93, .97, .9)[i % 3], tempo=1., **o) for i, (t, g) in enumerate(saetze)])
# ================= Bronzehorn: ruhig, tief, aus der Brust
OX = lambda r=.62, a=.02, b=1.45: rau(rs(Q('kuh', 'Moo', a, b), r), .25, 38)
group('attack_bronzehorn', [SV('Knight_Attack_002_0', berg), SV('Paladin_Attack_001', berg, r=.86), SV('Hero_Attack_003_0', berg, r=.86), SV('Minion_Sword_002', berg, r=.8), SV('Hero_Overwhelmed_001_0', berg, r=.88), SV('Minion_Attack_001_0', berg, r=.8), L('yell', 'yell11', berg, r=.84), L('yell', '2yell3', berg, r=.72), L('yell', '3yell4', berg, r=.76)])
group('hurt_bronzehorn', [L('adv', 'hurt1', berg, r=.7), L('adv', 'hurt4', berg, r=.7), L('yell', '3grunt1', berg, r=.68), L('yell', '1yell6', berg, r=.7), L('adv', 'hurt3', berg, r=.68)])
group('die_bronzehorn', [SV('Knight_Die_001_0', berg, r=.92), SV('Knight_Overwhelmed_001_0', berg, r=.92), L('yell', '2yell7', berg, r=.84), L('hurt', '4', berg, r=.86), SV('Hero_Die_001_0', berg, r=.88), L('yell', '3yell6', berg, r=.92)])
group('ack_bronzehorn', [SCR(111.9, 112.8, berg), SCR(117.9, 118.7, berg), SCR(123.9, 125.2, berg), SCR(127.9, 129.5, berg), SCR(133.9, 135.4, berg), SCR(135.9, 137.6, berg)])
doppel('attack_bronzehorn', [('Der Berg steht!', 'angry'), ('Keinen Schritt weiter!', 'angry'), ('Weg mit euch!', 'angry'), ('Haltet die Reihe!', 'angry'), ('Der Berg gehört uns!', 'angry'), ('Schlagt zu!', 'angry')], berg)
doppel('ack_bronzehorn', [('Ja.', 'neutral'), ('Wir sind bereit.', 'neutral'), ('Wie befohlen.', 'neutral'), ('Der Ochse trägt es.', 'neutral'), ('Langsam und sicher.', 'neutral'), ('Verstanden.', 'neutral')], berg, p=.4)
# ================= Tideshell: raue, schwere Seeleute
group('attack_tideshell', [SV('Alligator_Attack_001', matrose, r=.9), SV('Minion_Attack_002_0', matrose, r=.76), SV('Crossbowman_Semiwhelmed_001_0', matrose, r=.86), SV('Crossbowman_Kill_001', matrose, r=.86), SV('Pikeman_Taunt_001', matrose, r=.84), L('yell', '3yell2', matrose, r=.9), L('yell', 'yell10', matrose, r=.84), L('yell', '2yell9', matrose, r=.86), SV('Minion_Resurrect_001', matrose, r=.78)])
group('hurt_tideshell', [L('adv', 'hurt4', matrose, r=.62), L('hurt', '13', matrose, r=.7), L('adv', 'hurt2', matrose, r=.68), L('death', '9', matrose, r=.72), L('adv', 'hurt1', matrose, r=.64)])
group('die_tideshell', [SV('Pikeman_Die_001', matrose, r=.86), SV('Guard_Die_001_0', matrose, r=.84), L('yell', '3yell9', matrose, r=.88), L('hurt', '13', matrose, r=.84), L('yell', 'yell2', matrose, r=.82), L('death', '6', matrose, r=.86)])
group('ack_tideshell', [SV('Pikeman_See_001', matrose), SV('Crossbowman_See_001_0', matrose, r=.84), SV('Crossbowman_Taunt_001_0', matrose, r=.84), SCR(115.9, 116.8, matrose, r=.84), SCR(117.9, 118.7, matrose, r=.82), SV('Crossbowman_Attack_001', matrose, r=.84)])
doppel('attack_tideshell', [('Holt sie über Bord!', 'angry'), ('Stoßt zu!', 'angry'), ('Runter mit euch!', 'angry'), ('Das Wasser bleibt!', 'angry'), ('Macht sie nieder!', 'angry'), ('Rammt sie alle!', 'angry')], matrose, r=.94)
doppel('ack_tideshell', [('Jawohl.', 'neutral'), ('Wir sind bereit.', 'neutral'), ('Das Meer ruft.', 'neutral'), ('Der Kurs stimmt.', 'neutral'), ('Wird gemacht.', 'neutral'), ('Alle Mann an Bord.', 'neutral')], matrose, r=.94, p=.6)
# ================= Helden der Dunefang
def wolf(x, r=.97, kn=0, w=.09):
    """sprechender Wolf: Schauspieler, dazu Knurren aus der Kehle, das der Stimme folgt"""
    y = growl(peak(big(x, r), 2600, 3, .8), .16, 31); k = knurr(kn, len(y) / SR + .3, .75); y = beast(y, k, .16); return room(shelf(y, 160, 3, False), 'field', w, .6)
DW = lambda n, i=None, t=None, v=1.05, **o: (lambda: wolf(A('demon', n, i, t, v), **o))
WD = lambda t, g='disgusted', tempo=.95, **o: DE(t, wolf, g, f0=.72 if g == 'disgusted' else .62 if g == 'angry' else .85, form=.86, tempo=tempo, r=1., **o)
hero('HE_HammerWolf', None, start=DW('DL SMELL FLESH BOY', t=(0, 2.25)), move=[W_('demon', 'DL DEMON GROWL 3', .9, .25, 2, a=0, b=1.4), DW('DL BE AFRAID'), DW("DL THEY'VE ESCAPED", t=(1.2, 2.75)), W_('demon', 'DL DEMON GROWL 1', .85, .25, 6, a=0, b=1.4)], attack=[DW('DL DINNERTIME'), DW('DL KILL THEM SLOWLY', t=(0, 2.4)), W_('demon', 'DL DEMON SNARL 1', .82, .3, 9)],
     q=W_('demon', 'DL DEMON FIGHT GRUNT 1', .82, .35, 12, -3), w=lambda: room(rudel(2.6, 4, 400), 'grove', .3, 1.2), r=DW('DL FEAST ON SOUL'), kill=[DW('DL MERCY'), W_('demon', 'DL DEMON LAUGHS', .9, .2, 15, -10, 0, 2.6)], die=lambda: room(lay((rau(rs(Q('demon', 'DL DEMON GROWL 4', 0, 1.8), .85), .3), 0, 0), (heul(300, 1.9, 16), .9, -5)), 'field', .2, 1.))
hero('HE_HammerWolf', None, start_de=WD('Ich rieche dein Fleisch.'), move_de=[WD('Weiter.', 'neutral'), WD('Habt Angst.'), WD('Findet sie alle.', 'angry'), W_('demon', 'DL DEMON GROWL 3', .9, .25, 2, a=0, b=1.4)], attack_de=[WD('Zeit zu fressen!', 'angry'), WD('Tötet sie. Langsam.'), W_('demon', 'DL DEMON SNARL 1', .82, .3, 9)], r_de=WD('Das Rudel frisst euch alle!', 'angry', 1.), kill_de=[WD('Gnade ist für die Schwachen.'), W_('demon', 'DL DEMON LAUGHS', .9, .2, 15, -10, 0, 2.6)])
def hyaene(x, r=1., kn=8, l=None):
    """heisere Hyänenfrau; l: Lacher dahinter"""
    y = rau(press(big(x, r), .9), .42, 58); y = beast(y, knurr(kn, len(y) / SR + .2, .9), .22)
    if l is not None: y = lay((y, 0, 0), (l, len(y) / SR - .12, -2))
    return room(y, 'field', .12, .5)
HY = lambda t, l=None, sp=1.05, **o: TA(t, 'bella', lambda x: hyaene(x, l=l() if l else None, **o), sp, .92, .93, 1.7)
HYD = lambda t, l=None, tempo=.95: DE(t, lambda x: hyaene(x, l=l() if l else None), None, 'eva', .82, .95, 1.4, tempo)
k1, k2, k3 = (lambda: lacht(2, 1.2, .9)), (lambda: lacht(8, 1.3, .8, .2)), (lambda: lacht(9, 1.25, .7))
hero('HE_SkullHyena', None, start=HY('We were thirsty. Now, we are hungry.', k1, .98), move=[HY('I smell water.'), HY('After them.', k2), HY('Go on, run.'), HY('The pack is with me.')], attack=[LACH(0, 1.12, 1.), LACH(6, 1.25, .8, .2, 5), CI('attack2', 1, lambda x: hyaene(x), .9, .92)], q=HY('Catch!', k3), w=HY('Laugh with me!', k1), r=HY('Nobody sells us water again!', None, 1.1), kill=[LACH(8, 1.1, 1.9), LACH(1, 1.2, 1.5)], die=lambda: hyaene(src('femhurt', 'female_hurt_grunts_groans_1', 4), .95, l=lacht(5, .8, 1.1, .4)))
hero('HE_SkullHyena', None, start_de=HYD('Wir hatten Durst. Jetzt haben wir Hunger.', k1, 1.), move_de=[HYD('Ich rieche Wasser.'), HYD('Ihnen nach.', k2), HYD('Ihr könnt nicht weglaufen.'), HYD('Das Rudel ist bei mir.')], q_de=HYD('Fang das hier!', k3), w_de=HYD('Lacht mit mir!', k1), r_de=HYD('Keiner verkauft uns mehr Wasser!', None, 1.1))
# ================= Helden der Bronzehorn
KN = lambda n, r=.85, **o: SV(n, berg, r=r, **o)
BD = lambda t, g=None, tempo=.93, f0=.86: DE(t, berg, g, f0=f0 * (.8 if g else 1), form=.88, tempo=tempo, r=.97, p=.5)
hero('HE_AxeChief', None, start=KN('Knight_See_001_0'), move=[SCR(117.9, 118.7, berg, r=.86), KN('Hero_See_001_0'), SCR(135.9, 137.6, berg, r=.86), KN('Knight_Taunt_001_0')], attack=[KN('Knight_Semiwhelmed_001_0'), KN('Knight_Attack_002_0', .82), KN('Hero_Attack_003_0', .82)], q=KN('Paladin_Attack_001', .82), w=lambda: berg(lay((src('steam', 'Pikeman_Attack_001'), 0, 0)), r=.8), r=lambda: room(lay((berg(src('steam', 'Hero_Overwhelmed_001_0'), r=.82), 0, 0), (OX(.5), .15, -6)), 'field', .15, .8), kill=[KN('Hero_Kill_001_0'), KN('Knight_Kill_001_0')], die=KN('Knight_Die_001_0', .84))
hero('HE_AxeChief', None, start_de=BD('Wir gehen keinen Schritt weiter.'), move_de=[BD('Weiter hinauf.'), BD('Folgt mir.'), BD('Folgt dem Bernstein.'), BD('Ich trage es.')], attack_de=[BD('Das ist unser Berg!', 'angry', 1.05, .9), KN('Knight_Attack_002_0', .82), KN('Hero_Attack_003_0', .82)], w_de=BD('Schlagt das Zelt auf!', 'angry', 1.05, .9), r_de=lambda: room(lay((BD('Hier ist Schluss!', 'angry', 1., .9)(), 0, 0), (OX(.5), .15, -6)), 'field', .15, .8), kill_de=[BD('Zu schwach.'), KN('Knight_Kill_001_0')])
NA = lambda t, sp=1.08: TA(t, 'lily', human, sp, 1.02, .97, 1.45, p=.75)
FD = lambda t, tempo=1., f0=.93, form=1., ch=human, **o: DE(t, ch, None, 'eva', f0, form, 1.35, tempo * .95, **o)
hero('HE_Outrider', None, start=NA('I was the last one across. Never again.', 1.), move=[NA('Riding ahead.'), NA('The path is clear.'), NA('Easy, big one.', 1.), NA('I know the way.')], attack=[CI(f'attack{i}', 0, human, .95, .97, p=.7) for i in (1, 2, 3)], q=NA('Spears down!', 1.08), w=NA('Follow the light!'), r=NA('Ride them down!', 1.12), kill=[NA('The mountain is ours.'), VN('small_single_laugh', human, p=.6)], die=lambda: human(src('femhurt', 'female_hurt_grunts_groans_1', 0), .96))
hero('HE_Outrider', None, start_de=FD('Ich kam als Letzte herüber. Nie wieder.', 1.), move_de=[FD('Ich reite voraus.'), FD('Der Weg ist frei.'), FD('Ruhig bleiben.'), FD('Ich kenne den Weg.')], q_de=FD('Lanzen runter!', 1.1), w_de=FD('Folgt dem Licht!'), r_de=FD('Reitet sie nieder!', 1.1), kill_de=[FD('Der Berg gehört uns.'), VN('small_single_laugh', human, p=.6)])
# ================= Heldin der Tideshell: Meer unter der Stimme
def see(x, r=.98, p=.7, w=.13): return room(shelf(press(big(x, r), p), 6000, 2), 'grove', w, .7)
IV = lambda t, sp=1.06: TA(t, 'isabella', see, sp, 1., .96, 1.45)
hero('HE_Harpooner', None, start=IV('You call it a flood. We call it home.', 1.), move=[IV('With the tide.'), IV('I hear the sea.'), IV('Straight ahead.'), IV('Let it rise.')], attack=[CI(f'attack{i}', 2, see, .9, .95) for i in (1, 2, 3)], q=IV('Heave!', 1.), w=IV('Shells closed!', 1.1), r=IV('The water stays!', 1.08), kill=[IV('Back to the deep.'), VN('laugh', see)], die=lambda: see(src('femhurt', 'female_hurt_grunts_groans_1', 2), .95))
hero('HE_Harpooner', None, start_de=FD('Ihr nennt es Flut. Wir nennen es Heimat.', 1., .85, .97, see), move_de=[FD('Mit der Flut.', f0=.85, form=.97, ch=see), FD('Ich höre das Meer.', f0=.85, form=.97, ch=see), FD('Immer weiter.', f0=.85, form=.97, ch=see), FD('Lass es steigen.', f0=.85, form=.97, ch=see)], q_de=FD('Her mit euch!', f0=.85, form=.97, ch=see), w_de=FD('Schalen zu!', 1.1, f0=.85, form=.97, ch=see), r_de=FD('Das Wasser bleibt!', 1.08, f0=.85, form=.97, ch=see), kill_de=[FD('Zurück in die Tiefe.', f0=.85, form=.97, ch=see), VN('laugh', see)])
# ================= Ankerträger der Tideshell: größter Körper am Wasser, Ankerkette unter den Rufen
def anker(x, r=.78, p=.9, w=.13): return room(rau(peak(shelf(press(big(x, r), p), 160, 4, False), 2600, 2, 1.), .18, 40), 'field', w, .5)
AK = lambda n, r=.78, **o: SV(n, anker, r=r, **o)
AD = lambda t, g=None, tempo=.92, f0=.8: DE(t, anker, g, f0=f0 * (.82 if g else 1), form=.93, tempo=tempo, r=1., p=.5)
hero('HE_AnchorBearer', None, start=AK('Pikeman_Attack_001', .84), move=[SCR(41.9, 42.8, anker, r=.76), SCR(53.9, 55.1, anker, r=.76), SCR(63.9, 65.2, anker, r=.76), SCR(55.9, 57.45, anker, r=.76)], attack=[AK('Guard_Attack_001_0', .76), AK('Knight_Attack_001_0'), L('yell', '2yell3', anker, r=.8)], q=AK('Knight_Attack_001_0', .74), w=SCR(61.9, 62.7, anker, r=.78), r=L('yell', '3yell4', anker, r=.68), kill=[AK('Hero_Taunt_001_0'), AK('Knight_Kill_001_0', .74)], die=AK('Guard_Die_001_0', .72))
hero('HE_AnchorBearer', None, start_de=AD('Hier liegt der Anker. Hier bleibe ich.'), move_de=[AD('Langsam und schwer.'), AD('Wir halten stand.'), AD('Der Anker hält.'), AD('Folgt mir.')], attack_de=[AD('Zurück ins Wasser!', None, .92, .9), L('yell', '2yell3', anker, r=.8), AD('Macht Platz!', None, .92, .9)], q_de=AD('Anker los!', None, .9, .9), w_de=AD('Haltet die Stellung!', None, .92, .9), r_de=AD('Das Wasser holt euch alle!', None, .9, .9), kill_de=[AD('Keiner hält mich auf.'), AK('Knight_Kill_001_0', .74)])
if __name__ == '__main__': lauf()
