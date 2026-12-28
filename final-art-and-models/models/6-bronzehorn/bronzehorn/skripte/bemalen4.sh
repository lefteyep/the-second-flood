cd /root/w
# ru5b = ru5 with folded cloth given its own room in the sheet: python3 uvfrei.py neu/ru5.glb neu/ru5b.glb 975 1505 2050 2560
# oxl = oxo with curled mane locks: python3 locke.py neu/oxo.glb neu/oxl.glb
(python3 bemalt.py neu/ax8.glb neu/ax9.glb axttraeger out_axt; FREI=1 NAH=61 python3 bemalt.py neu/ru5b.glb neu/ru7.glb bernsteinruferin out_ruf) >/tmp/a1.log 2>&1 &
(HAARF=1.04,1,.97 python3 bemalt.py neu/bo5.glb neu/bo6.glb bogenschuetze out_bog) >/tmp/a2.log 2>&1 &
(python3 bemalt.py neu/he13.glb neu/he14.glb heldin-allein out_heldin && python3 reiter_glb.py neu/oxl.glb neu/he14.glb neu/hox17.glb 1536 heldin_spiel && python3 bemalt.py neu/hox17.glb neu/hox18.glb heldin-auf-ochse ox) >/tmp/a3.log 2>&1 &
wait; grep -h "Error\|glb \|mane" /tmp/a[123].log
