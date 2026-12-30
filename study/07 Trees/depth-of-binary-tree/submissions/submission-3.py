# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
             
        return self.depthFoo(root, 0)

    def depthFoo(self, root: Optional[TreeNode], depth: int):
        depth += 1

        if (not root.left) and (not root.right):
            return depth

        depthLeft, depthRight = 0, 0

        if root.left:
            depthLeft = self.depthFoo(root.left, depth)
        
        if root.right:
            depthRight = self.depthFoo(root.right, depth)

        return max(depthLeft, depthRight)