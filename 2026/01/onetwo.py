import collections
import math

numbers = [int(n) for n in open("2026/01/input.txt")]
counter = collections.Counter(numbers)
in_order = counter.most_common()

print("one", math.prod([n for n, _ in in_order[:3]]))
print("two", math.prod([n for n, _ in in_order[-3:]]))