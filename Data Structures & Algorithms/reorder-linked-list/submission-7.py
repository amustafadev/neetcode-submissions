# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

# resubmitting to log results
# previous submission was optimal at 27ms (beats 99.77%), memory at 8.0 MB (beats 94.72%)
# this version is identical. can be discarded/ignored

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
