class LRUCache:

    class Node:
        def __init__(self, key: int, val: int, prev = None, next = None) -> None:
            self.key = key
            self.val = val
            self.prev = prev
            self.next = next

    def __init__(self, capacity: int):
        self.head = None
        self.tail = None
        self.hashmap = {}
        self.capacity = capacity

    def move_to_tail(self, node) -> None:
        if node is self.tail:
            return
        
        if node is self.head:
            self.head = node.next
        else:
            node.prev.next = node.next
        
        node.next.prev = node.prev
        node.next = None
        node.prev = self.tail
        self.tail.next = node
        self.tail = node

    def get(self, key: int) -> int:
        node = self.hashmap.get(key)
        if node:
            self.move_to_tail(node)
            return node.val
        return -1

    def put(self, key: int, value: int) -> None:
        # update value
        node = self.hashmap.get(key)
        if node:
            node.val = value
            self.move_to_tail(node)
            return

        # create node
        node = self.Node(key, value)
        self.hashmap[key] = node

        # add to linked list
        if self.head is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            node.prev = self.tail
            self.tail = node
        
        # check capacity
        if len(self.hashmap) <= self.capacity:
            return

        # remove least used node
        del self.hashmap[self.head.key]
        self.head = self.head.next
        self.head.prev = None
