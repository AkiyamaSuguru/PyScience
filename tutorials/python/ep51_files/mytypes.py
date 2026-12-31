class Box:
    def __init__(self):
        self.cap = 4
        self.n = 0
        self.mem = [None] * self.cap

    def append(self, x):
        if self.n == self.cap:
            self.grow()
        self.mem[self.n] = x
        self.n += 1

    def grow(self):
        self.cap *= 2
        new = [None] * self.cap
        for i in range(self.n):
            new[i] = self.mem[i]
        self.mem = new


class MyList(Box):
    def __len__(self):
        return self.n

    def __getitem__(self, i):
        if not 0 <= i < self.n:
            raise IndexError("超出范围")
        return self.mem[i]

    def __setitem__(self, i, x):
        if not 0 <= i < self.n:
            raise IndexError("超出范围")
        self.mem[i] = x

    def __iter__(self):
        for i in range(self.n):
            yield self.mem[i]

    def __repr__(self):
        return f"MyList({list(self)})"


class Slots:
    def __init__(self):
        self.size = 8
        self.used = 0
        self.slots = [None] * self.size

    def find(self, key):
        i = hash(key) % self.size
        while self.slots[i] is not None and self.slots[i][0] != key:
            i = (i + 1) % self.size
        return i

    def grow(self):
        old = self.slots
        self.size *= 2
        self.used = 0
        self.slots = [None] * self.size
        for item in old:
            if item is not None:
                self[item[0]] = item[1]


class MyDict(Slots):
    def __setitem__(self, key, value):
        i = self.find(key)
        if self.slots[i] is None:
            self.used += 1
        self.slots[i] = (key, value)
        if self.used > self.size * 2 // 3:
            self.grow()

    def __getitem__(self, key):
        item = self.slots[self.find(key)]
        if item is None:
            raise KeyError(key)
        return item[1]

    def __len__(self):
        return self.used

    def __iter__(self):
        return (item[0] for item in self.slots if item is not None)

    def __contains__(self, key):
        return self.slots[self.find(key)] is not None
