import struct,json,numpy as np,cv2
b=open('kruste.bin','rb').read(); n=struct.unpack('<I',b[:4])[0]; J=json.loads(b[4:4+n]); o=4+n; E=[];I=[]
for x in J['n']:
    im=cv2.imdecode(np.frombuffer(b[o:o+x],np.uint8),0)[:J['m']].astype(np.float32)/255; o+=x; im=cv2.resize(im,(384,384),interpolation=cv2.INTER_AREA); I.append(im); E.append((im**4).mean())
E=np.array(E)*1000; print(np.round(E,1))
print('Mitte alt',np.round([(((I[k]+I[k+1])/2)**4).mean()*1000 for k in range(43)],1))
t=json.load(open('strom.json')); print(t['k'],t['k0'],np.round(1.6*(np.exp(np.arange(44)/t['k'])-1),2))
