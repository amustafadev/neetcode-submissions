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

        stack, res = [root], [[root.val]]

        while True:
            newStack, layer = [], []
            for node in stack:
                if node.left:
                    newStack.append(node.left)
                    layer.append(node.left.val)
                if node.right:
                    newStack.append(node.right)
                    layer.append(node.right.val)
            
            if not newStack:
                break

            stack = newStack
            res.append(layer)

        return res