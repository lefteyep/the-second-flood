"""Stimmen aus CC0-Aufnahmen (Soldaten, Orcs, Kerkermeister) und aus der freien Sprachausgabe Kokoro (Heldensätze, Befehle).
Aufruf: python stimmen.py [Namensanfang ...]  -> ../game/assets/audio/voice/*.mp3 und quellen/stimmen.json"""
import sys, os, glob, json, io, subprocess, functools
import numpy as np, soundfile as sf, pyworld as pw
from concurrent.futures import ProcessPoolExecutor
import dsp
from dsp import *
H = os.path.dirname(os.path.abspath(__file__)); OGA = os.environ.get('OGA', os.path.expanduser('~/zuujis-cc0')); KOK = os.environ.get('KOKORO', os.path.expanduser('~/models/kokoro-multi-lang-v1_0')); OUT = H + '/../../game/assets/audio/voice/'
# ---------- Quellen
SRC = {'orc': ('orc-voice', 'Tim Rockk'), 'demon': ('demon-voice', 'Tim Rockk'), 'steam': ('steampunk-fantasy-voices', 'xathien'), 'adv': ('voice-clip-pack-male-adventurer-rpg', 'wolfwoot'), 'yell': ('male-gruntyelling-sounds', 'HaelDB'),
       'hurt': ('hurt-death-sound-effect-for-character', None), 'fem': ('female-rpg-voice-starter-pack', 'cicifyre'), 'femhurt': ('female-hurt-grunts-groans', None), 'scream': ('female-scream-1', None), 'proto': ('proto-germanic-voices', 'Andrettin'),
       'troll': ('big-scary-troll-sounds', None), 'snarl': ('monster-snarls', None), 'moan': ('ghost-monster-voice-moaning-growling', None), 'zombie': ('zombie-moans-01-by-emopreben', None), 'undead': ('undead-moans', None), 'death': ('death-sounds-0', None),
       'human': ('zombie-skeleton-monster-voice-effects', None), 'bear': ('bear-growls', None), 'breath': ('ghost-breath', None), 'crack': ('35-wooden-crackshitsdestructions', None), 'growl': ('growl', None), 'bones': ('skeletonsfxshortpack', None)}
used = {}
@functools.lru_cache(None)
def find(k, name):
    g = sorted((f for f in glob.glob(f'{OGA}/*/{glob.escape(SRC[k][0])}/**/*', recursive=True) if os.path.basename(f).rsplit('.', 1)[0].lower() == name.lower() and f.rsplit('.', 1)[-1].lower() in ('wav', 'flac', 'ogg', 'mp3')), key=lambda f: ('wav flac ogg mp3'.split().index(f.rsplit('.', 1)[-1].lower()), f))
    if not g: raise FileNotFoundError(k + ' ' + name)
    return g[0]
def src(k, name, i=None):
    """Aufnahme laden; i: i-tes Stück einer Datei mit mehreren Rufen"""
    f = find(k, name); x = read(f).mean(1); used.setdefault(CUR[0], []).append(f'{SRC[k][0]}/{os.path.basename(f)}')
    if i is not None: s = split(x); x = s[i % len(s)]
    return trim(x)
def split(x, thr=-30, gap=.16):
    e = follower(x, .004, .05); on = e > db(thr) * e.max(); idx = np.flatnonzero(np.diff(np.concatenate([[0], on, [0]]))); seg = []
    for a, b in idx.reshape(-1, 2):
        if seg and a - seg[-1][1] < gap * SR: seg[-1][1] = b
        else: seg.append([a, b])
    return [x[max(0, a - 500):b + 3000] for a, b in seg if b - a > .18 * SR]
def trim(x, thr=-36):
    x = hp(x, 60); e = follower(x, .003, .04); on = np.flatnonzero(e > db(thr) * e.max()); return fade(x[max(0, on[0] - 300):on[-1] + 1800], .003, .04)
