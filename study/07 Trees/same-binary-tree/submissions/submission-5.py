# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:

        if (not p) and (not q):
            return True

        if (not p) or (not q):
            return False

        if p.val != q.val:
            return False

        """
        checking one by one is slower since right
        will be computed even if left is false

        # left = dfs(p.left, q.left)
        # right = dfs(q.right, q.right)

        we can return false if left is false immediately
        or write the return statement as written below
        """

        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)