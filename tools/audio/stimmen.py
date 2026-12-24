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
       'human': ('zombie-skeleton-monster-voice-effects', None), 'bear': ('bear-growls', None), 'breath': ('ghost-breath', None), 'crack': ('35-wooden-crackshitsdestructions', None), 'growl': ('growl', None), 'bones': ('skeletonsfxshortpack', None),
       'vn': ('voice-clip-packs-for-visual-novels-and-rpgs', 'cicifyre'), 'scribe': ('rts-commands-2', 'Scribe'), 'dragon1': ('dragon-like-narration-10', 'Nik. ROD'), 'dragon2': ('dragon-like-narration-20', 'Nik. ROD'), 'od': ('voice-acting-sketch-open-dungeons', 'eugeneloza'), 'mad': ('voices-of-madness', 'eugeneloza')}
ZUSATZ = os.environ.get('ZUSATZ', os.path.expanduser('~/src'))  # einzeln geladene Dateien und ausgepackte Archive
used = {}
WEITERE = {'scribe': 'rts/rts2.mp3', 'dragon1': 'rts/dragon1.mp3', 'dragon2': 'rts/dragon2.mp3'}
@functools.lru_cache(None)
def find(k, name):
    g = sorted((f for f in glob.glob(f'{OGA}/*/{glob.escape(SRC[k][0])}/**/*', recursive=True) if os.path.basename(f).rsplit('.', 1)[0].lower() == name.lower() and f.rsplit('.', 1)[-1].lower() in ('wav', 'flac', 'ogg', 'mp3')), key=lambda f: ('wav flac ogg mp3'.split().index(f.rsplit('.', 1)[-1].lower()), f))
    if k in WEITERE: g = [f'{ZUSATZ}/{WEITERE[k]}']
    if k == 'od': g = sorted(glob.glob(f'{ZUSATZ}/od_*/**/{glob.escape(name)}.ogg', recursive=True))
    if not g: raise FileNotFoundError(k + ' ' + name)
    return g[0]
def src(k, name, i=None):
    """Aufnahme laden; i: i-tes Stück einer Datei mit mehreren Rufen"""
    f = find(k, name); x = read(f).mean(1); used.setdefault(CUR[0], []).append(f'{SRC[k][0]}/{os.path.basename(f)}')
    if i is not None: s = split(x); x = s[i % len(s)]
    return trim(x)
def ruhig(x):
    """Raumrauschen der Heimaufnahmen dämpfen"""
    n, h = 2048, 512; W = np.hanning(n); y = np.pad(x, (n, 2 * n)); fr = np.stack([y[i:i + n] * W for i in range(0, len(y) - n, h)]); Z = np.fft.rfft(fr); A = abs(Z); N = np.percentile(A[A.sum(1) > 1e-6], 12, axis=0); g = np.clip(1 - 2.2 * N / (A + 1e-12), .12, 1); g = np.apply_along_axis(lambda v: np.convolve(v, np.ones(5) / 5, 'same'), 1, g)
    o = np.zeros(len(y)); fr = np.fft.irfft(Z * g, n) * W
    for i, f in enumerate(fr): o[i * h:i * h + n] += f / 1.5
    return o[n:n + len(x)]
def A(k, name, i=None, t=None, v=1., n=True):
    """Schauspieler-Aufnahme: i Satzteil oder (von, bis), t Zeitfenster in Sekunden, v Sprechtempo"""
    f = find(k, name); x = read(f).mean(1); used.setdefault(CUR[0], []).append(f'{SRC[k][0]}/{os.path.basename(f)}')
    if t: x = x[n_(t[0]):n_(t[1])]
    y = ruhig(x) if n else x
    if i is not None:  # Schnitt an der Rohaufnahme, damit die Zählung nicht vom Entrauschen abhängt
        a, b = i if isinstance(i, tuple) else (i, i); e = follower(x, .004, .05); on = e > db(-30) * e.max(); idx = np.flatnonzero(np.diff(np.concatenate([[0], on, [0]]))); seg = []
        for p, q in idx.reshape(-1, 2):
            if seg and p - seg[-1][1] < .16 * SR: seg[-1][1] = q
            else: seg.append([p, q])
        seg = [z for z in seg if z[1] - z[0] > .18 * SR]; y = y[max(0, seg[a][0] - 500):seg[b][1] + 3000]
    x = trim(y); return world(x, speed=v) if v != 1 else x
