# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:

        def dfs(root: TreeNode):
            if (not root):
                return (False, False, None)

            aT = root is p
            bT = root is q
            cT = None

            aL, bL, cL = dfs(root.left)
            aR, bR, cR = dfs(root.right)

            a = aT or aL or aR
            b = bT or bL or bR
            c = cT or cL or cR

            if (a and b) and (not c):
                c = root

            return (a, b, c)

        a, b, c = dfs(root)
        return c