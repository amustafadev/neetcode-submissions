# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        # find length
        L, cur = 0, head
        while cur:
            cur = cur.next
            L += 1
        
        # get index of node to remove
        N = L - n
        
        # remove node
        i, prev, cur = 0, None, head
        while i < N:
            prev = cur
            cur = cur.next
            i += 1
        if prev:
            prev.next = cur.next
        else:
            head = cur.next
        
        # return
        return head
