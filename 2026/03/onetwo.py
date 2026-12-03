test = """#######
#######
#######
#######
#######
#######
#######"""

test = open('2026/03/input.txt').read().strip()

data = [list(l) for l in test.splitlines()]
w = len(data[0])
h = len(data)

one = 0
for yt in range(h-1):
    for xl in range(w-1):
        # found top-left corner?
        if data[yt][xl] == '#':
            for xr in range(xl+1, w):
                # found top-right corner?
                if data[yt][xr] == '#':
                    # must be square!
                    yb = yt + (xr-xl)
                    if yb >= h:
                        continue
                    if data[yb][xl] == data[yb][xr] == '#':
                        one += 1

print("one", one)


class Vector:
    def __init__(self, y, x):
        self.y = y
        self.x = x

    def __str__(self):
        return str((self.y, self.x))

    def __repr__(self):
        return str(self)
    
    def __add__(self, other):
        return Vector(self.y+other.y, self.x+other.x)

    def __sub__(self, other):
        return Vector(self.y-other.y, self.x-other.x)


stamps = {}
for n in range(2, w+1):
    stamps[n] = []
    for m in range(n-1):
        d1 = m
        d2 = n-m-1
        tl = Vector(0, 0+d1)
        tr = tl + Vector(d1, d2)
        bl = tl + Vector(d2, -d1)
        br = bl + Vector(d1, d2)
        stamps[n].append((tl, tr, bl, br))
#        print(n, (tl, tr, bl, br))
#print(stamps)
#print(len(stamps))
#print(sum(len(l) for l in stamps.values()))

print(f'data is w={w} h={h}')
two = 0
for yt in range(h-1):
    for xl in range(w-1):
        # ignore stamps larger than the largest fitting square
        max_n = min(w-xl, h-yt)
#        print(f'checking at ({yt, xl}) max_n={max_n}')
        for n in range(2, max_n+1):
            for tl, tr, bl, br in stamps[n]:
#                print(f'.  checking stamp {tl}{tr}{bl}{br}')
                if (data[yt+tl.y][xl+tl.x] == '#' and
                    data[yt+tr.y][xl+tr.x] == '#' and
                    data[yt+bl.y][xl+bl.x] == '#' and
                    data[yt+br.y][xl+br.x] == '#'):
                    # stamp matches!
                    two += 1

# could be smarter by iterating through lines instead of blindly through stamps
# suspect data is sparse and most stamps could be dropped trivially

print('two', two)