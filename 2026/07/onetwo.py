locations = {}
betweens = []
froms = []
for l in open('2026/07/input.txt'):
    l = l.strip().split()
    loc = l[0]
    assert l[1] == 'is'
    if l[2] == 'at':
        pos = [int(x) for x in l[3].split(',')]
        assert loc not in locations
        locations[loc] = pos
    elif l[2] == 'between' and l[4] == 'and':
        betweens.append((loc, l[3], l[5]))
    elif l[3] == 'from':
        offset = [int(x) for x in l[2].split(',')]
        other = l[4]
        froms.append((loc, offset, other))
    else:
        raise Exception

connections = []
while True:
    dead = True
    print(len(locations), len(betweens), len(froms))
    for loc, o1, o2 in betweens:
        if all(x in locations for x in (loc, o1, o2)):
            continue
        if o1 in locations and o2 in locations:
            p1 = locations[o1]
            p2 = locations[o2]
            pn = ((p1[0]+p2[0])//2, (p1[1]+p2[1])//2)
            locations[loc] = pn
            connections.append((o1, o2))
            dead = False
        elif o1 in locations and loc in locations:
            p1 = locations[o1]
            pn = locations[loc]
            p2 = (pn[0]+(pn[0]-p1[0]), pn[1]+(pn[1]-p1[1]))
            locations[o2] = p2
            connections.append((o1, o2))
            dead = False
        elif o2 in locations and loc in locations:
            p2 = locations[o2]
            pn = locations[loc]
            p1 = (pn[0]-(p2[0]-pn[0]), pn[1]-(p2[1]-pn[1]))
            locations[o1] = p1
            connections.append((o1, o2))
            dead = False
    for loc, offset, o in froms:
        if loc in locations and o in locations:
            continue
        if o in locations:
            p = locations[o]
            pn = (p[0]+offset[0], p[1]+offset[1])
            locations[loc] = pn
            connections.append((loc, o))
            dead = False
        elif loc in locations:
            p = locations[loc]
            pn = (p[0]-offset[0], p[1]-offset[1])
            locations[o] = pn
            connections.append((loc, o))
            dead = False
    if dead:
        break
print('one', ','.join(str(x) for x in locations['SHOVEL']))

if 0:
    minx = maxx = pn[0]
    miny = maxy = pn[1]
    for l in locations.values():
        minx = min(minx, l[0])
        maxx = max(maxx, l[0])
        miny = min(miny, l[1])
        maxy = max(maxy, l[1])
    print(minx, maxx, miny, maxy)
    w = maxx - minx + 1
    h = maxy - miny + 1

if 0:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    for loc, (x, y) in locations.items():
        x -= minx
        y -= miny
        img.putpixel((x, y), (0, 0, 0))
        r = 10
        draw.ellipse((x - r, y - r, x + r, y + r), fill="blue")
    for o1, o2 in connections:
        p1 = locations[o1]
        p2 = locations[o2]
        draw.line([(p1[0]-minx, p1[1]-miny), (p2[0]-minx, p2[1]-miny)], fill="black", width=2)
    img.save("2026/07/dots.png")

# there are reverse offset rules, fixed above

# there are 'between' rules where one of the endpoints is missing, fixed above

# there are multiple 'between' rules that each have one endpoint defined, and
# where rules are connected through undefined points
# this is like a linear system
# Math is hard, let's use https://github.com/coin-or/pulp

import pulp

p = pulp.LpProblem("two", pulp.LpMinimize)
p += 0  # placeholder

all_points = set(locations.keys())
for loc, (x, y), o in froms:
    all_points.add(loc)
    all_points.add(o)
for loc, o1, o2 in betweens:
    all_points.add(loc)
    all_points.add(o1)
    all_points.add(o2)

x_vars = {t: pulp.LpVariable(f"x_{t}", lowBound=None, cat="Continuous") for t in all_points}
y_vars = {t: pulp.LpVariable(f"y_{t}", lowBound=None, cat="Continuous") for t in all_points}

for loc, (x, y) in locations.items():
    p += (x_vars[loc] == x)
    p += (y_vars[loc] == y)

for loc, (x, y), o in froms:
    p += (x_vars[loc] - x_vars[o] == x)
    p += (y_vars[loc] - y_vars[o] == y)

for loc, o1, o2 in betweens:
    p += (x_vars[o1] - 2*x_vars[loc] + x_vars[o2] == 0)
    p += (y_vars[o1] - 2*y_vars[loc] + y_vars[o2] == 0)


if 0:
    slacks = {}
    for name, c in list(p.constraints.items()):
        sp = pulp.LpVariable(f"sp_{name}", lowBound=0)
        sn = pulp.LpVariable(f"sn_{name}", lowBound=0)
        slacks[name] = (sp, sn)

        # Ausdruck sauber aus den Termen + Konstante rekonstruieren
        expr = pulp.lpSum(coeff * var for var, coeff in c.items()) + c.constant
        p.constraints[name] = (expr + sp - sn == 0)

    p.sense = pulp.LpMinimize
    p.setObjective(pulp.lpSum(sp + sn for sp, sn in slacks.values()))
    p.solve(pulp.HiGHS(msg=False))

    print("=== KONFLIKTE GEFUNDEN ===")
    for name, (sp, sn) in slacks.items():
        diff = (pulp.value(sp) or 0.0) - (pulp.value(sn) or 0.0)
        if abs(diff) > 1e-4:
            print(f"Konflikt bei '{name}': Abweichung = {diff:.2f} | Gleichung: {p.constraints[name]}")




# FALSCH: 'X': (17147.0, 11087.0)}


if 0:
    import sys
    sys.exit()




#p.solve(pulp.PULP_CBC_CMD(msg=False))
#p.solve(pulp.COIN_CMD(path="/opt/homebrew/bin/cbc", msg=False))
p.solve(pulp.HiGHS(msg=True))
assert p.status == 1
result = {
        t: (pulp.value(x_vars[t]), pulp.value(y_vars[t]))
        for t in sorted(all_points)
    }
print(result)
