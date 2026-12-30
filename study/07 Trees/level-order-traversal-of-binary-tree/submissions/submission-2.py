# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # last submission scored 156ms (beats 99.93%) and 11.3 MB (beats 13.78%)

    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []

        stack = [[root]]
        res = [[root.val]]

        while True:
            stackLayer, resLayer = [], []
            for node in stack[-1]:
                if node.left:
                    stackLayer.append(node.left)
                    resLayer.append(node.left.val)
                if node.right:
                    stackLayer.append(node.right)
                    resLayer.append(node.right.val)

            if not stackLayer:
                break

            stack.append(stackLayer)
            res.append(resLayer)

        return res