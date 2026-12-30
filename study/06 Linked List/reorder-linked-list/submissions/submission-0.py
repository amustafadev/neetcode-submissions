# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # find length
        cur, length = head, 0
        while cur:
            length += 1
            cur = cur.next

        # split halfway
        split_index = length // 2
        dummy = ListNode()
        list2 = dummy

        cur, index = head, -1
        while cur:
            index += 1
            
            if index == split_index:
                temp = cur
                cur = cur.next
                temp.next = None
                continue
            
            if index > split_index:
                list2.next = cur
                list2 = cur
            
            cur = cur.next

        list2 = dummy.next

        # reverse list 2
        prev, cur = None, list2
        while cur:
            temp = cur.next
            cur.next = prev
            prev = cur
            cur = temp
        
        # new list
        list1 = head
        list2 = prev

        while list2:
            temp1 = list1.next
            temp2 = list2.next

            list1.next = list2
            list2.next = temp1

            list1 = temp1
            list2 = temp2

            [2, 4, 6]
            [10, 8]

        
