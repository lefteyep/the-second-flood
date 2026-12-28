import numpy as np,cv2
P=np.load('platten.npz'); Z=P['zeit']; r=[]
for t in (.6,2,4,7,12,24):
    k=int(np.abs(Z-t).argmin()); a,n=P['AG'][k],P['NA'][k]; g=np.exp(-a/ (.9)); im=cv2.applyColorMap((g*255).astype(np.uint8),cv2.COLORMAP_INFERNO); im[~n]=(60,60,60); r.append(cv2.resize(im,(520,520),interpolation=cv2.INTER_AREA))
cv2.imwrite('schau.jpg',np.vstack([np.hstack(r[:3]),np.hstack(r[3:])]))

k=int(np.abs(Z-5).argmin()); a=P['AG'][k]; cv2.imwrite('nah.png',cv2.applyColorMap((np.exp(-a/.9)*255).astype(np.uint8),cv2.COLORMAP_INFERNO))
