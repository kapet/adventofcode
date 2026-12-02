waypoints = "roygbv"
matrix = {}
wp2 = waypoints + waypoints
for i in range(len(waypoints)):
    for j in range(1, len(waypoints)+1):
        matrix.setdefault(wp2[i], {})[wp2[i+j]] = j

#program = "roygbvroygbvroygbv"
program = open('2026/02/input.txt').read().strip()

def distance(program):
    one = 0
    position = 'r'
    for next in program:
        one += matrix[position][next]
        position = next
    return one
print('one', distance(program))

program = ''.join(sorted(list(program), key=lambda x: "rvbgyo".index(x)))
print('two', distance(program))
