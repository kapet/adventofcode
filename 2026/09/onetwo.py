pcb_ = []
for l in open('2026/09/input.txt'):
    pcb_.append(list(l.strip()))
w = len(pcb_[0])
h = len(pcb_)

def get_neighbors(pcb, y, x):
    # pretend there are blocks all around the board
    top = right = bottom = left = '#'
    if y > 0:
        top = pcb[y-1][x]
    if x < w-1:
        right = pcb[y][x+1]
    if y < h-1:
        bottom = pcb[y+1][x]
    if x > 0:
        left = pcb[y][x-1]
    return top, right, bottom, left

def what_fits(pcb, y, x):
    # return what values this field can take at all, by way of excluding what can't possibly match
    assert pcb[y][x] == '.'
    t, r, b, l = get_neighbors(pcb, y, x)
    fits = set('-|LJF7')
    # things in the next fields that block us from going there
    if t in '#-LJ':
        fits -= set('|LJ')
    if r in '#|FL':
        fits -= set('-LF')
    if b in '#-F7':
        fits -= set('|F7')
    if l in '#|7J':
        fits -= set('-J7')
    # things in the next fields that require us to go there
    if t in '|F7':
        fits -= set('-F7')
    if r in '-J7':
        fits -= set('|J7')
    if b in '|LJ':
        fits -= set('-LJ')
    if l in '-LF':
        fits -= set('|LF')
    return list(fits)

def deduct(pcb):
    # just fill in the obvious cases where only a single piece is allowed at all
    dead = False
    while not dead:
        dead = True
        for y in range(h):
            for x in range(w):
                if pcb[y][x] == '.':
                    fits = what_fits(pcb, y, x)
                    if len(fits) == 0:
                        raise Exception
                    elif len(fits) == 1:
                        pcb[y][x] = fits[0]
                        dead = False

def calc_time(pcb):
    times = {'.': 0, '#': 0, '|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    one = 0
    for y in range(h):
        for x in range(w):
            t = times[pcb[y][x]]
            factor = 1 + y + x*1000
            one += t * factor
    return one

deduct(pcb_)
one = calc_time(pcb_)
print('one', one)

def piece_neighbors(pcb, y, x):
    # return a 2-tuple of coordinates for the two neighbors that this field connects
    p = pcb[y][x]
    if p == '-':
        return ((y, x-1), (y, x+1))
    elif p == '|':
        return ((y-1, x), (y+1, x))
    elif p == 'F':
        return ((y, x+1), (y+1, x))
    elif p == '7':
        return ((y, x-1), (y+1, x))
    elif p == 'L':
        return ((y-1, x), (y, x+1))
    elif p == 'J':
        return ((y-1, x), (y, x-1))
    else:
        print(p)
        raise Exception

def do_color(pcb, colors, y, x, c):
    # flood assign all pieces on the path with (y,x) to color c
    todo = [(y, x)]
    done = set()
    while todo:
        y, x = todo.pop(0)
        if (y, x) in done:
            continue
        done.add((y, x))
        p = pcb[y][x]
        if p == '.':
            continue
        assert colors[y][x] == 0
        colors[y][x] = c
        todo.extend(piece_neighbors(pcb, y, x))

# do the initial coloring, each existing path gets a separate color
colors = [[0] * w for _ in range(h)]
next_color = 1
for y in range(h):
    for x in range(w):
        if colors[y][x] == 0 and pcb_[y][x] not in '.#':
            do_color(pcb_, colors, y, x, next_color)
            next_color += 1

def color_set(pcb, y, x):
    # fix path coloring after a piece was placed at y, x
    n1, n2 = piece_neighbors(pcb, y, x)
    c1 = colors[n1[0]][n1[1]]
    c2 = colors[n2[0]][n2[1]]
    if c1 == 0 and c2 == 0:
        # no neighbor yet, piece gets a new color
        global next_color
        colors[y][x] = next_color
        next_color += 1
    elif (c1 == c2) or (c2 == 0):
        colors[y][x] = c1
    elif c1 == 0:
        colors[y][x] = c2
    else:
        # connecting two diff colors, switch c2 to c1
        colors[y][x] = c1
        for y in range(h):
            for x in range(w):
                if colors[y][x] == c2:
                    colors[y][x] = c1

def deduct_with_color(pcb):
    # fill in obvious cases AND do some look-ahead to fill the rest
    dead = False
    while not dead:
        dead = True
        for y in range(h):
            for x in range(w):
                if pcb[y][x] == '.':
                    fits = what_fits(pcb, y, x)
                    if len(fits) == 0:
                        raise Exception
                    elif len(fits) == 1:
                        pcb[y][x] = fits[0]
                        color_set(pcb, y, x)
                        dead = False
                    elif len(fits) == 2:
                        # multiple pieces could fit, let's see if we can exclude one with lookahead
                        # if exactly two pieces fit, then there must be one connected and at least one open neighbor
                        really_fits = []
                        for f in fits:
                            # assume we put this piece in here, what gets connected?
                            pcb[y][x] = f
                            cexist = cnew = None
                            for yn, xn in piece_neighbors(pcb, y, x):
                                if pcb[yn][xn] != '.':
                                    # this is the already connected neighbor
                                    assert cexist == None
                                    cexist = colors[yn][xn]
                                else:
                                    # this is the empty neighbor. Are we forcing this one now?
                                    assert cnew == None
                                    fits_n = what_fits(pcb, yn, xn)
                                    if len(fits_n) == 1:
                                        # the first piece would force this neigbor piece!
                                        # if it then connects to another already connected piece, we can check path coloring
                                        pcb[yn][xn] = fits_n[0]
                                        for ynn, xnn in piece_neighbors(pcb, yn, xn):
                                            if not (ynn == y and xnn == x):
                                                assert cnew == None
                                                cnew = colors[ynn][xnn]
                                        pcb[yn][xn] = '.'
                            if cexist != cnew:
                                really_fits.append(f)
                        if len(really_fits) == 1:
                            pcb[y][x] = really_fits[0]
                            color_set(pcb, y, x)
                            dead = False
                        else:
                            pcb[y][x] = '.' 

deduct_with_color(pcb_)
two = calc_time(pcb_)
print('two', two)
