# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

# last submission
# coded solution is a simpler version of iterative DFS provided in the solutions
# 27ms (beats 99.24%) and 7.7MB (beata 100.00%) 

class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        return self.depthFoo(root, 0)

    def depthFoo(self, root: Optional[TreeNode], depth: int):
        if not root:
            return depth

        depth += 1

        if (not root.left) and (not root.right):
            return depth

        depthLeft = self.depthFoo(root.left, depth)
        depthRight = self.depthFoo(root.right, depth)

        return max(depthLeft, depthRight)