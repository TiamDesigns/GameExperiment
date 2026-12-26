"""Rebuilds effects. python3 build.py            all of them
python3 build.py ticket     only names that contain "ticket" """

import sys
import fog, fire, spells, ticket, eff

want = sys.argv[1:]
real = eff.save


def save(name, *a, **k):
    if not want or any(w in name for w in want):
        return real(name, *a, **k)


for m in (fog, fire, spells, ticket):
    m.save = save
for m in (fog, fire, spells, ticket):
    for f in m.ALL:
        f()
