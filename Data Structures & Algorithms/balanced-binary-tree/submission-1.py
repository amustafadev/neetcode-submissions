# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        return self.foo(root) < float('inf')

    def foo(self, root: Optional[TreeNode]) -> bool:
        if not root:
            return 0
        
        left = self.foo(root.left)
        right = self.foo(root.right)

        if abs(left - right) > 1:
            return float('inf')

        return max(left, right) + 1

        