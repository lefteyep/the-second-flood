import numpy as np,sys;from PIL import Image
d=np.load(f'aus/{sys.argv[1]}_spiel_tex.npz');C=d['C'][::-1];H=int(sys.argv[2]) if len(sys.argv)>2 else 560
C=C[-H-128:-128]; Image.fromarray(np.vstack([C[...,:3],np.repeat(C[...,3:],3,2)])).save('/tmp/tx.png')