# ---------- Sprachausgabe
VO = {'emma': 21, 'isabella': 22, 'alice': 20, 'lily': 23, 'daniel': 24, 'fable': 25, 'george': 26, 'lewis': 27, 'nicole': 6, 'kore': 5, 'heart': 3, 'bella': 2, 'sky': 10, 'aoede': 1, 'onyx': 17, 'fenrir': 14, 'michael': 16, 'echo': 12, 'adam': 11, 'santa': 19}
_tts = None
def say(text, v, speed=1.):
    global _tts
    import sherpa_onnx as so
    if _tts is None: _tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=KOK + '/model.onnx', voices=KOK + '/voices.bin', tokens=KOK + '/tokens.txt', data_dir=KOK + '/espeak-ng-data', dict_dir=KOK + '/dict', lexicon=KOK + '/lexicon-gb-en.txt'), num_threads=1)))
    a = _tts.generate(text, sid=VO[v], speed=speed); x = np.asarray(a.samples, float); used.setdefault(CUR[0], []).append(f'Kokoro 82M v1.0, Stimme {v}'); TEXT[CUR[0]] = text
    return trim(resample_poly(x, 147, 80) if a.sample_rate == 24000 else x)
# ---------- Formen
def world(x, f0=1., form=1., expand=1., whisper=0., speed=1.):
    """Tonhöhe, Mundraum (form<1 = größerer Körper), Betonung und Hauch getrennt ändern"""
    x = np.ascontiguousarray(x, float); F, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=900); S = pw.cheaptrick(x, F, t, SR); A = pw.d4c(x, F, t, SR); v = F > 0
    if v.any(): m = np.exp(np.log(F[v]).mean()); F[v] = m * (F[v] / m) ** expand * f0
    if form != 1:
        k = np.arange(S.shape[1]) / form; S = np.stack([np.exp(np.interp(k, np.arange(len(s)), np.log(s + 1e-16))) for s in S])
    if whisper: A = np.clip(A + whisper * (1 - A), 0, 1)
    return pw.synthesize(F, S, A, SR, 5. / speed)
def big(x, r): return rs(x, r)
def press(x, amt=1.):
    """gepresste, laute Stimme: weniger Tiefe, mehr 1,5-4 kHz, dichter"""
    x = norm(x); x = shelf(x, 220, -3 * amt, False); x = peak(x, 2200, 5 * amt, .8); x = comp(x / (np.sqrt((x ** 2).mean()) * 8), -24, 2 + 1.4 * amt, .004, .09); return sat(norm(x) * (1 + .7 * amt), 1.2)
def growl(x, amt=.5, f=34):
    """Knurren: raue Schwebung der Stimmlippen und eine Oktave tiefere Kopie"""
    n = len(x); r = np.random.default_rng(n % 997); w = lp(r.standard_normal(n), 14); w /= w.std() + 1e-9; am = 1 - amt * .75 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * w)) / SR)) ** 1.5
    lo = lp(world(x, .5, .82), 1500); m = min(n, len(lo)); y = norm(x) * am; y[:m] += norm(lo)[:m] * amt * .55; return sat(norm(y) * 1.5, 1.3)
def beast(x, layer, amt=.35):
    """Tierlaut folgt der Lautstärke der Stimme"""
    y = np.resize(norm(layer), len(x)) if len(layer) < len(x) else norm(layer)[:len(x)]; e = follower(x, .01, .08); e /= e.max(); return norm(x) + sat(y * 2) * e * amt
_I = {}
def room(x, kind, wet, tail=.6):
    if kind not in _I: _I[kind] = {'grove': lambda: make_ir(1.5, .012, .8, 1.1, 10, 21), 'crypt': lambda: make_ir(2.4, .018, .3, 1.5, 12, 22), 'field': lambda: make_ir(.5, .008, .45, 1.2, 7, 11)}[kind]()
    h = _I[kind][:, 0]; w = fftconvolve(hp(x, 180), h)[:len(x) + n_(tail)]; o = np.zeros(len(w)); o[:len(x)] = x; return fade(o + w * wet * 1.6, .002, tail * .7)
