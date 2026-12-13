import functools
import heapq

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
print(f'got {len(rooms)} rooms {n}x{n}')

if 0:
    def flood(room):
        mid = n // 2
        end = n - 1
        midpoints = [(0, mid), (mid, end), (end, mid), (mid, 0)]
        distances = []
        for sy, sx in midpoints:
            distance = [[None] * n for _ in range(n)]
            todo = [(sy, sx, 0)]
            while todo:
                y, x, i = todo.pop(0)
                if 0 <= y < n and 0 <= x < n and room[y][x] == '.' and distance[y][x] is None:
                    distance[y][x] = i
                    todo.append((y-1, x, i+1))
                    todo.append((y+1, x, i+1))
                    todo.append((y, x-1, i+1))
                    todo.append((y, x+1, i+1))
            distances.append(tuple(distance[y][x] for y, x in midpoints))
        return distances

if 0:
    # for each mundane room, figure out all distances for each doorway
    # after this we don't really need the mundane rooms any more
    for name in rooms.keys():
        mundane = rooms[name][1]
        distances = flood(mundane)
        rooms[name].append(distances)

if 0:
    def find_paths(all_distances):
        print(all_distances)
        return None

    @functools.cache
    def recurse(name, depth):
        recursive, mundane, distances = rooms[name]
        if depth <= -1:
            all_distances = [[None] * n for _ in range(n)]
            for y in range(n):
                for x in range(n):
                    all_distances[y][x] = recurse(recursive[y][x], depth+1)
            return find_paths(all_distances)
        else:
            return distances

    # can't work, too many internal connection options at 5**8 per side
    one = recurse('T', 0)
    print(one)
    print('one', min(one[-1][1]))

if 0:
    @functools.cache
    def get(name, y, x, depth):
        recursive, mundane, distances = rooms[name]
        if depth > 0:
            d1 = depth-1
            n1 = n**d1
            yh, yn = divmod(y, n1)
            xh, xn = divmod(x, n1)
            return get(recursive[yh][xh], yn, xn, depth-1)
        else:
            return distances

    UP, RIGHT, DOWN, LEFT = range(4)
    OFFSETS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    SWITCHDIR = {UP:DOWN, DOWN:UP, LEFT:RIGHT, RIGHT:LEFT}

    depth = 8+1
    total_n = n**depth
    minlen = None
    # we can start in any room on the left
    y = total_n // 2
    y_step = 1
    #for y in range(total_n):
    while 0 <= y < total_n:
        y += y_step
        y_step = -y_step - (1 if y_step > 0 else -1)

        print("\033[F\033[K", int(y/total_n*100), '%')
        runner = 0
        heap = [(total_n, y, 0, LEFT, 0)]
        while heap:
            if runner == 10000:
                print(len(heap), heap[0][0])
                runner = 0
            runner += 1
            #print('heap:', heap)
            _, y, x, src, steps = heapq.heappop(heap)
            #if minlen != None and minlen <= steps:
            #    continue
            distances = get('T', y, x, depth)[src]
            #print('  ', distances)
            for dest, d in enumerate(distances):
                if dest != src and d != None:
                    oy, ox = OFFSETS[dest]
                    ny, nx = y + oy, x + ox
                    if nx == total_n:
                        print('---- done', ny, nx, steps+d)
                        print()
                        if minlen != None:
                            minlen = min(minlen, steps+d)
                        else:
                            minlen = steps+d
                    elif 0 <= ny < total_n and 0 <= nx < total_n:
                        badness = total_n - nx
                        heapq.heappush(heap, (badness, ny, nx, SWITCHDIR[dest], steps+d+1))
                    else:
                        # out of bounds, don't go here
                        pass

if 1:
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

