pcb_ = []
for l in open('2026/09/input.txt'):
    pcb_.append(list(l.strip()))
w = len(pcb_[0])
h = len(pcb_)

def get_neighbors(pcb, y, x):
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

def copy_pcb(pcb):
    return [x[:] for x in pcb]

def print_pcb(pcb, replace=False):
    UP = '\033[F'
    NICE = {'-': '─', '|': '│', 'L': '└', 'F': '┌', '7': '┐', 'J': '┘', '.': '·', '#': '▒'}
    if replace:
        print(UP*len(pcb), end='')
    for l in pcb:
        print(''.join(NICE[c] for c in l))

deduct(pcb_)
if 1:
    print_pcb(pcb_)
one = calc_time(pcb_)
print('one', one)

def check_connected_circle(pcb):
    # flood from top-left corner
    todo = [(0,0)]
    tagged = copy_pcb(pcb)
    while todo:
        y, x = todo.pop(0)
        if tagged[y][x] == '#':
            continue
        tagged[y][x] = '#'
        p = pcb[y][x]
        if p in '|JL':
            todo.append((y-1, x))
        if p in '-LF':
            todo.append((y, x+1))
        if p in '|F7':
            todo.append((y+1, x))
        if p in '-7J':
            todo.append((y, x-1))
    return all(all(x=='#' for x in l) for l in tagged)

def deduct_recursive(pcb, rest):
    print(rest)
    # solve all that are obvious
    deduct(pcb)

    # find the field with the least number of options
    min_fits = 'x'*10
    min_pos = None, None
    for y in range(h):
        for x in range(w):
            if pcb[y][x] == '.':
                fits = what_fits(pcb, y, x)
                if len(fits) < len(min_fits):
                    min_fits = fits
                    min_pos = y, x
                    if len(min_fits) == 2:
                        # can't be less than 2 or deduct would have filled it
                        break
        if len(min_fits) == 2:
            break

    if len(min_fits) == 10:
        # no open field, pcb is solved if it is connected
        if check_connected_circle(pcb):
            return pcb
        else:
            return False

    for f in min_fits:
        test_pcb = copy_pcb(pcb)
        test_pcb[min_pos[0]][min_pos[1]] = f
        result = deduct_recursive(test_pcb, rest-1)
        if result:
            # found it
            return result
    else:
        # none of the options worked, must be a dead end
        return False


if 0:
    x = sum(l.count('.') for l in one_pcb)
    solved = deduct_recursive(one_pcb, x)
    if 1:
        for l in solved:
            print(''.join(l))
    two = calc_time(solved)
    print('two', two)

def find_next_open(pcb):
    found = None
    for y in range(h):
        for x in range(w):
            if pcb[y][x] == '.':
                fits = what_fits(pcb, y, x)
                if len(fits) == 2:
                    # must be one connected side and one blocked side
                    found = (y, x)
                    break
                elif len(fits) == 3:
                    neighbors = get_neighbors(pcb, y, x)
                    if neighbors.count('#') == 0:
                        # must be one connected side and three open sides
                        found = (y, x)
                        break
        if found:
            break
    assert found
    return found

def field_bad(pcb, y, x):
    if y < 0 or y >= h or x < 0 or x >= w:
        return False
    if pcb[y][x] != '.':
        return False
    return len(what_fits(pcb, y, x)) == 0

