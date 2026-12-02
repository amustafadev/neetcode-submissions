# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

# this version is provided optimal solution
# resubmitting because previous result was suboptimal. 55ms (beats 0.27%)
# if result still comes just as slow, no further submission will follow
# in which case I wonder if my version was objectively faster

class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        left, right = dummy, head
        
        while n > 0 and right:
            right = right.next
            n -= 1
        
        while right:
            left = left.next
            right = right.next

        left.next = left.next.next

        return dummy.next
