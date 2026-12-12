commands = []
fulltext = []
for l in open('2026/11/input.txt'):
    # acc = acc + 48 if acc < 460
    # 0   1 2   3 4  5  6   7 8
    fulltext.append(l.strip())
    l = l.strip().split()
    assert len(l) in (5, 9)
    cmd_add = cmd_sub = cmd_lt = cmd_gt = None
    assert l[0] == 'acc'
    assert l[1] == '='
    if l[2] == 'acc':
        # acc + x
        assert l[3] == '+'
        cmd_add = int(l[4])
    elif l[4] == 'acc':
        # x - acc
        assert l[3] == '-'
        cmd_sub = int(l[2])
    if len(l) == 9:
        assert l[5] == 'if'
        assert l[6] == 'acc'
        if l[7] == '<':
            cmd_lt = int(l[8])
        else:
            cmd_gt = int(l[8])
    commands.append((cmd_add, cmd_sub, cmd_lt, cmd_gt))

if 0:
    acc = 2026
    for cmd_add, cmd_sub, cmd_lt, cmd_gt in commands:
        if cmd_lt != None and acc >= cmd_lt:
            continue
        elif cmd_gt != None and acc <= cmd_gt:
            continue
        if cmd_add != None:
            acc += cmd_add
        else:
            acc = cmd_sub - acc
    print('one', acc)

class span:
    # span(a,b) -> all numbers from a to b (inclusive both ends!)
    def __init__(self, lo, hi):
        if lo > hi:
            lo, hi = hi, lo
        self.lo = lo
        self.hi = hi

    def __add__(self, other):
        assert type(other) == int
        return span(self.lo + other, self.hi + other)

    def __sub__(self, other):
        assert type(other) == int
        return span(self.lo - other, self.hi - other)

    def __rsub__(self, other):
        assert type(other) == int
        return span(other - self.lo, other - self.hi)

    def __eq__(self, value):
        return self.lo == value.lo and self.hi == value.hi

    def __repr__(self):
        return f'{self.lo}<>{self.hi}'

def merge_spans(spans: list):
    # sort by low values
    spans.sort(key=lambda x: x.lo)
    i = 0
    while True:
        if i+1 == len(spans):
            break
        if spans[i+1].lo <= spans[i].hi + 1:
            spans[i].hi = max(spans[i].hi, spans[i+1].hi)
            del spans[i+1]
        else:
            i += 1

def forward(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt):
    spans_do = []
    spans_dont = []
    # forward calculation
    if cmd_lt != None:
        for s in spans:
            if s.lo >= cmd_lt:
                spans_dont.append(s)
            elif s.hi < cmd_lt:
                spans_do.append(s)
            else:
                spans_do.append(span(s.lo, cmd_lt-1))
                spans_dont.append(span(cmd_lt, s.hi))
    elif cmd_gt != None:
        for s in spans:
            if s.hi <= cmd_gt:
                spans_dont.append(s)
            elif s.lo > cmd_gt:
                spans_do.append(s)
            else:
                spans_dont.append(span(s.lo, cmd_gt))
                spans_do.append(span(cmd_gt+1, s.hi))
    else:
        spans_do = spans
    spans = spans_dont
    if cmd_add != None:
        for s in spans_do:
            spans.append(s + cmd_add)
    else:
        for s in spans_do:
            spans.append(cmd_sub - s)
    merge_spans(spans)
    return spans

