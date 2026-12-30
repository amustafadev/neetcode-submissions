# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # self.array approach should theoretically be faster
    # the other approach requires copying full array at concat time
    # actual submissions however show no real difference
    # i prefer prev approch because it is more intuitive imo

    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        self.array = []

        def dfs(root: Optional[TreeNode]):
            if not root:
                return
            
            dfs(root.left)
            self.array.append(root.val)
            dfs(root.right)

        dfs(root)
        return self.array[k - 1]