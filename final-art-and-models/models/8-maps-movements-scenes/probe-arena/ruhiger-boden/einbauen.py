"""Ruhiger Boden mit kühl-warmem Verlauf. Aufruf: python3 einbauen.py <spielordner>   (zweimal starten schadet nicht)"""
import shutil, sys, pathlib
H = pathlib.Path(__file__).parent; S = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.'); A = S / 'game/js/render/arena/arena-modul.js'; t = A.read_text()
NEU = (('vec3(.84,.95,1.12),vec3(1.13,.975,.82)', 'vec3(.88,.96,1.09),vec3(1.10,.98,.86)'), ('vec3(.11,.16,.23),smoothstep(.30,.55,w_)', 'vec3(.15,.19,.24),smoothstep(.30,.55,w_)'), ('normalScale.set(.6, .6); MAT.boden_disc', 'normalScale.set(.42, .42); MAT.boden_disc'))  # Fassung 1 (dunkler, Stand 18 und 19) auf Fassung 2 (heller) heben
if 'uZug_' in t:
    for a, b in NEU:
        if t.count(a) == 1: t = t.replace(a, b)
        elif t.count(b) != 1: sys.exit(f'Stelle nicht gefunden: {a}')
    A.write_text(t); print('war schon eingebaut, auf Fassung 2 gehoben, Bilder erneuert')
else:
    def r(a, b, n=1):
        global t
        if t.count(a) != n: sys.exit(f'{t.count(a)} statt {n} Treffer: {a[:90]}')
        t = t.replace(a, b)
    # 1. Verlauf nach Weltrichtung (die Spielkamera dreht sich nie): links kühl, rechts warm. Nur Malnehmen, kein Bildzugriff
    r("${FOG}`);\n    if (o.natur)", "${o.zug ? 'float uZug_=smoothstep(-17.,17.,vW.x-vW.z*.18); gl_FragColor.rgb*=mix(vec3(1.),mix(vec3(.88,.96,1.09),vec3(1.10,.98,.86),uZug_),1.-smoothstep(26.,45.,length(vW.xz)));' : ''}\n        ${FOG}`);\n    if (o.natur)")
    r("n === 'disc' ? { glow: T.gl_disc, emi: T.disc_e, nass: T.disc_p } : { glow: T['gl_' + a],", "n === 'disc' ? { zug: 1, glow: T.gl_disc, emi: T.disc_e, nass: T.disc_p } : { zug: n === 'arm', glow: T['gl_' + a],")
    # 2. Pfützen auf Scheibe und Brücken: dunkler Himmel statt heller Wolken
    r("mix(mix(vec3(.05,.09,.16),vec3(.30,.44,.66),smoothstep(.30,.50,w_)),vec3(1.45,1.25,1.02),smoothstep(.55,.72,w_))", "mix(mix(vec3(.03,.055,.09),vec3(.15,.19,.24),smoothstep(.30,.55,w_)),vec3(.36,.34,.32),smoothstep(.56,.80,w_))")
    r("mix(mix(roughnessFactor,.42,pw),.07+.8*pfo,pf)", "mix(mix(roughnessFactor,' + (o.flach ? '.42' : '.62') + ',pw),' + (o.flach ? '.07' : '.17') + '+.8*pfo,pf)")
    # 3. Relief flacher, damit Fugen nicht wie Risse stechen
    r("MAT.boden_disc.envMap = T.env;", "for (const n of ['disc', 'arm']) MAT['boden_' + n].normalScale.set(.42, .42); MAT.boden_disc.envMap = T.env;")
    # 4. Randsteine heller, mit demselben Verlauf
    r("MAT.kante = patch(std({ color: '#bdbab4', map: T.kante_c, normalMap: T.kante_n, vertexColors: true, roughness: .85 }), { kant: 1 })", "MAT.kante = patch(std({ color: '#e6e1d6', map: T.kante_c, normalMap: T.kante_n, vertexColors: true, roughness: .85 }), { kant: 1, zug: 1 })")
    A.write_text(t); print('eingebaut')
for f in sorted((H / 'assets').glob('*.webp')): shutil.copyfile(f, S / 'game/assets/arena' / f.name)
