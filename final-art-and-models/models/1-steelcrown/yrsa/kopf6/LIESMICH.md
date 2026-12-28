# Yrsa, Kopf 6: Haut, Augen, Wimpern
Nach `bilder/v3/yrsa-koepfe-b.png` (vorn und Profil gleichzeitig angepasst).

- `kopf6_0/1/2.npz`: 10.000 / 3.000 / 850 Dreiecke Haut, dazu Augen; `kopf6_voll.npz`: feine Fassung (105.736).
  Haut `P` (Meter, y hoch, z vorn, Sitz 0/1.698/0.0075 schon eingerechnet), `N`, `F` (n,3), `UV` je Dreiecksecke (n,3,2), v von unten.
  Augen `eP eN eF eUV`; Wimpern `lP lF lUV` nur in `voll` und `0` (einzeln weglassbar).
- `T_Yrsa6_C/N/O.png`: ein gemeinsames Quadrat 2048. N: Gruen nach oben. O: R = Verschattung, G = Rauheit, B = Metall.
- Augenlinie 2,42 cm, Nasenspitze 12,6 cm im Kopfraum. Haaransatz ist aufgemalt.
- Skripte: `skripte/y6_*.py` (Reihenfolge: lm, fit, form, geo, ao, haut2, paket; schau zeigt die fertigen Dateien).
