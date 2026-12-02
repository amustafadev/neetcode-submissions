# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        # reverse list
        prev, cur = None, head
        while cur:
            temp = cur.next
            cur.next = prev
            prev = cur
            cur = temp
        
        # reverse list but skip nth node
        head = prev
        i, prev, cur = 1, None, head
        while cur:
            if i == n:
                cur = cur.next
            else:
                temp = cur.next
                cur.next = prev
                prev = cur
                cur = temp
            i += 1

        return prev