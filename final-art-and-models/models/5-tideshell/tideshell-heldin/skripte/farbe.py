"""python farbe.py DIR : shell and sash of T_Iva_C.png towards the colours measured in heldin-final-c.png (shell 197 179 168, sash teal). Keeps the baked picture as C_roh.png"""
import sys, os, shutil, cv2, numpy as np
D = sys.argv[1]; os.path.exists(D+'/C_roh.png') or shutil.copy(D+'/T_Iva_C.png', D+'/C_roh.png')
C = cv2.imread(D+'/C_roh.png', -1); O = cv2.imread(D+'/T_Iva_O.png', -1); c = C[:, :, 2::-1].astype(np.float32); t = C[:, :, 3]; L = c.mean(2)
eye = cv2.dilate((O[:, :, 1] < 34).astype(np.uint8), np.ones((9, 9))) > 0      # eyes are the smoothest thing on her
pale = (t < 25)&(O[:, :, 0] < 70)&(c[..., 0] < 1.45*c[..., 2])&(L > 95)&~eye; teal = t > 128
def fit(m, mu, k_):
    g = (np.array(mu)/255)**2.2/((c[m]/255)**2.2).mean(0); w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]; print('gain', g.round(2)); return ((c/255)**2.2*(1+w*(g-1)*k_)).clip(0, 1)**(1/2.2)*255
c = fit(pale, (190, 173, 164), .9); c = fit(teal, (42, 68, 67), .8); C[:, :, 2::-1] = c.round().astype(np.uint8); cv2.imwrite(D+'/T_Iva_C.png', C)
