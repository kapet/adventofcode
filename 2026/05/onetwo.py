TESTING = False

def for_one(val):
    new = set()
    # [9]
    new.add(val*10 + 9)
    # [*9]
    new.add(val*9)
    # [1->9]
    new.add(int(str(val).replace('1', '9')))
    # [oct]
    new.add(int(oct(val)[2:]))
    # [bksp]
    new.add(val // 10)

    if TESTING:
        # [/2]
        new.add(val // 2)
    else:
        # [/3]
        new.add(val // 3)
        # [0->6]
        new.add(int(str(val).replace('0', '6')))
        # [*8]
        new.add(val*8)
        # [2]
        new.add(val*10 + 2)
    return new

# no button presses -> only 0
values = set([0])  # output values possible
used = set()  # input values considered so far
n = 0  # how many button presses so far
while True:
    n += 1
    # an input value always produces the same output values, so drop values we already looked at
    interesting = values - used
    new = set()
    for val in interesting:
        new |= for_one(val)
    new_s = set(x for x in new if x < 10000)
    if n <= 3 and len(new) != len(new_s):
        print('warning: dropping values on first three presses')
    if not new_s:
        # not a single new output value means we won't find anything more
        print('stopping after n=', n)
        print('len values=', len(values))
        print('len used=', len(used))
        break
    values |= new_s
    used |= interesting
    if n == 3:
        one = sum(values)
two = sum(values)

print('one', one)
print('two', two)
