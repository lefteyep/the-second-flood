"""python punkte.py [name...] : sheet above, model below, Paulo's points ticked -> /root/w/t/p_<name>.jpg"""
import sys; from PIL import Image, ImageDraw, ImageFont; import blick
F = lambda s, b=0: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
P = dict(wolf=('Goldwolf', ['Jochbögen breiter, Ober- und Unterkiefer tiefer', 'Schnauze gut ein Viertel kürzer', 'Maul 21° offen statt weit aufgerissen', 'Wache, bernsteinfarbene Augen unter dunkler Braue', 'Dichte Unterwolle, lange Büschel an Hals und Schultern', 'Buschiger Schwanz, kräftige Pfoten und Beine', 'Schal vierfach gewickelt, weiche Falten', 'Brust und Schultern massiver']),
 hyaene=('Hyäne mit Maulkorb', ['Fleckenränder ausgefranst, Farbe sitzt im Haar selbst', 'Gesicht und Pfoten dunkler', 'Riemen dicker, Maulkorb liegt eng an', 'Schulterhörner größer und dicht am Körper', 'Ohren runder und breiter', 'Nackenmähne dichter und struppiger bis über die Schulter', 'Brust und Schultern massiver']),
 mastodon=('Kriegsmastodon', ['Stoßzähne erst weit nach außen, dann tief, dann nach innen und oben', 'Metallbänder breiter, dicker, mit Nieten', 'Stirnplatte größer, mit Rand, V und Dellen', 'Rüssel mit tieferen Querfalten', 'Wangen voller, mit dichtem Fell', 'Lange, spitze Zotteln an Brust, Flanken und Beinen', 'Brustkorb und Schultern massiver']))
def karte(n):
    t, L = P[n]; b = blick.bild(n); W = max(b.width, 2300); r = -(-len(L)//2); o = Image.new('RGB', (W, 110+b.height+50+r*52+30), blick.BG); d = ImageDraw.Draw(o); d.text((30, 26), t, font=F(46, 1), fill=(255, 255, 255)); d.text((30+d.textlength(t, font=F(46, 1))+40, 42), 'oben „Painting“, unten „3D model“: Seite, vorne, hinten, Spielkamera', font=F(28), fill=(225, 225, 225)); o.paste(b, (0, 100)); y = 100+b.height+20
    for i, s in enumerate(L): x = 40+(i//r)*W//2; yy = y+(i % r)*52; d.line([(x, yy+18), (x+10, yy+30), (x+32, yy+4)], fill=(255, 200, 60), width=6); d.text((x+50, yy), s, font=F(30), fill=(250, 250, 250))
    o.save(f'p_{n}.jpg', quality=90); print(o.size)
for n in sys.argv[1:] or P: karte(n)
