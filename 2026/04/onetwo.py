barcodes = [l.strip() for l in open('2026/04/input.txt')]

def solve(barcode):
    # let's try prefixes of increasing length
    for l in range(1, len(barcode)):
        instructions = list(barcode[:l])

        # now check the remaining elements after the prefix
        pos = 0
        for i in range(l, len(barcode)):
            if barcode[i] == '?' or barcode[i] == instructions[pos]:
                # instruction matches
                pass
            elif instructions[pos] == '?':
                # barcode forces wildcard instruction to a specific color
                instructions[pos] = barcode[i]
            else:
                # instruction does not match
                break
            pos += 1
            if pos >= len(instructions):
                pos = 0
        else:
            # all instructions did match!
            break
    else:
        # none of the prefixes work, we need to send the entire barcode
        instructions = list(barcode)

    return len(instructions)


one = 0
for barcode in barcodes:
    one += solve(barcode)
print('one', one)

barcode = ''.join(barcodes)
two = solve(barcode)
print('two', two)