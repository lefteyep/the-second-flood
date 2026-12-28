"""Ruhiger Boden für Scheibe und Brücken: Steine, Fugen und Goldstriche bleiben, Flecken und harte Kontraste gehen.
Aufruf: python3 boden_malen.py <ordner game/assets/arena> <ausgabeordner>"""
import cv2, numpy as np, sys
Q, Z = sys.argv[1:3]; lin = lambda i: (i.astype(np.float32) / 255) ** 2.2
def weich(a, s):  # große Unschärfe auf verkleinertem Bild
    h, w = a.shape[:2]; k = max(1, int(s // 4)); b = cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b, (0, 0), s / k), (w, h), interpolation=cv2.INTER_LINEAR)
def male(name, m_px, gold=None, rand=None):
    b = cv2.imread(f'{Q}/{name}.webp'); c = lin(b); Y = c @ np.float32([.0722, .7152, .2126]) + 1e-4; L = np.log(Y)
    grob, stein = weich(L, m_px * .9), weich(L, m_px * .12); fein = L - stein; platte = stein - grob
    # Ruß und Braun haben weniger Zeichnung: auf gleiche Stärke bringen
    st = np.sqrt(weich(fein * fein, m_px * .8)); fein *= np.clip(np.median(st) / st, .6, 1.9)
    fein = np.where(fein < 0, -.62 * (1 - np.exp(fein * .62 / .62)), .22 * (1 - np.exp(-fein * .8 / .22))) # Fugen weich gedeckelt, helle Kratzer fast weg
    platte = np.clip(platte * .30, -.16, .13); gr = np.clip((grob - np.median(grob)) * .10, -.07, .07)
    H = .052 * np.exp(fein + platte + gr)
    rgb = np.float32([1.12, 1.0, .95]); n = weich(cv2.resize(np.random.default_rng(3).normal(size=(64, 64)).astype(np.float32), (b.shape[1], b.shape[0]), interpolation=cv2.INTER_CUBIC), m_px * .4); n /= n.std()
    far = H[..., None] * (rgb + np.stack([n * .035, n * 0, -n * .03], -1))
    if rand:  # heller Steinkranz mit dunkler Fuge
        h, w = Y.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(x - w / 2, y - h / 2) / m_px; s = lambda a, e: np.clip((r - a) / (e - a), 0, 1)
        k = s(rand[0], rand[0] + .05); far *= (1 + (rand[2] - 1) * k)[..., None]; far *= (1 - .55 * np.exp(-((r - rand[0]) / .045) ** 2))[..., None]
        w_ = np.arctan2(y - h / 2, x - w / 2) / (2 * np.pi) * rand[3]; f = np.abs(w_ - np.round(w_)) * 2 * np.pi * r / rand[3]; far *= (1 - .5 * k * np.exp(-(f / .03) ** 2))[..., None]
    if gold is not None: far = far * (1 - gold[..., None]) + c * gold[..., None] * np.float32([.6, .85, 1.1])
    o = (np.clip(far, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8); cv2.imwrite(f'{Z}/{name}.webp', o, [cv2.IMWRITE_WEBP_QUALITY, 88]); print(name, o.mean((0, 1)).round(), o.std((0, 1)).round(1))
e = cv2.imread(f'{Q}/disc_e.webp')[..., 2]; g = cv2.resize(e, (4096, 4096), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
male('disc_c', 4096 / 33.06, cv2.dilate(g, np.ones((5, 5))), rand=(14.75, 0, 1.35, 88)); male('arm_c', 4096 / 31)
p = cv2.imread(f'{Q}/disc_p.webp').astype(np.float32); p2 = cv2.imread(f'{Q}/arm_p.webp'); print(p2.shape, p2.mean((0,1)))
for n, a in (('disc_p', p), ('arm_p', p2.astype(np.float32))): # Pfützen kleiner, nur die tiefen Stellen bleiben
    b = np.clip((a / 255 - .30) / .70, 0, 1) * 255; b[..., 0] = a[..., 0]; b[..., 2] = a[..., 2]; cv2.imwrite(f'{Z}/{n}.webp', b.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
