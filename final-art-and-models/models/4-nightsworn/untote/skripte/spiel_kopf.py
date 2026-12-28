"""python skripte/spiel_kopf.py Mourner [wie spiel.py] : spiel.py ohne die alten Kopfteile; beim Packen bleibt Platz fuer die Texturen des neuen Kopfes (selka-kopf/).
Danach kopf_einbau.py. Schreibt cache/Mourner_kopfplatz.npz (Ecken der beiden Plaetze, uv von unten)."""
import sys,os
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'spiel.py');_t=open(_f).read()
def _er(a,b):
    global _t
    assert _t.count(a)==1,(a[:60],_t.count(a));_t=_t.replace(a,b)
_er("P = list(P.values()) if isinstance(P, dict) else list(P); P = aussen(","P = [q for k_, q in P.items() if k_ not in ALT]; P = aussen(")
_er("def entpacken(L, P, p):","ALT = 'schaedel kiefer rachen haut kieferhaut wachstraenen haarkappe locken haarfein'.split()\ndef entpacken(L, P, p):")
_er("bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')","""
    A_ = d2(T3 * di[:, None, None]).sum(); X = []
    for nm_, ant_, asp_ in (('kopf', .20, 1.), ('haar', .05, 2.)):
        b_ = math.sqrt(A_ * ant_ / asp_); me_ = netz('platz_' + nm_, np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], np.float32), np.array([[0, 1, 2], [0, 2, 3]])); me_.uv_layers.new(name='UVMap').data.foreach_set('uv', (np.array([[0, 0], [asp_, 0], [asp_, 1], [0, 0], [asp_, 1], [0, 1]]) * b_).astype(np.float32).ravel()); X.append(objekt('platz_' + nm_, me_))
    for x_ in X: x_.select_set(True)
    bpy.context.view_layer.objects.active = L; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')""")
_er("lay = L.data.uv_layers.active.data; lay.foreach_get('uv', u2 :=","""
    e_ = {}
    for x_ in X: u_ = np.empty(12, np.float32); x_.data.uv_layers.active.data.foreach_get('uv', u_); e_[x_.name[6:]] = u_.reshape(-1, 2)[[0, 1, 2, 5]]; bpy.data.objects.remove(x_)
    np.savez(f'{B}/cache/{name}_kopfplatz.npz', **e_); log('Platz', {k: v.round(3).tolist() for k, v in e_.items()}); kit._active(L); lay = L.data.uv_layers.active.data; lay.foreach_get('uv', u2 :=""")
exec(compile(_t,_f,'exec'))