def an(x, ref):
    """Computerstimme an die Klangfarbe einer Schauspielerin angleichen (grobes Spektrum, höchstens 6 dB)"""
    def lt(y):
        f = np.stack([abs(np.fft.rfft(y[i:i + 4096] * np.hanning(4096))) ** 2 for i in range(0, max(1, len(y) - 4096), 2048)]).mean(0); q = np.geomspace(120, 9000, 22); return q, np.array([10 * np.log10(f[(np.fft.rfftfreq(4096, 1 / SR) > a / 1.2) & (np.fft.rfftfreq(4096, 1 / SR) < a * 1.2)].mean() + 1e-12) for a in q])
    q, a = lt(np.pad(x, (0, 5000))); _, b = lt(np.pad(ref, (0, 5000))); d = b - a; d = np.clip(d - np.median(d), -6, 6); Z = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(Z * db(np.interp(fr, q, d)), len(x))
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
SC = lambda a, b, ch, **o: (lambda: ch(A('scribe', 'rts voice2', t=(a, b)), **o))
group('ack_human', [SC(47.9, 48.8, human, p=.5), SC(49.9, 50.8, human, p=.5), SC(53.9, 55.2, human, p=.5), SC(63.9, 65.4, human, p=.5), SC(127.9, 129.5, human, p=.5), SC(133.9, 135.4, human, p=.5), SC(125.9, 127.6, human, p=.5)])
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
VN = lambda n, ch, **o: (lambda: ch(A('vn', n), **o))
group('ack_elf', [VN('alright', elf, r=.96), VN('okay_normal', elf, r=.96), SC(195.9, 197.2, elf, r=.98), SC(185.9, 186.8, elf, r=.98)] )
# ================= Untote
OD = lambda n, ch, i=None, t=None, v=1., **o: (lambda: ch(A('od', n, i, t, v), **o))
def bones(x, k, g=.5):
    c = [src('crack', f'crack{j:02d}.mp3') for j in (k, k % 10 + 1, (k + 4) % 10 + 1)]; o = np.zeros(max(len(x), n_(1.2)) + n_(.2)); o[:len(x)] += norm(x); r = np.random.default_rng(k); t = .12
    for y in c * 2:
        y = norm(rs(y, r.uniform(1.1, 1.7))) * g * r.uniform(.4, 1); a = n_(t); y = y[:len(o) - a]; o[a:a + len(y)] += y; t += r.uniform(.05, .17)
    return o
group('attack_undead', [L('human', 'humanYell1', dead, r=.78), L('human', 'humanYell2', dead, r=.78), L('human', 'humanYell5', dead, r=.8), L('yell', '3yell10', dead, r=.76, wh=.5), L('yell', '2yell9', dead, r=.76, wh=.55), L('zombie', 'ZombieMoans - Track 7 - ZombieMoan3', dead, r=.95, wh=.3), OD('OD_voice_keeper(groan)_wereunderatack3', dead, r=1., wh=.12, wet=.14), OD('OD_voice_keeper(groan)_allydefeated3', dead, i=1, r=.94, wh=.25), OD('OD_voice_keeper(groan)_wereunderatack2v1', dead, r=1., wh=.12, wet=.14)])
group('hurt_undead', [(lambda k=k, n=n: bones(dead(src('death', n), .8, .6), k, .7)) for k, n in ((1, '1'), (3, '3'), (5, '5'), (7, '11'))])
group('die_undead', [(lambda k=k, a=a: bones(dead(src(*a), .8, .55, .28), k, .8)) for k, a in ((2, ('hurt', '1')), (4, ('hurt', '7')), (6, ('hurt', '15')), (8, ('zombie', 'ZombieMoans - Track 5 - ZombieMoan1')), (9, ('zombie', 'ZombieMoans - Track 6 - ZombieMoan2')), (10, ('yell', 'yell3')))])
group('ack_undead', [OD('OD_voice_keeper(groan)_greeting1', dead, r=1., wh=.12, wet=.14), OD('OD_voice_keeper(groan)_creaturenew3', dead, r=1., wh=.12, wet=.14, v=1.15), OD('OD_voice_keeper(groan)_enemydefeated3', dead, r=1., wh=.12, wet=.14, v=1.2), OD('OD_voice_keeper(groan)_wereunderatack2v2', dead, r=1., wh=.12, wet=.14), OD('OD_voice_snake_creaturenew3v2(#LIP)', dead, r=.88, wh=.12, wet=.14, v=1.5), L('zombie', 'ZombieMoans - Track 7 - ZombieMoan3', dead, r=.95, wh=.3)])
# ================= Helden: start, move, attack, Q, W, R, kill, die
def REF(): return np.concatenate([read(find('vn', n)).mean(1) for n in ('i_really_dont_wanna_talk_right_now1', 'how_are_you_feeling_today', 'im_fine_thank_you')])
def TA(text, v, chain, speed, f0, form, ex, **o): return lambda: chain(an(world(say(text, v, speed), f0, form, ex), REF()), **o)
def CI(n, typ, ch, f0=1., form=1., **o): return lambda: ch(world(femsrc(n, typ), f0, form), **o)
def hero(h, mk, **g):
    for k, v in g.items(): group(f'{h}_{k}', [x if callable(x) else mk(x) for x in ([v] if isinstance(v, str) or callable(v) else v)])