spans = [span(2026, 2026)]
for cmd_add, cmd_sub, cmd_lt, cmd_gt in commands:
    spans = forward(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
assert len(spans) == 1
one = spans[0]
assert one.lo == one.hi
print('one', one.lo)

def backwards(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt):
    newspans = []
    for s in spans:
        if cmd_add != None:
            ns = s - cmd_add
        else:
            ns = cmd_sub - s

        if cmd_lt != None:
            # anything matching the condition must have gone through the operation
            # therefore it can not have been passed through
            if s.lo < cmd_lt:
                s.lo = cmd_lt

            # anything that after reversing the calculation would not match the condition
            # can not have been in the input
            if ns.hi >= cmd_lt:
                ns.hi = cmd_lt-1

            if s.lo <= s.hi:
                newspans.append(s)
            if ns.lo <= ns.hi:
                newspans.append(ns)

            if 0:
                if s.lo >= cmd_lt and ns.lo >= cmd_lt:
                    # entire span is over the limit, it did not trigger the condition and was unchanged
                    newspans.append(s)
                elif s.hi < cmd_lt and ns.hi < cmd_lt:
                    # entire span is under the limit, every element triggered the condition and changed
                    newspans.append(ns)
                elif s.lo >= cmd_lt and ns.lo < cmd_lt:
                    # right now it's over the limit, but before the calculation it could have been below
                    newspans.append(s)  # if the condition didn't trigger
                    end = min(ns.hi, cmd_lt-1)
                    newspans.append(span(ns.lo, end))  # if the condition DID trigger
                elif s.hi < cmd_lt and ns.hi >= cmd_lt:
                    newspans.append(span(ns.lo, cmd_lt-1))
                elif s.lo < cmd_lt and ns.lo >= cmd_lt:
                    newspans.append(span(cmd_lt, s.hi))
                else:
                    # never crossed
                    #print('---------------')
                    #print(cmd_add, cmd_sub, cmd_lt, cmd_gt)
                    #print(s, ns)
                    #print(s-cmd_lt)
                    assert s.lo <= cmd_lt and ns.lo <= cmd_lt
                    assert s.hi >= cmd_lt and ns.hi >= cmd_lt
                    newspans.append(span(cmd_lt, s.hi))  # condition didn't trigger
                    newspans.append(span(ns.lo, cmd_lt-1))  # condition did trigger
        elif cmd_gt != None:
            # anything matching the condition must have gone through the operation
            # therefore it can not have been passed through
            if s.hi > cmd_gt:
                s.hi = cmd_gt

            # anything that after reversing the calculation would not match the condition
            # can not have been in the input
            if ns.lo <= cmd_gt:
                ns.lo = cmd_gt+1

            if s.lo <= s.hi:
                newspans.append(s)
            if ns.lo <= ns.hi:
                newspans.append(ns)


            if 0:
                if s.hi <= cmd_gt and ns.hi <= cmd_gt:
                    newspans.append(s)
                elif s.lo > cmd_gt and ns.lo > cmd_gt:
                    # entire span is over the limit, every element triggered the condition and changed
                    newspans.append(ns)
                elif s.hi <= cmd_gt and ns.hi > cmd_gt:
                    newspans.append(s)
                    start = max(ns.lo, cmd_gt+1)
                    newspans.append(span(start, ns.hi))
                elif s.lo > cmd_gt and ns.lo <= cmd_gt:
                    # the entire original would have triggered, but there's some input that wouldn't have triggered
                    newspans.append(span(cmd_gt+1, ns.hi))
                elif s.hi > cmd_gt and ns.hi <= cmd_gt:
                    # the result has values that would have triggered the condition, but reversing the calculation
                    # gives values that would not trigger the condition. That makes all values over the limit impossible.
                    newspans.append(span(s.lo, cmd_gt))                
                else:
                    if not s.lo <= cmd_gt:
                        raise Exception
                    if not ns.lo <= cmd_gt:
                        raise Exception
                    if not s.hi >= cmd_gt:
                        raise Exception
                    if not ns.hi >= cmd_gt:
                        raise Exception
                    if 0:               
                        print('---------------')
                        print(cmd_add, cmd_sub, cmd_lt, cmd_gt)
                        print(s, ns)
                        print(s-cmd_gt)
                        assert s.lo <= cmd_gt and ns.lo <= cmd_gt
                        assert s.hi >= cmd_gt and ns.hi >= cmd_gt
                    newspans.append(span(s.lo, cmd_gt))
                    newspans.append(span(cmd_gt+1, ns.hi))
        else:
            # no conditions
            newspans.append(ns)
    merge_spans(newspans)
    return newspans

if 0:
    cmds = (-2, None, 15, None)
    spans = [span(10, 20)]
    print(spans)
    spans = backwards(spans, *cmds)
    print(spans)
    spans = forward(spans, *cmds)
    print(spans)

if 0:
    tests = [
        #  add   sub    lt    gt   input
        [(   5, None, None, None), span(5, 15)],
        [(  -5, None, None, None), span(5, 15)],
        [(   5, None,   50, None), span(5, 15)],
        [(   5, None, None,    0), span(5, 15)],
        [(   5, None,   10, None), span(5, 15)],
        [(  -5, None,   10, None), span(5, 15)],
        [(   5, None, None,   10), span(5, 15)],
        [(  -5, None, None,   10), span(5, 15)],
    ]
    for (cmd_add, cmd_sub, cmd_lt, cmd_gt), s in tests:
        spans = [s]
        print(f'CMD: {cmd_sub} - ACC + {cmd_add} IF <{cmd_lt} >{cmd_gt}')
        print('   in:', spans)
        spans = forward(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
        print('  mid:', spans)
        spans = backwards(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
        print('  out:', spans)

if 1:
    spans = [span(2026, 2026)]
    for cmd_add, cmd_sub, cmd_lt, cmd_gt in reversed(commands):
        spans = backwards(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
    #print('two', spans)
    print('two', sum(t.hi-t.lo+1 for t in spans))

# too high: 138297677190341
#           126962932793178

if 0:
    acc = set([span(2026, 2026)])
    i = -1
    for cmd_add, cmd_sub, cmd_lt, cmd_gt in reversed(commands):
        print('-----------------------')
        print(len(fulltext)+i, 'len', len(acc))
        print(fulltext[i])
        i -= 1
        newacc = set()
        for s in acc:
            if cmd_add != None:
                ns = s - cmd_add
            else:
                ns = cmd_sub - s
            if cmd_lt != None:
                if s.lo >= cmd_lt and ns.lo >= cmd_lt:
                    # entire span is beyond the limit, it did not trigger the condition and was unchanged
                    newacc.add(s)
                elif s.hi < cmd_lt and ns.hi < cmd_lt:
                    # entire span is under the limit, every element triggered the condition and changed
                    newacc.add(ns)
                elif s.hi >= cmd_lt and ns.lo < cmd_lt:
                    # right on the boundary
                    pass

                elif a >= cmd_lt and na < cmd_lt:
                    # crossed the boundary, two options here!
                    newacc.add(a)
                    newacc.add(na)
                elif a < cmd_lt and na >= cmd_lt:
                    pass
                else:
                    raise Exception
            elif cmd_gt != None:
                if a <= cmd_gt and na <= cmd_gt:
                    # new and old value below the limit, it can not have triggered
                    newacc.add(a)
                elif a > cmd_gt and na > cmd_gt:
                    # new and old value above the limit, it must have triggered
                    newacc.add(na)
                elif a <= cmd_gt and na > cmd_gt:
                    # crossed the boundary, two options here!
                    newacc.add(a)
                    newacc.add(na)
                elif a > cmd_gt and na <= cmd_gt:
                    # illegal
                    pass
                else:
                    print(a, na, cmd_gt)
                    raise Exception
            else:
                newacc.add(na)
        acc = newacc

    print(acc)
    print(len(acc))

"""
acc + 2 if acc < 10
06 08     06
07 09     07
08 10     08
09 11     09
10 10     08
11 11     09
12 12     10

acc - 2 if acc < 10
08 06     08
09 07     09
10 10     12
11 11     13
12 12     14

acc + 1 if acc > 10
08 08     07
09 09     08
10 10     09
   11     10
11 12     11
12 13     12
13 14     13

acc - 2 if acc > 10
07 07     09
08 08     10
09 09     11
10 10     12
11 09     11
12 10     12
13 11     13
"""