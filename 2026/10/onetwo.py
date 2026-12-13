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
    # manhattan distances does not penalize enough for complex wall setups, causing
    # the implementation to get lost in paths going that are nominally closer to the
    # shelter, but actually further away from it
    # using the actual distance in steps for each field protects from that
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

    # steps already taken
    pathlen = 0
    # steps for the robot with the furthest distance from the shelter
    badness = max(distances[y][x] for y,x in robots)

    shortest_path = {}  # keyed by the placement of all robots
    # the A* weight is the lower boundary of total steps that the path will need
    # this includes steps already taken (pathlen) AND steps still to take (at least badness)
    heap = [(badness+pathlen, pathlen, robots)]
    while heap:
        _, pathlen, robots = heapq.heappop(heap)

        t = tuple(robots)
        if t in shortest_path and shortest_path[t] <= pathlen:
            # some other path already had all the robots in the exact same spots, but
            # with the same or fewer steps, so no value in continuing this here now
            continue
        else:
            # this is a new robot placement, or a shorter path
            shortest_path[t] = pathlen

        # try all directions
        for oy, ox in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            newrobots = []
            moved = len(robots)
            for y, x in robots:
                ny, nx = y+oy, x+ox
                if region[ny][nx] == '#':
                    # stand still if in front of a wall
                    moved -= 1
                    ny, nx = y, x
                newrobots.append((ny, nx))
            if moved:  # any robot moved
                newbadness = max(distances[y][x] for y,x in newrobots)
                newpathlen = pathlen + 1
                if newbadness == 0:
                    # the new position has them all in their shelters
                    return newpathlen
                heapq.heappush(heap, (newbadness+newpathlen, newpathlen, newrobots))
            
    raise Exception

two = 1
for region in regions:
    two *= solve_region_broadcast(region)
print('two', two)
