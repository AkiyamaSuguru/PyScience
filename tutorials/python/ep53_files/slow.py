def squares(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def easy(n):
    return sum(range(n))


for k in range(30):
    squares(300_000)
    easy(300_000)
