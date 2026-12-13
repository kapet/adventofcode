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

class span:
    # span(a,b) -> all numbers from a to b (inclusive both ends!)
    def __init__(self, lo, hi):
        if lo > hi:
            lo, hi = hi, lo
        self.lo = lo
        self.hi = hi

    def __add__(self, other: int) -> 'span':
        return span(self.lo + other, self.hi + other)

    def __sub__(self, other: int) -> 'span':
        return span(self.lo - other, self.hi - other)

    def __rsub__(self, other: int) -> 'span':
        return span(other - self.lo, other - self.hi)

    def __eq__(self, value: 'span') -> 'span':
        return self.lo == value.lo and self.hi == value.hi

    def __repr__(self):
        return f'{self.lo}<>{self.hi}'

    def __lt__(self, other):
        return self.lo < other.lo

def merge_spans(spans: list):
    # in-place combine overlapping or directly adjacent spans

    # sort by low values
    spans.sort()

    # using a while loop to modify the list while we iterate over it
    # we stay on one element until we merged it with every following element that overlaps
    i = 0
    while True:
        if i+1 == len(spans):
            # there is no following element
            break
        if spans[i+1].lo <= spans[i].hi + 1:
            # next element is overlapping or adjacent, drop it and merge it into this one
            spans[i].hi = max(spans[i].hi, spans[i+1].hi)
            del spans[i+1]
        else:
            # nothing to merge, check next
            i += 1

def step_forward(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt):
    # first identify spans where the operation is applied and where it isn't applied
    spans_do = []
    spans_dont = []
    if cmd_lt != None:
        for s in spans:
            if s.lo >= cmd_lt:
                # entire span above the limit
                spans_dont.append(s)
            elif s.hi < cmd_lt:
                # entire span below the limit
                spans_do.append(s)
            else:
                # split into part that is below, and part that is above the limit
                spans_do.append(span(s.lo, cmd_lt-1))
                spans_dont.append(span(cmd_lt, s.hi))
    elif cmd_gt != None:
        for s in spans:
            if s.hi <= cmd_gt:
                # entirely below the limit
                spans_dont.append(s)
            elif s.lo > cmd_gt:
                # entirely above the limit
                spans_do.append(s)
            else:
                # split into below/above parts
                spans_dont.append(span(s.lo, cmd_gt))
                spans_do.append(span(cmd_gt+1, s.hi))
    else:
        # no condition, so apply to whole span
        spans_do = spans

    # move unaffected spans straight into the output
    spans = spans_dont

    # for all the affected spans, apply the op and put the result into the output
    if cmd_add != None:
        for s in spans_do:
            spans.append(s + cmd_add)
    else:
        for s in spans_do:
            spans.append(cmd_sub - s)

    # reduce the size of the output
    merge_spans(spans)
    return spans

spans = [span(2026, 2026)]
for cmd_add, cmd_sub, cmd_lt, cmd_gt in commands:
    spans = step_forward(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
assert len(spans) == 1
one = spans[0]
assert one.lo == one.hi
print('one', one.lo)

def step_backwards(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt):
    newspans = []
    for s in spans:
        # using the given output, calculate what the input for the op would have been
        if cmd_add != None:
            ns = s - cmd_add
        else:
            ns = cmd_sub - s

        # now consider the given output as "possibly passed through input values",
        # and the calculated input as the "possible modified input values".
        # these can and will have overlaps!

        if cmd_lt != None:
            # any input matching the condition would have gone through the operation,
            # therefore such values can not be part of the values that have been passed through
            if s.lo < cmd_lt:
                s.lo = cmd_lt

            # any input NOT matching the condition would NOT have gone through the op,
            # therefore such values can not be part of the possible input values
            if ns.hi >= cmd_lt:
                ns.hi = cmd_lt-1

            # the checks may have shifted boundaries such that the entire span is wiped out
            if s.lo <= s.hi:
                newspans.append(s)
            if ns.lo <= ns.hi:
                newspans.append(ns)

        elif cmd_gt != None:
            # same as above - limit the possible passed through input
            if s.hi > cmd_gt:
                s.hi = cmd_gt

            # and limit the possible modified input
            if ns.lo <= cmd_gt:
                ns.lo = cmd_gt+1

            # and only include spans that still have values
            if s.lo <= s.hi:
                newspans.append(s)
            if ns.lo <= ns.hi:
                newspans.append(ns)

        else:
            # no conditions means the op was always applied
            newspans.append(ns)

    # reduce the size of the output, there will probably be many overlapping spans
    merge_spans(newspans)
    return newspans

spans = [span(2026, 2026)]
for cmd_add, cmd_sub, cmd_lt, cmd_gt in reversed(commands):
    spans = step_backwards(spans, cmd_add, cmd_sub, cmd_lt, cmd_gt)
print('two', sum(t.hi-t.lo+1 for t in spans))
