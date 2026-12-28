"""python sauber.py : texels whose baked normal points into the surface (rays that hit a neighbour part) become flat and take the colour of the nearest good texel; works on out/T_Reiter_*.png, keeps *_basis.png"""
import os,shutil,numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt,binary_dilation
for k in 'CON':
    if not os.path.exists(f'out/T_Reiter_{k}_basis.png'): shutil.copy(f'out/T_Reiter_{k}.png',f'out/T_Reiter_{k}_basis.png')
C,O,N=(np.asarray(Image.open(f'out/T_Reiter_{k}_basis.png').convert('RGBA')).copy() for k in 'CON'); bad=N[...,2]<150; nah=binary_dilation(bad,iterations=2); print('bad texels',bad.mean().round(4))
i,j=distance_transform_edt(nah,return_distances=False,return_indices=True); dark=nah&(O[...,0]<90); N[bad]=[128,128,255,255]; C[dark,:3]=C[i,j][dark][:,:3]; O[dark,0]=np.maximum(O[dark,0],np.maximum(O[i,j][dark][:,0],150))
for k,a in zip('CON',(C,O,N)): Image.fromarray(a).save(f'out/T_Reiter_{k}.png',compress_level=3)
