"""
# Definition for a Node.
class Node:
    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
        self.val = int(x)
        self.next = next
        self.random = random
"""

class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        old2newMap, connectRequestMap = {}, {}

        dummy = Node(0)
        prev, cur = dummy, head
        while cur:
            # create new node
            new = Node(cur.val)
            old2newMap[cur] = new

            # update next pointer of prev
            prev.next = new

            # update random
            if cur.random:
                if old2newMap.get(cur.random):
                    new.random = old2newMap[cur.random]
                elif cur.random in connectRequestMap:
                    connectRequestMap[cur.random] += [new]
                else:
                    connectRequestMap[cur.random] = [new]
            
            # check request
            if connectRequestMap.get(cur):
                for node in connectRequestMap[cur]:
                    node.random = new

            # update pointers
            prev = new
            cur = cur.next

        # return
        return dummy.next
