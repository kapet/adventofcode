allp = set()
locations = {}
betweens = []
froms = []
for l in open('2026/07/input.txt'):
    l = l.strip().split()
    loc = l[0]
    allp.add(loc)
    assert l[1] == 'is'
    if l[2] == 'at':
        pos = [int(x) for x in l[3].split(',')]
        assert loc not in locations
        locations[loc] = pos
    elif l[2] == 'between' and l[4] == 'and':
        betweens.append((loc, l[3], l[5]))
        allp.add(l[3])
        allp.add(l[5])
    elif l[3] == 'from':
        offset = [int(x) for x in l[2].split(',')]
        other = l[4]
        froms.append((loc, offset, other))
        allp.add(other)
    else:
        raise Exception

# traps:
# - some locations have multiple rules (e.g. "b=10 / a=b+5 / a=c-3")
# - sometimes the missing location is on the right side of a rule
# - multiple "between" rules have only 1 known point and need to be solved together
# => this is like a linear system
# Math is hard, let's use https://github.com/coin-or/pulp

import pulp

p = pulp.LpProblem("two", pulp.LpMinimize)

x_vars = {t: pulp.LpVariable(f"x_{t}", lowBound=None, cat="Continuous") for t in allp}
y_vars = {t: pulp.LpVariable(f"y_{t}", lowBound=None, cat="Continuous") for t in allp}

for loc, (x, y) in locations.items():
    p += (x_vars[loc] == x)
    p += (y_vars[loc] == y)

for loc, (x, y), o in froms:
    p += (x_vars[loc] - x_vars[o] == x)
    p += (y_vars[loc] - y_vars[o] == y)

for loc, o1, o2 in betweens:
    p += (x_vars[o1] - 2*x_vars[loc] + x_vars[o2] == 0)
    p += (y_vars[o1] - 2*y_vars[loc] + y_vars[o2] == 0)

p.solve(pulp.HiGHS(msg=False))
assert p.status == 1
def result(t):
    x, y = int(pulp.value(x_vars[t])), int(pulp.value(y_vars[t]))
    return f'{x},{y}'
print('one', result('SHOVEL'))
print('two', result('X'))