# takes too long :-(
if 0:
    # at this point all obvious candidates are filled
    y, x = 0, 0    # start in the top left (always F)
    yi, xi = -1, 0  # pretend we walk up into that F so we start going right
    #path = [(0, 0, False)]
    #l = 1
    #lmax = h*w - sum(t.count('#') for t in pcb_)
    stack = []
    ttt = 0
    while True:
        ttt += 1
        if ttt == 1000:
            ttt = 0
            print(len(stack))
        #print('###########')
        #for l in pcb_:
        #    print(''.join(l))
        #print(y, x, len(stack))
        # follow the path if possible
        while True:
            p = pcb_[y][x]
            if p in '|-':
                pass
            elif p in 'L7':
                yi, xi = xi, yi
            elif p in 'FJ':
                yi, xi = -xi, -yi
            elif p == '.':
                break
            y, x = y+yi, x+xi
            if y == 0 and x == 0:
                # back at the start!
                break

        # back at the start?
        if y == 0 and x == 0:
            #print('checking connected circle')
            if check_connected_circle(pcb_):
                break

        # empty field? fork options
        elif p == '.':
            fits = what_fits(pcb_, y, x)
            if fits:
                stack.append((y, x, yi, xi, fits))

        # if we get here then either the current path goes nowhere, or we have a new fork
        # either way, select the next option from the top of the stack
        # if the top of the stack has no options left, go one more step back
        ok = False
        while not ok:
            y, x, yi, xi, fits = stack.pop()
            #print(f'  at {y},{x} fits {fits}')
            while fits:
                pcb_[y][x] = fits.pop()
                #print(f'  trying {pcb_[y][x]} at {y},{x}')
                # only continue with an option if it does not invalidate any empty neighboring field
                if field_bad(pcb_, y-1, x) or field_bad(pcb_, y+1, x) or field_bad(pcb_, y, x-1) or field_bad(pcb_, y, x+1):
                    #print('  field_bad')
                    pcb_[y][x] = '.'
                else:
                    stack.append((y, x, yi, xi, fits))
                    ok = True
                    break
            else:
                # we're out of options here, pop the next frame
                pcb_[y][x] = '.'

def piece_neighbors(pcb, y, x):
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

# color the paths
def do_color(pcb, colors, y, x, c):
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

colors = [[0] * w for _ in range(h)]
next_color = 1
for y in range(h):
    for x in range(w):
        if colors[y][x] == 0 and pcb_[y][x] not in '.#':
            do_color(pcb_, colors, y, x, next_color)
            next_color += 1

def color_set(pcb, y, x):
    n1, n2 = piece_neighbors(pcb, y, x)
    c1 = colors[n1[0]][n1[1]]
    c2 = colors[n2[0]][n2[1]]
    if c1 == 0 and c2 == 0:
        global next_color
        colors[y][x] = next_color
        next_color += 1
    elif (c1 == c2) or (c2 == 0):
        colors[y][x] = c1
    elif c1 == 0:
        colors[y][x] = c2
    else:  # connecting two diff colors
        colors[y][x] = c1
        for y in range(h):
            for x in range(w):
                if colors[y][x] == c2:
                    colors[y][x] = c1


def deduct_with_color(pcb, debug=False):
    dead = False
    while not dead:
        dead = True
        if debug:
            print('-------------------------------------------------')
            print_pcb(pcb)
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
                        # if exactly two pieces fit, then each must connect to an empty field
                        if debug:
                            print('two options at', y, x, fits)
                        really_fits = []
                        for f in fits:
                            # assume we put this piece in here, what gets connected?
                            if debug:
                                print(f'  trying {f}')
                            pcb[y][x] = f
                            cexist = cnew = None
                            for yn, xn in piece_neighbors(pcb, y, x):
                                if pcb[yn][xn] != '.':
                                    # this is the already connected neighbor
                                    assert cexist == None
                                    cexist = colors[yn][xn]
                                else:
                                    # this is the empty neighbor
                                    assert cnew == None
                                    fits_n = what_fits(pcb, yn, xn)
                                    if debug:
                                        print(f'    next neighbor at {yn} {xn} fits {fits_n}')
                                    if len(fits_n) == 1:
                                        # the first piece would force this neigbor piece!
                                        pcb[yn][xn] = fits_n[0]
                                        for ynn, xnn in piece_neighbors(pcb, yn, xn):
                                            print(f'    next neighbor connects to {ynn} {xnn} color {colors[ynn][xnn]}')
                                            if not (ynn == y and xnn == x):
                                                assert cnew == None
                                                cnew = colors[ynn][xnn]
                                        pcb[yn][xn] = '.'
                            if debug:
                                print(f'    cexist={cexist} cnew={cnew}')
                            if cexist != cnew:
                                really_fits.append(f)
                        if debug:
                            print(f'  result: {really_fits}')
                        if len(really_fits) == 1:
                            pcb[y][x] = really_fits[0]
                            color_set(pcb, y, x)
                            dead = False
                        else:
                            pcb[y][x] = '.' 


deduct_with_color(pcb_)
problem = False
for l in pcb_:
    if '.' in l:
        problem = True
    print(''.join(l))
if problem:
    deduct_with_color(pcb_, debug=True)
if 0:
    for l in colors:
        print(l)
two = calc_time(pcb_)
print('two', two)
if problem:
    print('PROBLEM')

# 8677380303 too low