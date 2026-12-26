# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # this is a more code efficient solution but performs exactly the same

    def goodNodes(self, root: TreeNode) -> int:

        def dfs(root: TreeNode, largest: int):
            if not root:
                return 0

            count = 0

            if root.val >= largest:
                count += 1
                largest = root.val

            return count + dfs(root.left, largest) + dfs(root.right, largest)

        return dfs(root, float('-inf'))