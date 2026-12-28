NOREF=1 SC=2.6 SPP=20 python3 zeig.py n1.jpg q,f - 10,150,240,200 2>&1|tail -1
NOREF=1 SC=2 SPP=20 python3 zeig.py n2.jpg f,b - 0,270,300,260 2>&1|tail -1
NOREF=1 SC=2 SPP=20 python3 zeig.py n3.jpg f,q - 0,540,340,440 2>&1|tail -1
NOREF=1 SC=2 SPP=20 python3 zeig.py n4.jpg f,l,r - -170,250,200,320 2>&1|tail -1
