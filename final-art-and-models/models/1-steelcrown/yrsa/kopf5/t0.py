from basis import *
o=old(0); d=dict(parts=['skin','eyes'],tex=dict(C=G+'T_YrsaKopf_C_2048.png',N=G+'T_YrsaKopf_N_2048.png',O=G+'T_YrsaKopf_O_2048.png'))
for n in('skin','eyes'): P,N,U,J,W,F=o[n]; d.update({n+'_P':P,n+'_N':N,n+'_UV':U,n+'_F':F}); print(n,P.min(0),P.max(0),len(F))
np.savez('h0.npz',**d)
