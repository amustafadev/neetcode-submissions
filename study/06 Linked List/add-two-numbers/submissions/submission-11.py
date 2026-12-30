# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        prev = dummy
        
        carry = 0
        while l1 or l2 or carry:
            digit = carry

            if l1:
                digit += l1.val
                l1 = l1.next
            if l2:
                digit += l2.val
                l2 = l2.next

            carry, digit = divmod(digit, 10)
        
            prev.next = ListNode(digit)
            prev = prev.next

        return dummy.next