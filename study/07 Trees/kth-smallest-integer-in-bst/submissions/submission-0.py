# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        self.array = []

        def dfs(root: Optional[TreeNode]):
            if not root:
                return
            
            self.array.append(root.val)

            dfs(root.left)
            dfs(root.right)

            return

        dfs(root)
        return sorted(self.array)[k - 1]