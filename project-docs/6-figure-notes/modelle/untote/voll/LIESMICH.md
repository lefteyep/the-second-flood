# HE_Mourner-voll.glb (Selka)
463.315 Dreiecke (Koerper 262.326, Kopf und Haar 200.989), Bilder 4096, 27 Gelenke, 32 Bewegungen wie die Kampfdatei. Fuer Portraet und Auftritt.
Eigene Bildaufteilung: Bilder der Kampfdatei passen NICHT darauf, also nicht mit szenen/skripte/voll-bau.mjs umwandeln.
Bau: skripte/spiel_kopf.py mit DREIECKE=330000 GROESSE=4096 HAUFEN=2500000 in einem eigenen Ordner (HOME umgesetzt), dann bemalt_Mourner.py, kopf_einbau.py mit KOERPER=400000 und einem KOPF-Ordner, dessen kopf_0 das Haar aus kopf_voll.npz traegt, sleeves.py, fig2glb.py 0 4096, import_figs.py mit tex=4096, einbau.mjs.
