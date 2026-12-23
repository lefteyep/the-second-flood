"""command line of every unit file:
  python units/NAME.py                 fast draft (512 px) -> shots/kit/NAME_*.jpg
  python units/NAME.py --final         full quality + GLB into game/assets/units
  options: --noanim  --anim (draft: contact sheet of the clips)  --splat (no browser)  --zoom  --out DIR"""
import sys, os, resource, time, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def kit_main(make, clips=None, team='#2C5FC4', team_id=None):
    from . import preview; from .char import log
    a = sys.argv[1:]; final = '--final' in a; out = a[a.index('--out') + 1] if '--out' in a else os.path.join(ROOT, 'game/assets/units'); sh = os.path.join(ROOT, 'shots/kit'); os.makedirs(sh, exist_ok=True)
    if team_id is None: team_id = 1 if team.upper().startswith(('#A', '#D')) else 0
    c, b = make(not final); c.team = team; c._kd = None; c.build(None); cl = clips(c) if clips and '--noanim' not in a else {}; c.clips = cl; log('clips', ' '.join(cl)); n = os.path.join(sh, c.name)
    if final: c.export(out)
    if final and '--splat' not in a:      # the exported GLB in three.js with the light of the game (12 s)
        subprocess.run(['node', os.path.join(ROOT, 'tools/blender/kit/sheet.mjs'), os.path.relpath(os.path.join(os.path.abspath(out), c.name), os.path.join(ROOT, 'game/assets/units')), str(team_id)], stdout=subprocess.DEVNULL)
    else:
        preview.quick(c, n + '.jpg')
        if '--zoom' in a: preview.quick(c, n + '_top.jpg', yaws=(-15, 45, 180), zoom=((0, 0, c.H * .81), c.H * .5), res=(620, 760)); preview.quick(c, n + '_low.jpg', yaws=(-15, 45, 180), zoom=((0, 0, c.H * .27), c.H * .58), res=(620, 760))
        if cl and '--anim' in a: preview.frames(c, n + '_anim.jpg')
    log('previews')
    print('CPU %.0f s, peak memory %.1f GB' % (time.process_time(), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)); return c
