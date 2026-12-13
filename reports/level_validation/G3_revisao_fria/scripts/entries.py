import sys, json, collections
sys.path.insert(0, '/home/user/acf/tools')
import dungeon_forge as df
from acf_common import read_json, ROOT, OPPOSITE
bp = read_json(ROOT / 'data/dungeon_blueprint.json')
entry = collections.defaultdict(collections.Counter)
exitc = collections.defaultdict(collections.Counter)
pairs = collections.defaultdict(collections.Counter)
t08side = collections.Counter()
combat_pos = collections.Counter()
t04_before_t02 = 0; t04_right_after_t01 = 0
for seed in range(200):
    lay = df.generate(seed, bp)
    order = lay['order']; rooms = lay['rooms']
    for i, r in enumerate(order):
        e = 'S' if i == 0 else next(s for s, t in rooms[r]['doors'].items() if t == order[i-1])
        nxt = order[i+1] if i+1 < len(order) else None
        x = next((s for s, t in rooms[r]['doors'].items() if t == nxt), 'PORTAL') if nxt else 'PORTAL'
        entry[r][e] += 1; exitc[r][x] += 1; pairs[r][e+'->'+x] += 1
    for o, inf in lay['optional'].items():
        t08side[OPPOSITE[inf['side']]] += 1
    for i, r in enumerate(order):
        if r in ('T03', 'T07'): combat_pos[i+1] += 1
    if order.index('T04') < order.index('T02'): t04_before_t02 += 1
    if order[1] == 'T04': t04_right_after_t01 += 1
for r in sorted(entry):
    print(r, 'entrada', dict(entry[r]), 'saida', dict(exitc[r]))
print('T08 entrada pelo socket', dict(t08side))
print('posicao do combate', dict(combat_pos))
print('T04 antes de T02', t04_before_t02, 'T04 logo apos T01', t04_right_after_t01)
print('T06 pares', dict(pairs['T06']))
print('T05 pares', dict(pairs['T05']))
