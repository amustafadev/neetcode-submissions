# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # find midpoint -> slow fast pointer method lands slow at ceil(len/2)
        slow, fast = head, head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next

        # reverse list after midpoint
        cur = slow.next
        prev, slow.next = None, None
        while cur:
            temp = cur.next
            cur.next = prev
            prev = cur
            cur = temp
        
        # merge lists
        p1, p2 = head, prev
        while p2:
            temp1, temp2 = p1.next, p2.next
            p1.next, p2.next = p2, temp1
            p1, p2 = temp1, temp2
