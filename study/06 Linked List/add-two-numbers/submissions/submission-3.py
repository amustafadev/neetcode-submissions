# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        n1, index = 0, 0
        cur = l1
        while cur:
            n1 += cur.val * (10 ** index)
            index += 1
            cur = cur.next

        n2, index = 0, 0
        cur = l2
        while cur:
            n2 += cur.val * (10 ** index)
            index += 1
            cur = cur.next

        n, digits = n1 + n2, []
        while True:
            d = n % 10
            digits.append(d)
            n = (n - d) // 10
            if n == 0:
                break
        
        dummy = ListNode()
        prev = dummy
        for d in digits:
            cur = ListNode(d)
            prev.next = cur
            prev = cur

        return dummy.next
