from PIL import Image; import io,sys
# python3 farbe.py <Name> <hoechstens Bytes>: out/atlas_c.png -> spiel/<Name>_c.webp, nicht groesser als angegeben
n,g=sys.argv[1],int(sys.argv[2]); im=Image.open('out/atlas_c.png').convert('RGB')
for q in range(92,50,-1):
    b=io.BytesIO(); im.save(b,'webp',quality=q,method=6)
    if len(b.getvalue())<=g-4000: break
print(n,q,len(b.getvalue()),g); open(f'spiel/{n}_c.webp','wb').write(b.getvalue())
