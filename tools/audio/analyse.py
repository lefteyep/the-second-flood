"""Prüfung ohne Ohren: python analyse.py music|sfx [namen...]  -> Bilder in shots/audio, Zahlen auf die Konsole"""
import sys, json, glob, os
from dsp import *
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '../../game/assets/audio/'); S_ = os.path.join(H, '../../shots/audio/')
def spec(x, w=1600, h=360, fmin=30, fmax=18000, nf=4096):
    x = x if x.ndim == 1 else x.mean(1); hop = max(1, len(x) // w); nf = nf if len(x) > 4 * nf else 1024; x = np.pad(x, nf // 2); win = np.hanning(nf); im = np.zeros((h, w)); fr = np.geomspace(fmin, fmax, h)[::-1] * nf / SR
    for i in range(w):
        s = x[i * hop:i * hop + nf]
        if len(s) < nf: break
        F = np.abs(np.fft.rfft(s * win)) / (nf / 4); im[:, i] = np.interp(fr, np.arange(len(F)), F) * np.sqrt(np.maximum(fr, 1) / 20)
    d = np.clip((20 * np.log10(im + 1e-7) + 80) / 75, 0, 1); c = np.stack([np.clip(d * 1.8 - .3, 0, 1), np.clip(d * 2 - 1, 0, 1), np.clip(np.where(d < .5, d * 1.4, 1.4 - d * 1.4 + (d > .9) * (d - .9) * 9), 0, 1)], 2); return (c * 255).astype(np.uint8)
def wave(x, w=1600, h=70):
    x = np.abs(x if x.ndim == 1 else x.mean(1)); n = max(1, len(x) // w); a = x[:n * w].reshape(-1, n).max(1); im = np.full((h, w, 3), 18, np.uint8)
    for i, v in enumerate(a[:w]): k = int(min(1, v) * h / 2); im[h // 2 - k:h // 2 + k + 1, i] = (230, 190, 90)
    return im
def sheet(items, path, w=1600, h=300, cols=1):
    cw = w // cols; ims = []
    for n, x in items:
        im = Image.fromarray(np.vstack([wave(x, cw - 6, 44), spec(x, cw - 6, h)])); ImageDraw.Draw(im).text((4, 2), n, fill=(255, 255, 255)); ims.append(im)
    rows = -(-len(ims) // cols); o = Image.new('RGB', (w, rows * (ims[0].height + 6)))
    for i, im in enumerate(ims): o.paste(im, ((i % cols) * cw, (i // cols) * (im.height + 6)))
    o.save(path, quality=88)
def chroma(x, a, b):
    s = x[n_(a):n_(b)].mean(1); F = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 17)) ; f = np.arange(len(F)) * SR / (1 << 17); w = (f > 110) & (f < 1400); pc = np.round(69 + 12 * np.log2(f[w] / 440)).astype(int) % 12; return np.bincount(pc, (F[w] ** 2), 12) ** .5
NN = 'C C# D Eb E F F# G Ab A Bb B'.split()
def music(names):
    import orch, music as M
    tr = {'final': 2}; P = {'menu': M.prog(['Dm', 'Dm', 'Bb', 'C'] + M.HA + M.HB + M.HA + ['Bb', 'C', 'Dm', 'Dm'], 0), 'battle_1': M.allprog(), 'battle_2': M.allprog(), 'battle_3': M.allprog()}
    items = []; bpm = {'menu': 84, 'final': 132}
    for n in names:
        x = read(A + f'music/{n}.mp3'); items.append((n, x)); pk = 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max()); print(f'{n}: {len(x) / SR:.2f}s LUFS {lufs(x):.1f} TP {pk:.1f} dB, L/R-Korrelation {np.corrcoef(x.T)[0, 1]:.2f}')
        B = [(30, 90), (90, 250), (250, 700), (700, 2000), (2000, 5000), (5000, 15000)]; F = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.arange(len(F)) * SR / len(x); T = F.sum(); print('  Bänder dB', [round(10 * np.log10(F[(f >= a) & (f < b)].sum() / T), 1) for a, b in B])
        st = [round(lufs(x[i:i + 3 * SR]), 0) for i in range(0, len(x) - 3 * SR, 6 * SR)]; print('  Verlauf', st)
        if n in ('victory', 'defeat'): continue
        s = json.load(open(H + '/.cache/log_' + (n.replace('_', '')) + '.json')); L = s['L']; p = .25; m = x.mean(1)
        a, b = n_(p), n_(p) + int(round(L * SR)); d = m[a:a + 2000] - m[b:b + 2000] if b + 2000 <= len(m) else m[a - 2000:a] - m[b - 2000:b]
        j = np.abs(np.diff(m)); print(f'  Naht: Abweichung {np.abs(d).max():.4f}; Sprung am Rand {abs(m[b - 1] - m[a]):.4f} (typisch {j.mean():.4f}, max {j.max():.3f})')
        if n in P:
            ok = 0; bad = []
            for c, bt, du in P[n]:
                t0 = p + bt * s['T']; C_ = chroma(x, t0 + .05, t0 + du * s['T']); pcs = set(orch.CH[c][1]); top = np.argsort(C_)[::-1]; r = sum(C_[q] ** 2 for q in pcs | {orch.CH[c][0]}) / (C_ ** 2).sum(); ok += r > .6; 
                if r <= .6: bad.append((c, int(bt // 4), round(float(r), 2), [NN[q] for q in top[:4]]))
            print(f'  Akkordtreffer {ok}/{len(P[n])}', bad)
    sheet(items, S_ + 'musik.jpg', 1600, 260)
def sfx(names):
    fs = sorted(glob.glob(A + 'sfx/*.mp3')); fs = [f for f in fs if not names or any(os.path.basename(f).startswith(n) for n in names)]; it = []
    for f in fs:
        x = read(f); m = x.mean(1); e = follower(m, .0005, .01); pk = e.max(); on = np.argmax(e > .1 * pk) / SR * 1000; pa = np.argmax(e) / SR * 1000; dec = (np.nonzero(e > .03 * pk)[0][-1]) / SR; F = np.abs(np.fft.rfft(m)) ** 2; fr = np.arange(len(F)) * SR / len(m); cen = (F * fr).sum() / F.sum()
        print(f'{os.path.basename(f)[:-4]:26s} {len(m) / SR:5.2f}s  Einsatz {on:4.0f}ms Spitze {pa:5.0f}ms {20 * np.log10(np.abs(x).max()):5.1f}dB laut {peak_loud(m):5.1f} Ende {dec:4.2f}s Schwerpunkt {cen:5.0f}Hz  >250Hz {100 * F[fr > 250].sum() / F.sum():3.0f}%'); it.append((os.path.basename(f)[:-4], x))
    for k in range(0, len(it), 30): sheet(it[k:k + 30], S_ + f'sfx_{(names or ["alle"])[0]}_{k // 30}.jpg', 1800, 150, 6)
if __name__ == '__main__': (music if sys.argv[1] == 'music' else sfx)(sys.argv[2:])
