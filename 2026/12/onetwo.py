data = open('2026/12/input.txt').read()
rooms = {}
for r in data.split('\n\n\n'):
    name, recursive, mundane = r.split('\n\n')
    name = name.split('"')[1]
    recursive = [list(t.strip()) for t in recursive.splitlines()]
    mundane = [list(t.strip()) for t in mundane.splitlines()]
    rooms[name] = [recursive, mundane]

r = rooms['T'][1]
n = len(r)
assert n == len(r[0])

def flood(room):
    mid = n // 2
    end = n - 1 + 1 # one extra row and colum left/bottom
    midpoints = [(0, mid), (mid, end), (end, mid), (mid, 0)]
    connections = set()
    for sy, sx in midpoints:
        distance = [[None] * (n+1) for _ in range(n+1)]
        todo = [(sy, sx, 0)]
        while todo:
            y, x, i = todo.pop(0)
            if not (0 <= y <= n and 0 <= x <= n):
                continue
            if y == n:
                v = room[y-1][x]
            elif x == n:
                v = room[y][x-1]
            else:
                v = room[y][x]
            if v == '.' and distance[y][x] is None:
                distance[y][x] = i
                todo.append((y-1, x, i+1))
                todo.append((y+1, x, i+1))
                todo.append((y, x-1, i+1))
                todo.append((y, x+1, i+1))
        for y, x in midpoints:
            if distance[y][x]:
                p1 = (sy, sx)
                p2 = (y, x)
                if p2 < p1:
                    p1, p2 = p2, p1
                connections.add((p1, p2, distance[y][x]))
    return list(connections)

# instead of recursing top-down, build the room connections bottom->up!
# hypothesis: there are only a limited number of connections in each room at each level
# otherwise this would be too complicated for aoc to verify quickly
# going bottom-up, the next layer down is always already fully known
# and because we have a fixed number of rooms, this is strictly limited complexity
levels = {}

# level 0: the mundane rooms
level0 = {}
for name in rooms.keys():
    mundane = rooms[name][1]
    connections = flood(mundane)
    level0[name] = connections
levels[0] = level0

for level in range(1, 10):
    # level x: every room expanded using the next level down's already calculated connections
    thislevel = {}
    for name in rooms.keys():
        recursive = rooms[name][0]
        connections = set()
        nodes = {}
        sub_n = n**level
        my_n = n**(level+1)
        for y in range(n):
            for x in range(n):
                for p1, p2, d in levels[level-1][recursive[y][x]]:
                    p1 = (sub_n*y + p1[0], sub_n*x + p1[1])
                    p2 = (sub_n*y + p2[0], sub_n*x + p2[1])
                    nodes.setdefault(p1, []).append((p1, p2, d))
                    nodes.setdefault(p2, []).append((p2, p1, d))

        onborder = set(t for t in nodes.keys() if t[0] in (0, my_n) or t[1] in (0, my_n))
        for b in onborder:
            # for each border node, use Dijkstra to find all connections to all other nodes
            distances = {b: 0}
            tovisit = set([b])
            visited = set()
            while tovisit:
                next = min_next = None
                for k in tovisit:
                    d = distances[k]
                    if min_next is None or min_next > d:
                        min_next = d
                        next = k
                if next is None:
                    # the rest of the nodes are not connected and can be ignored
                    break
                tovisit.remove(next)
                visited.add(next)
                for p1, p2, d in nodes[next]:
                    assert next == p1
                    if p2 not in visited:
                        # found a connection to a new node, add it to the set to check
                        tovisit.add(p2)
                        alt = distances[p1] + d
                        if p2 not in distances or alt < distances[p2]:
                            distances[p2] = alt

            # did we find any connection to another border node? anything internal gets dropped
            for p2 in distances.keys():
                if b != p2 and p2 in onborder:
                    p1 = b
                    d = distances[p2]
                    if p2 < p1:
                        p1, p2 = p2, p1
                    connections.add((p1, p2, d))

        thislevel[name] = list(connections)
    levels[level] = thislevel
    # the final -1 is because connections always terminate one field right/below the rightmost column
    # but the goal is defined as reaching the rightmost column
    print('one', level-1, 'T=', min(d for _, _, d in levels[level]['T'])-1)