def rehall(x, amt=.35):
    """Hall, der vor dem Wort anschwillt"""
    h = _I.get('crypt') if 'crypt' in _I else (room(x[:200], 'crypt', 0) is None or _I['crypt']); w = fftconvolve(x[::-1], h[:n_(1.1), 0])[::-1]; w = lp(w, 3800); k = min(n_(.32), len(w) - len(x)); y = w[len(w) - len(x) - k:]; o = norm(y) * amt; o = fade(o, .15, .05); o[k:k + len(x)] += norm(x); return o
# Volksklang
def human(x, r=1., p=.8): return room(press(big(x, r), p), 'field', .10, .3)
def orc(x, r=.84, g=.5, b=None, p=1.):
    y = growl(press(big(x, r), p), g); 
    if b is not None: y = beast(y, b, .4)
    return room(shelf(y, 180, 3, False), 'field', .12, .35)
def orcin(x, g=.22, f=46, p=.75):
    """Orc-Frau: Rauheit ohne die tiefere Oktave von growl, sonst klingt sie wie ein Mann"""
    y = norm(press(x, p)); w = lp(np.random.default_rng(len(y) % 997).standard_normal(len(y)), 14); w /= w.std() + 1e-9
    return room(y * (1 - g * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * w)) / SR)) ** 1.5), 'field', .1, .3)
def elf(x, r=1., wet=.17, p=.35): return room(shelf(press(big(x, r), p), 6500, 3), 'grove', wet, .8)
def dead(x, r=.85, wh=.45, wet=.22, pre=False):
    x = big(x, r); y = world(x, .97, .95, .8, .15); q = world(x, 1, 1.04, 1, 1.); m = min(len(y), len(q)); z = norm(press(y[:m], .5)) * (1 - wh) + norm(hp(q[:m], 500)) * wh; z = peak(z, 420, 3, 1.2)
    if pre: z = rehall(z, .3)
    return room(z, 'crypt', wet, 1.1)
CUR = ['']; TEXT = {}
R = {}
def add(name, fn): R[name] = fn
def L(k, nm, chain, **o):  # Aufnahme
    return lambda: chain(src(k, nm, o.pop('i', None) if False else o.get('i')), **{a: b for a, b in o.items() if a != 'i'})
def T(text, v, chain, speed=1., f0=1., form=1., ex=1.25, **o): return lambda: chain(world(say(text, v, speed), f0, form, ex), **o)
def group(n, items):
    for i, f in enumerate(items): add(f'{n}_{i + 1}', f)
