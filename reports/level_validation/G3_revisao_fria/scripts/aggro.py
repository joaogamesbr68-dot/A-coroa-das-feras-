import json, math
AG = {}
for k in ['boar','sprout','moth','stone_guardian','cerva']:
    AG[k] = json.load(open(f'/home/user/acf/data/enemies/{k}.json'))['perception']['aggro_tiles']
# células de entrada reais (S, E, W) — salas nunca são entradas por N
for t in ['T03','T07','T06']:
    d = json.load(open(f'/home/user/acf/levels/temple/{t}.lvl.json'))
    W = d['size_tiles']['w']
    for flip in (False, True):
        ents = [e for e in d['entities'] if e['type'] in ('enemy','boss')]
        ins = {'S': [(14,16),(15,16),(14,15),(15,15)], 'E': [(29,7),(29,8),(29,9),(28,8)], 'W': [(0,7),(0,8),(0,9),(1,8)]}
        for side, cells in ins.items():
            hits = []
            for e in ents:
                x = W-1-e['x'] if flip else e['x']; y = e['y']
                kind = e['params']['kind']
                cheb = min(max(abs(x-cx), abs(y-cy)) for cx, cy in cells)
                eu = min(math.hypot(x-cx, y-cy) for cx, cy in cells)
                if cheb <= AG[kind] or eu <= AG[kind]:
                    hits.append(f"{e['id']}({kind}) cheb={cheb} eucl={eu:.1f} aggro={AG[kind]}")
            if hits: print(t, 'flip' if flip else 'orig', 'entrada', side, '->', '; '.join(hits))
