# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

# resubmitting to check optimality
# submitted version is the optimal solution provided
# runtime is still around 40ms (beats 18%). expected is best (27-28ms)

class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # find midpoint -> slow fast pointer method lands slow at ceil(len/2)
        slow, fast = head, head.next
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
        first, second = head, prev
        while second:
            temp1, temp2 = first.next, second.next
            first.next = second
            second.next = temp1
            first, second = temp1, temp2
