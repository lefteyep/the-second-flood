"""python yausricht.py folder : pulls painted lines back onto the model's own lines (optical flow of the edges, at most 4 px, smooth)."""
import sys, cv2, numpy as np
for b in ('blatt1-koerper', 'blatt2-umhang-schwert', 'blatt3-schraeg-von-oben'):
    f = f'{sys.argv[1]}/{b}'; o, p = cv2.imread(f+'.png'), cv2.imread(f+'-gemalt.png'); m = (cv2.imread(f+'-maske.png', 0) > 127).astype(np.uint8); p = cv2.resize(p, (1672, 941), interpolation=cv2.INTER_LANCZOS4) if p.shape != o.shape else p
    def ed(a, s=1.2): g = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), s).astype(np.float32); return cv2.magnitude(cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1))
    n8 = lambda e: np.clip(np.log1p(e)*40, 0, 255).astype(np.uint8); D = cv2.DISOpticalFlow_create(2); D.setFinestScale(1); Y, X = np.mgrid[:941, :1672].astype(np.float32); M = np.zeros((941, 1672, 2), np.float32); cc = lambda q: np.corrcoef(n8(ed(o))[m > 0], n8(ed(q))[m > 0])[0, 1]; q = p; hist = [cc(q)]
    for it in range(2):
        fl = D.calc(n8(ed(o)), n8(ed(q)), None); l = np.linalg.norm(fl, axis=2, keepdims=True); w = m.astype(np.float32)*(l[..., 0] < 5); s = cv2.GaussianBlur(fl*w[..., None], (0, 0), 5)/np.maximum(cv2.GaussianBlur(w, (0, 0), 5), .05)[..., None]; M2 = M+s; M2 *= np.minimum(1, 4/np.maximum(np.linalg.norm(M2, axis=2, keepdims=True), 1e-3)); q2 = cv2.remap(p, X+M2[..., 0], Y+M2[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if cc(q2) > hist[-1]: M, q = M2, q2; hist.append(cc(q2))
    cv2.imwrite(f+'-gerichtet.png', q); print(b, 'edge agreement', np.round(hist, 3))
