from PIL import Image
S=Image.open('/mnt/project-files/footmen/bilder/v2/untote-modellblatt.jpg').convert('RGB');o=Image.new('RGB',(1860,1960))
for i,(v,c) in enumerate((('blattv',333),('blatts',890),('blatth',1470))):
    im=Image.open(f'/root/un/out/GraveGuard_{v}.png').convert('RGB').resize((980,980));o.paste(im.crop((180,0,800,980)),(i*620,980));o.paste(S.crop((c-302,30,c+302,985)).resize((620,980)),(i*620,0))
o.save('/tmp/v.png')