S = 'steam'
# ================= Menschen
group('attack_human', [L(S, 'Guard_Attack_001_0', human), L(S, 'Pikeman_Attack_001', human, r=.95), L(S, 'Knight_Attack_001_0', human, r=.94), L(S, 'Hero_See_001_0', human, r=.93), L(S, 'Townsperson_Attack_001', human, r=.97), L(S, 'Pikeman_Kill_001', human, r=.9), L(S, 'Guard_See_002_0', human), L('adv', 'attack1', human, r=.95), L('adv', 'attackbig1', human, r=.95), L('yell', 'yell12', human), L('yell', 'yell13', human, r=.96), L(S, 'Minion_Attack_001_0', human, r=.86)])
group('hurt_human', [L('adv', 'hurt1', human, r=.95), L('adv', 'hurt2', human, r=.95), L('yell', '1yell6', human, r=.97), L('yell', '1yell8', human), L('death', '9', human), L('adv', 'hurt3', human, r=.93)])
group('die_human', [L('yell', 'yell7', human), L('yell', 'yell4', human), L('yell', 'yell2', human, r=.96), L('hurt', '4', human), L('hurt', '13', human, r=.95), L('yell', '2yell7', human), L('yell', '2yell10', human, r=.96), L('death', '6', human)])
group('ack_human', [T('Shields up!', 'george', human, 1.15), T('On the move!', 'lewis', human, 1.15), T('For the Falcon!', 'daniel', human, 1.1), T('Holding formation!', 'fenrir', human, 1.2), T('Forward, march!', 'george', human, 1.1), T('Right away!', 'michael', human, 1.15), T('Steel and feather!', 'lewis', human, 1.1)])
# ================= Orcs
B1, B2 = ('snarl', 'monster-snarl-attack'), ('troll', 'troll-roars_0')
def OB(k, nm, r, g, b, i=0): return lambda: orc(src(k, nm), r, g, src(*b, i))
group('attack_orc', [L('orc', 'DIE', orc, r=.94, g=.25), OB('orc', 'ORC FIGHT', .9, .3, B1), OB('orc', 'ORC FIGHT 2', .9, .3, B1, 1), OB('orc', 'ORC GRUNT 3', .95, .25, B2), OB('yell', 'yell10', .8, .6, B2, 1), OB('yell', '3yell2', .78, .6, B1, 2), OB('yell', 'yell5', .8, .6, B2, 2), L('proto', 'attack_01', orc, r=.8, g=.5), L('proto', 'attack_02', orc, r=.8, g=.5), L('proto', 'attack_03', orc, r=.8, g=.55), OB('orc', 'ORC GROWL', .95, .2, B1, 3)])
group('hurt_orc', [L('orc', 'ORC GRUNT 1', orc, r=.92, g=.3), L('orc', 'ORC GRUNT 2', orc, r=.92, g=.3), L('orc', 'ORC FIGHT 3', orc, r=.92, g=.3), L('yell', '3yell7', orc, r=.78, g=.5), L('yell', '3grunt1', orc, r=.78, g=.5)])
group('die_orc', [L('orc', 'ORC DIES', orc, r=.95, g=.2, i=0), L('orc', 'ORC DIES', orc, r=.92, g=.2, i=1), OB('yell', '3yell9', .8, .55, B1, 1), OB('yell', '3yell6', .8, .55, B2, 0), OB('hurt', '2', .78, .5, B1, 2), OB('hurt', '10', .78, .5, B2, 1), OB('yell', '3yell1', .78, .55, B1, 4)])
group('ack_orc', [L('proto', 'acknowledge_01', orc, r=.8, g=.5), L('proto', 'acknowledge_02', orc, r=.8, g=.5), L('proto', 'acknowledge_03', orc, r=.8, g=.5), L('proto', 'acknowledge_04', orc, r=.8, g=.5), L('proto', 'ready', orc, r=.8, g=.5), L('proto', 'selected_02', orc, r=.8, g=.5), L('orc', 'ORC GRUNT 4', orc, r=.95, g=.2)])
# ================= Elfen
def FE(n, k): return lambda: elf(femsrc(n, k))
def femsrc(n, k):
    g = sorted(f for f in glob.glob(f'{OGA}/*/{SRC["fem"][0]}/**/{n}.wav', recursive=True)); f = g[k % len(g)]; used.setdefault(CUR[0], []).append(f'{SRC["fem"][0]}/{os.path.basename(os.path.dirname(f))}/{n}.wav'); return trim(read(f).mean(1))
