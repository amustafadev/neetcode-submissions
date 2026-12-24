# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
    
        def dfs(r1, r2):
            if r1 is r2:
                return True

            if not(r1 and r2) or (r1.val != r2.val):
                return False

            """
            checking one by one is slower since right
            will be computed even if left is false

            # left = dfs(r1.left, r2.left)
            # right = dfs(r1.right, r2.right)

            we can return false if left is false immediately
            or write the return statement as written below
            """

            return dfs(r1.left, r2.left) and dfs(r1.right, r2.right)

        return dfs(p, q)