# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

# final submission with same code. Prev was rated too slow (30ms | Beats 40.42%)
# retrying because this is the given optimal solution with some submissions beating 99%
# i wonder if my 1st sublission is more reliably optimal

class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        # initialize merged list
        merged = ListNode()
        node = merged

        # merge nodes
        while list1 and list2:
            if list1.val < list2.val:
                node.next = list1
                list1 = list1.next
            else:
                node.next = list2
                list2 = list2.next
            node = node.next

        # merge remainded if existes
        node.next = list1 or list2

        # return start node
        return merged.next
            