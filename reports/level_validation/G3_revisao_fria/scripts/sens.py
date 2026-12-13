import json, glob
P = json.load(open('/home/user/acf/data/controller_params.json'))
def walk(fr):
    v, a = P['speed'], P['accel']; t = max(0, fr)/60; ta = v/a
    return 0.5*a*t*t if t <= ta else v*t - v*ta/2
def dodge_real(W):
    # esquiva linear 400 px/s por 24 q (trace dodge_open.engine.csv), depois anda
    d = 160/24*min(W, 24)
    return d + (walk(W-24) if W > 24 else 0)
h = max(P['collider'])/2
rows = []
for f in sorted(glob.glob('/home/user/acf/data/enemies/*.json')):
    e = json.load(open(f))
    for a in e['attacks']:
        tele = min(a['telegraph_frames'], a.get('chain_telegraph_frames', a['telegraph_frames']))
        need = (a.get('width_px', 64)/2 + h) if a['shape'] in ('line','lines') else (a.get('radius_px',0) + h)
        out = []
        for r in (15, 18, 20):
            W = tele - r
            s = []
            if any(o in a['avoid'] for o in ('sidestep','retreat','safe_lane')):
                s.append(f"andar {walk(W)-need:+.0f}")
            if 'dodge' in a['avoid']:
                s.append(f"esquiva_real {dodge_real(W)-need:+.0f} (lint {walk(W)+160-need:+.0f})")
            if any(o.startswith('dodge_through') for o in a['avoid']):
                s.append(f"através janela {P['dodge_iframes']-a['active_frames']+1}q")
            out.append(f"r={r}: " + ', '.join(s))
        print(f"{e['id']}.{a['id']} tele={tele} need={need:.0f}px | " + ' | '.join(out))
