TESTING = False
if TESTING:
    filename = '2026/06/test.txt'
    coord123 = ((11,20),(10,22),(12,20))
    coordgoal = 7
else:
    filename = '2026/06/input.txt'
    coord123 = ((47,30),(29,59),(56,35))
    coordgoal = 2026

connections = {}
for l in open(filename):
    a, rest = l.strip().split('-')
    a = int(a)
    bs = rest.split(',')
    for b in bs:
        b = int(b)
        # individual lines are not complete, always need to record both directions
        connections.setdefault(a, set()).add(b)
        connections.setdefault(b, set()).add(a)

if 0:
    with open('2026/06/dots.txt', 'w') as outfile:
        outfile.write('graph G {\n')
        for a, bs in connections.items():
            for b in bs:
                outfile.write(f'  {a} -- {b};\n')
        outfile.write('}\n')

if 0:
    # flood from the outside inwards to find the node that is furthest away from the edge
    weights = {}
    for i in [x for x in connections.keys() if len(connections[x]) in (2,3)]:
        weights[i] = 0
    todo = list(weights.keys())
    while todo:
        a = todo.pop(0)
        for b in connections[a]:
            if b not in weights:
                weights[b] = weights[a] + 1
                todo.append(b)
    max_weight = sorted(weights.items(), key=lambda x: x[1])[-1]
    print('one', max_weight[0])

# it's a square grid, so it must have four corners and four equal length sides
corners = []
edges = []
internal = []
for a, bs in connections.items():
    if len(bs) == 2:
        corners.append(a)
    elif len(bs) == 3:
        edges.append(a)
    else:
        internal.append(a)
assert len(corners) == 4
assert len(edges) % 4 == 0
n = (len(edges) // 4) + 2
assert len(internal) == (n-2)*(n-2)
print(f'square of side length {n}')

# place all lights in the grid, starting at one corner
nodes = [[None]*n for _ in range(n)]
done = set()
def pick_node(selectors, targets):
    # selectors point at predecessor nodes, get their connections
    selectors = [connections[nodes[y][x]] for y,x in selectors]
    # only look at new nodes that are reachable from ALL predecessors
    selectors = set.intersection(*map(set, selectors))
    # return the first node in the target group and not yet done
    for s in selectors:
        if s in targets and s not in done:
            return s
    else:
        raise Exception
for y in range(n):
    for x in range(n):
        if y == 0:
            # first row
            if x == 0:
                # start node is hardcoded
                node = corners[0]
            elif x == n-1:
                node = pick_node([(0,x-1)], corners)
            else:
                node = pick_node([(0,x-1)], edges)
        elif y == n-1:
            # last row
            if x == 0 or x == n-1:
                node = pick_node([(y-1,x)], corners)
            else:
                node = pick_node([(y,x-1)], edges)
        elif x == 0 or x == n-1:
            # middle rows, first and last columns
            node = pick_node([(y-1, x)], edges)
        else:
            # middle rows, middle columns
            node = pick_node([(y-1, x), (y, x-1)], internal)
        nodes[y][x] = node
        done.add(node)

if TESTING:
    for l in nodes:
        print(l)

print('one', nodes[n//2][n//2])

p1 = p2 = p3 = pg = None
for y in range(n):
    for x in range(n):
        if nodes[y][x] == 1:
            p1 = (y, x)
        elif nodes[y][x] == 2:
            p2 = (y, x)
        elif nodes[y][x] == 3:
            p3 = (y, x)
        elif nodes[y][x] == coordgoal:
            pg = (y, x)

# coord123 is in (x,y), we need (y,x)
c1, c2, c3 = [(y,x) for (x,y) in coord123]

# each variant here is a different rotation/mirror state
def convert(variant, coord):
    y, x = coord
    # rotate the normal matrix
    if variant == 0:
        return (y, x)
    elif variant == 1:
        return (x, -y)
    elif variant == 2:
        return (-y, -x)
    elif variant == 3:
        return (-x, y)
    # rotate the mirrored matrix
    elif variant == 4:
        return (y, -x)
    elif variant == 5:
        return (-x, -y)
    elif variant == 6:
        return (-y, x)
    elif variant == 7:
        return (x, y)
    else:
        raise Exception

# try all variants of mirrored/rotated and find a scaling factor that works
for variant in range(8):
    q1, q2, q3 = [convert(variant, x) for x in (p1, p2, p3)]
    if q1[1] != q2[1]:
        s = (c2[1]-c1[1]) / (q2[1] - q1[1])
    else:
        s = (c2[0]-c1[0]) / (q2[0] - q1[0])
    if s != int(s):
        # assume this is an integer factor, if not skip
        continue
    s = int(s)
    if (
        (c1[0]+s*(q2[0]-q1[0]) == c2[0]) and
        (c1[1]+s*(q2[1]-q1[1]) == c2[1]) and
        (c1[0]+s*(q3[0]-q1[0]) == c3[0]) and
        (c1[1]+s*(q3[1]-q1[1]) == c3[1])):
        # found a factor that works!
        qg = convert(variant, pg)
        y = c1[0]+s*(qg[0]-q1[0])
        x = c1[1]+s*(qg[1]-q1[1])
        print(f'two {x},{y}')
        break
