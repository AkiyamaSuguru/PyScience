import threading

count = 0


def add():
    global count
    for i in range(1_000_000):
        count = count + 1


threads = [threading.Thread(target=add) for i in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(count)