group('attack_elf', [FE('attack1', 0), FE('attack2', 0), FE('attack3', 0), FE('attack1', 1), FE('attack2', 1), FE('attack3', 1), FE('attack1', 2), FE('attack2', 2), L('adv', 'attack5', elf, r=1.05), L('adv', 'attackbig2', elf, r=1.05), L('adv', 'attack7', elf, r=1.04)])
group('hurt_elf', [FE('damaged1', 0), FE('damaged2', 1), FE('damaged3', 2), FE('damaged1', 2), L('adv', 'hurt4', elf, r=1.05)])
group('die_elf', [L('femhurt', 'female_hurt_grunts_groans_1', elf, i=0), L('femhurt', 'female_hurt_grunts_groans_1', elf, i=2), L('femhurt', 'female_hurt_grunts_groans_1', elf, i=4), L('scream', 'female_scream_1', elf), L('hurt', '14', elf, r=1.06), L('hurt', '18', elf, r=1.06), L('yell', '1yell12', elf, r=1.06)])
group('ack_elf', [T('Like leaves on the wind.', 'heart', elf, 1.05), T('We follow.', 'lily', elf), T('Soft steps now.', 'aoede', elf), T('Into the rust wood.', 'alice', elf, 1.05), T('The evening waits.', 'daniel', elf, 1.05, f0=1.08, form=1.05), T('Quick and quiet.', 'heart', elf, 1.05), T('Wings in the evening.', 'bella', elf, 1.05)])
# ================= Untote
def bones(x, k, g=.5):
    c = [src('crack', f'crack{j:02d}.mp3') for j in (k, k % 10 + 1, (k + 4) % 10 + 1)]; o = np.zeros(max(len(x), n_(1.2)) + n_(.2)); o[:len(x)] += norm(x); r = np.random.default_rng(k); t = .12
    for y in c * 2:
        y = norm(rs(y, r.uniform(1.1, 1.7))) * g * r.uniform(.4, 1); a = n_(t); y = y[:len(o) - a]; o[a:a + len(y)] += y; t += r.uniform(.05, .17)
    return o
group('attack_undead', [L('human', 'humanYell1', dead, r=.78), L('human', 'humanYell2', dead, r=.78), L('human', 'humanYell5', dead, r=.8), L('yell', '3yell10', dead, r=.76, wh=.5), L('yell', '2yell9', dead, r=.76, wh=.55), L('zombie', 'ZombieMoans - Track 7 - ZombieMoan3', dead, r=.95, wh=.3), T('Stand and fight!', 'santa', dead, .9, f0=.8, form=.9), T('There is no dawn!', 'george', dead, .95, f0=.8, form=.9), T('We are still on watch!', 'echo', dead, 1., f0=.8, form=.88)])
group('hurt_undead', [(lambda k=k, n=n: bones(dead(src('death', n), .8, .6), k, .7)) for k, n in ((1, '1'), (3, '3'), (5, '5'), (7, '11'))])
group('die_undead', [(lambda k=k, a=a: bones(dead(src(*a), .8, .55, .28), k, .8)) for k, a in ((2, ('hurt', '1')), (4, ('hurt', '7')), (6, ('hurt', '15')), (8, ('zombie', 'ZombieMoans - Track 5 - ZombieMoan1')), (9, ('zombie', 'ZombieMoans - Track 6 - ZombieMoan2')), (10, ('yell', 'yell3')))])
group('ack_undead', [T('We still stand.', 'santa', dead, .95, f0=.8, form=.88), T('The watch goes on.', 'george', dead, .95, f0=.78, form=.88), T('Until relieved.', 'echo', dead, .95, f0=.82, form=.9), T('We remember.', 'lewis', dead, .9, f0=.8, form=.88), T('For the king.', 'adam', dead, .95, f0=.82, form=.88), T('It is still night.', 'fable', dead, .95, f0=.8, form=.88)])
# ================= Helden: start, move, attack, Q, W, R, kill, die
def hero(h, mk, **g):
    for k, v in g.items(): group(f'{h}_{k}', [x if callable(x) else mk(x) for x in ([v] if isinstance(v, str) or callable(v) else v)])
