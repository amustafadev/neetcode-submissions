# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    longest = 0
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        self.foo(root)
        return self.longest

    def foo(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0

        if (not root.left) and (not root.right):
            return 1

        depthLeft = self.foo(root.left)
        depthRight = self.foo(root.right)

        maxDepth = max(depthLeft, depthRight)
        self.longest = max(self.longest, depthLeft + depthRight)

        return maxDepth + 1

