"""Independent arithmetic check of the four SAT witnesses in the two pinned replay controls."""
from pathlib import Path
import re

def witnesses(path):
    text = Path(path).read_text()
    assert re.findall(r'(?m)^(?:un)?sat$', text) == ['unsat'] * 6 + ['sat'] * 2
    models = re.findall(r'(?ms)^sat\n(\(\(.*?\)\))\s*(?=^sat\n|\Z)', text)
    assert len(models) == 2
    for model in models:
        pairs = re.findall(r'\((\w+) (\(- \d+\)|\d+|true|false)\)', model)
        assert len(dict(pairs)) == len(pairs)
        yield {k: {'true': True, 'false': False}.get(v, v) if v in ('true','false') else -int(v[3:-1]) if v.startswith('(- ') else int(v) for k,v in pairs}

def inv(d,c,p,t,h,v):
    return 0 <= c <= d and c <= t and 0 <= v <= t <= d+int(p) and (h == -1 or h == c and t <= d)

def membership(d,c,m,p,t,h,v,u):
    return 0 <= c <= d and 0 <= v <= t <= d+int(p) and -1 <= u < d and u < t and (h == -1 or h == c and m and c <= t <= d)

first, second = witnesses('abortable_induction-witness-control.smt2.stdout')
for i, w in enumerate((first,second)):
    d,c,p,t,h,v,r,b = (w[k] for k in 'd c p t h v r b'.split())
    assert inv(d,c,p,t,h,v)
    if i == 0:
        assert p and v > c and not inv(d+1,d+1,False,t,h,v)
    else:
        assert 0 <= r <= d and 0 <= b <= r and (r < c or b == c)
        assert not inv(d,c,p,r,b,v)
    print('induction SAT witness',i+7,'PASS',w)
first, second = witnesses('abortable_membership-witness-control.smt2.stdout')
for i,w in enumerate((first,second)):
    d,c,m,n,p,t,h,v,u,r,b,named = (w[k] for k in 'd c m n p t h v u r b named'.split())
    assert membership(d,c,m,p,t,h,v,u)
    if i == 0:
        assert p and (not (m and n) or v >= d+1)
        assert not membership(d+1,d+1,n,False,t,h,v,d if m else u)
    else:
        assert p and not m and n and t < d+1
    print('membership SAT witness',i+7,'PASS',w)
