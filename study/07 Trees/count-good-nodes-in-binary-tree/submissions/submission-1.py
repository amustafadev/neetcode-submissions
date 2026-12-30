# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # last submission scored 159ms (beats 100.00%) abd 25.0 MB (beats 88.53%) 
    def goodNodes(self, root: TreeNode) -> int:

        def dfs(root: TreeNode, largest: int, count: int):
            if not root:
                return count

            if root.val >= largest:
                count += 1
                largest = root.val

            count = dfs(root.left, largest, count)
            count = dfs(root.right, largest, count)

            return count

        return dfs(root, float('-inf'), 0)