hero('HE_Captain', lambda t: TA(t, 'emma', human, 1.12, 1.12, 1., 1.5, p=.8), start='Falcon guard! The morning is ours to end.', move=['Forward.', 'With me!', 'Keep the line.', 'I see it.'], attack=[CI(f'attack{i}', 2, human, .95, .98, p=.7) for i in (1, 2, 3)], q=CI('jump2', 2, human, .95, .98, p=.7), w='To me! Every one of you!', r='Falcon storm!', kill=[VN('goodbye', human, p=.6), VN('small_single_laugh', human, p=.6)], die=L('femhurt', 'female_hurt_grunts_groans_1', human, i=1))
MG = lambda n, r=.98: (lambda: human(A('steam', n, n=False), r, p=.5))
CH = lambda n, a, b: (lambda: rehall(room(press(big(A('mad', n, t=(a, b)), .97), .8), 'grove', .3, .8), .3))
hero('HE_StormMage', None, start=MG('PlayerMinion_Boss_002'), move=[MG('PlayerMinion_Use_003'), MG('PlayerMinion_Use_002'), MG('PlayerMinion_Pickup_003'), MG('PlayerMinion_Pickup_002')], attack=[MG('PlayerMinion_Boss_001'), MG('PlayerMinion_Running_001'), MG('PlayerMinion_Use_001')], q=CH('b3-excited', 0, 1.6), w=CH('b5-excited', .1, 2.), r=CH('b1-menacing', 0, 3.2), kill=[MG('PlayerMinion_Die_001'), MG('PlayerMinion_Damage_001')], die=MG('PlayerMinion_Die_002'))
PR = lambda n, i=None, t=None, v=1.06: (lambda: human(world(A('od', 'OD_voice_hero_' + n, i, t, v), .92, .95), 1., p=.6))
hero('HE_WarPriest', None, start=PR('greeting4', 1), move=[PR('objectivenew2'), PR('creaturenew2'), PR('greeting2', v=1.2), PR('greeting7')], attack=[PR('enemydefeated1(#POP)', v=1.15), PR('wereunderattack4'), L('adv', 'attackbig1', human, r=.93)], q=PR('creaturebed3'), w=L('adv', 'attackbig3', human, r=.93), r=PR('victory7(#POP)', 1), kill=[PR('creaturedied3'), PR('enemydefeated2')], die=L('adv', 'death1', human, r=.94))
O = lambda n, r=.93, g=.22, i=None: (lambda: orc(src('orc', n, i), r, g, None, .7))
hero('HE_Warlord', None, start=O('THE VICTORY IS OURS'), move=[lambda: orc(src('proto', 'acknowledge_03'), .74, .5), O('ORC GROWL 2'), lambda: orc(src('proto', 'selected_01'), .74, .5), lambda: orc(src('proto', 'work_complete'), .74, .5)], attack=[O('LEAVE NO SURVIVORS'), O('DIE'), O('KEEP CHARGING')], q=O('ORC GRUNT 3'), w=lambda: orc(src('yell', 'yell10'), .72, .6, src('troll', 'troll-roars_0', 0)), r=lambda: orc(src('yell', '3yell9'), .7, .6, src('troll', 'troll-roars_0', 2)), kill=[O('I EXPECTED BETTER'), O('IS THAT ALL YOU HAVE'), O('ORC LAUGH')], die=O('ORC DIES', i=2))
hero('HE_BladeDancer', lambda t: T(t, 'kore', orcin, 1.1, 1.1, 1.05, 1.45), start='Two blades. No shadow. Come and look for me.', move=['Quick feet.', 'Going.', 'Watch my blades.', 'Closer.'], attack=[CI(f'attack{i}', 1, orcin, .9, .96) for i in (1, 2, 3)], q=CI('jump1', 1, orcin, .9, .96), w='Which one is me?', r='A thousand cuts!', kill=[VN('see_you_later', orcin), VN('laugh', orcin)], die=lambda: orcin(src('femhurt', 'female_hurt_grunts_groans_1', 3)))
UR = lambda n, i=None, t=None, r=1.03, g=.3: (lambda: orc(world(A('orc', n, i, t, n=False), 1., 1.05), r, g, None, .6))
hero('HE_Shaman', None, start=UR('BATTLE HAS JUST BEGUN'), move=[UR('ORCS WAIT', (1, 2)), UR('orcs we march', 1), UR('ORC GROWL'), UR('KEEP CHARGING')], attack=[UR('LOOK AT THE HUMAS RUN AWAY', 1), UR('LEAVE NO SURVIVORS'), UR('ORC FIGHT 2')], q=UR('ORC GRUNT 4'), w=lambda: orc(src('yell', '3yell2'), .84, .5), r=UR('LOOK AT THE HUMAS RUN AWAY', t=(5.4, 9.3)), kill=[UR('MERCY IS FOR THE WEAK'), UR('ORC GRUNT 5')], die=UR('TOMORROW IS A NEW DAY'))
W_ = lambda n, i=None, t=None, v=1.15: (lambda: elf(peak(A('od', 'OD_voice_keeper(neutral)_' + n, i, t, v), 180, 2, .8), r=.96, p=.8, wet=.12))
hero('HE_Warden', None, start=W_('enemydefeated2'), move=[W_('greeting1'), W_('creaturenew3'), W_('allydefeated3', 1), W_('weareunderattack2', v=1.)], attack=[W_('weareunderattack3'), W_('allydefeated4', v=1.3), L('yell', '1yell12', elf, r=.86)], q=L('yell', 'yell12', elf, r=.84), w=W_('victory1', v=1.), r=lambda: elf(src('yell', 'yell10'), r=.8), kill=[W_('creaturedied2'), W_('victory2', v=1.3)], die=W_('defeat2', v=1.1))
for i, t in enumerate(('Yes.', 'As you wish.', 'Quietly.')): R[f'ack_elf_{5 + i}'] = TA(t, 'alice', elf, .92, 1.02, 1., 1.1, p=.3)
hero('HE_Huntress', lambda t: TA(t, 'alice', elf, .92, 1.08, 1., 1.15, p=.35), start='One evening, one arrow, one heart.', move=['I see the trail.', 'I hear them.', 'Without a sound.', 'I am already there.'], attack=[CI(f'attack{i}', 1, elf, .97) for i in (1, 2, 3)], q=CI('jump3', 1, elf, .97), w='You never saw me.', r='The dusk has found you.', kill=[VN('goodbye', elf), 'Be still now.'], die=L('femhurt', 'female_hurt_grunts_groans_1', elf, i=5))
hero('HE_MothSeer', lambda t: TA(t, 'nicole', elf, .92, 1.04, 1., 1.1, wet=.24, p=.3), start='Come closer. The evening is long.', move=['Follow me.', 'I dreamed this path.', 'Hush now.', 'That way.'], attack=[CI(f'attack{i}', 0, elf, .88, .97, wet=.24) for i in (1, 2, 3)], q=CI('curse', 0, elf, .88, .97, wet=.24), w='I will keep you safe.', r='Autumn says: sleep.', kill=[VN('03-goodbye', elf, wet=.24), 'Sleep now.'], die=L('femhurt', 'female_hurt_grunts_groans_1', elf, i=6, wet=.24))
DR = lambda k, i=None, t=None, v=1.12: (lambda: room(peak(press(big(A(k, 'DragonNarration', i, t, v), 1.), .5), 2400, 3, .8), 'crypt', .1, .8))
hero('HE_GraveKing', None, start=DR('dragon1', 4), move=[DR('dragon2', 13), DR('dragon1', 9), DR('dragon2', 2), DR('dragon2', 8)], attack=[DR('dragon2', 0, v=1.25), DR('dragon2', 11, v=1.25), DR('dragon2', 9)], q=DR('dragon2', 18), w=DR('dragon1', 5, v=1.2), r=DR('dragon2', 14, v=1.15), kill=[DR('dragon1', 6, v=1.2), DR('dragon2', 5, v=1.2)], die=DR('dragon2', 16))
def kehle(x, bruch=.3):
    """Durchtrennte Kehle: Stimme setzt kurz aus, Luft entweicht daneben, feuchtes Gurgeln darunter"""
    x = norm(x); n = len(x); r = np.random.default_rng(n % 991); e = follower(x, .01, .09); e /= e.max() + 1e-9
    w = lp(r.standard_normal(n), 7); w /= w.std() + 1e-9; am = 1 - bruch * np.clip(w - .55, 0, 1); f = 23 * (1 + .3 * w); am *= 1 - .2 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    luft = lp(hp(r.standard_normal(n), 900), 5200); luft /= abs(luft).max(); return sat(norm(x * am + luft * e * .05) * 1.3, 1.2)
