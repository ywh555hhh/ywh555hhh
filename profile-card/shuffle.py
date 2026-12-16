"""Generate a library of legal sliding-tile loops. Cell 6 holds the heart."""
import datetime as dt
import itertools, json, random
from pathlib import Path
from collections import defaultdict
from functools import lru_cache

START = (1,2,4,5,7,9,10,11)
HEART = 6
HERE = Path(__file__).parent
COUNT = 4096

@lru_cache(None)
def moves(state):
    result = []
    for hole in sorted(set(range(12)) - set(state) - {HEART}):
        for delta in (-4,4,-1,1):
            next_state = list(state)
            dest = hole
            while True:
                src = dest+delta
                if src not in state or (abs(delta)==1 and src//4 != dest//4):
                    break
                next_state[state.index(src)] = dest
                result.append(tuple(next_state))
                dest=src
    return tuple(result)

def generate():
    rng=random.Random(42052)
    routes={}
    while len(routes)<COUNT:
        path=[START]
        remaining=set(range(8))
        for k in range(6):
            cur=path[-1]
            candidates=[c for c in moves(cur) if c not in path]
            if not candidates: break
            def score(c):
                return rng.random()*2.6+sum(i in remaining and cur[i]!=c[i] for i in range(8))
            nxt=max(candidates,key=score)
            remaining.difference_update([i for i in remaining if cur[i]!=nxt[i]])
            path.append(nxt)
        if remaining or len(path)!=7:continue
        reverse=list(reversed(path))
        # Change return order where slides commute, keeping a continuous loop.
        for _ in range(14):
            k=rng.randint(1,5)
            options=sorted((set(moves(reverse[k-1]))&set(moves(reverse[k+1])))-set(reverse))
            if options:reverse[k]=rng.choice(options)
        route=tuple(path+reverse[1:])
        if route[5]==route[7] or route[1]==route[-2] or len(set(route))<10:continue
        routes[route]=1
    return list(routes)

def choose(day, catalog):
    # Walk a shuffled ring of character families eight steps per day.
    # At least 16 families ensures disjoint consecutive draws.
    groups=defaultdict(list)
    for name in catalog:
        groups[name.split('_')[0]].append(name)
    keys=sorted(groups)
    assert len(keys)>=16
    rng=random.Random(705261)
    rng.shuffle(keys)
    for choices in groups.values():rng.shuffle(choices)
    serial=(day-dt.date(2026,1,1)).days
    selected=[]
    for n in range(8*serial,8*serial+8):
        turn,idx=divmod(n,len(keys))
        options=groups[keys[idx]]
        selected.append(options[turn%len(options)])
    random.Random('stickers:'+day.isoformat()).shuffle(selected)
    return selected

def route_for(day):
    serial=(day-dt.date(2026,1,1)).days
    ids=list(range(COUNT))
    random.Random('motion:wayne').shuffle(ids)
    index=ids[serial%COUNT]
    route=json.loads((HERE/'routes.json').read_text())[index]
    return index,route

def verify(routes):
    assert len(set(tuple(map(tuple,r)) for r in routes))==COUNT
    for r in routes:
        assert tuple(r[0])==tuple(r[-1])==START
        assert all(tuple(b) in moves(tuple(a)) for a,b in zip(r,r[1:]))
        assert all(len(set(p))>1 for p in zip(*r))
if __name__=='__main__':
    routes=generate()
    verify(routes)
    (HERE/'routes.json').write_text(json.dumps(routes,separators=(',',':')))
    for i in range(3):
        print(route_for(dt.date.today()+dt.timedelta(days=i))[0])
