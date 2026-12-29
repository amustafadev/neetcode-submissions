# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        
        def dfs(root: Optional[TreeNode], minim: int, maxim: int):
            if not root:
                return True
            
            if root.val <= minim or root.val >= maxim:
                return False

            left = dfs(root.left, minim, root.val)
            right = dfs(root.right, root.val, maxim)

            return left and right

        return dfs(root, -1000000000, 1000000000)