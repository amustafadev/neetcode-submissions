# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        # edge case
        if not list1:
            return list2

        # initialize pointers
        start = list1 if (not list2 or list1.val <= list2.val) else list2 
        l, r = None, list1
        p = list2

        while p:
            # merge behind r
            if (not r) or (p.val < r.val):
                temp = p.next
                if l:
                    l.next = p
                p.next = r
                l = p
                p = temp
            
            # slide l-r window
            else:
                l = r
                r = r.next
        
        return start
            