if 0:
    # for each mundane room, figure out all distances for each doorway
    # after this we don't really need the mundane rooms any more
    for name in rooms.keys():
        mundane = rooms[name][1]
        connections = flood(mundane)
        rooms[name].append(connections)

    # hypothesis: only very few paths actually exist
    @functools.cache
    def paths(name, depth):
        recursive, _, connections = rooms[name]
        if depth == 0:
            return connections
        else:
            sub_n = n**depth
            conn = {}
            for y in range(n):
                for x in range(n):
                    for p1, p2, d in paths(recursive[y][x], depth-1):
                        p1 = (sub_n*y + p1[0], sub_n*x + p1[1])
                        p2 = (sub_n*y + p2[0], sub_n*x + p2[1])
                        conn.setdefault(p1, []).append((p2, d))
                        conn.setdefault(p2, []).append((p1, d))

            my_n = n**(depth+1)
            for i in range(n//2, my_n, n):
                for sy, sx in ((0, i), (i, n-1), (n-1, n-1-i), (n-1-i, 0)):
                    todo = [(sy, sx, 0)]
                    while todo:
                        y, x, i = todo.pop(0)
                        if not (0 <= y < my_n and 0 <= x < n):
                            continue
                        if (y, x) not in conn:
                            continue


            if 0:
                for i in range(n-1):
                    for sy, sx in ((0, i), (i, n-1), (n-1, n-1-i), (n-1-i, 0)):
                        distance = [[None] * n for _ in range(n)]
                        todo = [(sy, sx, 0)]
                        while todo:
                            y, x, i = todo.pop(0)
                            if not (0 <= y < n and 0 <= x < n):
                                # trying to move out of bounds
                                continue
                            if not conn[y][x]:
                                # this sub-room has no connections anywhere
                                continue
                            if distance[y][x] and distance[y][x] <= i:
                                # we already evaluated this sub-room, on a better/similar path
                                continue
                            for p1, p2, d in conn[y][x]:
                                if p1 == (sy, sx):
                                    todo.append(())
                                    pass
                                elif p2 == (sy, sx):
                                    pass

                                    if (distance[y][x] is None) or (distance[y][x] > i):
                                        distance[y][x] = i
                                        todo.append((y-1, x, i+1))
                                        todo.append((y+1, x, i+1))
                                        todo.append((y, x-1, i+1))
                                        todo.append((y, x+1, i+1))

    p = paths('T', 1)
    print('one', p)

# new idea: recurse UP, not down
levels = {}

# level 0: the mundane rooms
level0 = {}
for name in rooms.keys():
    mundane = rooms[name][1]
    connections = flood(mundane)
    level0[name] = connections
    print('M', name, connections)
levels[0] = level0

for level in range(1, 10):
    # level 1: every room directly expanded
    thislevel = {}
    for name in rooms.keys():
        recursive = rooms[name][0]
        connections = set()
        nodes = {}
        onborder = set()
        sub_n = n**level
        my_n = n**(level+1)
        for y in range(n):
            for x in range(n):
                for p1, p2, d in levels[level-1][recursive[y][x]]:
                    p1 = (sub_n*y + p1[0], sub_n*x + p1[1])
                    p2 = (sub_n*y + p2[0], sub_n*x + p2[1])
                    nodes.setdefault(p1, []).append((p1, p2, d))
                    nodes.setdefault(p2, []).append((p2, p1, d))
                    if any(t in (0, my_n) for t in (p1[0], p1[1])):
                        onborder.add(p1)
                    elif any(t in (0, my_n) for t in (p2[0], p2[1])):
                        onborder.add(p2)
        #print('#########################', level, name)
        #print(nodes)


        for b in onborder:
            #print('#########################')
            #print('border point', b)
            tovisit = set(nodes.keys())
            #print('looking for', len(tovisit), 'other nodes')
            distances = {b: 0}
            while tovisit:
                #print('------------------')
                #print('current distances:', distances)
                next = [(k, distances.get(k, None)) for k in tovisit]
                next.sort(key=lambda x: (x[1] is None, x[1]))
                next, has_next = next[0]
                #print('next node:', next, 'distance:', has_next)
                if has_next is None:
                    break
                tovisit.remove(next)
                #print('remaining nodes:', len(tovisit))
                for p1, p2, d in nodes[next]:
                    #print('next node connected to:', p2)
                    assert next == p1
                    if p2 in tovisit:
                        alt = distances[p1] + d
                        if p2 not in distances or alt < distances[p2]:
                            #print('  not yet visited, new distance', alt)
                            distances[p2] = alt
                        else:
                            #print('  not yet visited, but already has shorter distance')
                            pass
                    else:
                        #print('  already visited, skipping')
                        pass
            #print('## dist=', distances)

            for p2 in distances.keys():
    #            print(b, p2, p2 in onborder)
                if b != p2 and p2 in onborder:
                    #print('found', b, p2)
                    p1 = b
                    d = distances[p2]
                    if p2 < p1:
                        p1, p2 = p2, p1
                    connections.add((p1, p2, d))

        thislevel[name] = list(connections)
        #print(level, name, list(connections))
    levels[level] = thislevel
    print('one', level, 'T=', min(d for _, _, d in levels[level]['T'])-1)