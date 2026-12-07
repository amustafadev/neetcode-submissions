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
        while (n1 or n2) or carry:
            digit = (n1.val if n1 else 0) + (n2.val if n2 else 0) + carry

            if digit >= 10:
                digit %= 10
                carry = 1
            else:
                carry = 0
        
            node = ListNode(digit)
            prev.next = node
            prev = node

            n1 = n1.next if n1 else None
            n2 = n2.next if n2 else None

        return dummy.next