D = lambda n, r=.93, v=.98: (lambda: room(peak(press(kehle(world(big(src('demon', n), r), .84, 1., .9, .03, v)), .4), 2600, 4, .8), 'crypt', .05, .7))
hero('HE_Gaoler', None, start=D('DL NOT WELCOME'), move=[D('DL WELCOME'), D('DL DEMON GROWL 1'), D('DL DEMON SNIGGER 2')], attack=[D('DL NOWHERE TO RUN'), D('DL WEAPONS ARE USELESS'), D('DL DEMON FIGHT GRUNT 3')], q=D("DL WAIT THEIR MINE"), w=D('DL SILENCE'), r=D('DL TIME IS UP'), kill=[D('DL DEMON SNIGGER 1'), D('DL NOTHING TO FEAR')], die=D('DL DEMON DIES'))
SK = lambda n, i=None, t=None, v=1.22, wh=.05: (lambda: dead(world(A('od', 'OD_voice_snake_' + n, i, t, v), 1.14, 1.12, 1.1), r=1., wh=wh, wet=.11, pre=True))
hero('HE_Mourner', None, start=SK('creaturedied4'), move=[SK('creaturedied5'), SK('creaturenew3v2(#LIP)', v=1.5), SK('enemydefeated2'), SK('objectivemet3')], attack=[SK('allydefeated2', 2, v=1.45), SK('enemydefeated4', (0, 1), v=1.5), SK('defeat1', 1)], q=SK('allydefeated2', 0), w=SK('greeting2', 0, wh=.35), r=SK('victory1v3', v=1.), kill=[SK('enemydefeated3'), SK('defeat1', 0)], die=SK('defeat4', 0, v=1.))
LEISE = ('ack_elf', 'attack_elf', 'HE_Huntress', 'HE_MothSeer', 'HE_Warden')  # Silentwing: ruhig, leise, ernst
def finish_v(x, tgt, mx):
    x = hp(x, 70); x = x[:n_(mx)]; n = n_(.1); m = max(np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, max(1, len(x) - n), n // 4)); x = x * db(tgt) / m; x = limit(x, -2.5); return fade(x, .002, min(.25, len(x) / SR * .3))
def one(k):
    CUR[0] = k; dsp.seed(sum(map(ord, k))); x = finish_v(R[k](), (-15.5 if k.startswith('HE_') else -16.5) - 2.5 * k.startswith(LEISE), 5. if k.startswith('HE_') else 2.6); write_mp3(OUT + k + '.mp3', x, q=6); return k, used.get(k, []), TEXT.get(k), round(len(x) / SR, 2)
def safe(k):
    try: return one(k)
    except Exception as e: return k, ['FEHLER ' + repr(e)], None, 0
def lauf():
    ks = [k for k in R if not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(safe, ks, chunksize=2))
    p = H + '/quellen/stimmen.json'; os.makedirs(H + '/quellen', exist_ok=True); d = json.load(open(p)) if os.path.exists(p) else {}
    for k, u, t, s in res: d[k] = {'quelle': sorted(set(u)), 'text': t, 's': s}
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False); bad = [r for r in res if r[3] == 0]; print(len(res), 'fertig, Fehler:', bad[:8], 'Sekunden', round(sum(r[3] for r in res), 1))
if __name__ == '__main__': lauf()
