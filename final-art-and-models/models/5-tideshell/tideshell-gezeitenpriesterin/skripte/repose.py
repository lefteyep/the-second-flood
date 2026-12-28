"""python repose.py <in.fig> <out.fig> : new movements for a finished figure without baking again."""
import sys,struct,numpy as np,game,kit
b=open(sys.argv[1],'rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); M=kit.bake_clips(game.Moves(game.rig())); assert M.shape[1]==nb and np.isfinite(M).all(),M.shape
S=np.diag([1,-1,1.]); A=M.copy(); A[...,:3]=S@M[...,:3]@S; A[...,3]=M[...,3]*(100,-100,100); open(sys.argv[2],'wb').write(struct.pack('<4sIII',m,nl,nb,len(M))+b[16:len(b)-nf*nb*48]+A.astype('<f4').tobytes()); print('frames',nf,'->',len(M))
