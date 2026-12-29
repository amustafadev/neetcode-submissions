# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # last submission improved significantly on memory for some reason
    # optimal DFS solution provided on leetcode is pretty much identical 
    # last submission scored best at 74ms (beats 84.00%) and 13.4MB (beats 81.97%)
    # additional memory likely because DFS approach

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        
        def dfs(root: Optional[TreeNode], minim: int, maxim: int):
            if not root:
                return True
            
            if root.val <= minim or root.val >= maxim:
                return False

            return dfs(root.left, minim, root.val) and  dfs(root.right, root.val, maxim)

        return dfs(root, -1000000000, 1000000000)