hero('HE_Captain', lambda t: T(t, 'emma', human, 1.12, 1., .98, 1.4, p=.9), start='Falcon guard! The morning is ours to end.', move=['Forward.', 'With me!', 'Keep the line.', 'I see it.'], attack=['Take them!', 'Strike now!', 'Feathers of steel!'], q='Shield!', w='To me! Every one of you!', r='Falcon storm!', kill=['One less.', 'You fought well.'], die=['Hold... the line.'])
hero('HE_StormMage', lambda t: T(t, 'fable', human, 1.08, .92, .95, 1.4, p=.6), start='The sky has not moved in years. Let us wake it.', move=['Patience.', 'The clouds agree.', 'Very well.', 'I am coming.'], attack=['Feel the storm!', 'Lightning, speak!', 'Stand still.'], q='Freeze!', w='Leap, lightning!', r='Heaven, fall!', kill=['Struck.', 'Thunder has the last word.'], die=['The wind... at last.'])
hero('HE_WarPriest', lambda t: T(t, 'lewis', human, 1.1, .95, .95, 1.4, p=.7), start='First light is with us. It never leaves.', move=['I walk with you.', 'Lead on.', 'The light goes ahead.', 'Gladly.'], attack=['Repent!', 'By hammer and dawn!', 'Down with you!'], q='Rise, be whole!', w='Begone, shadow!', r='Under the light, none shall fall!', kill=['Rest now.', 'Go in peace.'], die=['Dawn... take me.'])
O = lambda n, r=.93, g=.22, i=None: (lambda: orc(src('orc', n, i), r, g, None, .7))
hero('HE_Warlord', None, start=O('THE VICTORY IS OURS'), move=[lambda: orc(src('proto', 'acknowledge_03'), .74, .5), O('ORC GROWL 2'), lambda: orc(src('proto', 'selected_01'), .74, .5), lambda: orc(src('proto', 'work_complete'), .74, .5)], attack=[O('LEAVE NO SURVIVORS'), O('DIE'), O('KEEP CHARGING')], q=O('ORC GRUNT 3'), w=lambda: orc(src('yell', 'yell10'), .72, .6, src('troll', 'troll-roars_0', 0)), r=lambda: orc(src('yell', '3yell9'), .7, .6, src('troll', 'troll-roars_0', 2)), kill=[O('I EXPECTED BETTER'), O('IS THAT ALL YOU HAVE'), O('ORC LAUGH')], die=O('ORC DIES', i=2))
hero('HE_BladeDancer', lambda t: T(t, 'kore', orcin, 1.1, 1.1, 1.05, 1.45), start='Two blades. No shadow. Come and look for me.', move=['Quick feet.', 'Going.', 'Watch my hands.', 'Closer.'], attack=['You will bleed!', 'Too slow!', 'I pick you!'], q='Hah! Here!', w='Which one is me?', r='A thousand cuts!', kill=['Who is next?', 'You blinked.'], die=['One step... late.'])
hero('HE_Shaman', lambda t: T(t, 'santa', orc, 1., .8, .86, 1.4, r=1., g=.38, p=.8), start='The noon burns. I only give it a voice.', move=['Smoke moves.', 'The old spirits nod.', 'Hm. Yes.', 'I follow the ash.'], attack=['Burn them all!', 'Fire is hungry!', 'Choke on it!'], q='Totem, wake!', w='Let their blood boil!', r='Ash and ember, rise!', kill=['Smoke, now.', 'The fire thanks you.'], die=['So this... is the dark.'])
hero('HE_Warden', lambda t: T(t, 'daniel', elf, 1., .86, .9, 1.35, p=.6, wet=.14), start='Bark over heart. Nothing gets past me.', move=['Slow is sure.', 'Rooted, yet walking.', 'I will stand there.', 'As you wish.'], attack=['Break on me!', 'Enough!', 'For the falling leaves!'], q='Hold them, roots!', w='Feel my thorns!', r='Heart of the forest!', kill=['Back to the soil.', 'The moss will cover you.'], die=['Let me... take seed.'])
hero('HE_Huntress', lambda t: T(t, 'alice', elf, 1.08, 1.02, 1., 1.4, p=.5), start='One evening, one arrow, one heart.', move=['On the trail.', 'I hear them.', 'Downwind.', 'Already there.'], attack=['You are marked.', 'Arrows, fly!', 'Hold still for me.'], q='Straight to the heart!', w='You never saw me.', r='The moth has found you!', kill=['A clean shot.', 'The hunt ends.'], die=['I lost... the trail.'])
hero('HE_MothSeer', lambda t: T(t, 'nicole', elf, 1.05, 1., 1., 1.25, wet=.24, p=.4), start='Come closer, little lights. There is war.', move=['Flutter on.', 'I dreamed this path.', 'Hush now, little one.', 'Yes, that way.'], attack=['Wings, take them.', 'Look into the light.', 'Dust to your eyes.'], q='Swarm around them!', w='My silk will keep you safe.', r='Autumn says: sleep.', kill=['Dream well.', 'The light took you.'], die=['The lamp... goes out.'])
hero('HE_GraveKing', lambda t: T(t, 'george', dead, .95, .78, .88, 1.3, r=1., wh=.1, wet=.12, pre=True), start='I ordered the sun to wait. It obeyed.', move=['We advance.', 'My guard walks.', 'I remember this road.', 'So it shall be.'], attack=['Kneel before me!', 'Take their place in the crypt!', 'By my crown!'], q='Carry your own stone!', w='Rise, my guard!', r='Let the dead march!', kill=['One more for the watch.', 'You are relieved.'], die=['Is it... morning?'])
D = lambda n, r=.94, wh=.12: (lambda: room(peak(press(big(src('demon', n), r), .4), 2600, 3, .8), 'crypt', .08, .7))
hero('HE_Gaoler', None, start=D('DL NOT WELCOME'), move=[D('DL WELCOME'), D('DL DEMON GROWL 1'), D('DL DEMON SNIGGER 2')], attack=[D('DL NOWHERE TO RUN'), D('DL WEAPONS ARE USELESS'), D('DL DEMON FIGHT GRUNT 3')], q=D("DL WAIT THEIR MINE"), w=D('DL SILENCE', .88), r=D('DL TIME IS UP'), kill=[D('DL DEMON SNIGGER 1'), D('DL NOTHING TO FEAR')], die=D('DL DEMON DIES'))
hero('HE_Mourner', lambda t: T(t, 'isabella', dead, .95, .86, .95, 1.3, r=1., wh=.2, wet=.15, pre=True), start='I have wept for all of you already.', move=['Slowly, as to a grave.', 'I hear the bell.', 'We go together.', 'Yes, child.'], attack=['I mourn for you!', 'Listen to them weep.', 'Be still.'], q='Hear my lament!', w='Grave mist, rise.', r='Come. The crypt is calling.', kill=['I will sing for you.', 'Hush now.'], die=['Who will... weep for me?'])
def finish_v(x, tgt, mx):
    x = hp(x, 70); x = x[:n_(mx)]; n = n_(.1); m = max(np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, max(1, len(x) - n), n // 4)); x = x * db(tgt) / m; x = limit(x, -2.5); return fade(x, .002, min(.25, len(x) / SR * .3))
def one(k):
    CUR[0] = k; dsp.seed(sum(map(ord, k))); x = finish_v(R[k](), -15.5 if k.startswith('HE_') else -16.5, 5. if k.startswith('HE_') else 2.6); write_mp3(OUT + k + '.mp3', x, q=6); return k, used.get(k, []), TEXT.get(k), round(len(x) / SR, 2)
def safe(k):
    try: return one(k)
    except Exception as e: return k, ['FEHLER ' + repr(e)], None, 0
if __name__ == '__main__':
    ks = [k for k in R if not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(safe, ks, chunksize=2))
    p = H + '/quellen/stimmen.json'; os.makedirs(H + '/quellen', exist_ok=True); d = json.load(open(p)) if os.path.exists(p) else {}
    for k, u, t, s in res: d[k] = {'quelle': sorted(set(u)), 'text': t, 's': s}
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False); bad = [r for r in res if r[3] == 0]; print(len(res), 'fertig, Fehler:', bad[:8], 'Sekunden', round(sum(r[3] for r in res), 1))
