import heapq

regions = []
region = []
for l in open('2026/10/input.txt'):
    l = l.strip()
    if l:
        region.append(list(l))
    else:
        regions.append(region)
        region = []
if region:
    regions.append(region)

def solve_robot(region, y, x):
    h = len(region)
    w = len(region[0])

    visited = [[-1] * w for _ in range(h)]
    todo = [(y, x, 0)]
    while todo:
        y, x, i = todo.pop(0)
        p = region[y][x]
        if p == '#' or visited[y][x] >= 0:
            continue
        elif p == 'S':
            break
        elif p in '@.':
            visited[y][x] = i
            todo.extend([(y-1,x,i+1), (y+1,x,i+1), (y,x-1,i+1), (y,x+1,i+1)])
        else:
            print(p)
            raise Exception

    assert region[y][x] == 'S'
    return i

def find_robots(region, shelter=False):
    if shelter:
        # these are all in the second to last row
        row = len(region)-2
        lookfor = 'S'
    else:
        # initially they are always in the second row
        row = 1
        lookfor = '@'
    robots = []
    for x, t in enumerate(region[row]):
        if t == lookfor:
            robots.append((row, x))
    return robots

def solve_region(region):
    result = 0
    for y, x in find_robots(region):
        result += solve_robot(region, y, x)
    return result

one = 1
for region in regions:
    one *= solve_region(region)
print('one', one)

def build_distances(region, shelters):
    h = len(region)
    w = len(region[0])
    distances = [[None] * w for _ in range(h)]
    todo = [(y,x,0) for y,x in shelters]
    while todo:
        y, x, d = todo.pop(0)
        if 0 <= y < h and 0 <= x < w and region[y][x] in '.S@' and distances[y][x] == None:
            distances[y][x] = d
            todo.append((y-1, x, d+1))
            todo.append((y+1, x, d+1))
            todo.append((y, x-1, d+1))
            todo.append((y, x+1, d+1))
    return distances

def solve_region_broadcast(region):
    # first robot goes to first shelter, etc.
    shelters = find_robots(region, shelter=True)
    robots = find_robots(region)
    distances = build_distances(region, shelters)

    pathlen = 0
    badness = max(distances[y][x] for y,x in robots)

    shortest_path = {}
    min_solution = None
    heap = [(badness, pathlen, robots)]
    i = 0
    while heap:
        i += 1
        #print(len(heap), heap[0])
        if i == 50000:
            i = 0
            print(len(heap), heap[0][0], heap[0][1], min_solution, len(shortest_path))

        _, pathlen, robots = heapq.heappop(heap)

        if min_solution and min_solution < pathlen:
            continue
        t = tuple(robots)
        if t in shortest_path and shortest_path[t] <= pathlen:
            continue
        else:
            shortest_path[t] = pathlen

        if all(r==s for r, s in zip(robots, shelters)):
            if min_solution:
                min_solution = min(min_solution, pathlen)
            else:
                min_solution = pathlen
            #print('found solution len', len(path))
            #print(path)
            #continue
            break

        # try all directions
        for step, oy, ox in (('D', 1, 0), ('R', 0, 1), ('U', -1, 0), ('L', 0, -1)):
            newrobots = []
            moved = len(robots)
            for y, x in robots:
                ny, nx = y+oy, x+ox
                if region[ny][nx] == '#':
                    moved -= 1
                    ny, nx = y, x
                newrobots.append((ny, nx))
            if moved:
                newbadness = max(distances[y][x] for y,x in newrobots)
                heapq.heappush(heap, (newbadness+pathlen+1, pathlen+1, newrobots))
            
    return min_solution

two = 1
for region in regions:
    print('########################')
    two *= solve_region_broadcast(region)
print('two', two)
