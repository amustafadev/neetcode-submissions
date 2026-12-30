# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        self.longest = 0
        self.foo(root)
        return self.longest

    def foo(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0

        depthLeft = self.foo(root.left)
        depthRight = self.foo(root.right)

        self.longest = max(self.longest, depthLeft + depthRight)

        return max(depthLeft, depthRight) + 1

