"""
# Definition for a Node.
class Node:
    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
        self.val = int(x)
        self.next = next
        self.random = random
"""

# resubmitting because prev submission has slow runtime (297ms|beats 9.29%) and high memory (16.5MB|beats 14.54%)

class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        # create new nodes without next and random links
        # store map of old to new nodes
        cur, nodeMap = head, {None: None}
        while cur:
            nodeMap[cur] = Node(cur.val)
            cur = cur.next

        # create links on a second pass
        cur = head
        while cur:
            nodeMap[cur].next = nodeMap[cur.next]
            nodeMap[cur].random = nodeMap[cur.random]
            cur = cur.next

        # return
        return nodeMap[head]
