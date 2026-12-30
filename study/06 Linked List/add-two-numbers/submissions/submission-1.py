# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        total = self.listToNumber(l1) + self.listToNumber(l2)
        return self.numberToList(total)

    def listToNumber(self, head: Optional[ListNode]) -> int:
        res, index = 0, 0
        cur = head
        while cur:
            res += cur.val * (10 ** index)
            index += 1
            cur = cur.next
        return res

    def numberToList(self, n: int) -> Optional[ListNode]:
        digits = []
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
