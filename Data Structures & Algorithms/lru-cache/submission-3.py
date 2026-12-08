class LRUCache:

    class Node:
        def __init__(self, key: int, val: int, next = None) -> None:
            self.key = key
            self.val = val
            self.next = next

    def __init__(self, capacity: int):
        self.size = 0
        self.head = None
        self.tail = None
        self.capacity = capacity

    def move_to_tail(self, prev, cur) -> None:
        if cur == self.tail:
            return
        
        if prev:
            prev.next = cur.next
        else:
            self.head = cur.next
        
        cur.next = None
        self.tail.next = cur
        self.tail = cur

        return

    def get(self, key: int) -> int:
        prev, cur = None, self.head
        while cur:
            if cur.key == key:
                self.move_to_tail(prev, cur)
                return cur.val
            prev = cur
            cur = cur.next
        return -1

    def put(self, key: int, value: int) -> None:
        # check capacity
        if self.capacity == 0:
            return

        # update value
        prev, cur = None, self.head
        while cur:
            if cur.key == key:
                cur.val = value
                self.move_to_tail(prev, cur)
                return
            prev = cur
            cur = cur.next

        # add key
        node = self.Node(key, value)
        if self.head:
            self.tail.next = node
            self.tail = self.tail.next
        else:
            self.head = node
            self.tail = node
        self.size += 1

        # check capacity
        if self.size > self.capacity:
            self.head = self.head.next
            self.size -=1
        
        # return
        return
