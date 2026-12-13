import json, collections
SOLID = set('#RTWH~')
def load(t, flip=False):
    d = json.load(open(f'/home/user/acf/levels/temple/{t}.lvl.json'))
    g = [list(r) for r in d['grid']]
    W = len(g[0]); H = len(g)
    ents = {e['id']: e for e in d['entities']}
    if flip:
        g = [r[::-1] for r in g]
        for e in ents.values():
            e['x'] = W - 1 - e['x']
            if 'cells' in e.get('params', {}):
                e['params']['cells'] = [[W - 1 - c[0], c[1]] for c in e['params']['cells']]
    return d, g, ents, W, H
def bfs(g, W, H, start, bridges=()):
    br = set(map(tuple, bridges))
    dist = {start: 0}; q = collections.deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x+dx, y+dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in dist:
                c = g[ny][nx]
                if c in SOLID and not (c == '~' and (nx, ny) in br):
                    continue
                dist[(nx, ny)] = dist[(x, y)] + 1; q.append((nx, ny))
    return dist
def adj(dist, x, y):
    c = [dist.get(p) for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))]
    c = [v for v in c if v is not None]
    return min(c) + 1 if c else None
starts = {'S': (14, 16), 'E': (29, 8), 'W': (0, 8)}
for t, objs in [('T01', ['lever_vestibulo']), ('T02', ['plate_main', 'reset_in', 'reset_out']), ('T04', ['lever_ponte', 'seal_santuario']), ('T05', ['cp_recanto']), ('T06', ['cerva']), ('T08', ['chest_oferendas'])]:
    for flip in (False, True):
        d, g, ents, W, H = load(t, flip)
        bridges = []
        for e in ents.values():
            if e['type'] == 'bridge': bridges = e['params']['cells']
        row = []
        for s, st in starts.items():
            if t == 'T08' and s not in ('S','E','W'): continue
            dist = bfs(g, W, H, st, bridges)
            vals = []
            for o in objs:
                e = ents[o]
                if t == 'T02' and o == 'plate_main':
                    v = dist.get((e['x'], e['y']))
                else:
                    v = adj(dist, e['x'], e['y'])
                vals.append(f'{o}={v}')
            row.append(f'{s}: ' + ', '.join(vals))
        print(t, 'flip' if flip else 'orig', ' | '.join(row))
