import cv2,os,sys
D='/tmp/g/game/assets/ui/art/'
for n,vn in dict(steelcrown='Human',greentusk='Orc',silentwing='Elf',nightsworn='Undead',tideshell='Tideshell',bronzehorn='Bronzehorn',dunefang='Dunefang').items():
    p=f'/tmp/s2/volk-{n}'+('-h' if n=='steelcrown' else '')+'.png'
    if not os.path.exists(p):print('fehlt',n);continue
    b=cv2.imread(p);r=round(2508*1053/1080);x=(2508-r)//2;o=cv2.resize(b[:,x:x+r],(1756,1800),interpolation=cv2.INTER_AREA)
    cv2.imwrite(D+f'volk_{vn}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,84]);print(vn,os.path.getsize(D+f'volk_{vn}.webp')//1000)
