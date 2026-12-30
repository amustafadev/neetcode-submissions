class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        # treat each element as a node
        # index of the element can be assumed as "val" of the node (not relevant to question)
        # the value of the element at any index is the index of the node it points to
        # e.g if value at index 5 is 3, the node with value 5 points to the node with value 3
        # list of n + 1 elements but only possible 1 - n values guarantees a cycle because
        # at least 1 value will repeat
        # use floyd'a algorithm to detect start of cycle

        slow, fast = 0, 0
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break

        slow2 = 0
        while slow != slow2:
            slow = nums[slow]
            slow2 = nums[slow2]

        return slow