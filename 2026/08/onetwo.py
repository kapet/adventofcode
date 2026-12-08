for l in open('2026/08/input.txt'):
    a, b = l.strip().split(': ')
    if a == 'Seed':
        seed = b
    elif a == 'Password start':
        start = int(b)
    elif a == 'Password length':
        length = int(b)

passw = list(seed)
i = 1
while len(passw) < start + length:
    x = passw[i-1:2*i-1]
    x = list(reversed(x))
    passw.extend(x)
    i += 1
print('one', ''.join(passw[start-1:start-1+length]))

import math
def degauss(s):
    n = (math.isqrt(1+8*s) - 1) // 2
    i = s - (n*(n+1)) // 2
    return n+1, i

x = 100000000000000 + start - len(seed)
two = []
for p in range(x, x+length):
    while True:
        p, i = degauss(p-1)
        p = (p - len(seed)) + (p-1-i)
        if p < 10:
            break
    two.append(passw[p+len(seed)-1])
print('two', ''.join(two))

"""
            1     1     2     2     3     3    4     4    5.    5    6     6
1   5       0     5     0     5     0     5    0.    5    0     5    0     5
abcde a cb edc caed ebcae cdebca accdebc deaccdeb bedeaccde acbedeaccd ceacbedeacc
SSSSS                                                                ^ ^^^^^
      1 2. 3.  4    5     6      7       8        9         10         11
                                                                     

"""