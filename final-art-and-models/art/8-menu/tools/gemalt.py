# Schneidet die gemalten Bögen aus ../ergebnis zu: gemalt.py <Zielordner icons>
import cv2,numpy as np,sys,os
import symbole_frei as sf
H=os.path.dirname(os.path.abspath(__file__))+'/../ergebnis/';Z=sys.argv[1]+'/'
B={'07-items':['item_1','item_2','item_3','item_4','item_5','item_6'],'08-shop':['up_Weapon','up_Armor','up_Hero','up_HeroItem','gold','up_RacialOrc'],
'09-abilities-steelcrown':['HE_Captain_W','HE_Captain_E','HE_StormMage_E','HE_StormMage_R','HE_WarPriest_Q','HE_WarPriest_R'],
'10-abilities-greentusk-nightsworn':['HE_BladeDancer_W','HE_BladeDancer_R','HE_Warlord_E','HE_Shaman_R','HE_Gaoler_E','HE_Mourner_E'],
'12-abilities-steelcrown-greentusk':['HE_Captain_Q', 'HE_StormMage_W', 'HE_WarPriest_W', 'HE_Warlord_Q', 'HE_Warlord_R', 'HE_BladeDancer_Q'],
'13-abilities-greentusk-nightsworn':['HE_BladeDancer_E', 'HE_Shaman_Q', 'HE_Shaman_E', 'HE_GraveKing_Q', 'HE_GraveKing_R', 'HE_Gaoler_Q'],
'14-abilities-nightsworn-tideshell-halls-violett':['HE_Gaoler_W', 'HE_Gaoler_R', 'cmd_flut', 'cmd_wall', 'up_TierElf', 'up_TierUndead'],
'24-people-strengths':['up_RacialHuman','up_RacialBronzehorn','up_RacialDunefang','up_RacialTideshell','up_RacialElf','up_RacialUndead'],
'25-commands':['cmd_beute','cmd_lager','cmd_stampede','HE_Mourner_Q','HE_Mourner_W','HE_Warlord_W']}
def raus(c,n):
    f=c.astype(np.float32)/255;l=f.max(2,keepdims=True);f=f*(np.clip(l,1e-3,1)**.84/np.clip(l,1e-3,1)) # etwas heller, die Knöpfe sind klein
    o=cv2.resize(np.clip(f*255,0,255).astype(np.uint8),(232,232),interpolation=cv2.INTER_AREA).astype(np.float32);o+=(o-cv2.GaussianBlur(o,(0,0),.9))*.4
    cv2.imwrite(Z+n+'.webp',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
for b,ns in B.items():
    if not os.path.exists(H+b+'.png'):print('fehlt',b);continue
    a=cv2.imread(H+b+'.png');h,w=a.shape[:2];s=min(w//3,h//2)
    for i,n in enumerate(ns):
        x,y=i%3*w//3,i//2//1*0+(i//3)*h//2;c=a[y:y+h//2,x:x+w//3]
        l=c.max(2).astype(np.float32);m=l>40;m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));ys,xs=np.where(m)
        if len(xs):# Gegenstand auf 90 Prozent bringen
            x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();q=int(min(s,max(max(x1-x0,y1-y0)/.92,s*.72)));cx,cy=(x0+x1)//2,(y0+y1)//2;X=int(np.clip(cx-q//2,0,c.shape[1]-q));Y=int(np.clip(cy-q//2,0,c.shape[0]-q));c=c[Y:Y+q,X:X+q]
        raus(c,n)
if os.path.exists(H+'26-halls.png'):
    a=cv2.imread(H+'26-halls.png');q=a.shape[0]//2
    for i,n in enumerate(['up_TierHuman','up_TierOrc','up_TierBronzehorn','up_TierDunefang']):x,y=i%2*q,i//2*q;raus(a[y+6:y+q-6,x+6:x+q-6],n)
if os.path.exists(H+'11-tideshell-barracks.png'):
    a=cv2.imread(H+'11-tideshell-barracks.png');raus(a[60:1210,150:1150][:, :][0:1150],'up_TierTideshell') if 0 else raus(a[50:1204,50:1204],'up_TierTideshell')
# Zweite Reihe: 24 Fähigkeiten der drei neuen Völker, Bögen 2x2 in ../../symbole/ergebnis, Reihenfolge Q W / E R
N=sys.argv[2]+'/' if len(sys.argv)>2 else None
for b in('tideshell-iva','tideshell-anchor','bronzehorn-tarek','bronzehorn-nara','dunefang-rauk','dunefang-hekka')if N else():
    a=cv2.imread(H+'../../symbole/ergebnis/'+b+'.png');q=a.shape[0]//2;Z,alt=N,Z
    for i,k in enumerate('QWER'):x,y=i%2*q,i//2*q;raus(a[y+6:y+q-6,x+6:x+q-6],'HE_'+b.split('-')[1].capitalize()+'_'+k)
    Z=alt
for n,k in(('HE_Nara_R',1),):
    if N and os.path.exists(H+'15-musk-ox-fix.png'):a=cv2.imread(H+'15-musk-ox-fix.png');q=min(a.shape[0],a.shape[1]//2);Z,alt=N,Z;w=a.shape[1]//2;y=(a.shape[0]-q)//2;raus(a[y+6:y+q-6,k*w+6:k*w+q-6],n);Z=alt
if N and os.path.exists(H+'16-musk-ox-call.png'):a=cv2.imread(H+'16-musk-ox-call.png');Z,alt=N,Z;h=a.shape[0];a=a[int(h*.07):int(h*.89),int(h*.03):int(h*.85)];a=cv2.LUT(a,np.array([255*(i/255)**.8 for i in range(256)],np.uint8));raus(a,'HE_Tarek_W');Z=alt
for b,n in(('03-crest-bronzehorn','emblem_Bronzehorn'),('04-crest-tideshell','emblem_Tideshell'),('05-crest-dunefang','emblem_Dunefang'),('06-crest-nightsworn','emblem_Undead')):
    f,al=sf.frei(cv2.imread(H+b+'.png').astype(np.float32));ys,xs=np.where(al>.3);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;f,al=f[y0:y1,x0:x1],al[y0:y1,x0:x1]
    for S,name in((640,n+'_gross'),(256,n)):
        s=S*.98/max(al.shape);w,h=round(al.shape[1]*s),round(al.shape[0]*s);p=cv2.resize(f*al[...,None],(w,h),interpolation=cv2.INTER_AREA);q=cv2.resize(al,(w,h),interpolation=cv2.INTER_AREA);o=np.zeros((S,S,4),np.uint8);X,Y=(S-w)//2,(S-h)//2
        o[Y:Y+h,X:X+w]=np.dstack([np.clip(p/np.maximum(q[...,None],.02),0,255),q*255]);cv2.imwrite(Z+name+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,90])
# Fähigkeiten von Haldor, Batur, Varga: Bögen 33 bis 35, 2x2, Q W / E R
for b in('33-abilities-haldor','34-abilities-batur','35-abilities-varga')if N else():
    if not os.path.exists(H+b+'.png'):print('fehlt',b);continue
    a=cv2.imread(H+b+'.png');q=a.shape[0]//2;Z,alt=N,Z
    for i,k in enumerate('QWER'):x,y=i%2*q,i//2*q;r={'HE_Batur_E':36,'HE_Batur_W':50,'HE_Batur_R':40,'HE_Haldor_Q':14}.get('HE_'+b.split('-')[2].capitalize()+'_'+k,6);raus(a[y+r:y+q-r,x+r:x+q-r],'HE_'+b.split('-')[2].capitalize()+'_'+k)
    Z=alt
