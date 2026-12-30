# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        prev = dummy
        
        n1, n2, carry = l1, l2, 0
        while n1 or n2 or carry:
            digit = carry
            if n1:
                digit += n1.val
                n1 = n1.next
            if n2:
                digit += n2.val
                n2 = n2.next

            if digit >= 10:
                digit %= 10
                carry = 1
            else:
                carry = 0
        
            node = ListNode(digit)
            prev.next = node
            prev = node

        return dummy.next